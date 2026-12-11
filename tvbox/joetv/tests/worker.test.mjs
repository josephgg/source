import assert from "node:assert/strict";
import test from "node:test";

import worker, { __test__, handle } from "../src/index.js";
import { CATALOG } from "../data/catalog.js";

const {
  encodeId,
  decodeId,
  sanitizeMediaUrl,
  normalizePlayLines,
  parsePayload,
  normalizeTitle,
  yearOf,
  resolveGroupKey,
  scoreTitle,
} = __test__;

test("资源 ID 可逆且不含 URL 危险字符", () => {
  const routes = [
    { sourceIndex: 0, id: "12345" },
    { sourceIndex: 17, id: "abc/def?x=1" },
  ];
  const id = encodeId(routes);
  assert.match(id, /^K[A-Za-z0-9_-]+$/);
  assert.deepEqual(decodeId(id), routes);
});

test("旧索引资源 ID 保持兼容", () => {
  const legacy = "J" + Buffer.from("0:12345,17:abc%2Fdef%3Fx%3D1").toString("base64url");
  assert.deepEqual(decodeId(legacy), [
    { sourceIndex: 0, id: "12345" },
    { sourceIndex: 17, id: "abc/def?x=1" },
  ]);
});

test("稳定源 key 在目录重排后仍指向原上游", () => {
  assert.ok(CATALOG.sources.length > 1);
  assert.ok(CATALOG.sources[0].key, "构建目录必须包含稳定 source key");
  const original = [...CATALOG.sources];
  const expectedKey = original[0].key;
  const id = encodeId([{ sourceIndex: 0, id: "stable-id" }]);
  try {
    CATALOG.sources.reverse();
    const decoded = decodeId(id);
    assert.equal(decoded.length, 1);
    assert.equal(decoded[0].sourceIndex, original.length - 1);
    assert.equal(CATALOG.sources[decoded[0].sourceIndex].key, expectedKey);
  } finally {
    CATALOG.sources.splice(0, CATALOG.sources.length, ...original);
  }
});

test("网盘页与裸中文地址被剔除", () => {
  assert.equal(
    sanitizeMediaUrl("https://play.hhuus.com/play/x/index.m3u8"),
    "https://play.hhuus.com/play/x/index.m3u8",
  );
  assert.equal(sanitizeMediaUrl("https://example.com/中文/1.m3u8"), "");
  assert.equal(sanitizeMediaUrl("https://pan.baidu.com/s/abc"), "");
  assert.equal(sanitizeMediaUrl("not-a-url"), "");
  assert.equal(
    sanitizeMediaUrl("https://cdn.example.com/a/index.m3u8?token=1"),
    "https://cdn.example.com/a/index.m3u8?token=1",
  );
});

test("备用线路跳过首条伪线路", () => {
  const source = { label: "测试", skip_first_line: true };
  const lines = normalizePlayLines(
    {
      playFrom: "m3u8$$$m3u8",
      playUrl:
        "第1集$https://play.hhuus.com/play/x/index.m3u8#第2集$https://play.hhuus.com/play/x/2.m3u8$$$第1集$https://cdn.example.com/1.m3u8#第2集$https://cdn.example.com/2.m3u8",
    },
    source,
  );
  assert.equal(lines.length, 1);
  assert.equal(lines[0].episodes.length, 2);
  assert.ok(lines[0].episodes.every((x) => x.includes("cdn.example.com")));
});

test("XML CMS 搜索响应可解析", () => {
  const data = parsePayload(`<?xml version="1.0"?><rss><list><video>
    <id>42</id><name><![CDATA[测试影片]]></name><pic>https://x/a.jpg</pic>
    <note>HD</note><dl><dd flag="m3u8"><![CDATA[第1集$https://cdn.example.com/1.m3u8]]></dd></dl>
  </video></list></rss>`);
  assert.equal(data.list.length, 1);
  assert.equal(data.list[0].vod_id, "42");
  assert.equal(data.list[0].vod_name, "测试影片");
  assert.match(data.list[0].vod_play_url, /cdn\.example\.com/);
});

test("标题归一化合并标点但保留季号", () => {
  assert.equal(normalizeTitle(" 庆余年：第二季 "), normalizeTitle("庆余年第二季"));
  assert.notEqual(normalizeTitle("庆余年第二季"), normalizeTitle("庆余年"));
});

test("内容归并区分季号和同名年份", () => {
  const groups = new Map();
  const first = { name: "庆余年", year: "2019" };
  const second = { name: "庆余年第二季", year: "2024" };
  const firstKey = resolveGroupKey(groups, first);
  groups.set(firstKey, first);
  const secondKey = resolveGroupKey(groups, second);
  groups.set(secondKey, second);
  assert.notEqual(firstKey, secondKey, "不同季不能合并");
  assert.equal(resolveGroupKey(groups, { name: "庆余年", year: "2019" }), firstKey);

  const remake = { name: "庆余年", year: "2021" };
  const remakeKey = resolveGroupKey(groups, remake);
  assert.notEqual(remakeKey, firstKey, "同名不同年份不能合并");
  groups.set(remakeKey, remake);
  assert.equal(yearOf({ year: "2024 年" }), "2024");
});

