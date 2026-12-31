#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""长期源数据库：点播/直播分离、健康证据、频道线路优先级与精选输出。

所有后续新增源、检测候选和精选输出都以 SQLite 为基准，不再依赖散落的 JSON。
"""
import argparse
import collections
import concurrent.futures
import datetime as dt
import hashlib
import json
import os
import re
import sqlite3
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
TVBOX = os.path.dirname(HERE)
REPO = os.path.dirname(TVBOX)
sys.path.insert(0, TVBOX)
import build as B  # noqa: E402
from tools import probe_play, probe_rules  # noqa: E402

DB_PATH = os.path.join(TVBOX, "data", "source_catalog.sqlite3")
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=CTX))
LIVE_VOD_FILE = re.compile(r"\.(mp4|mkv|avi|mov|wmv|m4v)(\?|$)", re.I)
LIVE_VOD_PATH = re.compile(r"(playback|/vod/|/(19|20)\d{6}/)", re.I)
LIVE_DENY_HOST = re.compile(r"(youtube\.com|youtu\.be|kuwo\.cn|music\.163\.com|y\.qq\.com|bilibili\.com/video|douyin\.com)", re.I)

SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS metadata (
    key TEXT PRIMARY KEY, value TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS sources (
    id INTEGER PRIMARY KEY, source_key TEXT NOT NULL UNIQUE, name TEXT NOT NULL,
    source_type TEXT NOT NULL CHECK(source_type IN ('vod','live','joetv')),
    base_url TEXT DEFAULT '', priority INTEGER NOT NULL DEFAULT 100,
    reliability REAL NOT NULL DEFAULT 0.5, enabled INTEGER NOT NULL DEFAULT 1,
    notes TEXT DEFAULT '', created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS vod_sites (
    id INTEGER PRIMARY KEY, source_id INTEGER NOT NULL REFERENCES sources(id),
    site_key TEXT NOT NULL UNIQUE, name TEXT NOT NULL, api TEXT NOT NULL,
    ext TEXT DEFAULT '', jar TEXT DEFAULT '', site_type INTEGER NOT NULL DEFAULT 1,
    searchable INTEGER NOT NULL DEFAULT 1, quick_search INTEGER NOT NULL DEFAULT 1,
    categories_json TEXT DEFAULT '[]', header_json TEXT DEFAULT '{}', style_json TEXT DEFAULT '{}',
    config_json TEXT NOT NULL, library_key TEXT NOT NULL DEFAULT '', fingerprint TEXT NOT NULL DEFAULT '',
    content_target TEXT DEFAULT '', content_path TEXT DEFAULT '', content_summary TEXT DEFAULT '',
    sample_titles_json TEXT DEFAULT '[]', origin TEXT DEFAULT 'all', is_lite INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'unknown', validity TEXT NOT NULL DEFAULT 'unknown',
    verification_scope TEXT DEFAULT '', last_checked_at TEXT, last_success_at TEXT,
    check_count INTEGER NOT NULL DEFAULT 0, success_count INTEGER NOT NULL DEFAULT 0,
    fail_count INTEGER NOT NULL DEFAULT 0, consecutive_successes INTEGER NOT NULL DEFAULT 0,
    consecutive_failures INTEGER NOT NULL DEFAULT 0, response_ms INTEGER,
    evidence_json TEXT DEFAULT '{}', created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS live_sources (
    id INTEGER PRIMARY KEY, source_id INTEGER NOT NULL REFERENCES sources(id),
    source_key TEXT NOT NULL UNIQUE, name TEXT NOT NULL, url TEXT NOT NULL,
    format TEXT NOT NULL DEFAULT 'm3u', epg TEXT DEFAULT '', logo TEXT DEFAULT '',
    status TEXT NOT NULL DEFAULT 'unknown', validity TEXT NOT NULL DEFAULT 'unknown',
    last_checked_at TEXT, last_success_at TEXT, channel_count INTEGER NOT NULL DEFAULT 0,
    evidence_json TEXT DEFAULT '{}', created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS channels (
    id INTEGER PRIMARY KEY, channel_key TEXT NOT NULL UNIQUE, name TEXT NOT NULL,
    normalized_name TEXT NOT NULL, group_title TEXT DEFAULT '', category TEXT DEFAULT '',
    tvg_id TEXT DEFAULT '', logo TEXT DEFAULT '', created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
    raw_name TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS live_streams (
    id INTEGER PRIMARY KEY, channel_id INTEGER NOT NULL REFERENCES channels(id),
    live_source_id INTEGER NOT NULL REFERENCES live_sources(id),
    source_id INTEGER NOT NULL REFERENCES sources(id), url TEXT NOT NULL,
    url_key TEXT NOT NULL, priority INTEGER NOT NULL DEFAULT 100, line_order INTEGER NOT NULL DEFAULT 0,
    protocol TEXT DEFAULT '', content_target TEXT DEFAULT '', resolution TEXT DEFAULT '',
    quality TEXT DEFAULT '', quality_rank INTEGER NOT NULL DEFAULT 0,
    region TEXT DEFAULT '', isp TEXT DEFAULT '', flags_json TEXT DEFAULT '[]',
    raw_name TEXT DEFAULT '',
    status TEXT NOT NULL DEFAULT 'unknown', validity TEXT NOT NULL DEFAULT 'unknown',
    last_checked_at TEXT, last_success_at TEXT, check_count INTEGER NOT NULL DEFAULT 0,
    success_count INTEGER NOT NULL DEFAULT 0, fail_count INTEGER NOT NULL DEFAULT 0,
    consecutive_successes INTEGER NOT NULL DEFAULT 0, consecutive_failures INTEGER NOT NULL DEFAULT 0,
    response_ms INTEGER, http_status INTEGER, evidence_json TEXT DEFAULT '{}',
    created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
    UNIQUE(live_source_id, url)
);
CREATE TABLE IF NOT EXISTS checks (
    id INTEGER PRIMARY KEY, entity_type TEXT NOT NULL, entity_id INTEGER NOT NULL,
    check_type TEXT NOT NULL, result TEXT NOT NULL, validity TEXT NOT NULL,
    http_status INTEGER, response_ms INTEGER, checked_at TEXT NOT NULL,
    evidence_json TEXT NOT NULL, sample_content_json TEXT NOT NULL DEFAULT '[]',
    run_key TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS update_log (
    id INTEGER PRIMARY KEY, ts TEXT NOT NULL, command TEXT NOT NULL,
    target_type TEXT NOT NULL DEFAULT '', target_key TEXT NOT NULL DEFAULT '',
    action TEXT NOT NULL, detail TEXT NOT NULL DEFAULT '', detail_json TEXT NOT NULL DEFAULT '{}'
);
CREATE INDEX IF NOT EXISTS idx_update_log_ts ON update_log(ts);
CREATE INDEX IF NOT EXISTS idx_vod_status ON vod_sites(status, validity, last_checked_at);
CREATE INDEX IF NOT EXISTS idx_vod_library ON vod_sites(library_key);
CREATE INDEX IF NOT EXISTS idx_live_channel ON live_streams(channel_id, priority, validity);
CREATE INDEX IF NOT EXISTS idx_live_status ON live_streams(validity, last_checked_at);
CREATE INDEX IF NOT EXISTS idx_checks_entity ON checks(entity_type, entity_id, checked_at);
DROP VIEW IF EXISTS v_live_ranked;
DROP VIEW IF EXISTS v_live_catalog;
DROP VIEW IF EXISTS v_vod_catalog;
CREATE VIEW IF NOT EXISTS v_vod_catalog AS
SELECT v.id,v.site_key,v.name,v.api,v.site_type,v.searchable,v.library_key,v.content_target,v.content_path,
       v.content_summary,v.sample_titles_json,v.validity,v.verification_scope,v.last_checked_at,v.last_success_at,
       v.response_ms,v.consecutive_successes,v.consecutive_failures,v.evidence_json,
       s.source_key,s.name source_name,s.priority,s.reliability,s.enabled,
       CASE WHEN v.last_success_at >= datetime('now','+8 hours','-36 hours') THEN 1 ELSE 0 END AS fresh_36h
FROM vod_sites v JOIN sources s ON s.id=v.source_id;
CREATE VIEW IF NOT EXISTS v_live_catalog AS
SELECT ls.id,ls.channel_id,c.name channel_name,c.normalized_name,c.raw_name,c.category,c.group_title,c.tvg_id,c.logo,
       ls.url,ls.protocol,ls.resolution,ls.quality,ls.quality_rank,ls.region,ls.isp,ls.flags_json,
       ls.priority,ls.line_order,ls.validity,ls.last_checked_at,ls.last_success_at,
       ls.response_ms,ls.http_status,ls.consecutive_successes,ls.consecutive_failures,ls.evidence_json,
       s.source_key,s.name source_name,s.priority source_priority,s.reliability,s.enabled,
       CASE WHEN ls.last_checked_at >= datetime('now','+8 hours','-72 hours') THEN 1 ELSE 0 END AS fresh_72h
FROM live_streams ls JOIN channels c ON c.id=ls.channel_id JOIN sources s ON s.id=ls.source_id;
CREATE VIEW IF NOT EXISTS v_live_ranked AS
SELECT *,ROW_NUMBER() OVER (PARTITION BY channel_id ORDER BY
       CASE validity WHEN 'valid' THEN 0 WHEN 'degraded' THEN 1 ELSE 2 END,
       priority,quality_rank DESC,line_order,response_ms,id) AS channel_rank
FROM v_live_catalog WHERE enabled=1;
"""


def now():
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).isoformat(timespec="seconds")


