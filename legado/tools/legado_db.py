#!/usr/bin/env python3
"""legado 书源长期库（SQLite）。

记录上游仓库抓取状态、每条书源的来源/分级/首次与最近出现时间、域名探活历史、
每次构建的发布快照（releases）与操作留痕（update_log）。
消失的书源只标记 retired，不删除，保留历史。

用法：
  python tools/legado_db.py sync                 # 用当前 api/ 产物与 domain_health.json 同步入库
  python tools/legado_db.py stats                # 总量、分级、类型、上游状态
  python tools/legado_db.py history --limit 20   # 最近构建/操作记录
  python tools/legado_db.py query --tier curated --lite-only --limit 20
  python tools/legado_db.py upstreams
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent  # legado/
DB_PATH = HERE / "data" / "legado_catalog.sqlite3"
TZ = timezone(timedelta(hours=8))


def now_iso() -> str:
    return datetime.now(TZ).isoformat(timespec="seconds")


SCHEMA = """
CREATE TABLE IF NOT EXISTS upstreams (
    id INTEGER PRIMARY KEY,
    source_key TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    repo TEXT NOT NULL DEFAULT '',
    url TEXT NOT NULL DEFAULT '',
    tier TEXT NOT NULL DEFAULT 'community',
    weight INTEGER NOT NULL DEFAULT 0,
    enabled INTEGER NOT NULL DEFAULT 1,
    last_fetch_at TEXT NOT NULL DEFAULT '',
    last_status TEXT NOT NULL DEFAULT '',
    last_error TEXT NOT NULL DEFAULT '',
    used_url TEXT NOT NULL DEFAULT '',
    last_count INTEGER NOT NULL DEFAULT 0,
    last_kept INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS book_sources (
    id INTEGER PRIMARY KEY,
    fingerprint TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    url TEXT NOT NULL,
    url_norm TEXT NOT NULL,
    host TEXT NOT NULL DEFAULT '',
    source_type INTEGER NOT NULL DEFAULT 0,
    group_name TEXT NOT NULL DEFAULT '',
    tier TEXT NOT NULL DEFAULT 'community',
    upstream_key TEXT NOT NULL DEFAULT '',
    adult INTEGER NOT NULL DEFAULT 0,
    searchable INTEGER NOT NULL DEFAULT 1,
    in_lite INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'active',
    first_seen_at TEXT NOT NULL,
    last_seen_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS domains (
    id INTEGER PRIMARY KEY,
    host TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL DEFAULT 'unknown',
    http_status INTEGER,
    response_ms INTEGER,
    dead_streak INTEGER NOT NULL DEFAULT 0,
    ok_streak INTEGER NOT NULL DEFAULT 0,
    last_checked_at TEXT NOT NULL DEFAULT '',
    first_seen_at TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS checks (
    id INTEGER PRIMARY KEY,
    entity_type TEXT NOT NULL,
    entity_id INTEGER NOT NULL,
    check_type TEXT NOT NULL,
    result TEXT NOT NULL,
    validity TEXT NOT NULL,
    http_status INTEGER,
    response_ms INTEGER,
    checked_at TEXT NOT NULL,
    evidence_json TEXT NOT NULL DEFAULT '{}'
);
CREATE TABLE IF NOT EXISTS releases (
    id INTEGER PRIMARY KEY,
    ts TEXT NOT NULL,
    total INTEGER NOT NULL,
    lite INTEGER NOT NULL,
    all_md5 TEXT NOT NULL DEFAULT '',
    lite_md5 TEXT NOT NULL DEFAULT '',
    added INTEGER NOT NULL DEFAULT 0,
    removed INTEGER NOT NULL DEFAULT 0,
    changed INTEGER NOT NULL DEFAULT 0,
    note TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS update_log (
    id INTEGER PRIMARY KEY,
    ts TEXT NOT NULL,
    command TEXT NOT NULL,
    target_type TEXT NOT NULL DEFAULT '',
    target_key TEXT NOT NULL DEFAULT '',
    action TEXT NOT NULL,
    detail TEXT NOT NULL DEFAULT '',
    detail_json TEXT NOT NULL DEFAULT '{}'
);
CREATE INDEX IF NOT EXISTS idx_bs_tier ON book_sources(tier, status);
CREATE INDEX IF NOT EXISTS idx_bs_host ON book_sources(host);
CREATE INDEX IF NOT EXISTS idx_bs_lite ON book_sources(in_lite, status);
CREATE INDEX IF NOT EXISTS idx_checks_entity ON checks(entity_type, entity_id, checked_at);
CREATE INDEX IF NOT EXISTS idx_update_log_ts ON update_log(ts);
"""


def connect(path: Path | str | None = None) -> sqlite3.Connection:
    p = Path(path) if path else DB_PATH
    p.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(p))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.executescript(SCHEMA)
    return conn


def log_action(conn, command: str, action: str, target_type: str = "", target_key: str = "",
               detail: str = "", detail_obj: dict | None = None, ts: str | None = None) -> None:
    conn.execute(
        "INSERT INTO update_log(ts, command, target_type, target_key, action, detail, detail_json) VALUES(?,?,?,?,?,?,?)",
        (ts or now_iso(), command, target_type, target_key, action, detail,
         json.dumps(detail_obj or {}, ensure_ascii=False)),
    )


def _validity_of_probe(status: str) -> str:
    return {"ok": "valid", "weak": "unknown", "dead": "invalid", "unknown": "unknown"}.get(status, "unknown")


def sync_build(conn, *, ts: str, upstreams: list[dict], records: list[dict], release: dict,
               probe_hosts: dict | None = None, note: str = "") -> dict:
    """把一次构建结果写入长期库。

    records 每项：fp, name, url, url_norm, host, type, group, tier, upstream, adult, searchable, in_lite
    probe_hosts：host -> {status, http_status, response_ms, checked_at, dead_streak, ok_streak, evidence}
    """
    cur = conn.cursor()
    # 1. 上游仓库状态
    for u in upstreams:
        cur.execute(
            """INSERT INTO upstreams(source_key,name,repo,url,tier,weight,enabled,last_fetch_at,last_status,
                                     last_error,used_url,last_count,last_kept)
               VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)
               ON CONFLICT(source_key) DO UPDATE SET
                 name=excluded.name, repo=excluded.repo, url=excluded.url, tier=excluded.tier,
                 weight=excluded.weight, enabled=excluded.enabled, last_fetch_at=excluded.last_fetch_at,
                 last_status=excluded.last_status, last_error=excluded.last_error, used_url=excluded.used_url,
                 last_count=excluded.last_count, last_kept=excluded.last_kept""",
            (u["id"], u.get("name", u["id"]), u.get("repo", ""), u.get("url", ""), u.get("tier", "community"),
             int(u.get("weight", 0)), 1 if u.get("enabled", True) else 0, ts, u.get("status", ""),
             u.get("error", "") or "", u.get("used_url", "") or "", int(u.get("count", 0)), int(u.get("kept", 0))),
        )

    # 2. 书源
    seen_ids: set[int] = set()
    new_sources: list[str] = []
    for r in records:
        row = cur.execute("SELECT id, status, in_lite FROM book_sources WHERE fingerprint=?", (r["fp"],)).fetchone()
        if row:
            cur.execute(
                """UPDATE book_sources SET name=?, url=?, url_norm=?, host=?, source_type=?, group_name=?,
                       tier=?, upstream_key=?, adult=?, searchable=?, in_lite=?, status='active', last_seen_at=?
                   WHERE id=?""",
                (r["name"], r["url"], r["url_norm"], r["host"], int(r["type"]), r["group"], r["tier"],
                 r["upstream"], 1 if r["adult"] else 0, 1 if r["searchable"] else 0,
                 1 if r["in_lite"] else 0, ts, row["id"]),
            )
            seen_ids.add(row["id"])
        else:
            cur.execute(
                """INSERT INTO book_sources(fingerprint,name,url,url_norm,host,source_type,group_name,tier,
                       upstream_key,adult,searchable,in_lite,status,first_seen_at,last_seen_at)
                   VALUES(?,?,?,?,?,?,?,?,?,?,?,?,'active',?,?)""",
                (r["fp"], r["name"], r["url"], r["url_norm"], r["host"], int(r["type"]), r["group"], r["tier"],
                 r["upstream"], 1 if r["adult"] else 0, 1 if r["searchable"] else 0,
                 1 if r["in_lite"] else 0, ts, ts),
            )
            sid = cur.lastrowid
            seen_ids.add(sid)
            new_sources.append(r["name"])
            cur.execute(
                """INSERT INTO checks(entity_type, entity_id, check_type, result, validity, checked_at, evidence_json)
                   VALUES('book_source', ?, 'static', 'ok', 'valid', ?, ?)""",
                (sid, ts, json.dumps({"upstream": r["upstream"], "tier": r["tier"]}, ensure_ascii=False)),
            )
    # 消失的书源标记 retired（不删，保留历史）
    retired = 0
    for row in cur.execute("SELECT id, name FROM book_sources WHERE status='active'").fetchall():
        if row["id"] not in seen_ids:
            cur.execute("UPDATE book_sources SET status='retired', in_lite=0 WHERE id=?", (row["id"],))
            retired += 1

    # 3. 域名探活
    probe_hosts = probe_hosts or {}
    probe_updated = 0
    for host, info in probe_hosts.items():
        drow = cur.execute("SELECT id, last_checked_at, dead_streak FROM domains WHERE host=?", (host,)).fetchone()
        checked_at = info.get("checked_at", "")
        if drow:
            cur.execute(
                """UPDATE domains SET status=?, http_status=?, response_ms=?, dead_streak=?, ok_streak=?,
                       last_checked_at=? WHERE id=?""",
                (info.get("status", "unknown"), info.get("http_status"), info.get("response_ms"),
                 int(info.get("dead_streak", 0)), int(info.get("ok_streak", 0)), checked_at, drow["id"]),
            )
            did = drow["id"]
            if drow["last_checked_at"] == checked_at:
                continue  # 本轮未重新探测，不重复写检查历史
        else:
            cur.execute(
                """INSERT INTO domains(host,status,http_status,response_ms,dead_streak,ok_streak,last_checked_at,first_seen_at)
                   VALUES(?,?,?,?,?,?,?,?)""",
                (host, info.get("status", "unknown"), info.get("http_status"), info.get("response_ms"),
                 int(info.get("dead_streak", 0)), int(info.get("ok_streak", 0)), checked_at, ts),
            )
            did = cur.lastrowid
        cur.execute(
            """INSERT INTO checks(entity_type, entity_id, check_type, result, validity, http_status, response_ms,
                   checked_at, evidence_json) VALUES('domain', ?, 'domain', ?, ?, ?, ?, ?, ?)""",
            (did, info.get("status", "unknown"), _validity_of_probe(info.get("status", "unknown")),
             info.get("http_status"), info.get("response_ms"), checked_at,
             json.dumps({"dead_streak": info.get("dead_streak", 0), "evidence": info.get("evidence", "")},
                        ensure_ascii=False)),
        )
        probe_updated += 1

    # 4. 发布快照
    cur.execute(
        """INSERT INTO releases(ts,total,lite,all_md5,lite_md5,added,removed,changed,note)
           VALUES(?,?,?,?,?,?,?,?,?)""",
        (ts, int(release.get("total", 0)), int(release.get("lite", 0)), release.get("all_md5", ""),
         release.get("lite_md5", ""), int(release.get("added", 0)), int(release.get("removed", 0)),
         int(release.get("changed", 0)), release.get("note", note)),
    )
    rel_id = cur.lastrowid

    # 5. 操作留痕
    log_action(conn, "build", "release", "release", str(rel_id),
               f"全量 {release.get('total', 0)} / 精选 {release.get('lite', 0)}，新增 {release.get('added', 0)}"
               f" 移除 {release.get('removed', 0)} 退役 {retired}",
               {"release": release, "retired": retired, "new_sources": new_sources[:50],
                "new_count": len(new_sources), "probe_hosts_updated": probe_updated}, ts=ts)
    conn.commit()
    return {"new": len(new_sources), "retired": retired, "probe_updated": probe_updated, "release_id": rel_id}


def load_all_sources(api_dir: Path) -> list[dict]:
    """读全量书源：优先 all-part*.json 分片，兼容旧版单文件 all.json。"""
    parts = sorted(api_dir.glob("all-part*.json"), key=lambda p: (len(p.name), p.name))
    if not parts and (api_dir / "all.json").exists():
        parts = [api_dir / "all.json"]
    data: list[dict] = []
    for p in parts:
        try:
            part = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(part, list):
                data.extend(part)
        except Exception:  # noqa: BLE001
            continue
    return data


def sync_from_files(all_path: Path | None, lite_path: Path, index_path: Path, health_path: Path,
                    db_path: Path | None = None, note: str = "manual-sync") -> dict:
    """从 api/ 产物同步（build.py 已直接写库时不需要再跑）。"""
    import hashlib
    import re
    from urllib.parse import urlsplit

    all_src = load_all_sources(all_path.parent) if all_path else []
    lite_src = json.loads(lite_path.read_text(encoding="utf-8"))
    index = json.loads(index_path.read_text(encoding="utf-8"))
    health = {}
    if health_path.exists():
        health = json.loads(health_path.read_text(encoding="utf-8")).get("hosts", {})

    def fp_of(url: str, name: str) -> str:
        u = re.sub(r"##.*$", "", url.strip()).rstrip("/").lower()
        return hashlib.sha1(f"{u}\n{name.strip()}".encode("utf-8")).hexdigest()[:16]

    lite_fps = {fp_of(s["bookSourceUrl"], s["bookSourceName"]) for s in lite_src}
    tier_by_up = {u["id"]: u.get("tier", "community") for u in index.get("upstreams", [])}
    # 产物里没有来源字段，按 index 上游顺序无法反查；用 group 里的成人标记 + 层级推断
    records = []
    for s in all_src:
        url = s["bookSourceUrl"]
        name = s["bookSourceName"]
        host = urlsplit(url).hostname or ""
        fp = fp_of(url, name)
        group = s.get("bookSourceGroup", "")
        records.append({
            "fp": fp, "name": name, "url": url, "url_norm": url.rstrip("/").lower(), "host": host,
            "type": int(s.get("bookSourceType", 0)), "group": group,
            "tier": "verified" if fp in lite_fps else "community",
            "upstream": "", "adult": "成人" in group.split(","), "searchable": True,
            "in_lite": fp in lite_fps,
        })
    ts = index.get("generated_at") or now_iso()
    release = {
        "total": len(all_src), "lite": len(lite_src),
        "all_md5": index.get("md5", {}).get("all", ""),
        "lite_md5": index.get("md5", {}).get("lite", ""),
        "added": 0, "removed": 0, "changed": 0, "note": note,
    }
    conn = connect(db_path)
    try:
        res = sync_build(conn, ts=ts, upstreams=index.get("upstreams", []), records=records,
                         release=release, probe_hosts=health, note=note)
        log_action(conn, "sync", "sync", "build", ts, f"从产物同步 {len(all_src)} 条（{note}）", {"tier_by_up": len(tier_by_up)})
        conn.commit()
        return res
    finally:
        conn.close()


def cmd_sync(args):
    all_path = Path(args.all)
    if not all_path.exists():
        all_path = Path(args.lite).parent / "all-part1.json"
    res = sync_from_files(all_path if all_path.exists() else None, Path(args.lite), Path(args.index),
                          Path(args.health), Path(args.db) if args.db else None)
    print(f"已入库：新增 {res['new']} 条，退役 {res['retired']} 条，域名更新 {res['probe_updated']} 个")


def cmd_stats(args):
    conn = connect(args.db)
    print("== 总量 ==")
    for row in conn.execute("SELECT tier, status, COUNT(*) c, SUM(in_lite) lite FROM book_sources GROUP BY tier, status ORDER BY tier, status"):
        print(f"  {row['tier']:<10} {row['status']:<8} {row['c']:>5} 条（精选 {row['lite'] or 0}）")
    total = conn.execute("SELECT COUNT(*) FROM book_sources").fetchone()[0]
    active = conn.execute("SELECT COUNT(*) FROM book_sources WHERE status='active'").fetchone()[0]
    lite = conn.execute("SELECT COUNT(*) FROM book_sources WHERE in_lite=1 AND status='active'").fetchone()[0]
    adult = conn.execute("SELECT COUNT(*) FROM book_sources WHERE adult=1 AND status='active'").fetchone()[0]
    print(f"  合计 {total} 条，活跃 {active} 条，精选 {lite} 条，成人 {adult} 条")
    print("== 类型（活跃） ==")
    for row in conn.execute("SELECT source_type t, COUNT(*) c FROM book_sources WHERE status='active' GROUP BY source_type ORDER BY t"):
        print(f"  类型 {row['t']}: {row['c']} 条")
    print("== 域名 ==")
    for row in conn.execute("SELECT status, COUNT(*) c FROM domains GROUP BY status ORDER BY c DESC"):
        print(f"  {row['status']:<8} {row['c']}")
    print("== 最近发布 ==")
    for row in conn.execute("SELECT ts,total,lite,added,removed,note FROM releases ORDER BY id DESC LIMIT 5"):
        print(f"  {row['ts']}  全量 {row['total']} / 精选 {row['lite']}  +{row['added']} -{row['removed']}  {row['note']}")
    conn.close()


def cmd_history(args):
    conn = connect(args.db)
    for row in conn.execute("SELECT ts,command,target_type,target_key,action,detail FROM update_log ORDER BY id DESC LIMIT ?", (args.limit,)):
        print(f"{row['ts']} [{row['command']}/{row['action']}] {row['target_type']}:{row['target_key']} {row['detail']}")
    conn.close()


def cmd_query(args):
    conn = connect(args.db)
    sql = "SELECT * FROM book_sources WHERE 1=1"
    params: list = []
    if args.tier:
        sql += " AND tier=?"
        params.append(args.tier)
    if args.type is not None:
        sql += " AND source_type=?"
        params.append(args.type)
    if args.host:
        sql += " AND host LIKE ?"
        params.append(f"%{args.host}%")
    if args.name:
        sql += " AND name LIKE ?"
        params.append(f"%{args.name}%")
    if args.lite_only:
        sql += " AND in_lite=1 AND status='active'"
    if not args.include_retired:
        sql += " AND status='active'"
    sql += " ORDER BY tier, name LIMIT ?"
    params.append(args.limit)
    rows = conn.execute(sql, params).fetchall()
    print(f"命中 {len(rows)} 条（最多显示 {args.limit}）")
    for r in rows:
        flags = "★" if r["in_lite"] else " "
        ad = "[成人]" if r["adult"] else ""
        print(f"{flags} {r['tier']:<9} 类型{r['source_type']} {ad}{r['name']}  {r['url']}  (首次 {r['first_seen_at'][:10]})")
    conn.close()


def cmd_upstreams(args):
    conn = connect(args.db)
    for r in conn.execute("SELECT * FROM upstreams ORDER BY weight DESC, source_key"):
        flag = "ON " if r["enabled"] else "OFF"
        print(f"{flag} {r['tier']:<9} {r['source_key']:<24} {r['last_status']:<10} 抓到 {r['last_count']:>5} 保留 {r['last_kept']:>5}  {r['name']}")
        if r["last_error"]:
            print(f"      错误: {r['last_error'][:120]}")
    conn.close()


def main():
    p = argparse.ArgumentParser(description="legado 书源长期库")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("sync", help="用 api/ 产物与 domain_health.json 同步入库")
    s.add_argument("--all", default=str(HERE / "api" / "all.json"))
    s.add_argument("--lite", default=str(HERE / "api" / "lite.json"))
    s.add_argument("--index", default=str(HERE / "api" / "index.json"))
    s.add_argument("--health", default=str(HERE / "domain_health.json"))
    s.add_argument("--db", default=None)
    s.set_defaults(func=cmd_sync)

    s = sub.add_parser("stats", help="统计")
    s.add_argument("--db", default=None)
    s.set_defaults(func=cmd_stats)

    s = sub.add_parser("history", help="最近操作/构建历史")
    s.add_argument("--limit", type=int, default=20)
    s.add_argument("--db", default=None)
    s.set_defaults(func=cmd_history)

    s = sub.add_parser("query", help="查询书源")
    s.add_argument("--tier", default=None)
    s.add_argument("--type", type=int, default=None)
    s.add_argument("--host", default=None)
    s.add_argument("--name", default=None)
    s.add_argument("--lite-only", action="store_true")
    s.add_argument("--include-retired", action="store_true")
    s.add_argument("--limit", type=int, default=50)
    s.add_argument("--db", default=None)
    s.set_defaults(func=cmd_query)

    s = sub.add_parser("upstreams", help="上游抓取状态")
    s.add_argument("--db", default=None)
    s.set_defaults(func=cmd_upstreams)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
