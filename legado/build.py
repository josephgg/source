#!/usr/bin/env python3
"""legado 书源构建器。

抓取 sources.json 里的公开书源仓库 → 字段清洗 → 按「归一化地址 + 名称」去重 →
分级（verified / curated / community）→ 输出：
  api/all.json    全量清洗去重后的书源数组（Legado 直接导入）
  api/lite.json   精选档：verified + curated，剔除成人源与连续三轮 DNS 解析失败的域名
  api/index.json  构建元数据（计数、md5、上游状态、精选候选域名）
  report.md       构建报告
  data/releases.jsonl  每次有变化的发布快照（追加）
  data/legado_catalog.sqlite3  长期源库（本机持久化，已 gitignore）

用法：
  python build.py             # 正常抓取并构建
  python build.py --offline   # 只用 data/cache 缓存重建（CI 探活后二次构建用）
  python build.py --no-db     # 不写 SQLite
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import traceback
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

HERE = Path(__file__).resolve().parent  # legado/
API_DIR = HERE / "api"
DATA_DIR = HERE / "data"
CACHE_DIR = DATA_DIR / "cache"
CONFIG_PATH = HERE / "sources.json"
HEALTH_PATH = HERE / "domain_health.json"
RELEASES_PATH = DATA_DIR / "releases.jsonl"
REPORT_PATH = HERE / "report.md"
LAST_ERROR_PATH = HERE / "last_error.txt"
DB_PATH = DATA_DIR / "legado_catalog.sqlite3"

TZ = timezone(timedelta(hours=8))
TIER_RANK = {"verified": 0, "curated": 1, "community": 2}
# 域名连续多少轮 DNS 解析失败才退出精选（probe_domain.py 只把 DNS 失败判为 dead）
DEAD_STREAK_EXCLUDE = 3
RULE_KEYS = ("ruleSearch", "ruleExplore", "ruleBookInfo", "ruleToc", "ruleContent", "ruleReview")
BOOL_KEYS = ("enabled", "enabledExplore", "enabledCookieJar", "enabledReview", "customButton", "eventListener")
INT_KEYS = ("weight", "customOrder", "bookSourceTimeout")
TIME_KEYS = ("lastUpdateTime", "respondTime")
# 阅读 2.x / 其它阅读器 / 校验工具残留字段，Legado 3 不识别，统一清掉
LEGACY_DROP = {
    "bookInfoRule", "contentRule", "exploreRule", "searchRule", "tocRule", "key", "tag",
    "chapterContent", "chapterCount", "checkResult", "checkResultDetail", "checkKeyWord",
    "loginJs", "contentType", "enabledSearch",
}

UA = "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Mobile Safari/537.36"


def now_iso() -> str:
    return datetime.now(TZ).isoformat(timespec="seconds")


def load_config() -> dict:
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8", newline="\n")
    os.replace(tmp, path)


# --------------------------------------------------------------------------- 抓取

def http_get(url: str, timeout: int) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def fetch_upstream(up: dict, timeout: int, offline: bool) -> tuple[list | None, str, str, str]:
    """返回 (records, status, error, used_url)。status: ok / stale(缓存兜底) / failed / offline。"""
    cache = CACHE_DIR / f"{up['id']}.json"
    urls = [up["url"]] + list(up.get("fallback") or [])
    if offline:
        if cache.exists():
            try:
                return json.loads(cache.read_text(encoding="utf-8")), "offline", "", str(cache)
            except Exception as exc:  # noqa: BLE001
                return None, "failed", f"cache broken: {exc}", ""
        return None, "failed", "offline and no cache", ""

    errors: list[str] = []
    for url in urls:
        try:
            raw = http_get(url, timeout)
            data = json.loads(raw)
            if not isinstance(data, list):
                raise ValueError(f"顶层不是数组，而是 {type(data).__name__}")
            CACHE_DIR.mkdir(parents=True, exist_ok=True)
            cache.write_bytes(raw)
            return data, "ok", "", url
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{url} -> {type(exc).__name__}: {str(exc)[:120]}")
    if cache.exists():
        try:
            return json.loads(cache.read_text(encoding="utf-8")), "stale", "; ".join(errors)[:300], str(cache)
        except Exception:  # noqa: BLE001
            pass
    return None, "failed", "; ".join(errors)[:300], ""


# --------------------------------------------------------------------------- 清洗

def clean_url(u) -> str:
    """剥离书源地址尾部作者标记：##@遇知、# 🎃、# yc1101、# ♤yc 等。"""
    s = str(u or "").strip()
    s = re.sub(r"##.*$", "", s).strip()
    m = re.search(r"#([^/?#]*)$", s)
    if m:
        frag = m.group(1)
        # 合法 URL fragment 极少用于书源基址；含空格/非 ASCII/短代码的视为作者标记
        if frag and (re.search(r"[^\x21-\x7e]", frag) or re.match(r"^[A-Za-z]{1,4}\d{2,}$", frag)):
            s = s[:m.start()].rstrip()
    return s


