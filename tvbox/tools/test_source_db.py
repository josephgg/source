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