test("缺少年份时只在候选唯一的情况下合并", () => {
  const groups = new Map();
  const unknownKey = resolveGroupKey(groups, { name: "测试剧", year: "" });
  groups.set(unknownKey, { name: "测试剧" });
  const knownKey = resolveGroupKey(groups, { name: "测试剧", year: "2024" });
  assert.ok(groups.has(knownKey), "明确年份到达后接管唯一的无年份分组");
  assert.equal(groups.size, 1);

  groups.set(resolveGroupKey(groups, { name: "测试剧", year: "2020" }), { name: "测试剧" });
  const ambiguous = resolveGroupKey(groups, { name: "测试剧", year: "" });
  assert.notEqual(ambiguous, knownKey, "存在多个年份时不能猜测归属");
});

test("根路径返回状态，未知路径返回 404", async () => {
  const home = await worker.fetch(new Request("https://joetv.example/"), {}, null);
  assert.equal(home.status, 200);
  const body = await home.json();
  assert.equal(body.name, "JoeTV");
  assert.ok(body.sources >= 1);
  assert.ok(body.evidence_at, "健康状态必须暴露上游实测证据时间");
  assert.ok(body.evidence_age_hours >= 0);
  assert.equal(body.detail_budget_ms, 5000);

  const missing = await handle(new Request("https://joetv.example/nope"));
  assert.equal(missing.status, 404);
});

// 真实上游用例依赖外网；CI 里先用 JOETV_SKIP_LIVE=1 跑离线集，再单独跑这一组。
const SKIP_LIVE = process.env.JOETV_SKIP_LIVE === "1";

test("真实上游：分类、搜索、详情和播放地址", { timeout: 60000, skip: SKIP_LIVE }, async () => {
  const base = "https://joetv.example/api.php/provide/vod/";
  const classes = await (await handle(new Request(base + "?ac=list"))).json();
  assert.equal(classes.code, 1);
  assert.ok(classes.class.length >= 3);

  const search = await (await handle(new Request(base + "?ac=videolist&wd=庆余年"))).json();
  assert.equal(search.code, 1);
  assert.ok(search.list.length > 0, "至少一个上游应返回搜索结果");
  const identities = search.list.map((x) => `${normalizeTitle(x.vod_name)}@@${x.vod_year || ""}`);
  assert.equal(identities.length, new Set(identities).size, "同一标题与年份不应重复；不同季/年份可以并存");

  const first = search.list[0];
  assert.ok(first.vod_id.startsWith("K"));
  const detail = await (await handle(new Request(base + "?ac=detail&ids=" + encodeURIComponent(first.vod_id)))).json();
  assert.equal(detail.code, 1);
  assert.ok(detail.list.length === 1);
  assert.ok(detail.list[0].vod_play_url.includes("http"));
  assert.ok(!detail.list[0].vod_play_url.includes("pan.baidu.com"));
});

test("真实上游：电影分类可返回列表", { timeout: 60000, skip: SKIP_LIVE }, async () => {
  const url = "https://joetv.example/api.php/provide/vod/?ac=detail&t=movie&pg=1";
  const data = await (await handle(new Request(url))).json();
  assert.equal(data.code, 1);
  assert.ok(data.list.length > 0, "电影分类至少应有一个上游返回数据");
  assert.ok(data.list.every((x) => String(x.vod_id).startsWith("K")));
});

test("同名搜索：版本条目优先于共享前缀的其他作品", () => {
  const kw = "繁花";
  const exact = scoreTitle({ name: "繁花" }, kw);
  const version = scoreTitle({ name: "繁花 普通话" }, kw);
  const versionB = scoreTitle({ name: "繁花 沪语版" }, kw);
  const shortTail = scoreTitle({ name: "繁花错" }, kw);
  const longTail = scoreTitle({ name: "繁花照春晚" }, kw);
  const longer = scoreTitle({ name: "繁花之东北爱情故事" }, kw);

  assert.equal(exact, 100);
  assert.ok(version > shortTail, "「繁花 普通话」应高于「繁花错」");
  assert.ok(versionB > shortTail, "「繁花 沪语版」应高于「繁花错」");
  assert.ok(shortTail > longTail, "标题越接近原名越靠前");
  assert.ok(longTail > longer);
  // 前缀条目不能被溢出长度惩罚压到「包含匹配」档以下
  assert.ok(longer >= 40, "长标题仍需高于 includes 档");

  // 非前缀命中不受影响
  assert.equal(scoreTitle({ name: "一路繁花" }, kw), 40);
  assert.equal(scoreTitle({ name: "某部无关片" }, kw), 0);
});