def normalize_url(u: str) -> str:
    """用于去重/查询的归一化地址：scheme+host 小写、去默认端口、去尾斜杠。"""
    try:
        parts = urlsplit(u)
    except ValueError:
        return u.strip().lower().rstrip("/")
    scheme = (parts.scheme or "https").lower()
    host = (parts.hostname or "").lower()
    port = parts.port
    if (scheme == "http" and port == 80) or (scheme == "https" and port == 443):
        port = None
    netloc = host + (f":{port}" if port else "")
    path = (parts.path or "").rstrip("/")
    return urlunsplit((scheme, netloc, path, parts.query, ""))


def fingerprint(url: str, name: str) -> str:
    return hashlib.sha1(f"{normalize_url(url)}\n{name.strip()}".encode("utf-8")).hexdigest()[:16]


def valid_http_url(u: str) -> bool:
    if not re.match(r"^https?://", u or "", re.I):
        return False
    try:
        parts = urlsplit(u)
        host = parts.hostname or ""
        _ = parts.port  # 端口非法会抛 ValueError
    except ValueError:
        return False
    if not host or " " in host or any(ord(ch) > 127 for ch in host):
        return False  # 含中文/全角的「域名」是作者标记粘连，不是合法主机
    return "." in host or host == "localhost"


def _to_int(v, default=None):
    if isinstance(v, bool):
        return default
    if isinstance(v, int):
        return v
    if isinstance(v, float) and v.is_integer():
        return int(v)
    if isinstance(v, str):
        s = v.strip()
        if s.lstrip("-").isdigit():
            return int(s)
    return default


def is_adult(name: str, group: str, host: str, keywords: list[str]) -> bool:
    text = f"{name} {group} {host}".lower()
    return any(k.lower() in text for k in keywords)


