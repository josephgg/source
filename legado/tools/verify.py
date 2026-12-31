#!/usr/bin/env python3
"""legado 产物严格验收：字段类型、地址合法性、去重、分片完整性、精选子集、md5 一致性。

用法：python tools/verify.py
退出码 0 通过，1 失败（并打印前 20 个问题）。
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent.parent  # legado/
API_DIR = HERE / "api"
PART_MAX_BYTES = 20 * 1024 * 1024  # jsDelivr 单文件上限

LEGACY_KEYS = {
    "bookInfoRule", "contentRule", "exploreRule", "searchRule", "tocRule", "key", "tag",
    "chapterContent", "chapterCount", "checkResult", "checkResultDetail", "checkKeyWord",
    "loginJs", "contentType", "enabledSearch",
}
RULE_KEYS = ("ruleSearch", "ruleExplore", "ruleBookInfo", "ruleToc", "ruleContent", "ruleReview")
BOOL_KEYS = ("enabled", "enabledExplore", "enabledCookieJar", "enabledReview", "customButton", "eventListener")
INT_KEYS = ("weight", "customOrder", "bookSourceTimeout", "lastUpdateTime", "respondTime")


def norm_key(rec: dict) -> tuple[str, str]:
    url = re.sub(r"##.*$", "", str(rec.get("bookSourceUrl", "")).strip()).rstrip("/").lower()
    return url, str(rec.get("bookSourceName", "")).strip()


def check_records(data, label: str, problems: list[str], global_seen: set | None = None) -> None:
    if not isinstance(data, list) or not data:
        problems.append(f"{label}: 不是非空数组")
        return
    seen: set[tuple[str, str]] = set()
    for i, rec in enumerate(data):
        tag = f"{label}[{i}]"
        if not isinstance(rec, dict):
            problems.append(f"{tag}: 不是对象")
            continue
        name = rec.get("bookSourceName")
        url = rec.get("bookSourceUrl")
        if not isinstance(name, str) or not name.strip():
            problems.append(f"{tag}: 缺少 bookSourceName")
        if not isinstance(url, str) or not re.match(r"^https?://", url):
            problems.append(f"{tag}: bookSourceUrl 非法 {url!r}")
        else:
            host = urlsplit(url).hostname or ""
            if not host or "." not in host or any(ord(ch) > 127 for ch in host):
                problems.append(f"{tag}: 域名非法 {url!r}")
            if re.search(r"##", url) or re.search(r"#\s", url):
                problems.append(f"{tag}: 地址尾部残留作者标记 {url!r}")
        t = rec.get("bookSourceType", 0)
        if not isinstance(t, int) or isinstance(t, bool) or t not in (0, 1, 2, 3, 4):
            problems.append(f"{tag}: bookSourceType 非法 {t!r}")
        if not isinstance(rec.get("bookSourceGroup"), str):
            problems.append(f"{tag}: bookSourceGroup 非字符串")
        for k in LEGACY_KEYS:
            if k in rec:
                problems.append(f"{tag}: 残留旧字段 {k}")
        for k in RULE_KEYS:
            if k in rec:
                v = rec[k]
                if not isinstance(v, dict):
                    problems.append(f"{tag}: {k} 不是对象")
                else:
                    for rk, rv in v.items():
                        if not isinstance(rv, str):
                            problems.append(f"{tag}: {k}.{rk} 非字符串（{type(rv).__name__}）")
        for k in BOOL_KEYS:
            if k in rec and not isinstance(rec[k], bool):
                problems.append(f"{tag}: {k} 非布尔")
        for k in INT_KEYS:
            if k in rec and (not isinstance(rec[k], int) or isinstance(rec[k], bool)):
                problems.append(f"{tag}: {k} 非整数")
        if "header" in rec and not isinstance(rec["header"], str):
            problems.append(f"{tag}: header 非字符串")
        key = norm_key(rec)
        if key in seen:
            problems.append(f"{tag}: 重复书源 {key[1]} @ {key[0]}")
        seen.add(key)
        if global_seen is not None:
            if key in global_seen:
                problems.append(f"{tag}: 跨分片重复书源 {key[1]} @ {key[0]}")
            global_seen.add(key)


def main() -> int:
    problems: list[str] = []
    lite_path, idx_path = API_DIR / "lite.json", API_DIR / "index.json"
    for p in (lite_path, idx_path, HERE / "report.md"):
        if not p.exists():
            problems.append(f"缺少文件 {p.name}")
    if problems:
        print("\n".join(problems))
        return 1

    index = json.loads(idx_path.read_text(encoding="utf-8"))
    parts_meta = index.get("files", {}).get("all_parts") or []
    if not parts_meta:
        problems.append("index.json 缺少 files.all_parts")

    all_keys: set[tuple[str, str]] = set()
    all_count = 0
    for pm in parts_meta:
        p = HERE / pm["path"]
        if not p.exists():
            problems.append(f"缺少分片 {pm['path']}")
            continue
        raw = p.read_bytes()
        if len(raw) > PART_MAX_BYTES:
            problems.append(f"{pm['name']}: {len(raw) / 1024 / 1024:.1f}MB 超过 20MB 上限")
        if len(raw) != pm.get("bytes"):
            problems.append(f"{pm['name']}: bytes 与 index 不一致")
        md5 = hashlib.md5(raw).hexdigest()
        if md5 != pm.get("md5"):
            problems.append(f"{pm['name']}: md5 与 index 不一致")
        try:
            data = json.loads(raw.decode("utf-8"))
        except Exception as exc:  # noqa: BLE001
            problems.append(f"{pm['name']}: JSON 解析失败 {exc}")
            continue
        if len(data) != pm.get("count"):
            problems.append(f"{pm['name']}: count {len(data)} 与 index {pm.get('count')} 不一致")
        check_records(data, pm["name"], problems, all_keys)
        all_count += len(data)

    if all_count != index.get("counts", {}).get("all"):
        problems.append(f"全量合计 {all_count} 与 index counts.all 不一致")

    lite_raw = lite_path.read_bytes()
    lite_data = json.loads(lite_raw.decode("utf-8"))
    lite_md5 = hashlib.md5(lite_raw).hexdigest()
    if index.get("md5", {}).get("lite") != lite_md5:
        problems.append("index.json 的 lite md5 与文件不一致")
    if index.get("counts", {}).get("lite") != len(lite_data):
        problems.append("index.json 的 lite 计数不一致")
    if len(lite_raw) > PART_MAX_BYTES:
        problems.append(f"lite.json {len(lite_raw) / 1024 / 1024:.1f}MB 超过 20MB 上限")
    check_records(lite_data, "lite", problems)

    lite_keys = {norm_key(r) for r in lite_data if isinstance(r, dict)}
    if not lite_keys <= all_keys:
        problems.append(f"lite 有 {len(lite_keys - all_keys)} 条不在全量分片中")
    for i, rec in enumerate(lite_data):
        if "成人" in str(rec.get("bookSourceGroup", "")).split(","):
            problems.append(f"lite[{i}]: 成人源混入精选 {rec.get('bookSourceName')}")
        if not str(rec.get("searchUrl") or "").strip() and not (rec.get("ruleSearch") or {}).get("bookList"):
            problems.append(f"lite[{i}]: 不可搜索的源混入精选 {rec.get('bookSourceName')}")

    if len(lite_data) < 300:
        problems.append(f"lite 仅 {len(lite_data)} 条，低于 300 条下限")
    if all_count < 1000:
        problems.append(f"全量仅 {all_count} 条，低于 1000 条下限")

    if problems:
        print(f"验收失败：{len(problems)} 个问题")
        for p in problems[:20]:
            print("  -", p)
        return 1
    print(f"验收通过：全量 {all_count} 条 / {len(parts_meta)} 个分片，精选 {len(lite_data)} 条；"
          f"md5 all={index['md5']['all'][:12]} lite={lite_md5[:12]}")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
