# legado 书源构建报告

- 生成时间：2026-12-31T15:58:58+08:00
- 全量 all.json：**5255** 条（md5 `009741adb5d5ffefe7e8be3b1341a8bc`）
- 精选 lite.json：**593** 条（md5 `f902e1c6b8350b582b2d6c2ffafbfdde`）
- 原始抓取 9596 条，去重 2831 条，清洗丢弃 1510 条，成人标记 10 条
- 精选死域名排除：0 条（探活时间 2026-12-31T15:56:09+08:00）

## 上游状态

| 上游 | 分级 | 状态 | 抓到 | 保留 | 说明 |
| --- | --- | --- | ---: | ---: | --- |
| tickmao/Novel 实测书源 | verified | offline | 397 | 314 | https://github.com/tickmao/Novel |
| XIU2/Yuedu 精品书源 | curated | offline | 22 | 20 | https://github.com/XIU2/Yuedu |
| 破冰书源 | curated | offline | 128 | 126 | https://github.com/PB-pobing/pobing |
| 关耳女频书源 | curated | offline | 86 | 86 | https://yuedu.miaogongzi.net/gx.html |
| 轻小说·哔哩轻小说 | curated | offline | 2 | 2 | https://github.com/jiwangyihao/source-j-legado |
| 轻小说·哔哩轻小说备用 | curated | offline | 2 | 2 | https://github.com/jiwangyihao/source-j-legado |
| 轻小说·ESJ Zone | curated | offline | 1 | 1 | https://github.com/jiwangyihao/source-j-legado |
| 轻小说·Fishhawk | curated | offline | 1 | 1 | https://github.com/jiwangyihao/source-j-legado |
| 轻小说·FQWeb | curated | offline | 1 | 0 | https://github.com/jiwangyihao/source-j-legado |
| 轻小说·LK LightNovel | curated | offline | 1 | 1 | https://github.com/jiwangyihao/source-j-legado |
| 轻小说·真白萌 | curated | offline | 1 | 1 | https://github.com/jiwangyihao/source-j-legado |
| 轻小说·Re:Zero | curated | offline | 1 | 1 | https://github.com/jiwangyihao/source-j-legado |
| 轻小说·文库 | curated | offline | 1 | 1 | https://github.com/jiwangyihao/source-j-legado |
| 轻小说·再漫画 | curated | offline | 1 | 1 | https://github.com/jiwangyihao/source-j-legado |
| Pixiv 小说书源 | curated | offline | 3 | 3 | https://github.com/DowneyRem/PixivSource |
| Linpx 小说书源 | curated | offline | 2 | 2 | https://github.com/DowneyRem/PixivSource |
| 番茄聚合书源（chaogei） | curated | offline | 30 | 30 | https://github.com/Chaogei/fqnovel-booksource |
| CandyMuj 资源接口书源 | curated | offline | 2 | 2 | https://github.com/CandyMuj/ResourceInterface |
| tickmao/Novel 扩展书源（未校验） | community | offline | 1053 | 633 | https://github.com/tickmao/Novel |
| YCK 书单·小说清洗版 | community | offline | 267 | 239 | https://github.com/liufuyou/read |
| Yiove 星辰合集·小说清洗版 | community | offline | 714 | 441 | https://github.com/liufuyou/read |
| aoaostar 全量书源（3907） | community | offline | 3907 | 1814 | https://github.com/aoaostar/legado |
| 大灰狼 good.json 有效书源 | community | offline | 2973 | 1534 | https://github.com/shidahuilang/shuyuan-bak |

## 清洗丢弃原因

- `no_rule`: 1405
- `invalid_url`: 104
- `no_name`: 1

## 分级分布

- verified: 314
- curated: 280
- community: 4661

## 类型分布

- 类型 0: 4983
- 类型 1: 80
- 类型 2: 103
- 类型 3: 81
- 类型 4: 8

## 精选档构成

- tickmao/Novel 实测书源: 314
- 破冰书源: 126
- 关耳女频书源: 85
- 番茄聚合书源（chaogei）: 30
- XIU2/Yuedu 精品书源: 20
- Pixiv 小说书源: 3
- 轻小说·哔哩轻小说: 2
- 轻小说·哔哩轻小说备用: 2
- Linpx 小说书源: 2
- CandyMuj 资源接口书源: 2
- 轻小说·ESJ Zone: 1
- 轻小说·Fishhawk: 1
- 轻小说·LK LightNovel: 1
- 轻小说·真白萌: 1
- 轻小说·Re:Zero: 1
- 轻小说·文库: 1
- 轻小说·再漫画: 1

## 全量分片

- `api/all-part1.json`：1872 条，12.0 MB，md5 `3a1659e4996825fc73392e439cfb6613`
- `api/all-part2.json`：2222 条，12.0 MB，md5 `279ac8a553771a394560d8f6946e8f58`
- `api/all-part3.json`：1161 条，7.7 MB，md5 `d7c2b9b1c7ef8217cc7008dcaf4ce334`

## 导入地址

- 精选（推荐，单文件）：`https://cdn.jsdelivr.net/gh/josephgg/source@main/legado/api/lite.json`
- 全量分片：`https://cdn.jsdelivr.net/gh/josephgg/source@main/legado/api/all-part1.json`
- 全量分片：`https://cdn.jsdelivr.net/gh/josephgg/source@main/legado/api/all-part2.json`
- 全量分片：`https://cdn.jsdelivr.net/gh/josephgg/source@main/legado/api/all-part3.json`

> 全量需把各分片都导入一遍（App 自动合并去重）。jsDelivr `@main` 最长滞后 12 小时；要立即生效把 `@main` 换成锁版 commit SHA，或用 raw 地址。