def normalize_source(raw, up: dict, cfg: dict) -> tuple[dict | None, str, dict | None]:
    """返回 (清洗后的书源, 丢弃原因, 内部元数据)。只删不改：保留所有 Legado 3 字段与未知扩展字段。"""
    if not isinstance(raw, dict):
        return None, "not_object", None
    name = str(raw.get("bookSourceName") or "").strip()
    if not name:
        return None, "no_name", None
    url = clean_url(raw.get("bookSourceUrl"))
    if not valid_http_url(url):
        return None, "invalid_url", None

    rec: dict = {}
    for k, v in raw.items():
        if k in LEGACY_DROP:
            continue
        if k in RULE_KEYS:
            if isinstance(v, dict):
                cleaned = {}
                for rk, rv in v.items():
                    if isinstance(rv, str):
                        cleaned[rk] = rv
                    elif isinstance(rv, bool):
                        continue  # 例如 ruleToc.isVolume=true，Legado 要字符串，丢弃
                    elif isinstance(rv, (int, float)):
                        cleaned[rk] = str(rv)
                    # list / dict / null 一律丢弃
                rec[k] = cleaned
            else:
                rec[k] = {}  # 例如 ruleExplore 是 list 的异常条目
        else:
            rec[k] = v

    rec["bookSourceUrl"] = url
    rec["bookSourceName"] = name

    st = _to_int(rec.get("bookSourceType", 0), 0)
    if st not in (0, 1, 2, 3, 4):
        st = 0
    rec["bookSourceType"] = st

    for k in TIME_KEYS:
        if k in rec:
            iv = _to_int(rec[k])
            if iv is None:
                rec.pop(k)
            else:
                rec[k] = iv
    for k in BOOL_KEYS:
        if k in rec and not isinstance(rec[k], bool):
            rec.pop(k)
    for k in INT_KEYS:
        if k in rec:
            iv = _to_int(rec[k])
            if iv is None:
                rec.pop(k)
            else:
                rec[k] = iv
    if "header" in rec and not isinstance(rec["header"], str):
        rec["header"] = json.dumps(rec["header"], ensure_ascii=False)

    rule_search = rec.get("ruleSearch") or {}
    rule_explore = rec.get("ruleExplore") or {}
    searchable = bool(str(rec.get("searchUrl") or "").strip()) or bool(
        str(rule_search.get("bookList") or "").strip() or str(rule_search.get("name") or "").strip()
    )
    explorable = bool(str(rec.get("exploreUrl") or "").strip()) or bool(str(rule_explore.get("bookList") or "").strip())
    if not searchable and not explorable:
        return None, "no_rule", None

    label = cfg["build"]["type_labels"].get(str(st), "小说")
    group = str(rec.get("bookSourceGroup") or "").strip()
    parts = [p.strip() for p in re.split(r"[,，]", group) if p.strip()]
    adult = is_adult(name, group, urlsplit(url).hostname or "", cfg["build"]["adult_keywords"])
    if adult and "成人" not in parts:
        parts.insert(0, "成人")
    if label not in parts:
        parts.append(label)
    rec["bookSourceGroup"] = ",".join(parts)

    meta = {
        "fp": fingerprint(url, name),
        "name": name,
        "url": url,
        "url_norm": normalize_url(url),
        "host": (urlsplit(url).hostname or "").lower(),
        "type": st,
        "group": rec["bookSourceGroup"],
        "tier": up["tier"],
        "upstream": up["id"],
        "weight": int(up.get("weight", 0)),
        "adult": adult,
        "searchable": searchable,
    }
    return rec, "", meta


# --------------------------------------------------------------------------- 构建

