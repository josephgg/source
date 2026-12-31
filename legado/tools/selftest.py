#!/usr/bin/env python3
"""legado 模块单元测试：清洗/归一化/去重/分级/数据库入库。

用法：python tools/selftest.py
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent  # legado/
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "tools"))

import build as B  # noqa: E402
import legado_db  # noqa: E402

CFG = {
    "build": {
        "type_labels": {"0": "小说", "1": "听书", "2": "漫画", "3": "文件", "4": "视频"},
        "adult_keywords": ["成人", "18禁", "色情", "porn", "禁漫"],
        "lite_tiers": ["verified", "curated"],
        "min_retain_ratio": 0.8,
    }
}
UP = {"id": "u1", "tier": "curated", "weight": 80}


def test_clean_url():
    assert B.clean_url("https://a.com##@遇知") == "https://a.com"
    assert B.clean_url("https://a.com# 🎃") == "https://a.com"
    assert B.clean_url("https://a.com# yc1101") == "https://a.com"
    assert B.clean_url("https://a.com#pb1101") == "https://a.com"
    assert B.clean_url("https://a.com#♤yc") == "https://a.com"
    assert B.clean_url("https://a.com/book#123") == "https://a.com/book#123"
    assert B.clean_url("  https://a.com/  ") == "https://a.com/"


def test_normalize_url_and_fp():
    assert B.normalize_url("HTTPS://A.com:443/x/") == "https://a.com/x"
    assert B.normalize_url("http://a.com:80/") == "http://a.com"
    assert B.fingerprint("https://a.com/", "书") == B.fingerprint("https://A.com", "书")
    assert B.fingerprint("https://a.com", "书") != B.fingerprint("https://a.com", "书2")


def test_normalize_source():
    raw = {
        "bookSourceName": "测试源",
        "bookSourceUrl": "https://example.com##@作者",
        "bookSourceType": "0",
        "bookSourceGroup": "自用",
        "searchUrl": "/search?q={{key}}",
        "ruleSearch": {"bookList": "li", "name": "a@text", "isVip": True},
        "ruleExplore": [{"bookList": "x"}],  # 异常 list → {}
        "lastUpdateTime": "1700000000",
        "weight": "5",
        "searchRule": {"bookList": "legacy"},
        "enabled": "true",  # 非布尔 → 丢弃
        "header": {"User-Agent": "x"},  # 对象 → JSON 字符串
    }
    rec, reason, meta = B.normalize_source(raw, UP, CFG)
    assert reason == ""
    assert rec["bookSourceUrl"] == "https://example.com"
    assert rec["bookSourceType"] == 0
    assert rec["bookSourceGroup"] == "自用,小说"
    assert rec["ruleSearch"] == {"bookList": "li", "name": "a@text"}
    assert rec["ruleExplore"] == {}
    assert rec["lastUpdateTime"] == 1700000000
    assert rec["weight"] == 5
    assert "searchRule" not in rec
    assert "enabled" not in rec
    assert rec["header"] == '{"User-Agent": "x"}'
    assert meta["host"] == "example.com"
    assert meta["searchable"] is True
    assert meta["adult"] is False


def test_drop_rules():
    assert B.normalize_source({"bookSourceName": "x", "bookSourceUrl": "not-a-url"}, UP, CFG)[1] == "invalid_url"
    assert B.normalize_source({"bookSourceName": "", "bookSourceUrl": "https://a.com"}, UP, CFG)[1] == "no_name"
    assert B.normalize_source({"bookSourceName": "x", "bookSourceUrl": "https://a.com"}, UP, CFG)[1] == "no_rule"
    # 只有发现页也能保留
    rec, reason, _ = B.normalize_source(
        {"bookSourceName": "x", "bookSourceUrl": "https://a.com", "exploreUrl": "发现"}, UP, CFG)
    assert reason == "" and rec["bookSourceGroup"] == "小说"
    # 只有 ruleSearch.name 也算可搜索
    rec, reason, meta = B.normalize_source(
        {"bookSourceName": "x", "bookSourceUrl": "https://a.com", "ruleSearch": {"name": "a@text"}}, UP, CFG)
    assert reason == "" and meta["searchable"] is True


def test_adult_and_type_label():
    rec, _, meta = B.normalize_source(
        {"bookSourceName": "禁漫天堂", "bookSourceUrl": "https://a.com", "bookSourceType": 2,
         "bookSourceGroup": "漫画", "searchUrl": "s"}, UP, CFG)
    assert meta["adult"] is True
    assert rec["bookSourceGroup"].startswith("成人,")
    assert "漫画" in rec["bookSourceGroup"].split(",")
    # 已有标签不重复追加
    rec, _, _ = B.normalize_source(
        {"bookSourceName": "n", "bookSourceUrl": "https://a.com", "bookSourceType": 1,
         "bookSourceGroup": "听书,其他", "searchUrl": "s"}, UP, CFG)
    assert rec["bookSourceGroup"] == "听书,其他"


def test_split_parts():
    recs = [{"bookSourceName": f"源{i}", "bookSourceUrl": f"https://a.com/{i}"} for i in range(5)]
    parts = B.split_into_parts(recs, 200)
    assert len(parts) >= 2
    total = 0
    for text, count in parts:
        data = json.loads(text)
        assert isinstance(data, list) and len(data) == count
        total += count
    assert total == 5


def test_db_sync_and_retire():
    td = tempfile.mkdtemp(prefix="legado_test_")
    db = Path(td) / "t.sqlite3"
    conn = legado_db.connect(db)
    try:
        ups = [{"id": "u1", "name": "上游1", "repo": "", "url": "https://x", "tier": "curated",
                "weight": 80, "enabled": True, "status": "ok", "error": "", "used_url": "https://x",
                "count": 2, "kept": 2}]
        recs = [
            {"fp": "fp1", "name": "甲", "url": "https://a.com", "url_norm": "https://a.com", "host": "a.com",
             "type": 0, "group": "小说", "tier": "curated", "upstream": "u1", "adult": False,
             "searchable": True, "in_lite": True},
            {"fp": "fp2", "name": "乙", "url": "https://b.com", "url_norm": "https://b.com", "host": "b.com",
             "type": 0, "group": "小说", "tier": "curated", "upstream": "u1", "adult": False,
             "searchable": True, "in_lite": True},
        ]
        rel = {"total": 2, "lite": 2, "all_md5": "a", "lite_md5": "b", "added": 2, "removed": 0, "changed": 0}
        probe = {"a.com": {"status": "ok", "http_status": 200, "response_ms": 100, "checked_at": "2026-12-31T10:00:00+08:00",
                           "dead_streak": 0, "ok_streak": 1, "evidence": "https 200"}}
        r1 = legado_db.sync_build(conn, ts="2026-12-31T10:00:00+08:00", upstreams=ups, records=recs,
                                  release=rel, probe_hosts=probe)
        assert r1["new"] == 2 and r1["retired"] == 0
        assert conn.execute("SELECT COUNT(*) FROM book_sources WHERE status='active'").fetchone()[0] == 2
        assert conn.execute("SELECT COUNT(*) FROM checks WHERE entity_type='book_source'").fetchone()[0] == 2
        assert conn.execute("SELECT COUNT(*) FROM checks WHERE entity_type='domain'").fetchone()[0] == 1
        # 第二轮乙消失 → retired，不删除
        r2 = legado_db.sync_build(conn, ts="2026-12-31T11:00:00+08:00", upstreams=ups, records=recs[:1],
                                  release={**rel, "total": 1, "lite": 1}, probe_hosts=probe)
        assert r2["retired"] == 1
        row = conn.execute("SELECT status, in_lite FROM book_sources WHERE fingerprint='fp2'").fetchone()
        assert row["status"] == "retired" and row["in_lite"] == 0
        assert conn.execute("SELECT COUNT(*) FROM releases").fetchone()[0] == 2
        assert conn.execute("SELECT COUNT(*) FROM update_log").fetchone()[0] == 2
    finally:
        conn.close()
        import shutil
        shutil.rmtree(td, ignore_errors=True)


def main():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for fn in tests:
        fn()
        print(f"  ok  {fn.__name__}")
    print(f"selftest 通过：{len(tests)} 组")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
