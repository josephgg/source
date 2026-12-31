# legado 书源模块（阅读 / Legado）

把 GitHub 上多个公开书源仓库聚合成两份可直接导入「阅读（Legado）」的书源文件：
**all.json（全量清洗去重）** 与 **lite.json（精选档）**。与 `tvbox/` 的边界一致：
只做公开配置的抓取、清洗、去重与分级，**不托管任何内容，也不提供 App**。

> 书源规则里可以写 JS / Java，导入前请确认来源可信；不要把账号、支付信息填进书源。

## 订阅地址

```text
# 精选档（推荐，单文件 5MB 左右）：实测源 + 人工精选源，剔除成人源与确认死域名
https://cdn.jsdelivr.net/gh/josephgg/source@main/legado/api/lite.json
```

全量档约 5200 条、单文件 30MB+ 超过 jsDelivr 20MB 上限，按体积切成多个分片（当前 3 个，每个 ≤12MB），**每个分片都要导入一遍**（App 自动合并去重），分片清单与 md5 见 `api/index.json` 的 `files.all_parts`：

```text
https://cdn.jsdelivr.net/gh/josephgg/source@main/legado/api/all-part1.json
https://cdn.jsdelivr.net/gh/josephgg/source@main/legado/api/all-part2.json
https://cdn.jsdelivr.net/gh/josephgg/source@main/legado/api/all-part3.json
```

- raw 直连（不经 CDN）：把上面地址里的 `https://cdn.jsdelivr.net/gh/josephgg/source@main/` 换成 `https://raw.githubusercontent.com/josephgg/source/main/`。
- jsDelivr 的 `@main` 是 branch→commit 解析缓存，最长滞后 12 小时；要立刻生效把 `@main` 换成锁版 commit SHA（`@<sha>`）。
- 导入方式：阅读 App → 我的 → 书源管理 → 右上角 ⋮ → 网络导入 → 粘贴地址。App 会自动合并去重，重复导入不会越导越多。
- 构建元数据（条数、md5、分片、上游状态）见 `api/index.json`；构建摘要见 `report.md`。

## 目录结构

```text
legado/
├── sources.json            唯一配置入口：上游清单、分级、权重、过滤关键词
├── build.py                构建器：抓取→清洗→去重→分级→写 api/、report、releases、SQLite
├── domain_health.json      精选候选域名的探活结果（连续 dead_streak，随 CI 更新入库）
├── api/
│   ├── lite.json           精选书源数组（单文件）
│   ├── all-part1..N.json   全量书源数组分片（每片 ≤12MB，App 逐片导入自动合并去重）
│   └── index.json          构建元数据（计数、md5、分片、上游状态、lite_candidates）
├── data/
│   ├── releases.jsonl      每次产物变化追加一行发布快照（入仓）
│   ├── cache/              上游原始 JSON 缓存（gitignore，供 --offline 重建与失败兜底）
│   └── legado_catalog.sqlite3  长期源库（gitignore，只留本机）
├── tools/
│   ├── probe_domain.py     精选候选域名探活（DNS/根路径）
│   ├── legado_db.py        SQLite 长期库：入库、统计、历史、查询
│   ├── verify.py           产物严格验收
│   └── selftest.py         清洗/去重/分级/入库单元测试
└── report.md               最近一次构建报告
```

## 上游与分级

上游全部写在 `sources.json` 的 `sources[]`，每条含 `id / name / repo / tier / weight / url / fallback / enabled`。改完推送到 `main` 会触发 `.github/workflows/legado-build.yml` 重建；本地也能直接跑。

