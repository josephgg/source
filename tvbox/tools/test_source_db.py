#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SQLite 源库离线回归测试。"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import source_db as db  # noqa: E402


class SourceDbTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.conn = db.connect(os.path.join(self.tmp.name, "test.sqlite3"))

    def tearDown(self):
        self.conn.close()
        self.tmp.cleanup()

    def write(self, name, value):
        path = os.path.join(self.tmp.name, name)
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(value, handle, ensure_ascii=False)
        return path

    def test_vod_import_separates_valid_and_invalid(self):
        all_path = self.write("all.json", {"sites": [
            {"key": "good_site", "name": "好站", "api": "https://good.example/api.php/provide/vod/", "type": 1},
            {"key": "bad_site", "name": "坏站", "api": "https://bad.example/api.php/provide/vod/", "type": 1},
        ]})
        lite_path = self.write("lite.json", {"sites": [{"key": "good_site"}]})
        play_path = self.write("play.json", {"tested_at": db.time.time(), "sites": [
            {"key": "good_site", "verdict": "ok", "good_streak": 2},
            {"key": "bad_site", "verdict": "bad_playlist", "bad_streak": 2},
        ]})
        rule_path = self.write("rule.json", {"sites": []})
        search_path = self.write("search.json", {})
        conf_path = self.write("sources.json", {"sources": [{"id": "good", "name": "好源", "priority": 1}]})
        count = db.import_vod(self.conn, all_path, lite_path, play_path, rule_path, search_path, conf_path)
        self.assertEqual(count, 2)
        rows = {r["site_key"]: r for r in self.conn.execute("SELECT * FROM vod_sites")}
        self.assertEqual(rows["good_site"]["validity"], "valid")
        self.assertEqual(rows["bad_site"]["validity"], "invalid")
        self.assertEqual(rows["good_site"]["is_lite"], 1)
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM checks").fetchone()[0], 2)

    def test_live_channel_dedup_and_priority_export(self):
        m3u = os.path.join(self.tmp.name, "live.m3u")
        with open(m3u, "w", encoding="utf-8") as handle:
            handle.write("#EXTM3U\n#EXTINF:-1 group-title=\"央视\",CCTV-1 高清\nhttps://a.example/cctv1.m3u8\n"
                         "#EXTINF:-1 group-title=\"央视\",CCTV1\nhttps://b.example/cctv1.m3u8\n")
        all_path = self.write("all.json", {"lives": []})
        db.import_live(self.conn, m3u, all_path, expand=False)
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM channels").fetchone()[0], 1)
        streams = self.conn.execute("SELECT * FROM live_streams ORDER BY priority").fetchall()
        self.assertEqual(len(streams), 2)
        db.update_live_result(self.conn, streams[0]["id"], True, 200, 10, {"hls": True})
        db.update_live_result(self.conn, streams[1]["id"], False, 404, 20, {"error": "404"})
        output = os.path.join(self.tmp.name, "out.m3u")
        stream_count, channel_count = db.export_live(self.conn, output, per_channel=2)
        self.assertEqual((stream_count, channel_count), (1, 1))
        text = Path(output).read_text(encoding="utf-8")
        self.assertIn("https://a.example/cctv1.m3u8", text)
        self.assertNotIn("https://b.example/cctv1.m3u8", text)

    def test_same_channel_orders_by_priority_then_latency(self):
        m3u = os.path.join(self.tmp.name, "live.m3u")
        with open(m3u, "w", encoding="utf-8") as handle:
            handle.write("#EXTINF:-1,CCTV-1\nhttps://first.example/live.m3u8\n"
                         "#EXTINF:-1,CCTV1\nhttps://second.example/live.m3u8\n")
        db.import_live(self.conn, m3u, self.write("all.json", {"lives": []}), expand=False)
        rows = self.conn.execute("SELECT * FROM live_streams ORDER BY priority").fetchall()
        db.update_live_result(self.conn, rows[0]["id"], True, 200, 100, {})
        db.update_live_result(self.conn, rows[1]["id"], True, 200, 20, {})
        output = os.path.join(self.tmp.name, "out.m3u")
        db.export_live(self.conn, output, per_channel=1)
        text = Path(output).read_text(encoding="utf-8")
        self.assertIn("https://first.example/live.m3u8", text)
        self.assertNotIn("https://second.example/live.m3u8", text)

    def test_manual_vod_source_is_kept_and_exported(self):
        entity_id = db.add_vod(self.conn, "manual", "手工源", "manual_site", "手工站",
                               "https://manual.example/api.php/provide/vod/", priority=1)
        self.assertGreater(entity_id, 0)
        self.conn.execute("UPDATE vod_sites SET validity='valid',last_success_at=? WHERE id=?", (db.now(), entity_id))
        self.conn.commit()
        output = os.path.join(self.tmp.name, "vod.json")
        count = db.export_vod(self.conn, output)
        self.assertEqual(count, 1)
        self.assertEqual(json.loads(Path(output).read_text(encoding="utf-8"))["sites"][0]["key"], "manual_site")

    def test_snapshot_reimport_is_idempotent_and_preserves_newer_probe(self):
        all_path = self.write("all.json", {"sites": [
            {"key": "good_site", "name": "好站", "api": "https://good.example/api.php/provide/vod/", "type": 1},
        ]})
        lite_path = self.write("lite.json", {"sites": []})
        play_path = self.write("play.json", {"tested_at": db.time.time(), "sites": [
            {"key": "good_site", "verdict": "ok", "good_streak": 2},
        ]})
        rule_path = self.write("rule.json", {"sites": []})
        search_path = self.write("search.json", {})
        conf_path = self.write("sources.json", {"sources": [{"id": "good", "name": "好源"}]})
        db.import_vod(self.conn, all_path, lite_path, play_path, rule_path, search_path, conf_path)
        first_checks = self.conn.execute("SELECT COUNT(*) FROM checks").fetchone()[0]
        db.import_vod(self.conn, all_path, lite_path, play_path, rule_path, search_path, conf_path)
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM checks").fetchone()[0], first_checks)
        self.conn.execute("UPDATE vod_sites SET validity='invalid',consecutive_failures=2,last_checked_at=? WHERE site_key='good_site'", (db.now(),))
        db.import_vod(self.conn, all_path, lite_path, play_path, rule_path, search_path, conf_path)
        self.assertEqual(self.conn.execute("SELECT validity FROM vod_sites WHERE site_key='good_site'").fetchone()[0], "invalid")
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM v_vod_catalog").fetchone()[0], 1)

    def test_removed_live_line_is_retired_without_deleting_history(self):
        m3u = os.path.join(self.tmp.name, "live.m3u")
        all_path = self.write("all.json", {"lives": []})
        with open(m3u, "w", encoding="utf-8") as handle:
            handle.write("#EXTM3U\n#EXTINF:-1,测试台\nhttps://a.example/live.m3u8\n")
        db.import_live(self.conn, m3u, all_path, expand=False)
        row = self.conn.execute("SELECT id FROM live_streams").fetchone()
        db.update_live_result(self.conn, row[0], True, 200, 5, {"hls": True})
        with open(m3u, "w", encoding="utf-8") as handle:
            handle.write("#EXTM3U\n")
        db.import_live(self.conn, m3u, all_path, expand=False)
        retired = self.conn.execute("SELECT status,validity FROM live_streams WHERE id=?", (row[0],)).fetchone()
        self.assertEqual(tuple(retired), ("retired", "invalid"))
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM checks").fetchone()[0], 1)

    def test_empty_media_response_returns_bool_false(self):
        class Headers:
            def get_content_type(self):
                return "text/html"

        class Response:
            status = 200
            headers = Headers()

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self, size):
                return b""

        with mock.patch.object(db.OPENER, "open", return_value=Response()):
            valid, status, ms, evidence = db.probe_stream({"url": "https://empty.example/live.m3u8"}, timeout=1)
        self.assertIs(valid, False)
        self.assertEqual(status, 200)

    def test_quality_is_attribute_not_channel_identity(self):
        m3u = os.path.join(self.tmp.name, "live.m3u")
        with open(m3u, "w", encoding="utf-8") as handle:
            handle.write("#EXTM3U\n"
                         "#EXTINF:-1 group-title=\"卫视\",东方卫视\nhttps://a.example/base.m3u8\n"
                         "#EXTINF:-1 group-title=\"卫视\",东方卫视4K\nhttps://a.example/4k.m3u8\n"
                         "#EXTINF:-1 group-title=\"卫视\",东方卫视HD\nhttps://a.example/hd.m3u8\n")
        db.import_live(self.conn, m3u, self.write("all.json", {"lives": []}), expand=False)
        # 三个画质变体是同一个频道的三条线路，频道名不带画质。
        channels = self.conn.execute("SELECT name,raw_name FROM channels").fetchall()
        self.assertEqual(len(channels), 1)
        self.assertEqual(channels[0]["name"], "东方卫视")
        rows = {r["url"]: r for r in self.conn.execute("SELECT * FROM live_streams")}
        self.assertEqual(rows["https://a.example/4k.m3u8"]["quality"], "4K")
        self.assertEqual(rows["https://a.example/4k.m3u8"]["quality_rank"], 40)
        self.assertEqual(rows["https://a.example/hd.m3u8"]["quality"], "HD")
        self.assertEqual(rows["https://a.example/base.m3u8"]["quality"], "")
        self.assertEqual(rows["https://a.example/base.m3u8"]["raw_name"], "东方卫视")

    def test_bracket_quality_and_flags_are_extracted(self):
        info = db.parse_channel_name("RTHK TV 34 (1080p) [Geo-blocked]")
        self.assertEqual(info["display"], "RTHK TV 34")
        self.assertEqual(info["quality"], "1080P")
        self.assertEqual(info["flags"], ["geo_blocked"])
        info = db.parse_channel_name("CCTV5·IPv4直连")
        self.assertEqual(info["display"], "CCTV5")
        self.assertEqual(info["isp"], "直连")
        info = db.parse_channel_name("TVBS欢乐台(备份)[1920x1080]")
        self.assertEqual(info["display"], "TVBS欢乐台")
        self.assertEqual(info["quality"], "1080P")
        self.assertEqual(info["flags"], ["backup"])

    def test_region_stays_in_name_and_bare_name_keeps_raw(self):
        # 地区是身份的一部分，保留在名字里，但仍记入字段。
        info = db.resolve_channel_name("美亞電影台(HK)")
        self.assertEqual(info["display"], "美亞電影台(HK)")
        self.assertEqual(info["region"], "HK")
        # 剥离画质后只剩通用词，保留原名，避免把不同频道并成一个。
        for raw in ("CCTV-4K", "河北4K", "高清大片"):
            self.assertTrue(db.resolve_channel_name(raw).get("kept_raw"), raw)
        # 台号仍可标识频道，正常剥离。
        self.assertEqual(db.resolve_channel_name("CCTV16-4K超高清", {"cctv16"})["display"], "CCTV16")

    def test_normalize_live_attributes_merges_and_backfills(self):
        m3u = os.path.join(self.tmp.name, "live.m3u")
        with open(m3u, "w", encoding="utf-8") as handle:
            handle.write("#EXTM3U\n#EXTINF:-1 group-title=\"卫视\",东方卫视\nhttps://a.example/base.m3u8\n")
        db.import_live(self.conn, m3u, self.write("all.json", {"lives": []}), expand=False)
        # 伪造历史脏数据：画质写在名字上、resolution 用中文哨兵值。
        self.conn.execute("INSERT INTO channels(channel_key,name,normalized_name,group_title,category,created_at,updated_at)"
                          " VALUES('东方卫视4k','东方卫视4K','东方卫视4k','卫视','卫视',?,?)", (db.now(), db.now()))
        dirty_id = self.conn.execute("SELECT id FROM channels WHERE channel_key='东方卫视4k'").fetchone()[0]
        self.conn.execute("INSERT INTO live_streams(channel_id,live_source_id,source_id,url,url_key,priority,line_order,"
                          "resolution,created_at,updated_at) VALUES(?,1,1,'https://b.example/4k.m3u8','https://b.example/4k.m3u8',"
                          "1000000,1,'未知',?,?)", (dirty_id, db.now(), db.now()))
        self.conn.commit()
        result = db.normalize_live_attributes(self.conn)
        self.conn.commit()
        self.assertEqual(result["merged_channels"], 1)
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM channels").fetchone()[0], 1)
        row = self.conn.execute("SELECT * FROM live_streams WHERE url='https://b.example/4k.m3u8'").fetchone()
        self.assertEqual(row["quality"], "4K")
        self.assertEqual(row["resolution"], "4K")
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM live_streams").fetchone()[0], 2)
        # 幂等：再跑一次不再变化。
        before = self.conn.execute("SELECT COUNT(*) FROM channels").fetchone()[0]
        db.normalize_live_attributes(self.conn)
        self.conn.commit()
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM channels").fetchone()[0], before)

    def test_quality_breaks_tie_within_same_priority(self):
        m3u = os.path.join(self.tmp.name, "live.m3u")
        with open(m3u, "w", encoding="utf-8") as handle:
            handle.write("#EXTM3U\n"
                         "#EXTINF:-1 group-title=\"卫视\",东方卫视\nhttps://a.example/base.m3u8\n"
                         "#EXTINF:-1 group-title=\"卫视\",东方卫视4K\nhttps://a.example/4k.m3u8\n")
        db.import_live(self.conn, m3u, self.write("all.json", {"lives": []}), expand=False)
        for row in self.conn.execute("SELECT id FROM live_streams").fetchall():
            db.update_live_result(self.conn, row[0], True, 200, 10, {"hls": True})
        self.conn.commit()
        ranked = self.conn.execute("SELECT url,channel_rank FROM v_live_ranked ORDER BY channel_rank").fetchall()
        self.assertEqual(ranked[0]["url"], "https://a.example/4k.m3u8")

    def test_quality_token_boundaries(self):
        # 数字/中文相邻的画质词要剥离。
        self.assertEqual(db.parse_channel_name("CCTV-1HD")["display"], "CCTV-1")
        self.assertEqual(db.parse_channel_name("东方卫视4K")["display"], "东方卫视")
        self.assertEqual(db.parse_channel_name("光明DJ4K")["display"], "光明DJ")
        # 画质+序号不是纯属性，保持原样。
        self.assertEqual(db.parse_channel_name("斗鱼搞笑HD1")["display"], "斗鱼搞笑HD1")
        self.assertEqual(db.parse_channel_name("斗鱼搞笑HD1")["quality"], "")
        # 嵌在字母词内不误拆（如 XHDPay 不是画质）。
        self.assertEqual(db.parse_channel_name("XHDPay")["display"], "XHDPay")
        self.assertEqual(db.parse_channel_name("XHDPay")["quality"], "")
        # 独立 token 正常剥离。
        self.assertEqual(db.parse_channel_name("FHD测试")["quality"], "1080P")

    def test_checks_are_queryable_and_stats_are_consistent(self):
        m3u = os.path.join(self.tmp.name, "live.m3u")
        with open(m3u, "w", encoding="utf-8") as handle:
            handle.write("#EXTINF:-1,测试台\nhttps://test.example/live.m3u8\n")
        db.import_live(self.conn, m3u, self.write("all.json", {"lives": []}), expand=False)
        row = self.conn.execute("SELECT id FROM live_streams").fetchone()
        db.update_live_result(self.conn, row[0], True, 200, 5, {"hls": True})
        result = db.stats(self.conn)
        self.assertEqual(result["live_streams"], 1)
        self.assertEqual(result["live_validity"], {"valid": 1})
        self.assertEqual(result["checks"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