def load_health() -> dict:
    if HEALTH_PATH.exists():
        try:
            return json.loads(HEALTH_PATH.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            pass
    return {"generated_at": "", "hosts": {}}


def prev_part_paths() -> list[Path]:
    return sorted(API_DIR.glob("all-part*.json"), key=lambda p: (len(p.name), p.name))


def load_prev_all() -> list[dict]:
    """上一轮全量书源：优先读分片 all-part*.json，兼容旧版单文件 all.json。"""
    paths = prev_part_paths()
    legacy = API_DIR / "all.json"
    if not paths and legacy.exists():
        paths = [legacy]
    data: list[dict] = []
    for p in paths:
        try:
            part = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(part, list):
                data.extend(part)
        except Exception:  # noqa: BLE001
            continue
    return data


def split_into_parts(records: list[dict], max_bytes: int) -> list[tuple[str, int]]:
    """把全量书源切成多个 JSON 数组分片，每片序列化后不超过 max_bytes。

    返回 [(json_text, count)]。单个书源本身超过上限时独占一片。
    """
    parts: list[tuple[str, int]] = []
    buf: list[str] = []
    size = 2  # "[" + "]"
    for rec in records:
        s = json.dumps(rec, ensure_ascii=False, separators=(",", ":"))
        add = len(s.encode("utf-8")) + (1 if buf else 0)
        if buf and size + add > max_bytes:
            parts.append(("[" + ",".join(buf) + "]\n", len(buf)))
            buf, size = [], 2
            add = len(s.encode("utf-8"))
        buf.append(s)
        size += add
    if buf:
        parts.append(("[" + ",".join(buf) + "]\n", len(buf)))
    return parts


def build(offline: bool = False, use_probe: bool = True, write_db: bool = True) -> int:
    cfg = load_config()
    timeout = int(cfg["build"].get("http_timeout", 60))
    lite_tiers = set(cfg["build"].get("lite_tiers", ["verified", "curated"]))
    min_ratio = float(cfg["build"].get("min_retain_ratio", 0.8))

    upstreams = sorted(
        [u for u in cfg["sources"] if u.get("enabled", True)],
        key=lambda u: (TIER_RANK.get(u.get("tier", "community"), 9), -int(u.get("weight", 0))),
    )
    all_upstreams = cfg["sources"]

    raw_total = 0
    drop_reasons: Counter = Counter()
    up_stats: list[dict] = []
    chosen: dict[str, dict] = {}          # fp -> {rec, meta}
    dup_by_up: Counter = Counter()
    per_up_kept: Counter = Counter()
    failed_ups: list[str] = []

    for up in upstreams:
        records, status, error, used_url = fetch_upstream(up, timeout, offline)
        stat = {
            "id": up["id"], "name": up["name"], "repo": up.get("repo", ""), "url": up["url"],
            "tier": up["tier"], "weight": int(up.get("weight", 0)), "enabled": True,
            "status": status, "error": error, "used_url": used_url, "count": 0, "kept": 0,
        }
        if records is None:
            failed_ups.append(up["id"])
            up_stats.append(stat)
            continue
        stat["count"] = len(records)
        raw_total += len(records)
        for raw in records:
            rec, reason, meta = normalize_source(raw, up, cfg)
            if rec is None:
                drop_reasons[reason] += 1
                continue
            fp = meta["fp"]
            if fp in chosen:
                dup_by_up[up["id"]] += 1
                continue
            chosen[fp] = {"rec": rec, "meta": meta}
            per_up_kept[up["id"]] += 1
        stat["kept"] = per_up_kept[up["id"]]
        up_stats.append(stat)

    # 禁用的上游也写进 index/db 便于对照
    for up in all_upstreams:
        if not up.get("enabled", True):
            up_stats.append({
                "id": up["id"], "name": up["name"], "repo": up.get("repo", ""), "url": up["url"],
                "tier": up["tier"], "weight": int(up.get("weight", 0)), "enabled": False,
                "status": "disabled", "error": "", "used_url": "", "count": 0, "kept": 0,
            })

    if not chosen:
        raise RuntimeError("全部上游抓取失败且无缓存，拒绝写出空产物")

    health = load_health()
    hosts_health = health.get("hosts", {}) if use_probe else {}
    dead_hosts = {h for h, v in hosts_health.items() if int(v.get("dead_streak", 0)) >= DEAD_STREAK_EXCLUDE}

    items = list(chosen.values())
    # 精选候选域名：分级达标且非成人（供 probe_domain.py 持续复测，包括已恢复的）
    lite_candidates = sorted({it["meta"]["host"] for it in items
                              if it["meta"]["tier"] in lite_tiers and not it["meta"]["adult"]})

    lite_items = []
    excluded_dead = 0
    for it in items:
        m = it["meta"]
        if m["tier"] not in lite_tiers or m["adult"]:
            m["in_lite"] = False
            continue
        if not m["searchable"]:
            m["in_lite"] = False
            continue
        if m["host"] in dead_hosts:
            m["in_lite"] = False
            excluded_dead += 1
            continue
        m["in_lite"] = True
        lite_items.append(it)

    # 排序：分级 → 权重 → 名称
    def sort_key(it):
        m = it["meta"]
        return (TIER_RANK.get(m["tier"], 9), -m["weight"], m["name"], m["url"])

    items.sort(key=sort_key)
    lite_items.sort(key=sort_key)
    all_out = [it["rec"] for it in items]
    lite_out = [it["rec"] for it in lite_items]

    # 规模保护：相对上一轮大幅缩水就中止，避免上游故障把产物打空
    prev = load_prev_all()
    allow_shrink = os.environ.get("ALLOW_SHRINK", "") == "1"
    if prev and not allow_shrink:
        if len(all_out) < len(prev) * min_ratio:
            raise RuntimeError(f"全量书源从 {len(prev)} 缩到 {len(all_out)}，低于 min_retain_ratio={min_ratio}；"
                               f"确认无误可设 ALLOW_SHRINK=1 强制覆盖")
        prev_lite_path = API_DIR / "lite.json"
        if prev_lite_path.exists():
            try:
                prev_lite = json.loads(prev_lite_path.read_text(encoding="utf-8"))
                if len(prev_lite) and len(lite_out) < len(prev_lite) * 0.7:
                    raise RuntimeError(f"精选从 {len(prev_lite)} 缩到 {len(lite_out)}（<0.7），中止；"
                                       f"确认无误可设 ALLOW_SHRINK=1")
            except json.JSONDecodeError:
                pass

    ts = now_iso()
    lite_text = json.dumps(lite_out, ensure_ascii=False, separators=(",", ":")) + "\n"
    lite_md5 = hashlib.md5(lite_text.encode("utf-8")).hexdigest()

    # 全量单文件 30MB+ 超过 jsDelivr 20MB 上限、手机导入也吃力 → 按体积切分片（默认每片 ≤12MB）
    max_part_bytes = int(float(cfg["build"].get("all_part_max_mb", 12)) * 1024 * 1024)
    part_blobs = split_into_parts(all_out, max_part_bytes)
    parts_meta = []
    for i, (text, count) in enumerate(part_blobs, 1):
        name = f"all-part{i}.json"
        parts_meta.append({
            "name": name, "path": f"api/{name}", "count": count,
            "bytes": len(text.encode("utf-8")),
            "md5": hashlib.md5(text.encode("utf-8")).hexdigest(),
        })
    all_md5 = hashlib.md5("".join(p["md5"] for p in parts_meta).encode("utf-8")).hexdigest()

    # 与上一轮比对（新增 / 移除 / 内容变化）
    prev_fp = {}
    for rec in prev:
        try:
            fp = fingerprint(rec.get("bookSourceUrl", ""), rec.get("bookSourceName", ""))
            prev_fp[fp] = hashlib.md5(json.dumps(rec, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
        except Exception:  # noqa: BLE001
            continue
    cur_fp = {}
    for it in items:
        cur_fp[it["meta"]["fp"]] = hashlib.md5(
            json.dumps(it["rec"], ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    added = len(set(cur_fp) - set(prev_fp))
    removed = len(set(prev_fp) - set(cur_fp))
    changed = sum(1 for fp, h in cur_fp.items() if fp in prev_fp and prev_fp[fp] != h)

    tier_counts = Counter(it["meta"]["tier"] for it in items)
    type_counts = Counter(str(it["meta"]["type"]) for it in items)
    adult_count = sum(1 for it in items if it["meta"]["adult"])

    cdn = cfg["meta"]["cdn_base"].rstrip("/")
    raw_base = cfg["meta"]["raw_base"].rstrip("/")
    index = {
        "module": "legado",
        "version": cfg["meta"].get("version", 1),
        "generated_at": ts,
        "counts": {
            "all": len(all_out), "lite": len(lite_out), "raw": raw_total,
            "dropped": dict(drop_reasons), "duplicates_removed": sum(dup_by_up.values()),
            "adult": adult_count,
            "upstreams_ok": sum(1 for u in up_stats if u["status"] in ("ok", "offline")),
            "upstreams_failed": len(failed_ups),
        },
        "md5": {"all": all_md5, "lite": lite_md5},
        "files": {
            "lite": {"name": "lite.json", "path": "api/lite.json", "count": len(lite_out),
                     "bytes": len(lite_text.encode("utf-8")), "md5": lite_md5},
            "all_parts": parts_meta,
        },
        "urls": {
            "lite_cdn": f"{cdn}/api/lite.json", "lite_raw": f"{raw_base}/api/lite.json",
            "all_parts_cdn": [f"{cdn}/{p['path']}" for p in parts_meta],
            "all_parts_raw": [f"{raw_base}/{p['path']}" for p in parts_meta],
        },
        "tiers": dict(tier_counts),
        "types": dict(type_counts),
        "upstreams": up_stats,
        "lite_candidates": lite_candidates,
        "probe": {
            "generated_at": health.get("generated_at", ""),
            "dead_hosts": len(dead_hosts),
            "excluded_from_lite": excluded_dead,
        },
    }
    index_text = json.dumps(index, ensure_ascii=False, indent=2) + "\n"

    API_DIR.mkdir(parents=True, exist_ok=True)
    written = set()
    for (text, _), pm in zip(part_blobs, parts_meta):
        atomic_write(API_DIR / pm["name"], text)
        written.add(pm["name"])
    for old in API_DIR.glob("all-part*.json"):
        if old.name not in written:
            old.unlink()  # 分片数变少时清掉多余旧分片
    legacy_all = API_DIR / "all.json"
    if legacy_all.exists():
        legacy_all.unlink()  # 旧版单文件全量已由分片替代
    atomic_write(API_DIR / "lite.json", lite_text)
    atomic_write(API_DIR / "index.json", index_text)
    atomic_write(REPORT_PATH, render_report(index, dup_by_up, drop_reasons, items, lite_items))

    # 发布快照：仅在产物变化时追加
    prev_md5 = ""
    if prev and (API_DIR / "index.json").exists():
        pass
    last_line = None
    if RELEASES_PATH.exists():
        lines = [ln for ln in RELEASES_PATH.read_text(encoding="utf-8").splitlines() if ln.strip()]
        if lines:
            try:
                last_line = json.loads(lines[-1])
            except Exception:  # noqa: BLE001
                last_line = None
    if not last_line or last_line.get("all_md5") != all_md5 or last_line.get("lite_md5") != lite_md5:
        entry = {"ts": ts, "total": len(all_out), "lite": len(lite_out), "all_md5": all_md5, "lite_md5": lite_md5,
                 "added": added, "removed": removed, "changed": changed, "note": "build"}
        RELEASES_PATH.parent.mkdir(parents=True, exist_ok=True)
        with RELEASES_PATH.open("a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")

    # SQLite 长期库
    db_res = None
    if write_db:
        try:
            sys.path.insert(0, str(HERE / "tools"))
            import legado_db  # noqa: PLC0415

            conn = legado_db.connect(DB_PATH)
            records_meta = []
            for it in items:
                m = it["meta"]
                records_meta.append({
                    "fp": m["fp"], "name": m["name"], "url": m["url"], "url_norm": m["url_norm"],
                    "host": m["host"], "type": m["type"], "group": m["group"], "tier": m["tier"],
                    "upstream": m["upstream"], "adult": m["adult"], "searchable": m["searchable"],
                    "in_lite": m.get("in_lite", False),
                })
            release = {"total": len(all_out), "lite": len(lite_out), "all_md5": all_md5,
                       "lite_md5": lite_md5, "added": added, "removed": removed, "changed": changed,
                       "note": "build"}
            db_res = legado_db.sync_build(conn, ts=ts, upstreams=up_stats, records=records_meta,
                                          release=release, probe_hosts=hosts_health, note="build")
            conn.close()
        except Exception as exc:  # noqa: BLE001
            print(f"[warn] SQLite 入库失败（不影响产物）：{type(exc).__name__}: {exc}")

    print(f"构建完成 {ts}")
    print(f"  原始 {raw_total} 条 → 去重清洗后全量 {len(all_out)} 条，精选 {len(lite_out)} 条"
          f"（成人 {adult_count} 条已排除出精选）")
    print(f"  丢弃：{dict(drop_reasons)}；重复：{sum(dup_by_up.values())}")
    print(f"  与上轮相比：+{added} -{removed} ~{changed}；死域名排除 {excluded_dead} 条")
    print(f"  全量分片 {len(parts_meta)} 个：" + "，".join(
        f"{p['name']} {p['count']} 条 {p['bytes'] / 1024 / 1024:.1f}MB" for p in parts_meta))
    print(f"  md5 all={all_md5} lite={lite_md5}")
    for u in up_stats:
        if u["status"] not in ("ok", "offline"):
            print(f"  [上游异常] {u['id']} status={u['status']} {u['error'][:120]}")
    if db_res:
        print(f"  入库：新增 {db_res['new']}，退役 {db_res['retired']}，域名更新 {db_res['probe_updated']}")
    return 0


def render_report(index: dict, dup_by_up: Counter, drop_reasons: Counter, items: list, lite_items: list) -> str:
    lines = [
        "# legado 书源构建报告",
        "",
        f"- 生成时间：{index['generated_at']}",
        f"- 全量 all.json：**{index['counts']['all']}** 条（md5 `{index['md5']['all']}`）",
        f"- 精选 lite.json：**{index['counts']['lite']}** 条（md5 `{index['md5']['lite']}`）",
        f"- 原始抓取 {index['counts']['raw']} 条，去重 {index['counts']['duplicates_removed']} 条，"
        f"清洗丢弃 {sum(drop_reasons.values())} 条，成人标记 {index['counts']['adult']} 条",
        f"- 精选死域名排除：{index['probe']['excluded_from_lite']} 条"
        f"（探活时间 {index['probe']['generated_at'] or '未探活'}）",
        "",
        "## 上游状态",
        "",
        "| 上游 | 分级 | 状态 | 抓到 | 保留 | 说明 |",
        "| --- | --- | --- | ---: | ---: | --- |",
    ]
    for u in index["upstreams"]:
        note = u["error"][:80] if u["error"] else (u["repo"] or "")
        lines.append(f"| {u['name']} | {u['tier']} | {u['status']} | {u['count']} | {u['kept']} | {note} |")
    lines += ["", "## 清洗丢弃原因", ""]
    for k, v in drop_reasons.most_common():
        lines.append(f"- `{k}`: {v}")
    lines += ["", "## 分级分布", ""]
    for k, v in index["tiers"].items():
        lines.append(f"- {k}: {v}")
    lines += ["", "## 类型分布", ""]
    for k, v in sorted(index["types"].items()):
        lines.append(f"- 类型 {k}: {v}")
    lines += ["", "## 精选档构成", ""]
    lite_by_up = Counter(it["meta"]["upstream"] for it in lite_items)
    name_by_up = {u["id"]: u["name"] for u in index["upstreams"]}
    for up_id, c in lite_by_up.most_common():
        lines.append(f"- {name_by_up.get(up_id, up_id)}: {c}")
    lines += ["", "## 全量分片", ""]
    for p in index["files"]["all_parts"]:
        lines.append(f"- `{p['path']}`：{p['count']} 条，{p['bytes'] / 1024 / 1024:.1f} MB，md5 `{p['md5']}`")
    lines += ["", "## 导入地址", "",
              f"- 精选（推荐，单文件）：`{index['urls']['lite_cdn']}`"]
    for u in index["urls"]["all_parts_cdn"]:
        lines.append(f"- 全量分片：`{u}`")
    lines += ["", "> 全量需把各分片都导入一遍（App 自动合并去重）。jsDelivr `@main` 最长滞后 12 小时；"
                  "要立即生效把 `@main` 换成锁版 commit SHA，或用 raw 地址。", ""]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="legado 书源构建器")
    ap.add_argument("--offline", action="store_true", help="只用 data/cache 缓存重建")
    ap.add_argument("--no-db", action="store_true", help="不写 SQLite")
    ap.add_argument("--no-probe", action="store_true", help="忽略 domain_health.json 的死域名过滤")
    args = ap.parse_args()
    try:
        rc = build(offline=args.offline, use_probe=not args.no_probe, write_db=not args.no_db)
        if LAST_ERROR_PATH.exists():
            LAST_ERROR_PATH.unlink()
        sys.exit(rc)
    except SystemExit:
        raise
    except Exception:  # noqa: BLE001
        tb = traceback.format_exc()
        LAST_ERROR_PATH.write_text(tb, encoding="utf-8")
        print(tb, file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