| 分级 | 含义 | 当前上游 |
| --- | --- | --- |
| `verified` | 上游逐条做过 搜索→目录→正文 全链路实测并周期复验 | tickmao/Novel `full.json` |
| `curated` | 作者长期维护、人工筛选或社区口碑好的小集合 | XIU2/Yuedu、破冰、关耳女频、轻小说（jiwangyihao 10 个文件）、Pixiv/Linpx、番茄聚合（chaogei）、CandyMuj |
| `community` | 大合集/备份仓，数量大、失效与重复比例高，只做清洗去重 | tickmao `full-extended`、liufuyou（YCK/Yiove 清洗版）、aoaostar 全量、大灰狼 `good.json` |

- **精选档 lite = `verified` + `curated`**，再剔除成人源、不可搜索源、以及 `domain_health.json` 里 `dead_streak >= 3` 的域名。
- 同一书源出现在多个上游时，按 `分级 → 权重 → 配置顺序` 取第一条，其余计入去重。
- 新增上游：在 `sources[]` 追加一条（`tier` 决定它是否进精选），本地跑一遍构建看 `report.md` 的保留数即可。上游长期失效把 `enabled` 改 `false`，不要删条目（保留历史对照）。

## 清洗与去重口径（build.py）

1. **地址清洗**：剥离尾部作者标记——`##...`、`# 🎃`、`# yc1101`、`# ♤yc` 这类（含空格 / 非 ASCII / 短代码的 `#` 片段）；保留正常路径与 query。含中文/全角字符的非法主机（作者标记粘连）直接丢弃。
2. **字段清洗**（只删不改，保留所有 Legado 3 字段与未知扩展字段）：
   - `bookSourceType` 归一为 int（0 小说 / 1 听书 / 2 漫画 / 3 文件 / 4 视频，非法值归 0）；
   - `ruleSearch/ruleExplore/ruleBookInfo/ruleToc/ruleContent/ruleReview` 必须是对象，子字段必须是字符串（布尔/数字/对象一律丢弃或转字符串，例如异常的 `ruleExplore` 数组会置 `{}`）；
   - `lastUpdateTime/respondTime/weight/customOrder/bookSourceTimeout` 统一 int，非法则删字段；布尔字段非布尔则删字段；`header` 非字符串则序列化；
   - 清掉阅读 2.x / 其它阅读器 / 校验工具残留字段（`searchRule`、`bookInfoRule`、`contentRule`、`checkResult`、`key`、`tag` 等，见 `build.py` 的 `LEGACY_DROP`）。
3. **可用性门槛**：`searchUrl`/`ruleSearch.bookList`/`ruleSearch.name` 与 `exploreUrl`/`ruleExplore.bookList` 全为空 → 丢弃（搜不了也发现不了）；`bookSourceName` 为空、URL 非法 → 丢弃。
4. **去重**：按「归一化地址（scheme/host 小写、去默认端口、去尾斜杠）+ 名称」的 sha1 指纹去重。同站不同名保留（同一站点挂多个规则是常态）。
5. **分组打标**：`bookSourceGroup` 追加类型标签（`小说/听书/漫画/文件/视频`），成人源再在最前加 `成人`；已存在则不重复追加。这是唯一会修改原字段的地方。
6. **成人口径**：`name / group / host` 命中 `adult_keywords`（成人、18禁、色情、porn、禁漫…）标 `成人`，全量档保留、精选档排除（与 tvbox 的「成人站退出精选」一致）。
7. **规模保护**：全量相对上一轮缩水超过 `min_retain_ratio`（0.8）、或精选缩水超过 30% 时中止不覆盖；确认无误用 `ALLOW_SHRINK=1 python build.py` 强制覆盖。
8. **全量分片**：全量单文件 30MB+ 超过 jsDelivr 20MB 上限、手机导入也吃力，构建时按体积切成 `api/all-part1..N.json`（默认每片 ≤12MB，`sources.json` 的 `build.all_part_max_mb` 可调）；分片数变化会自动清理多余旧分片。

## 域名探活口径（tools/probe_domain.py）

只测**精选候选域名**（`index.json` 的 `lite_candidates`，约 530 个），不测全量几千个主机。

