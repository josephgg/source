#!/usr/bin/env python3
"""legado 精选书源域名探活。

只探测「精选候选」域名（分级 verified/curated 且非成人，来自 api/index.json 的
lite_candidates），结果合并进 domain_health.json：
  status   ok(2xx/3xx) / weak(4xx/5xx，站点可达但根路径被拦或无首页，API 型书源常见) /
           dead(仅 DNS 解析失败) / unknown(超时/连接失败/TLS 错误)
  dead_streak  连续 dead 轮数；build.py 只对 dead_streak>=3 的域名执行「退出精选」
  ok_streak    连续 ok 轮数

只有 DNS 解析失败（NXDOMAIN 等）才算 dead。根路径 404 不算死——很多书源基址是
API 子域名，根路径本来就 404；超时与连接失败记 unknown，避免海外 CI 或本机网络
抖动误杀境内站点。

用法：
  python tools/probe_domain.py                  # 探测候选域名（20 小时内已测的跳过）
  python tools/probe_domain.py --force          # 全部重测
  python tools/probe_domain.py --max-age 0 --workers 48 --timeout 6
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import socket
import ssl
import sys
import time
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime, timezone, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent  # legado/
INDEX_PATH = HERE / "api" / "index.json"
HEALTH_PATH = HERE / "domain_health.json"
TZ = timezone(timedelta(hours=8))
UA = ("Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/120.0 Mobile Safari/537.36")


def now_iso() -> str:
    return datetime.now(TZ).isoformat(timespec="seconds")


def parse_iso(s: str) -> datetime | None:
    if not s:
        return None
    try:
        return datetime.fromisoformat(s)
    except ValueError:
        return None


def probe_host(host: str, timeout: float) -> dict:
    """返回 {status, http_status, response_ms, evidence}。"""
    t0 = time.time()
    last_err = ""
    dns_failed = 0
    schemes = ("https", "http")
    for scheme in schemes:
        url = f"{scheme}://{host}/"
        req = urllib.request.Request(url, headers={
            "User-Agent": UA,
            "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9",
        })
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                resp.read(512)
                ms = int((time.time() - t0) * 1000)
                code = resp.status
                status = "ok" if code < 400 else "weak"
                return {"status": status, "http_status": code, "response_ms": ms,
                        "evidence": f"{scheme} {code}"}
        except urllib.error.HTTPError as exc:
            ms = int((time.time() - t0) * 1000)
            return {"status": "weak", "http_status": exc.code, "response_ms": ms,
                    "evidence": f"{scheme} {exc.code}"}
        except (urllib.error.URLError, ssl.SSLError, TimeoutError, OSError) as exc:
            reason = getattr(exc, "reason", None)
            if isinstance(reason, socket.gaierror) or isinstance(exc, socket.gaierror):
                dns_failed += 1
            last_err = f"{scheme} {type(exc).__name__}: {str(exc)[:100]}"
            continue
    ms = int((time.time() - t0) * 1000)
    if dns_failed == len(schemes):
        return {"status": "dead", "http_status": None, "response_ms": ms, "evidence": f"dns: {last_err[:100]}"}
    return {"status": "unknown", "http_status": None, "response_ms": ms, "evidence": last_err}


def main():
    ap = argparse.ArgumentParser(description="legado 精选书源域名探活")
    ap.add_argument("--index", default=str(INDEX_PATH))
    ap.add_argument("--health", default=str(HEALTH_PATH))
    ap.add_argument("--workers", type=int, default=32)
    ap.add_argument("--timeout", type=float, default=6.0)
    ap.add_argument("--max-age", type=float, default=20.0, help="小时内已测过的域名跳过（默认 20）")
    ap.add_argument("--force", action="store_true", help="忽略 max-age 全部重测")
    ap.add_argument("--limit", type=int, default=0, help="只测前 N 个（调试用）")
    args = ap.parse_args()

    index = json.loads(Path(args.index).read_text(encoding="utf-8"))
    candidates = list(index.get("lite_candidates") or [])
    if not candidates:
        print("index.json 里没有 lite_candidates，先跑 build.py")
        sys.exit(1)
    if args.limit:
        candidates = candidates[:args.limit]

    health_path = Path(args.health)
    health = {"generated_at": "", "summary": {}, "hosts": {}}
    if health_path.exists():
        try:
            health = json.loads(health_path.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            pass
    prev_hosts: dict = health.get("hosts", {}) or {}
    now = datetime.now(TZ)

    todo = []
    skipped = 0
    for host in candidates:
        old = prev_hosts.get(host)
        if old and not args.force:
            checked = parse_iso(old.get("checked_at", ""))
            if checked and (now - checked).total_seconds() < args.max_age * 3600:
                skipped += 1
                continue
        todo.append(host)

    results: dict[str, dict] = {}
    if todo:
        t0 = time.time()
        done = 0
        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
            fut = {pool.submit(probe_host, h, args.timeout): h for h in todo}
            for f in concurrent.futures.as_completed(fut):
                h = fut[f]
                try:
                    res = f.result()
                except Exception as exc:  # noqa: BLE001
                    res = {"status": "unknown", "http_status": None, "response_ms": None,
                           "evidence": f"{type(exc).__name__}: {str(exc)[:80]}"}
                old = prev_hosts.get(h) or {}
                ds = int(old.get("dead_streak", 0))
                oks = int(old.get("ok_streak", 0))
                st = res["status"]
                if st == "dead":
                    ds, oks = ds + 1, 0
                elif st == "ok":
                    ds, oks = 0, oks + 1
                elif st == "weak":
                    ds, oks = 0, 0
                # unknown：保持原 streak，避免网络抖动反复横跳
                res.update({"checked_at": now_iso(), "dead_streak": ds, "ok_streak": oks})
                results[h] = res
                done += 1
                if done % 50 == 0 or done == len(todo):
                    print(f"  探活进度 {done}/{len(todo)}（{time.time() - t0:.1f}s）", flush=True)

    merged: dict[str, dict] = {}
    for host in candidates:
        if host in results:
            merged[host] = results[host]
        elif host in prev_hosts:
            merged[host] = prev_hosts[host]

    summary = dict(Counter(v.get("status", "unknown") for v in merged.values()))
    summary["dead_excluded"] = sum(1 for v in merged.values() if int(v.get("dead_streak", 0)) >= 3)
    out = {
        "generated_at": now_iso(),
        "checked_this_run": len(results),
        "skipped_recent": skipped,
        "summary": summary,
        "hosts": dict(sorted(merged.items())),
    }
    tmp = health_path.with_name(health_path.name + ".tmp")
    tmp.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    os.replace(tmp, health_path)
    print(f"域名探活完成：候选 {len(candidates)}，本轮测 {len(results)}，跳过 {skipped}；{summary}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