test("详情抽检：限流/超时不算坏线路，HTML 播放页才算", async () => {
  const { probeMediaState } = __test__;
  const orig = globalThis.fetch;
  const stub = (body, status = 200, ctype = "text/html") => async () =>
    new Response(body, { status, headers: { "content-type": ctype } });
  try {
    // 403（CDN 限流）与网络异常 → unknown，保留给客户端
    globalThis.fetch = stub("", 403);
    assert.equal(await probeMediaState("https://cdn.example/a/index.m3u8"), "unknown");

    globalThis.fetch = async () => {
      throw new TypeError("network error");
    };
    assert.equal(await probeMediaState("https://cdn.example/b/index.m3u8"), "unknown");

    // 真 HTML 播放器页/网盘页 → bad，必须丢，否则点开黑屏或闪退
    globalThis.fetch = stub("<!DOCTYPE html><html><head></head></html>", 200, "text/html");
    assert.equal(await probeMediaState("https://cdn.example/c/share/abc"), "bad");

    // 正常清单与 TS 流 → ok
    globalThis.fetch = stub("#EXTM3U\n#EXT-X-VERSION:3", 200, "application/vnd.apple.mpegurl");
    assert.equal(await probeMediaState("https://cdn.example/d/index.m3u8"), "ok");

    globalThis.fetch = stub(new Uint8Array([0x47, 0x40, 0x11, 0x10]), 200, "video/mp2t");
    assert.equal(await probeMediaState("https://cdn.example/e/index.ts"), "ok");

    let called = false;
    globalThis.fetch = async () => { called = true; return new Response(""); };
    assert.equal(await probeMediaState("https://cdn.example/f/index.m3u8", 0), "unknown");
    assert.equal(called, false, "整体预算耗尽后不能再发起媒体探测");
  } finally {
    globalThis.fetch = orig;
  }
});

test("冷启动慢详情受整体预算约束", { timeout: 8000 }, async () => {
  const orig = globalThis.fetch;
  globalThis.fetch = async (_url, options) => new Promise((_resolve, reject) => {
    options.signal.addEventListener("abort", () => reject(new DOMException("aborted", "AbortError")));
  });
  try {
    const id = encodeId([{ sourceIndex: 0, id: "slow-detail" }]);
    const started = Date.now();
    const response = await handle(new Request(
      "https://joetv.example/api.php/provide/vod/?ac=detail&ids=" + encodeURIComponent(id),
    ));
    const elapsed = Date.now() - started;
    const data = await response.json();
    assert.equal(data.code, 0);
    assert.ok(elapsed >= 2800 && elapsed < 5500, `详情应及时降级返回，实际 ${elapsed}ms`);
  } finally {
    globalThis.fetch = orig;
  }
});

test("失败的详情不打长缓存，用户重试能拿到新结果", async () => {
  const bad = await handle(new Request("https://joetv.example/api.php/provide/vod/?ac=detail&ids=Jbad"));
  const badData = await bad.json();
  assert.equal(badData.code, 0);
  assert.match(bad.headers.get("cache-control") || "", /no-store/i, "失败详情必须 no-store");

  const ready = await handle(new Request("https://joetv.example/api.php/provide/vod/"));
  assert.equal((await ready.json()).code, 1);
  assert.doesNotMatch(ready.headers.get("cache-control") || "", /no-store/i, "正常结果仍可缓存");
});

test("详情线路：按源质量排序，同一内容库最多占 3 条", () => {
  const { rankRoutes } = __test__;
  const sources = [
    { id: "s1", rank: 1, cluster: "same" },
    { id: "s2", rank: 2, cluster: "same" },
    { id: "s3", rank: 3, cluster: "same" },
    { id: "s4", rank: 4, cluster: "same" },
    { id: "s5", rank: 5, cluster: "other-a" },
    { id: "s6", rank: 6, cluster: "other-b" },
  ];
  const routes = sources.map((s, i) => ({ sourceIndex: i, id: `id-${i}` }));
  // 故意打乱顺序，验证排序按 source.rank 而不是传入顺序
  const picked = rankRoutes([routes[4], routes[0], routes[3], routes[5], routes[1], routes[2]], sources);
  assert.deepEqual(picked.map((r) => r.sourceIndex), [0, 1, 2, 4, 5, 3],
    "同库先给 3 条，再给其他库，最后名额没用满才回填");
  assert.equal(rankRoutes(routes, sources, 3).length, 3, "limit 生效");
});

test("聚合搜索跳过只可浏览的上游", async () => {
  const { CATALOG } = await import("../data/catalog.js");
  const browseOnly = (CATALOG.sources || []).filter((s) => s.no_search);
  if (!browseOnly.length) return;
  const orig = globalThis.fetch;
  const hit = [];
  globalThis.fetch = async (url) => {
    hit.push(String(url));
    return new Response(
      JSON.stringify({ code: 1, pagecount: 1, list: [{ vod_id: "1", vod_name: "繁花" }] }),
      { headers: { "content-type": "application/json" } },
    );
  };
  try {
    const data = await (
      await handle(new Request("https://joetv.example/api.php/provide/vod/?ac=videolist&wd=繁花"))
    ).json();
    assert.equal(data.code, 1);
    for (const site of browseOnly) {
      const api = String(site.api);
      assert.ok(!hit.some((url) => url.startsWith(api)), `不应请求只可浏览的 ${site.label}`);
    }
    assert.deepEqual(data.list.map((x) => x.vod_name), ["繁花"], "同名结果合并为一条");
  } finally {
    globalThis.fetch = orig;
  }
});