def connect(path=DB_PATH):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    conn = sqlite3.connect(path, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout=30000")
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.executescript(SCHEMA)
    migrate_schema(conn)
    conn.execute("INSERT OR IGNORE INTO metadata(key,value,updated_at) VALUES('schema_version','2',?)", (now(),))
    conn.execute("INSERT OR REPLACE INTO metadata(key,value,updated_at) VALUES('db_role','long_term_source_of_truth',?)", (now(),))
    conn.commit()
    return conn


CHANNEL_COLUMNS = {"raw_name": "TEXT DEFAULT ''"}
STREAM_COLUMNS = {
    "quality": "TEXT DEFAULT ''",
    "quality_rank": "INTEGER NOT NULL DEFAULT 0",
    "region": "TEXT DEFAULT ''",
    "isp": "TEXT DEFAULT ''",
    "flags_json": "TEXT DEFAULT '[]'",
    "raw_name": "TEXT DEFAULT ''",
}


def migrate_schema(conn):
    """老库补列。属性字段只新增不删除，历史脏值由 normalize_live_attributes 清洗。"""
    for table, wanted in (("channels", CHANNEL_COLUMNS), ("live_streams", STREAM_COLUMNS)):
        existing = {row[1] for row in conn.execute("PRAGMA table_info(%s)" % table)}
        for column, ddl in wanted.items():
            if column not in existing:
                conn.execute("ALTER TABLE %s ADD COLUMN %s %s" % (table, column, ddl))
    columns = {row[1] for row in conn.execute("PRAGMA table_info(checks)")}
    if "run_key" not in columns:
        conn.execute("ALTER TABLE checks ADD COLUMN run_key TEXT NOT NULL DEFAULT ''")
    conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_checks_run_key ON checks(run_key) WHERE run_key != ''")


def load_json(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def jdump(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def parse_ts(value):
    if not value:
        return None
    try:
        return dt.datetime.fromtimestamp(float(value), dt.timezone(dt.timedelta(hours=8))).isoformat(timespec="seconds")
    except Exception:
        return str(value)


def log_update(conn, command, action, target_type="", target_key="", detail="", **extra):
    """把每次写库操作记进 update_log，便于回溯「谁在什么时候改了什么」。"""
    conn.execute(
        "INSERT INTO update_log(ts,command,target_type,target_key,action,detail,detail_json) VALUES(?,?,?,?,?,?,?)",
        (now(), command, target_type, target_key, action, detail, jdump(extra) if extra else "{}"),
    )


def snapshot_vod(conn):
    return {r["site_key"]: (r["name"], r["api"], r["ext"] or "", r["jar"] or "", r["site_type"])
            for r in conn.execute("SELECT site_key,name,api,ext,jar,site_type FROM vod_sites")}


def snapshot_live(conn):
    return {
        "sources": conn.execute("SELECT COUNT(*) FROM live_sources").fetchone()[0],
        "channels": conn.execute("SELECT COUNT(*) FROM channels").fetchone()[0],
        "streams": conn.execute("SELECT COUNT(*) FROM live_streams").fetchone()[0],
    }


# ---------------------------------------------------------------------------
# 频道名属性解析
# 画质（1080P/4K/HD…）、ISP 线路、来源标记只是线路属性，不参与频道身份，
# 一律剥离到 live_streams 的独立字段；地区标记（如 (HK)/(Singapore)）是频道身份
# 的一部分，保留在名字里；剥离后若剩余名字无法标识频道（如 CCTV-4K → CCTV、
# 河北4K → 河北）则保留原名，避免把不同频道错并成一个。
# ---------------------------------------------------------------------------
BRACKET_RE = re.compile(r"[\[（(【]([^\]）)】]*)[\]）)】]")
# 画质词边界：中文/数字/标点相邻都算独立 token（如 东方卫视4K、CCTV-1HD、DJ4K），
# 但不允许嵌在字母词内部（避免 FHD/UHD 被拆、SD 误伤 USD）；尾部要求不是字母数字，
# 因此 HD1/HD5 这类"画质+序号"保持原样不动。
QUALITY_TOKEN_RE = re.compile(
    r"(?i)(?:(?<![0-9a-z])(?:\d{3,4}\s*[x*]\s*\d{3,4}|2160p?|1080p?|960p?|720p?|576p?|480p?)(?![0-9a-z])"
    r"|(?<![0-9])(?:8k|4k)(?![0-9a-z])"
    r"|(?<![a-z])(?:uhd|fhd|hd|sd)(?![0-9a-z])"
    r"|超高清|全高清|高清|超清|标清|蓝光)")
ISP_TOKEN_RE = re.compile(r"(?i)(?:(?<![0-9a-z])(?:ipv4|ipv6)(?![0-9a-z])|直连|电信|移动|联通)")
REGION_MAP = {
    "hk": "HK", "hong kong": "HK", "netherlands": "Netherlands", "uzbekistan": "Uzbekistan",
    "singapore": "Singapore", "北美": "北美", "usa": "USA", "uk": "UK", "us": "US",
}
FLAG_MAP = {
    "geo-blocked": "geo_blocked", "geo blocked": "geo_blocked", "备份": "backup", "备用": "backup",
    "视频": "video", "勿": "junk", "址": "junk", "贩": "junk", "已": "junk",
}
# 剥离属性后仍能标识频道的标志词；含数字台号也算（如 CCTV16）。
CHANNEL_MARKER_RE = re.compile(
    r"(?i)(卫视|电视台|频道|电台|广播|新闻|综合|影视|娱乐|体育|音乐|电影|少儿|科教|财经|生活|公共|国际|"
    r"都市|乡村|旅游|购物|美食|汽车|房产|健康|法治|军事|农业|气象|交通|教育|纪录|纪实|资讯|直播|剧场|戏曲|影院|台|"
    r"cctv-?\d|凤凰|翡翠|明珠|tvb)")
# 剥离属性后只剩通用词，说明属性本身是身份的一部分，必须保留原名。
BARE_NAME_RE = re.compile(r"(?i)^(cctv|tv|iptv|卫视|电视台|频道|台|河北|江苏|浙江|广东|四川|山东|湖南|湖北|河南|福建|安徽|江西|辽宁|吉林|黑龙江|陕西|山西|云南|贵州|广西|海南|甘肃|青海|宁夏|新疆|西藏|内蒙古|北京|上海|天津|重庆|苏州|广州|深圳|杭州|南京|成都|武汉|西安|青岛|大连|宁波|厦门|长沙|郑州|济南|合肥|福州|南昌|太原|石家庄|哈尔滨|长春|沈阳|昆明|贵阳|南宁|海口|兰州|西宁|银川|乌鲁木齐|拉萨|呼和浩特)$")


def quality_of(token):
    """把画质标记归一为 (标准值, 排序权重)。权重只用于同优先级下的属性排序。"""
    text = re.sub(r"\s+", "", str(token or "")).lower()
    if not text:
        return "", 0
    size = re.match(r"^(\d{3,4})[x*](\d{3,4})$", text)
    if size:
        height = int(size.group(2))
        if height >= 2000:
            return "4K", 40
        if height >= 1000:
            return "1080P", 30
        if height >= 700:
            return "720P", 20
        if height >= 500:
            return "576P", 10
        return "SD", 5
    if re.search(r"8k|7680", text):
        return "8K", 50
    if re.search(r"4k|uhd|2160|超高清", text):
        return "4K", 40
    if re.search(r"蓝光|bd", text):
        return "蓝光", 35
    if re.search(r"1080|fhd|全高清|超清", text):
        return "1080P", 30
    if re.search(r"高清|hd", text):
        return "HD", 25
    if re.search(r"720", text):
        return "720P", 20
    if re.search(r"960", text):
        return "960P", 15
    if re.search(r"576", text):
        return "576P", 10
    if re.search(r"480|标清|sd", text):
        return "SD", 5
    return "", 0


def norm_key(text):
    """频道身份 key：去掉分隔符与括号字符后小写，不做任何语义剥离。"""
    value = re.sub(r"[\[\]()（）【】]", "", str(text or ""))
    return re.sub(r"[\s\-_·|.,，。:：/\\]+", "", value).lower()


def parse_channel_name(raw):
    """把原始频道名拆成 (身份, 属性)。画质/ISP/标记进字段，地区留在名字里。"""
    text = str(raw or "").strip()
    attrs = {"quality": "", "quality_rank": 0, "region": "", "isp": "", "flags": []}

    def note_quality(token):
        label, rank = quality_of(token)
        if label and rank > attrs["quality_rank"]:
            attrs["quality"], attrs["quality_rank"] = label, rank

    def take_bracket(match):
        inner = match.group(1).strip()
        if not inner:
            return " "
        if quality_of(inner)[0]:
            note_quality(inner)
            return " "
        low = inner.lower()
        if low in REGION_MAP:
            # 地区是频道身份的一部分：记进字段供筛选，但保留在名字里。
            attrs["region"] = attrs["region"] or REGION_MAP[low]
            return match.group(0)
        if low in FLAG_MAP or "geo-block" in low:
            flag = FLAG_MAP.get(low, "geo_blocked")
            if flag not in attrs["flags"]:
                attrs["flags"].append(flag)
            return " "
        return match.group(0)  # 非属性内容（如【完整版】）保留在名字里

    text = BRACKET_RE.sub(take_bracket, text)
    text = QUALITY_TOKEN_RE.sub(lambda m: (note_quality(m.group(0)), " ")[1], text)

    def take_isp(match):
        token = match.group(0)
        attrs["isp"] = attrs["isp"] or ("直连" if token.lower() in ("ipv4", "ipv6", "直连") else token)
        return " "

    text = ISP_TOKEN_RE.sub(take_isp, text)
    display = re.sub(r"\s+", " ", text).strip(" -_·|,")
    display = re.sub(r"\s+(-)", r"\1", display)  # 去掉剥离后残留的空格，如 "咪咕 -1" → "咪咕-1"
    stripped = bool(attrs["quality"] or attrs["isp"] or attrs["flags"])
    return {"raw": str(raw or "").strip(), "display": display, "key": norm_key(display),
            "stripped": stripped, **attrs}


def resolve_channel_name(raw, anchor_keys=()):
    """决定最终频道身份：剥离属性后若无法标识频道，则保留原名（属性仍单独记录）。"""
    info = parse_channel_name(raw)
    if not info["stripped"]:
        return info
    display, key = info["display"], info["key"]
    identifiable = bool(key) and not BARE_NAME_RE.match(display) and (
        key in anchor_keys or CHANNEL_MARKER_RE.search(display) or len(display) >= 3)
    if identifiable:
        return info
    info["display"] = info["raw"]
    info["key"] = norm_key(info["raw"])
    info["kept_raw"] = True
    return info


def norm_channel(name):
    """兼容旧调用：返回剥离属性后的频道身份 key。"""
    return parse_channel_name(name)["key"]


def channel_category(name, group=""):
    text = (group or "") + name
    if re.search(r"(cctv|央视|中央)", text, re.I):
        return "央视"
    if "卫视" in text:
        return "卫视"
    if re.search(r"(凤凰|翡翠|明珠|tvb|澳门|香港|台湾|中天|东森|三立|民视|台视|华视|中视)", text, re.I):
        return "港澳台"
    if re.search(r"(北京|上海|天津|重庆|河北|山西|辽宁|吉林|黑龙江|江苏|浙江|安徽|福建|江西|山东|河南|湖北|湖南|广东|广西|海南|四川|贵州|云南|陕西|甘肃|青海|宁夏|新疆|西藏|内蒙古)", text):
        return "地方台"
    return "其他"


def upsert_source(conn, key, name, source_type, base_url="", priority=100, reliability=0.5, enabled=1, notes=""):
    stamp = now()
    conn.execute("""INSERT INTO sources(source_key,name,source_type,base_url,priority,reliability,enabled,notes,created_at,updated_at)
                    VALUES(?,?,?,?,?,?,?,?,?,?) ON CONFLICT(source_key) DO UPDATE SET
                    name=excluded.name,base_url=excluded.base_url,priority=excluded.priority,
                    reliability=excluded.reliability,enabled=excluded.enabled,notes=excluded.notes,updated_at=excluded.updated_at""",
                 (key, name, source_type, base_url, priority, reliability, enabled, notes, stamp, stamp))
    return conn.execute("SELECT id FROM sources WHERE source_key=?", (key,)).fetchone()[0]


def source_for_site(conn, site_key):
    rows = conn.execute("SELECT source_key,id FROM sources WHERE source_type='vod' ORDER BY length(source_key) DESC").fetchall()
    for row in rows:
        if site_key.startswith(row["source_key"]):
            return row["id"]
    return conn.execute("SELECT id FROM sources WHERE source_key='unknown'").fetchone()[0]


def add_check(conn, entity_type, entity_id, check_type, result, validity, evidence, response_ms=None, http_status=None, checked_at=None, samples=None, run_key=""):
    conn.execute("""INSERT OR IGNORE INTO checks(entity_type,entity_id,check_type,result,validity,http_status,response_ms,checked_at,evidence_json,sample_content_json,run_key)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
                 (entity_type, entity_id, check_type, result, validity, http_status, response_ms,
                  checked_at or now(), jdump(evidence), jdump(samples or []), run_key))


def snapshot_run_key(entity_type, entity_id, check_type, rec):
    evidence = jdump(rec)
    checked_at = parse_ts(rec.get("tested_at")) or ""
    digest = hashlib.sha256(("%s|%s|%s|%s|%s" % (entity_type, entity_id, check_type, checked_at, evidence)).encode("utf-8")).hexdigest()[:24]
    return "snapshot:%s:%s:%s" % (entity_type, entity_id, digest)


def import_vod(conn, all_path, lite_path, play_path, rule_path, search_path, conf_path):
    conf = load_json(conf_path)
    upsert_source(conn, "unknown", "未归属源", "vod", priority=9999, reliability=0)
    for src in conf.get("sources", []):
        upsert_source(conn, src["id"].replace("-", ""), src.get("name", src["id"]), "vod",
                      src.get("url", ""), src.get("priority", 100), enabled=int(src.get("enabled", True)),
                      notes=src.get("note", ""))
    all_cfg = load_json(all_path)
    lite_keys = {s.get("key") for s in load_json(lite_path).get("sites", [])}
    play = load_json(play_path) if os.path.exists(play_path) else {}
    rules = load_json(rule_path) if os.path.exists(rule_path) else {}
    search = load_json(search_path) if os.path.exists(search_path) else {}
    play_map = {r.get("key"): r for r in play.get("sites", []) if isinstance(r, dict)}
    rule_map = {r.get("key"): r for r in rules.get("sites", []) if isinstance(r, dict)}
    search_map = search if isinstance(search, dict) else {}
    stamp = now()
    imported = 0
    for site in all_cfg.get("sites", []):
        key = site.get("key")
        if not key:
            continue
        source_id = source_for_site(conn, key)
        api = site.get("api") or ""
        parsed = urllib.parse.urlsplit(api)
        p, r, s = play_map.get(key, {}), rule_map.get(key, {}), search_map.get(key, {})
        validity, status, scope = "unknown", "unknown", ""
        evidence = {}
        checked = []
        successes = []
        failures = 0
        success_streak = 0
        fail_streak = 0
        response_ms = None
        samples = []
        if p:
            verdict = p.get("verdict", "")
            checked.append(parse_ts(p.get("tested_at") or play.get("tested_at")))
            evidence["play"] = p
            response_ms = p.get("ms") or p.get("duration_ms")
            samples = p.get("titles") or p.get("samples") or []
            if verdict in ("ok", "direct"):
                validity, status, scope = "valid", "active", "playback"
                success_streak = int(p.get("good_streak") or p.get("ok_streak") or 1)
            elif verdict in ("ok_secondary", "unsupported_codec", "xml_endpoint", "no_episode", "no_result"):
                validity, status, scope = "degraded", "degraded", "playback"
            elif verdict in ("rule_based", "python_spider"):
                validity, status, scope = "unverifiable", "unknown", "client_runtime"
            elif verdict in ("bad_playlist", "direct_invalid", "share_page", "bad_url", "live_format", "dns_dead", "dead_link", "bad_segment"):
                fail_streak = int(p.get("bad_streak") or 1)
                validity, status, scope = ("invalid" if fail_streak >= 2 or verdict in ("share_page", "bad_url", "live_format", "dns_dead") else "degraded"), "degraded", "playback"
            else:
                validity, status, scope = "unknown", "unknown", "playback"
        if r:
            checked.append(parse_ts(r.get("tested_at") or rules.get("tested_at")))
            evidence["rule"] = r
            if r.get("level") == "ok":
                if validity in ("unknown", "unverifiable"):
                    validity, status, scope = "valid", "active", "rule_reachable"
                successes.append(parse_ts(r.get("tested_at") or rules.get("tested_at")))
            elif r.get("level") == "weak":
                if validity != "invalid":
                    validity, status = "degraded", "degraded"
            elif r.get("level") == "dead":
                fail_streak = max(fail_streak, int(r.get("dead_streak") or 1))
                if fail_streak >= 2:
                    validity, status = "invalid", "disabled"
            elif validity == "unknown":
                validity, status = "unverifiable", "unknown"
        if s:
            checked.append(parse_ts(s.get("tested_at")))
            evidence["search"] = s
            if s.get("action") in ("disable", "adult"):
                validity, status = "invalid", "disabled"
            elif s.get("action") == "quick_off" and validity == "valid":
                validity, status = "degraded", "degraded"
        checked = [x for x in checked if x]
        successes = [x for x in successes if x]
        last_checked = max(checked) if checked else None
        last_success = max(successes) if successes else (last_checked if validity == "valid" else None)
        if validity == "valid":
            success_streak = max(1, success_streak)
        failures = fail_streak
        existing = conn.execute("SELECT * FROM vod_sites WHERE site_key=?", (key,)).fetchone()
        check_count = int(existing["check_count"]) if existing else 0
        success_count = int(existing["success_count"]) if existing else 0
        fail_count = int(existing["fail_count"]) if existing else 0
        same_snapshot = bool(existing and existing["last_checked_at"] == last_checked)
        if existing and existing["last_checked_at"] and (not last_checked or existing["last_checked_at"] >= last_checked):
            validity, status, scope = existing["validity"], existing["status"], existing["verification_scope"]
            last_checked, last_success = existing["last_checked_at"], existing["last_success_at"]
            success_streak, failures = existing["consecutive_successes"], existing["consecutive_failures"]
            response_ms, evidence, samples = existing["response_ms"], json.loads(existing["evidence_json"]), json.loads(existing["sample_titles_json"])
        elif checked and not same_snapshot:
            check_count += 1
            success_count += int(validity == "valid")
            fail_count += int(validity in ("invalid", "degraded"))
        values = (source_id, key, site.get("name") or key, api, site.get("ext") or "", site.get("jar") or "",
                  int(site.get("type") or 1), int(site.get("searchable", 1)), int(site.get("quickSearch", 1)),
                  jdump(site.get("categories") or []), jdump(site.get("header") or {}), jdump(site.get("style") or {}),
                  jdump(site), B.lib_of(site), B.fingerprint(site), parsed.netloc, parsed.path,
                  "分类:%s；搜索:%s" % (",".join(map(str, site.get("categories") or [])), "开启" if site.get("searchable", 1) else "关闭"),
                  jdump(samples), "lite" if key in lite_keys else "all", int(key in lite_keys), status, validity, scope,
                  last_checked, last_success, check_count, success_count,
                  fail_count, success_streak, failures, response_ms, jdump(evidence), stamp, stamp)
        conn.execute("""INSERT INTO vod_sites(source_id,site_key,name,api,ext,jar,site_type,searchable,quick_search,
                        categories_json,header_json,style_json,config_json,library_key,fingerprint,content_target,
                        content_path,content_summary,sample_titles_json,origin,is_lite,status,validity,verification_scope,
                        last_checked_at,last_success_at,check_count,success_count,fail_count,consecutive_successes,
                        consecutive_failures,response_ms,evidence_json,created_at,updated_at)
                        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                        ON CONFLICT(site_key) DO UPDATE SET source_id=excluded.source_id,name=excluded.name,api=excluded.api,
                        ext=excluded.ext,jar=excluded.jar,site_type=excluded.site_type,searchable=excluded.searchable,
                        quick_search=excluded.quick_search,categories_json=excluded.categories_json,header_json=excluded.header_json,
                        style_json=excluded.style_json,config_json=excluded.config_json,library_key=excluded.library_key,
                        fingerprint=excluded.fingerprint,content_target=excluded.content_target,content_path=excluded.content_path,
                        content_summary=excluded.content_summary,sample_titles_json=excluded.sample_titles_json,origin=excluded.origin,
                        is_lite=excluded.is_lite,status=excluded.status,validity=excluded.validity,verification_scope=excluded.verification_scope,
                        last_checked_at=excluded.last_checked_at,last_success_at=excluded.last_success_at,check_count=excluded.check_count,
                        success_count=excluded.success_count,fail_count=excluded.fail_count,consecutive_successes=excluded.consecutive_successes,
                        consecutive_failures=excluded.consecutive_failures,response_ms=excluded.response_ms,evidence_json=excluded.evidence_json,
                        updated_at=excluded.updated_at""", values)
        entity_id = conn.execute("SELECT id FROM vod_sites WHERE site_key=?", (key,)).fetchone()[0]
        for check_type, rec in (("play", p), ("rule", r), ("search", s)):
            if rec:
                result = rec.get("verdict") or rec.get("level") or rec.get("action") or "unknown"
                add_check(conn, "vod_site", entity_id, check_type, result, validity, rec,
                          rec.get("ms") or rec.get("latency_ms"), checked_at=parse_ts(rec.get("tested_at")), samples=samples,
                          run_key=snapshot_run_key("vod_site", entity_id, check_type, rec))
        imported += 1
    return imported


def parse_m3u(text, default_group=""):
    entries, attrs, group = [], {}, default_group
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("#EXTINF"):
            attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', line))
            group = attrs.get("group-title") or default_group
            attrs["_name"] = line.rsplit(",", 1)[-1].strip()
        elif line.startswith("#EXTGRP:"):
            group = line.split(":", 1)[1].strip()
        elif line and not line.startswith("#") and attrs:
            entries.append({"name": attrs.get("_name", ""), "url": line, "group": group,
                            "tvg_id": attrs.get("tvg-id", ""), "logo": attrs.get("tvg-logo", "")})
            attrs = {}
    return entries


def fetch_text(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": B.UA, "Accept-Encoding": "identity"})
    with OPENER.open(req, timeout=timeout) as response:
        raw = response.read()
        charset = response.headers.get_content_charset()
    for enc in ([charset] if charset else []) + ["utf-8", "gbk", "gb18030"]:
        try:
            return raw.decode(enc)
        except Exception:
            pass
    return raw.decode("utf-8", "replace")


def import_live(conn, m3u_path, all_path, expand=True):
    upsert_source(conn, "iptv-main", "IPTV 主清单", "live", priority=1, reliability=0.9)
    main_id = conn.execute("SELECT id FROM sources WHERE source_key='iptv-main'").fetchone()[0]
    live_id = upsert_live_source(conn, main_id, "iptv-main", "IPTV 主清单", m3u_path, "m3u")
    with open(m3u_path, encoding="utf-8", errors="replace") as handle:
        text = handle.read()
    count = upsert_streams(conn, live_id, main_id, parse_m3u(text), priority_base=1)
    conn.execute("UPDATE live_sources SET channel_count=?,status='active',validity='unknown',last_checked_at=?,evidence_json=? WHERE id=?",
                 (count, now(), jdump({"list_loaded": True, "entries": count, "note": "清单已加载，线路有效性以 live_streams 检测结果为准"}), live_id))
    if expand and os.path.exists(all_path):
        cfg = load_json(all_path)
        for index, item in enumerate(cfg.get("lives", [])):
            url = item.get("url") or ""
            if not url.startswith("http"):
                continue
            key = "live-%02d" % (index + 1)
            sid = upsert_source(conn, key, item.get("name") or key, "live", url, 100 + index, 0.5)
            lid = upsert_live_source(conn, sid, key, item.get("name") or key, url, "m3u", item.get("epg", ""), item.get("logo", ""))
            try:
                entries = parse_m3u(fetch_text(url), item.get("name") or key)
                n = upsert_streams(conn, lid, sid, entries, priority_base=100 + index)
                conn.execute("UPDATE live_sources SET channel_count=?,status='active',validity='unknown',last_checked_at=?,evidence_json=? WHERE id=?",
                             (n, now(), jdump({"expanded": True, "entries": n, "note": "清单已加载，线路有效性以 live_streams 检测结果为准"}), lid))
            except Exception as exc:
                conn.execute("UPDATE live_sources SET status='degraded',validity='unknown',last_checked_at=?,evidence_json=? WHERE id=?",
                             (now(), jdump({"error": str(exc)[:300]}), lid))
    return count


def upsert_live_source(conn, source_id, key, name, url, fmt="m3u", epg="", logo=""):
    stamp = now()
    conn.execute("""INSERT INTO live_sources(source_id,source_key,name,url,format,epg,logo,created_at,updated_at)
                    VALUES(?,?,?,?,?,?,?,?,?) ON CONFLICT(source_key) DO UPDATE SET source_id=excluded.source_id,
                    name=excluded.name,url=excluded.url,format=excluded.format,epg=excluded.epg,logo=excluded.logo,updated_at=excluded.updated_at""",
                 (source_id, key, name, url, fmt, epg, logo, stamp, stamp))
    return conn.execute("SELECT id FROM live_sources WHERE source_key=?", (key,)).fetchone()[0]


def upsert_streams(conn, live_source_id, source_id, entries, priority_base=100):
    count = 0
    seen_urls = set()
    # 已有频道身份 + 本批未剥离属性的名字，作为"剥离后仍可标识频道"的判定锚点。
    anchor_keys = {row[0] for row in conn.execute("SELECT channel_key FROM channels")}
    anchor_keys |= {info["key"] for info in (parse_channel_name(e.get("name") or "") for e in entries)
                    if not info["stripped"] and info["key"]}
    for order, entry in enumerate(entries):
        name = (entry.get("name") or "").strip()
        url = (entry.get("url") or "").strip()
        info = resolve_channel_name(name, anchor_keys)
        normalized = info["key"]
        if not name or not normalized or not url.startswith("http"):
            continue
        if LIVE_VOD_FILE.search(url.split("|")[0]) or LIVE_VOD_PATH.search(url.split("|")[0]) or LIVE_DENY_HOST.search(url):
            continue
        # 分类只看频道身份与分组，不看画质等属性。
        category = channel_category(info["display"], entry.get("group", ""))
        stamp = now()
        conn.execute("""INSERT INTO channels(channel_key,name,normalized_name,group_title,category,tvg_id,logo,raw_name,created_at,updated_at)
                        VALUES(?,?,?,?,?,?,?,?,?,?) ON CONFLICT(channel_key) DO UPDATE SET
                        name=CASE WHEN channels.name='' OR (excluded.name!=excluded.raw_name AND channels.name=channels.raw_name)
                                  THEN excluded.name ELSE channels.name END,
                        normalized_name=excluded.normalized_name,group_title=excluded.group_title,category=excluded.category,
                        tvg_id=CASE WHEN channels.tvg_id='' THEN excluded.tvg_id ELSE channels.tvg_id END,
                        logo=CASE WHEN channels.logo='' THEN excluded.logo ELSE channels.logo END,
                        raw_name=CASE WHEN channels.raw_name='' THEN excluded.raw_name ELSE channels.raw_name END,
                        updated_at=excluded.updated_at""",
                     (normalized, info["display"], normalized, entry.get("group", ""), category,
                      entry.get("tvg_id", ""), entry.get("logo", ""), info["raw"], stamp, stamp))
        channel_id = conn.execute("SELECT id FROM channels WHERE channel_key=?", (normalized,)).fetchone()[0]
        parsed = urllib.parse.urlsplit(url.split("|")[0])
        protocol = "hls" if parsed.path.lower().endswith(".m3u8") else ("rtsp" if parsed.scheme == "rtsp" else "http")
        # 画质/地区/ISP/标记都是线路属性：只进字段，不进频道名，也不改变频道身份。
        quality, quality_rank = info["quality"], info["quality_rank"]
        # 优先级只编码"来源 > 频道类别"；画质与源内顺序作为次级排序键，
        # 因此画质只是属性优先级，不会盖过来源可靠性。
        priority = priority_base * 1000000 + {"央视": 0, "卫视": 1, "港澳台": 2, "地方台": 3, "其他": 4}[category] * 10000
        url_key = parsed.scheme + "://" + parsed.netloc.lower() + parsed.path
        conn.execute("""INSERT INTO live_streams(channel_id,live_source_id,source_id,url,url_key,priority,line_order,protocol,
                        content_target,resolution,quality,quality_rank,region,isp,flags_json,raw_name,created_at,updated_at)
                        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(live_source_id,url) DO UPDATE SET channel_id=excluded.channel_id,
                        source_id=excluded.source_id,url_key=excluded.url_key,priority=excluded.priority,line_order=excluded.line_order,
                        protocol=excluded.protocol,content_target=excluded.content_target,resolution=excluded.resolution,
                        quality=excluded.quality,quality_rank=excluded.quality_rank,region=excluded.region,isp=excluded.isp,
                        flags_json=excluded.flags_json,raw_name=excluded.raw_name,
                        status=CASE WHEN live_streams.status='retired' THEN 'unknown' ELSE live_streams.status END,
                        validity=CASE WHEN live_streams.status='retired' THEN 'unknown' ELSE live_streams.validity END,updated_at=excluded.updated_at""",
                     (channel_id, live_source_id, source_id, url, url_key, priority, order, protocol, parsed.netloc,
                      quality, quality, quality_rank, info["region"], info["isp"], jdump(info["flags"]), info["raw"], stamp, stamp))
        seen_urls.add(url)
        count += 1
    # 清单中已消失的线路不删除，保留 checks 历史，但退出有效源与后续检测。
    for old in conn.execute("SELECT id,url FROM live_streams WHERE live_source_id=? AND status!='retired'", (live_source_id,)).fetchall():
        if old["url"] not in seen_urls:
            conn.execute("UPDATE live_streams SET status='retired',validity='invalid',updated_at=? WHERE id=?",
                         (now(), old["id"]))
    return count


def normalize_live_attributes(conn):
    """清洗历史数据：把画质/地区/ISP/标记从频道名搬进线路属性字段，并合并同身份频道。

    幂等：重复执行结果一致。合并只改 channel_id 指向，不删线路、不动 checks 历史。
    """
    stamp = now()
    channels = conn.execute("SELECT * FROM channels ORDER BY id").fetchall()
    # 锚点只取"本身不含属性"的名字，避免把 CCTV-4K 之类并进光秃秃的 CCTV。
    anchor_keys = set()
    for row in channels:
        info = parse_channel_name(row["raw_name"] or row["name"])
        if not info["stripped"] and info["key"]:
            anchor_keys.add(info["key"])

    resolved, target_of = {}, {}
    for row in channels:
        raw = row["raw_name"] or row["name"]
        info = resolve_channel_name(raw, anchor_keys)
        resolved[row["id"]] = info
        target_of[row["id"]] = info["key"]

    # 1) 先按线路自己的原始名回填属性，避免合并后画质信息被主频道覆盖。
    attributed = 0
    for row in conn.execute("SELECT id,channel_id,raw_name FROM live_streams").fetchall():
        raw = row["raw_name"] or ""
        if not raw:
            channel = conn.execute("SELECT raw_name,name FROM channels WHERE id=?", (row["channel_id"],)).fetchone()
            raw = (channel["raw_name"] or channel["name"]) if channel else ""
        info = parse_channel_name(raw)
        conn.execute("""UPDATE live_streams SET raw_name=?,quality=?,quality_rank=?,region=?,isp=?,flags_json=?,
                        resolution=?,updated_at=? WHERE id=?""",
                     (raw, info["quality"], info["quality_rank"], info["region"], info["isp"],
                      jdump(info["flags"]), info["quality"], stamp, row["id"]))
        attributed += 1

    # 2) 合并同身份频道：保留线路最多的作为主记录，其余线路改挂后删除冗余频道行。
    groups = collections.defaultdict(list)
    for channel_id, key in target_of.items():
        groups[key].append(channel_id)
    merged = 0
    for key, ids in groups.items():
        if len(ids) < 2:
            continue
        counts = {cid: conn.execute("SELECT COUNT(*) FROM live_streams WHERE channel_id=?", (cid,)).fetchone()[0] for cid in ids}
        keep = max(ids, key=lambda cid: (counts[cid], -cid))
        for cid in ids:
            if cid == keep:
                continue
            conn.execute("UPDATE live_streams SET channel_id=?,updated_at=? WHERE channel_id=?", (keep, stamp, cid))
            conn.execute("""UPDATE channels SET
                            tvg_id=CASE WHEN tvg_id='' THEN (SELECT tvg_id FROM channels WHERE id=?) ELSE tvg_id END,
                            logo=CASE WHEN logo='' THEN (SELECT logo FROM channels WHERE id=?) ELSE logo END WHERE id=?""",
                         (cid, cid, keep))
            conn.execute("DELETE FROM channels WHERE id=?", (cid,))
            merged += 1

    # 3) 回填频道名（去掉属性后的干净名）与分类。
    renamed = 0
    for channel_id, info in resolved.items():
        row = conn.execute("SELECT name,raw_name,group_title,channel_key FROM channels WHERE id=?", (channel_id,)).fetchone()
        if not row:
            continue
        raw = row["raw_name"] or row["name"]
        if row["name"] != info["display"] or row["raw_name"] != raw or row["channel_key"] != info["key"]:
            conn.execute("UPDATE channels SET name=?,normalized_name=?,channel_key=?,raw_name=?,category=?,updated_at=? WHERE id=?",
                         (info["display"], info["key"], info["key"], raw,
                          channel_category(info["display"], row["group_title"]), stamp, channel_id))
            renamed += 1

    # 4) resolution 只保留标准画质值，历史哨兵值（如"未知"）一律清空。
    cleaned = conn.execute("""UPDATE live_streams SET resolution='' WHERE resolution NOT IN
                              ('','8K','4K','蓝光','1080P','HD','720P','960P','576P','SD')""").rowcount
    return {"channels_before": len(channels),
            "channels_after": conn.execute("SELECT COUNT(*) FROM channels").fetchone()[0],
            "streams_attributed": attributed, "merged_channels": merged,
            "renamed_channels": renamed, "cleaned_resolution": cleaned}


def normalize_lib_url(url):
    text = str(url or "").split("?")[0].replace("https://", "").replace("http://", "").strip("/")
    text = re.sub(r"^www\.", "", text)
    text = text.replace("/api.php/", "/").replace("/api/", "/")
    return text


def import_joetv(conn, catalog_path, live_path):
    if not os.path.exists(catalog_path):
        return 0
    catalog = load_json(catalog_path)
    live = load_json(live_path) if os.path.exists(live_path) else {}
    libs = live.get("libs", {})
    lib_by_url = {}
    for rec in libs.values():
        for url in [rec.get("api")] + list(rec.get("urls") or []):
            if url:
                lib_by_url[normalize_lib_url(url)] = rec
    sid = upsert_source(conn, "joetv", "JoeTV 聚合上游", "joetv", priority=1, reliability=0.9)
    stamp = now()
    for src in catalog.get("sources", []):
        key = "joetv_" + src["id"]
        live_rec = lib_by_url.get(normalize_lib_url(src.get("api")), {})
        validity = "valid" if live_rec.get("ok") else ("degraded" if live_rec.get("classes") else "invalid")
        samples = []
        for rec in (live_rec.get("search") or {}).values():
            samples.extend(rec.get("sample") or [])
        config = {"key": key, "name": src.get("name"), "api": src.get("api"), "type": 1,
                  "searchable": int(src.get("searchable", False)), "categories": list((src.get("categories") or {}).keys())}
        conn.execute("""INSERT INTO vod_sites(source_id,site_key,name,api,site_type,searchable,categories_json,config_json,
                        library_key,content_target,content_summary,sample_titles_json,origin,status,validity,verification_scope,
                        last_checked_at,last_success_at,check_count,success_count,consecutive_successes,response_ms,evidence_json,created_at,updated_at)
                        VALUES(?,?,?,?,1,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                        ON CONFLICT(site_key) DO UPDATE SET name=excluded.name,api=excluded.api,searchable=excluded.searchable,
                        categories_json=excluded.categories_json,config_json=excluded.config_json,content_summary=excluded.content_summary,
                        sample_titles_json=excluded.sample_titles_json,status=excluded.status,validity=excluded.validity,
                        last_checked_at=excluded.last_checked_at,last_success_at=excluded.last_success_at,response_ms=excluded.response_ms,
                        evidence_json=excluded.evidence_json,updated_at=excluded.updated_at""",
                     (sid, key, src.get("name") or key, src.get("api") or "", int(src.get("searchable", False)),
                      jdump(config.get("categories")), jdump(config), src.get("cluster") or B.lib_of(config),
                      urllib.parse.urlsplit(src.get("api") or "").netloc,
                      "可搜；浏览 %s；播放 %s" % (src.get("browse_total", 0), src.get("play_verdict", "unknown")),
                      jdump(samples[:20]), "joetv", "active" if validity == "valid" else "degraded", validity, "joetv_live",
                      parse_ts(live_rec.get("ts") or live.get("ts")), parse_ts(live_rec.get("ts") or live.get("ts")) if validity == "valid" else None,
                      1, int(validity == "valid"), int(validity == "valid"), src.get("latency_ms"), jdump(live_rec), stamp, stamp))
        entity_id = conn.execute("SELECT id FROM vod_sites WHERE site_key=?", (key,)).fetchone()[0]
        joetv_rec = dict(live_rec)
        joetv_rec["tested_at"] = live_rec.get("ts") or live.get("ts")
        add_check(conn, "vod_site", entity_id, "joetv_live", "ok" if live_rec.get("ok") else "fail", validity,
                  joetv_rec, live_rec.get("latency_ms"), checked_at=parse_ts(joetv_rec["tested_at"]), samples=samples[:20],
                  run_key=snapshot_run_key("vod_site", entity_id, "joetv_live", joetv_rec))
    return len(catalog.get("sources", []))


def add_vod(conn, source_key, source_name, site_key, name, api, priority=100, jar="", ext="", site_type=1, notes=""):
    source_id = upsert_source(conn, source_key, source_name or source_key, "vod", priority=priority, notes=notes)
    config = {"key": site_key, "name": name, "api": api, "type": site_type, "searchable": 1}
    if jar:
        config["jar"] = jar
    if ext:
        config["ext"] = ext
    parsed = urllib.parse.urlsplit(api)
    stamp = now()
    conn.execute("""INSERT INTO vod_sites(source_id,site_key,name,api,ext,jar,site_type,config_json,library_key,
                    fingerprint,content_target,content_path,origin,created_at,updated_at)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?,?,'manual',?,?)
                    ON CONFLICT(site_key) DO UPDATE SET source_id=excluded.source_id,name=excluded.name,api=excluded.api,
                    ext=excluded.ext,jar=excluded.jar,site_type=excluded.site_type,config_json=excluded.config_json,
                    library_key=excluded.library_key,fingerprint=excluded.fingerprint,content_target=excluded.content_target,
                    content_path=excluded.content_path,updated_at=excluded.updated_at""",
                 (source_id, site_key, name, api, ext, jar, site_type, jdump(config), B.lib_of(config),
                  B.fingerprint(config), parsed.netloc, parsed.path, stamp, stamp))
    conn.commit()
    return conn.execute("SELECT id FROM vod_sites WHERE site_key=?", (site_key,)).fetchone()[0]


def add_live_source(conn, source_key, name, url, priority=100, notes=""):
    source_id = upsert_source(conn, source_key, name, "live", url, priority, notes=notes)
    live_id = upsert_live_source(conn, source_id, source_key, name, url)
    try:
        entries = parse_m3u(fetch_text(url), name)
        count = upsert_streams(conn, live_id, source_id, entries, priority)
        conn.execute("UPDATE live_sources SET channel_count=?,status='active',validity='valid',last_checked_at=? WHERE id=?",
                     (count, now(), live_id))
    except Exception as exc:
        conn.execute("UPDATE live_sources SET status='degraded',validity='unknown',last_checked_at=?,evidence_json=? WHERE id=?",
                     (now(), jdump({"error": str(exc)[:300]}), live_id))
        count = 0
    conn.commit()
    return live_id, count


def probe_stream(row, timeout=5):
    url = row["url"].split("|")[0]
    started = time.time()
    status, evidence = None, {}
    try:
        req = urllib.request.Request(url, headers={"User-Agent": B.UA, "Range": "bytes=0-4095", "Accept": "*/*"})
        with OPENER.open(req, timeout=timeout) as response:
            status = response.status
            content_type = response.headers.get_content_type() or ""
            head = response.read(4096)
        ms = int((time.time() - started) * 1000)
        low = head.lstrip().lower()
        hls = b"#extm3u" in low[:256]
        ts = len(head) >= 188 and head[0] == 0x47
        fmp4 = b"ftyp" in head[:32]
        binary = head and not (content_type.startswith(("text/", "audio/")) or low.startswith((b"<!doctype", b"<html", b"<?xml", b"{", b"[")))
        valid = bool(status in (200, 206) and (hls or ts or fmp4 or binary))
        return valid, status, ms, {"content_type": content_type, "hls": hls, "ts": ts, "fmp4": fmp4, "bytes": len(head)}
    except urllib.error.HTTPError as exc:
        return False, exc.code, int((time.time() - started) * 1000), {"error": "HTTP %s" % exc.code}
    except Exception as exc:
        return False, None, int((time.time() - started) * 1000), {"error": type(exc).__name__ + ": " + str(exc)[:200]}


def update_live_result(conn, stream_id, valid, status, ms, evidence):
    stamp = now()
    row = conn.execute("SELECT * FROM live_streams WHERE id=?", (stream_id,)).fetchone()
    success_streak = int(row["consecutive_successes"]) + 1 if valid else 0
    fail_streak = int(row["consecutive_failures"]) + 1 if not valid else 0
    validity = "valid" if valid else ("invalid" if fail_streak >= 2 else "degraded")
    conn.execute("""UPDATE live_streams SET validity=?,status=?,last_checked_at=?,last_success_at=CASE WHEN ? THEN ? ELSE last_success_at END,
                    check_count=check_count+1,success_count=success_count+?,fail_count=fail_count+?,consecutive_successes=?,
                    consecutive_failures=?,response_ms=?,http_status=?,evidence_json=?,updated_at=? WHERE id=?""",
                 (validity, "active" if valid else "degraded", stamp, valid, stamp, int(valid), int(not valid),
                  success_streak, fail_streak, ms, status, jdump(evidence), stamp, stream_id))
    add_check(conn, "live_stream", stream_id, "http_media", "ok" if valid else "fail", validity, evidence, ms, status, stamp)


def probe_live(conn, limit=0, jobs=64, per_channel=3, timeout=5, fresh_only=True):
    where = "ls.status!='retired'"
    if fresh_only:
        where += " AND (last_checked_at IS NULL OR last_checked_at < datetime('now','+8 hours','-1 day'))"
    rows = conn.execute("""SELECT ls.* FROM live_streams ls JOIN channels c ON c.id=ls.channel_id
                           JOIN sources s ON s.id=ls.source_id
                           WHERE """ + where + " AND s.enabled=1 ORDER BY c.category,c.name,ls.priority,ls.quality_rank DESC,ls.line_order").fetchall()
    by_channel = collections.OrderedDict()
    for row in rows:
        by_channel.setdefault(row["channel_id"], []).append(row)
    selected = []
    for items in by_channel.values():
        chosen = items[:per_channel]
        seen_sources = {row["source_id"] for row in chosen}
        # 除优先线路外，再抽最多两个其他来源，避免首选源失效后没有备用证据。
        for row in items[per_channel:]:
            if row["source_id"] not in seen_sources:
                chosen.append(row)
                seen_sources.add(row["source_id"])
                if len(seen_sources) >= 3:
                    break
        selected.extend(chosen)
    if limit:
        selected = selected[:limit]
    print("待检测直播线路：%d 条，覆盖 %d 个频道" % (len(selected), len({r["channel_id"] for r in selected})), flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = {pool.submit(probe_stream, row, timeout): row for row in selected}
        for index, future in enumerate(concurrent.futures.as_completed(futures), 1):
            row = futures[future]
            valid, status, ms, evidence = future.result()
            update_live_result(conn, row["id"], valid, status, ms, evidence)
            if index % 100 == 0:
                conn.commit()
                print("直播检测进度 %d/%d" % (index, len(selected)), flush=True)
    conn.commit()
    return len(selected)


def vod_validity(site, ph, rh):
    p, r = ph.get(site["key"], {}), rh.get(site["key"], {})
    if p.get("verdict") in ("ok", "direct"):
        return "valid", "playback"
    if r.get("level") == "ok":
        return "valid", "rule_reachable"
    if p.get("verdict") in ("ok_secondary", "unsupported_codec", "xml_endpoint"):
        return "degraded", "playback"
    if r.get("level") == "weak":
        return "degraded", "rule_reachable"
    if r.get("level") == "dead" and int(r.get("dead_streak") or 1) >= 2:
        return "invalid", "rule_reachable"
    if p.get("verdict") in ("bad_playlist", "direct_invalid", "share_page", "bad_url", "live_format", "dns_dead"):
        return "invalid", "playback"
    if p:
        return "unknown", "playback"
    return "unknown", ""


def probe_vod(conn, limit=0, jobs=16, fresh_only=True):
    where = "WHERE source_id IN (SELECT id FROM sources WHERE source_type='vod')"
    if fresh_only:
        where += " AND (last_checked_at IS NULL OR last_checked_at < datetime('now','+8 hours','-1 day'))"
    rows = conn.execute("SELECT * FROM vod_sites " + where + " ORDER BY is_lite DESC,id LIMIT ?", (limit or -1,)).fetchall()
    print("待检测点播源：%d" % len(rows), flush=True)
    counts = collections.Counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = {}
        for row in rows:
            site = json.loads(row["config_json"])
            kind = probe_rules.kind_of(site)
            future = pool.submit(probe_rules.probe if kind != "cms" else probe_play.probe, site)
            futures[future] = (row, kind)
        for index, future in enumerate(concurrent.futures.as_completed(futures), 1):
            row, kind = futures[future]
            result = future.result()
            stamp = now()
            old = conn.execute("SELECT consecutive_successes,consecutive_failures FROM vod_sites WHERE id=?", (row["id"],)).fetchone()
            if kind == "cms":
                verdict = result.get("verdict", "unknown")
                valid = verdict in ("ok", "direct")
                ff = int(old["consecutive_failures"]) + 1 if verdict in ("bad_playlist", "direct_invalid", "dead_link", "bad_segment") else 0
                result["bad_streak"] = ff
                validity = "valid" if valid else ("degraded" if verdict in ("ok_secondary", "unsupported_codec", "xml_endpoint") or ff == 1 else ("invalid" if ff >= 2 else "unknown"))
                check_type, scope = "play", "playback"
            else:
                verdict = result.get("level", "unverifiable")
                valid = verdict == "ok"
                ff = int(old["consecutive_failures"]) + 1 if verdict == "dead" else 0
                result["dead_streak"] = ff
                validity = "valid" if valid else ("degraded" if verdict == "weak" or ff == 1 else ("invalid" if ff >= 2 else "unknown"))
                check_type, scope = "rule", "rule_reachable"
            ss = int(old["consecutive_successes"]) + 1 if valid else 0
            conn.execute("""UPDATE vod_sites SET status=?,validity=?,verification_scope=?,last_checked_at=?,
                            last_success_at=CASE WHEN ? THEN ? ELSE last_success_at END,check_count=check_count+1,
                            success_count=success_count+?,fail_count=fail_count+?,consecutive_successes=?,
                            consecutive_failures=?,response_ms=?,evidence_json=?,updated_at=? WHERE id=?""",
                         ("active" if valid else "degraded", validity, scope, stamp, valid, stamp, int(valid), int(not valid), ss, ff,
                          result.get("ms") or result.get("home_ms"), jdump(result), stamp, row["id"]))
            add_check(conn, "vod_site", row["id"], check_type, verdict, validity, result,
                      result.get("ms") or result.get("home_ms"), checked_at=stamp)
            counts[verdict] += 1
            if index % 50 == 0:
                conn.commit()
                print("点播检测进度 %d/%d" % (index, len(rows)), flush=True)
    conn.commit()
    print("点播检测结果：%s" % dict(counts))
    return len(rows)


def export_vod(conn, output, lite_only=False, valid_only=True, max_age_hours=36):
    where = "WHERE s.source_type IN ('vod','joetv') AND s.enabled=1"
    if lite_only:
        where += " AND is_lite=1"
    if valid_only:
        where += " AND validity='valid' AND last_success_at >= datetime('now','+8 hours','-%d hours')" % max_age_hours
    rows = conn.execute("""SELECT v.*,s.priority,s.reliability,s.source_key FROM vod_sites v JOIN sources s ON s.id=v.source_id """
                        + where + " ORDER BY s.priority,v.consecutive_successes DESC,v.response_ms ASC,v.id").fetchall()
    if not rows:
        raise SystemExit("没有符合条件的有效点播源")
    sites, seen_libraries = [], set()
    for row in rows:
        library = row["library_key"]
        if library and library in seen_libraries:
            continue
        if library:
            seen_libraries.add(library)
        site = json.loads(row["config_json"])
        site["key"] = row["site_key"]
        site["name"] = row["name"]
        sites.append(site)
    base_path = os.path.join(TVBOX, "api", "lite.json")
    base = load_json(base_path) if os.path.exists(base_path) else {}
    out = {k: v for k, v in base.items() if k != "sites"}
    out["sites"] = sites
    out["x-db-generated"] = {"generated_at": now(), "validity": "valid", "max_age_hours": max_age_hours,
                             "dedup": "library_key", "source": "source_catalog.sqlite3", "count": len(sites)}
    os.makedirs(os.path.dirname(output), exist_ok=True)
    with open(output, "w", encoding="utf-8") as handle:
        json.dump(out, handle, ensure_ascii=False, separators=(",", ":"))
    return len(sites)


def export_live(conn, output, per_channel=2, max_age_hours=72):
    sql = """SELECT ls.*,c.name,c.normalized_name,c.group_title,c.category,c.tvg_id,c.logo,s.priority source_priority
             FROM live_streams ls JOIN channels c ON c.id=ls.channel_id JOIN sources s ON s.id=ls.source_id
             WHERE ls.validity='valid' AND s.enabled=1 AND ls.last_checked_at >= datetime('now','+8 hours','-%d hours')
             ORDER BY c.category,c.name,s.priority,ls.priority,ls.quality_rank DESC,ls.line_order,ls.response_ms,ls.id""" % max_age_hours
    rows = conn.execute(sql).fetchall()
    grouped = collections.OrderedDict()
    for row in rows:
        grouped.setdefault(row["channel_id"], []).append(row)
    lines = ['#EXTM3U x-tvg-url="https://worker-9dd4.onrender.com/guide.xml.gz"',
             '# Generated: ' + now(),
             '# Source: source_catalog.sqlite3; validity=valid; max_age_hours=%d; per_channel=%d' % (max_age_hours, per_channel)]
    selected = 0
    seen_urls = set()
    for items in grouped.values():
        chosen = []
        # 首选 + 异源备用；异源不足时再用同源高速线路补足。
        for pass_mode in (1, 0):
            for row in items:
                if len(chosen) >= per_channel:
                    break
                if row["url"] in seen_urls or any(row["url"] == item["url"] for item in chosen):
                    continue
                if pass_mode and chosen and row["source_id"] == chosen[0]["source_id"]:
                    continue
                chosen.append(row)
                seen_urls.add(row["url"])
        for row in chosen:
            escape = lambda value: str(value or "").replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")
            # 频道名保持干净；画质/地区/ISP 作为独立属性输出，不拼回名字。
            extra = ""
            if row["quality"]:
                extra += ' tvg-rec="%s"' % escape(row["quality"])
            attrs = 'tvg-id="%s" tvg-name="%s" group-title="%s"%s' % (
                escape(row["tvg_id"]), escape(row["name"]), escape(row["group_title"] or row["category"]), extra)
            lines.append('#EXTINF:-1 %s,%s' % (attrs, row["name"]))
            lines.append(row["url"])
            selected += 1
    os.makedirs(os.path.dirname(output), exist_ok=True)
    with open(output, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")
    return selected, len(grouped)


def stats(conn):
    result = {}
    result["vod_total"] = conn.execute("SELECT COUNT(*) FROM vod_sites").fetchone()[0]
    result["vod_validity"] = dict(conn.execute("SELECT validity,COUNT(*) FROM vod_sites GROUP BY validity").fetchall())
    result["live_sources"] = conn.execute("SELECT COUNT(*) FROM live_sources").fetchone()[0]
    result["channels"] = conn.execute("SELECT COUNT(*) FROM channels").fetchone()[0]
    result["live_streams"] = conn.execute("SELECT COUNT(*) FROM live_streams").fetchone()[0]
    result["live_validity"] = dict(conn.execute("SELECT validity,COUNT(*) FROM live_streams GROUP BY validity").fetchall())
    result["vod_fresh_valid_36h"] = conn.execute("SELECT COUNT(*) FROM v_vod_catalog WHERE enabled=1 AND validity='valid' AND fresh_36h=1").fetchone()[0]
    result["live_fresh_valid_72h"] = conn.execute("SELECT COUNT(*) FROM v_live_catalog WHERE enabled=1 AND validity='valid' AND fresh_72h=1").fetchone()[0]
    result["channels_with_valid_stream"] = conn.execute("SELECT COUNT(DISTINCT channel_id) FROM v_live_catalog WHERE enabled=1 AND validity='valid' AND fresh_72h=1").fetchone()[0]
    result["last_live_check"] = conn.execute("SELECT MAX(last_checked_at) FROM live_streams").fetchone()[0]
    result["checks"] = conn.execute("SELECT COUNT(*) FROM checks").fetchone()[0]
    result["update_log"] = conn.execute("SELECT COUNT(*) FROM update_log").fetchone()[0]
    result["last_update"] = conn.execute("SELECT MAX(ts) FROM update_log").fetchone()[0]
    result["db_bytes"] = os.path.getsize(conn.execute("PRAGMA database_list").fetchone()[2])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init")
    imp = sub.add_parser("import-all")
    imp.add_argument("--no-expand-live", action="store_true")
    sub.add_parser("stats")
    nl = sub.add_parser("normalize-live", help="把画质/ISP/标记从频道名搬进属性字段并合并同身份频道")
    nl.add_argument("--dry-run", action="store_true", help="只统计不落库")
    av = sub.add_parser("add-vod")
    av.add_argument("--source-key", required=True)
    av.add_argument("--source-name", default="")
    av.add_argument("--site-key", required=True)
    av.add_argument("--name", required=True)
    av.add_argument("--api", required=True)
    av.add_argument("--priority", type=int, default=100)
    av.add_argument("--jar", default="")
    av.add_argument("--ext", default="")
    av.add_argument("--type", type=int, default=1)
    av.add_argument("--notes", default="")
    al = sub.add_parser("add-live-source")
    al.add_argument("--source-key", required=True)
    al.add_argument("--name", required=True)
    al.add_argument("--url", required=True)
    al.add_argument("--priority", type=int, default=100)
    al.add_argument("--notes", default="")
    lst = sub.add_parser("list")
    lst.add_argument("--kind", choices=["vod", "live"], default="vod")
    lst.add_argument("--validity", default="")
    lst.add_argument("--limit", type=int, default=20)
    cand = sub.add_parser("candidates")
    cand.add_argument("--kind", choices=["vod", "live"], default="vod")
    cand.add_argument("--output", default="")
    cand.add_argument("--all", action="store_true")
    pv = sub.add_parser("probe-vod")
    pv.add_argument("--limit", type=int, default=0)
    pv.add_argument("--jobs", type=int, default=16)
    pv.add_argument("--force", action="store_true")
    pl = sub.add_parser("probe-live")
    pl.add_argument("--limit", type=int, default=0)
    pl.add_argument("--jobs", type=int, default=64)
    pl.add_argument("--per-channel", type=int, default=3)
    pl.add_argument("--timeout", type=int, default=5)
    pl.add_argument("--force", action="store_true")
    ev = sub.add_parser("export-vod")
    ev.add_argument("--output", default=os.path.join(TVBOX, "data", "exports", "vod-valid.json"))
    ev.add_argument("--lite", action="store_true")
    ev.add_argument("--max-age-hours", type=int, default=36)
    el = sub.add_parser("export-live")
    el.add_argument("--output", default=os.path.join(TVBOX, "data", "exports", "live-valid.m3u"))
    el.add_argument("--per-channel", type=int, default=2)
    ea = sub.add_parser("export-all")
    ea.add_argument("--output-dir", default=os.path.join(TVBOX, "data", "exports"))
    ea.add_argument("--per-channel", type=int, default=2)
    hi = sub.add_parser("history", help="查看 update_log 里的最近更新记录")
    hi.add_argument("--limit", type=int, default=20)
    args = parser.parse_args()
    conn = connect()
    if args.command == "init":
        print(json.dumps(stats(conn), ensure_ascii=False, indent=2))
    elif args.command == "import-all":
        # 同步静态快照并保留人工新增、检测历史与更新的 DB 实测结论。
        before_vod, before_live = snapshot_vod(conn), snapshot_live(conn)
        n = import_vod(conn, os.path.join(TVBOX, "api/all.json"), os.path.join(TVBOX, "api/lite.json"),
                       os.path.join(TVBOX, "play_health.json"), os.path.join(TVBOX, "rule_health.json"),
                       os.path.join(TVBOX, "search_quality.json"), os.path.join(TVBOX, "sources.json"))
        j = import_joetv(conn, os.path.join(TVBOX, "joetv/data/catalog.json"), os.path.join(TVBOX, "joetv/data/live.json"))
        import_live(conn, os.path.join(REPO, "iptv_filtered.m3u"), os.path.join(TVBOX, "api/all.json"), not args.no_expand_live)
        after_vod, after_live = snapshot_vod(conn), snapshot_live(conn)
        added = sorted(k for k in after_vod if k not in before_vod)
        removed = sorted(k for k in before_vod if k not in after_vod)
        changed = sorted(k for k in after_vod if k in before_vod and after_vod[k] != before_vod[k])
        log_update(conn, "import-all", "sync", "vod", "",
                   "点播 %d（新增 %d / 变更 %d / 未动 %d），JoeTV %d；直播线路 %d→%d，频道 %d→%d"
                   % (len(after_vod), len(added), len(changed), len(after_vod) - len(added) - len(changed), j,
                      before_live["streams"], after_live["streams"], before_live["channels"], after_live["channels"]),
                   added=added, changed=changed, removed=removed,
                   live_before=before_live, live_after=after_live, joetv=j, all_sites=n)
        conn.commit()
        print("导入点播 %d，JoeTV %d" % (n, j))
        print(json.dumps(stats(conn), ensure_ascii=False, indent=2))
    elif args.command == "stats":
        print(json.dumps(stats(conn), ensure_ascii=False, indent=2))
    elif args.command == "normalize-live":
        result = normalize_live_attributes(conn)
        if args.dry_run:
            conn.rollback()
            print("试运行（未落库）：" + json.dumps(result, ensure_ascii=False, indent=2))
        else:
            log_update(conn, "normalize-live", "normalize", "live_stream", "",
                       "清洗频道名属性" + json.dumps(result, ensure_ascii=False)[:300])
            conn.commit()
            print(json.dumps(result, ensure_ascii=False, indent=2))
    elif args.command == "add-vod":
        entity_id = add_vod(conn, args.source_key, args.source_name, args.site_key, args.name, args.api,
                            args.priority, args.jar, args.ext, args.type, args.notes)
        log_update(conn, "add-vod", "add", "vod_site", args.site_key,
                   "手动新增点播源：%s（%s）" % (args.name, args.api),
                   source_key=args.source_key, name=args.name, api=args.api, priority=args.priority,
                   jar=args.jar, ext=args.ext, site_type=args.type, notes=args.notes)
        conn.commit()
        print("已新增点播源 id=%d；下一步执行 probe-vod 检测" % entity_id)
    elif args.command == "add-live-source":
        live_id, count = add_live_source(conn, args.source_key, args.name, args.url, args.priority, args.notes)
        log_update(conn, "add-live-source", "add", "live_source", args.source_key,
                   "手动新增直播源：%s，展开 %d 条线路" % (args.name, count),
                   name=args.name, url=args.url, priority=args.priority, notes=args.notes, streams=count)
        conn.commit()
        print("已新增直播源 id=%d，展开 %d 条线路；下一步执行 probe-live 检测" % (live_id, count))
    elif args.command == "list":
        if args.kind == "vod":
            rows = conn.execute("SELECT site_key,name,validity,status,last_checked_at,content_target FROM vod_sites WHERE (?='' OR validity=?) ORDER BY id LIMIT ?",
                                (args.validity, args.validity, args.limit)).fetchall()
        else:
            rows = conn.execute("SELECT c.name,ls.url,ls.validity,ls.priority,ls.last_checked_at FROM live_streams ls JOIN channels c ON c.id=ls.channel_id WHERE (?='' OR ls.validity=?) ORDER BY ls.priority LIMIT ?",
                                (args.validity, args.validity, args.limit)).fetchall()
        for row in rows:
            print(jdump(dict(row)))
    elif args.command == "candidates":
        if args.kind == "vod":
            where = "" if args.all else "WHERE (last_checked_at IS NULL OR last_checked_at < datetime('now','+8 hours','-1 day'))"
            rows = conn.execute("SELECT config_json FROM vod_sites " + where + " ORDER BY is_lite DESC,id").fetchall()
            payload = {"sites": [json.loads(row[0]) for row in rows]}
        else:
            where = "" if args.all else "WHERE (last_checked_at IS NULL OR last_checked_at < datetime('now','+8 hours','-1 day'))"
            rows = conn.execute("SELECT url,priority FROM live_streams " + where + " ORDER BY priority").fetchall()
            payload = {"streams": [dict(row) for row in rows]}
        output = args.output or os.path.join(TVBOX, "data", "db_%s_candidates.json" % args.kind)
        os.makedirs(os.path.dirname(output), exist_ok=True)
        with open(output, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
        print("候选已写入 %s（%d 条）" % (output, len(rows)))
    elif args.command == "probe-vod":
        before_checks = conn.execute("SELECT COUNT(*) FROM checks").fetchone()[0]
        n = probe_vod(conn, args.limit, args.jobs, not args.force)
        after_checks = conn.execute("SELECT COUNT(*) FROM checks").fetchone()[0]
        log_update(conn, "probe-vod", "probe", "vod_site", "",
                   "点播检测 %d 站，新增检测记录 %d 条" % (n, after_checks - before_checks),
                   limit=args.limit, jobs=args.jobs, force=bool(args.force), checked=n, checks_added=after_checks - before_checks)
        conn.commit()
    elif args.command == "probe-live":
        before_checks = conn.execute("SELECT COUNT(*) FROM checks").fetchone()[0]
        n = probe_live(conn, args.limit, args.jobs, args.per_channel, timeout=args.timeout, fresh_only=not args.force)
        after_checks = conn.execute("SELECT COUNT(*) FROM checks").fetchone()[0]
        log_update(conn, "probe-live", "probe", "live_stream", "",
                   "直播检测 %d 条线路，新增检测记录 %d 条" % (n, after_checks - before_checks),
                   limit=args.limit, jobs=args.jobs, per_channel=args.per_channel, timeout=args.timeout,
                   force=bool(args.force), checked=n, checks_added=after_checks - before_checks)
        conn.commit()
    elif args.command == "export-vod":
        count = export_vod(conn, args.output, args.lite, max_age_hours=args.max_age_hours)
        log_update(conn, "export-vod", "export", "vod_site", "", "导出 %d 站 → %s" % (count, args.output),
                   output=args.output, lite=bool(args.lite), max_age_hours=args.max_age_hours, count=count)
        conn.commit()
        print("导出有效点播源：%d" % count)
    elif args.command == "export-live":
        streams, channels = export_live(conn, args.output, args.per_channel)
        log_update(conn, "export-live", "export", "live_stream", "",
                   "导出 %d 频道 / %d 线路 → %s" % (channels, streams, args.output),
                   output=args.output, per_channel=args.per_channel, streams=streams, channels=channels)
        conn.commit()
        print("导出直播：%d 个频道 / %d 条优先线路" % (channels, streams))
    elif args.command == "export-all":
        os.makedirs(args.output_dir, exist_ok=True)
        vod = export_vod(conn, os.path.join(args.output_dir, "vod-valid.json"))
        lite = export_vod(conn, os.path.join(args.output_dir, "vod-lite-valid.json"), lite_only=True)
        streams, channels = export_live(conn, os.path.join(args.output_dir, "live-valid.m3u"), args.per_channel)
        log_update(conn, "export-all", "export", "all", "",
                   "导出有效点播 %d、稳定精选 %d、直播 %d 频道 / %d 线路" % (vod, lite, channels, streams),
                   output_dir=args.output_dir, per_channel=args.per_channel, vod=vod, lite=lite, channels=channels, streams=streams)
        conn.commit()
        print("导出完成：有效点播 %d，稳定精选 %d，直播 %d 个频道 / %d 条优先线路" % (vod, lite, channels, streams))
    elif args.command == "history":
        rows = conn.execute("SELECT ts,command,action,target_type,target_key,detail FROM update_log ORDER BY id DESC LIMIT ?",
                            (args.limit,)).fetchall()
        for row in rows:
            print("%s  %-14s %-10s %-10s %s" % (row["ts"], row["command"], row["action"], row["target_key"], row["detail"]))


if __name__ == "__main__":
    main()