| status | 判据 | 含义 |
| --- | --- | --- |
| `ok` | 根路径 2xx/3xx | 可达 |
| `weak` | 根路径 4xx/5xx | 主机可达但根路径被拦/无首页；**API 型书源根路径常 404，不算死** |
| `dead` | https 与 http 均 DNS 解析失败 | 域名已不存在 |
| `unknown` | 超时 / 连接失败 / TLS 错误 | 网络抖动或墙，不计死 |

- 连续 `dead_streak >= 3` 才在构建时退出精选（约 3 天），`ok`/`weak` 清零；`unknown` 保持原 streak，避免来回横跳。
- 本机 DNS 常被污染、海外 CI 对境内站偏慢，所以只有 DNS 失败判死，且要求连续 3 轮。
- 20 小时内已测过的域名自动跳过（`--max-age 20`），`--force` 全量重测。

## 维护流程

```bash
cd repo-source/legado
python tools/selftest.py
python build.py                                  # 抓取 + 清洗 + 去重 + 分级 + 入库
python tools/probe_domain.py --workers 32 --timeout 6
python build.py --offline                        # 用探活结果重建精选（走缓存，不联网）
python tools/verify.py
python tools/legado_db.py stats
```

- CI（`legado-build.yml`）每天 05:00（北京时间）跑同一套流程并自动提交 `legado/` 产物；`push` 改 `sources.json` 等文件也会触发。
- 本地 `git push` 前先 `git pull --rebase`（CI 每天会提交产物）；产物冲突以最新一次构建为准。
- `build.py` 失败会把 traceback 写进 `legado/last_error.txt`（CI 会把该文件提交回仓库方便排错）。

## SQLite 长期库（tools/legado_db.py）

`data/legado_catalog.sqlite3` 只留本机（已 gitignore），记录跨轮次的历史；`build.py` 每次构建自动同步，也可手动 `python tools/legado_db.py sync` 从 `api/` 产物补齐。

| 表 | 内容 |
| --- | --- |
| `upstreams` | 每个上游仓库的抓取状态、错误、抓到/保留数、最近使用的镜像地址 |
| `book_sources` | 每条书源：指纹、名称、地址、主机、类型、分组、分级、来源上游、成人标记、是否精选、`first_seen_at / last_seen_at / status`；上游消失只标 `retired`，不删除 |
| `domains` | 域名最近探活状态、`dead_streak / ok_streak`、最近检测时间 |
| `checks` | 检查历史：新书源的静态校验（`entity_type=book_source`）与每次探活的域名结果（`entity_type=domain`） |
| `releases` | 每次构建的总量、精选量、md5、新增/移除/变化数 |
| `update_log` | 操作留痕：每次构建/同步的摘要、新增书源名单、退役数 |

常用查询：

```bash
python tools/legado_db.py stats
python tools/legado_db.py upstreams
python tools/legado_db.py history --limit 20
python tools/legado_db.py query --tier curated --lite-only --limit 30
python tools/legado_db.py query --host qidian --include-retired
```

## 已知限制

- **不做真实搜索/正文实测**：规则解析在 Android 端执行（XPath/CSS/JSONPath + JS），服务端只做静态清洗与域名探活；精选档的「实测」来自上游 tickmao/Novel 的复验结论，不是本模块自测。
- **根路径探活有盲区**：站点根路径 200 不代表搜索接口可用，根路径 404 也不代表书源失效；`weak/unknown` 只做记录，不影响精选。
- **JS 规则**：部分书源含 `jsLib` / `loginCheckJs`，导入后在 App 内执行，本模块只做字段类型校验，不执行也不审计脚本内容。
- **全量体积**：约 5200 条里 `exploreUrl`（发现页分类配置）占 58%，是体积主因；已按 12MB 分片，单次全量导入需依次导入 3 个分片。
- **合规**：书源来自第三方公开仓库，版权归各作者；仅供个人学习使用，请支持正版。
