# 构建报告

生成时间：2026-12-30T22:32:07+08:00

| 指标 | 数值 |
| --- | --- |
| 合并后站点数 | 6255 |
| 参与聚合搜索 | 5376 |
| 稳定精选站点数 | 6 |
| 实体剔除确认失效站 | 1183 |
| 解析源数量 | 36 |
| 直播源数量 | 12 |
| 跨源去重丢弃 | 7897 |
| 爬虫文件失效 | 69 |
| 搜索实测：关搜索 | 53 |
| 搜索实测：仅关快速搜索 | 0 |
| 剔除：成人内容 | 0 |
| 剔除：域名黑名单 | 5 |
| 剔除：本机代理地址 | 9 |

## 稳定精选实测证据

仅保留最近 36 小时内连续两轮通过的源；HLS 抽检首/中/尾分片，直链校验媒体签名。

| 站点 | 类型 | 连续通过 | 分片抽检 | 抽检字节 | 耗时 |
| --- | --- | --- | --- | --- | --- |
| 影视·A | ok | 13 轮 | 3/970 | 2574352 | 29061ms |
| 影视·大众 | ok | 6 轮 | 3/874 | 1471696 | 14775ms |
| 影视·360 | ok | 35 轮 | 3/970 | 2591280 | 97052ms |
| 影视·ikun | ok | 6 轮 | 3/1466 | 1299832 | 19650ms |
| 影视·无损云 | ok | 15 轮 | 3/1443 | 880968 | 8800ms |
| 影视·仓 | ok | 6 轮 | 3/337 | 4767079 | 9350ms |

## 各源状态

| 源 | 站点 | 新增 | 耗时 | 状态 |
| --- | --- | --- | --- | --- |
| 高天流云 | 298 | 295 | 636ms | OK |
| 老刘备 | 234 | 229 | 548ms | OK |
| 分享者 | 168 | 164 | 611ms | OK |
| 王二小放牛娃 | 99 | 98 | 760ms | OK |
| 香雅晴 | 48 | 46 | 619ms | OK |
| 俊佬 | 24 | 23 | 171ms | OK |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃饭太硬线路 | - | 0 | 122ms | 失败：ValueError: not json | head=����..JFIF..........��.�............ . . .... ................!...!.1&""&18/-/8D==DVQVpp�........... |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃肥猫线路 | 43 | 39 | 122ms | OK |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃摸鱼线路 | 100 | 96 | 122ms | OK |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃王二小线路 | 99 | 0 | 122ms | OK |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃短剧专线 | 35 | 35 | 122ms | OK |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃儿童专线 | - | 0 | 122ms | 失败：ValueError: not json | head=�PNG  . ... IHDR...x...�.....����....sRGB.��.�....sBIT....|.d�.. .IDATx���Y�e�u��[{8Ýr�.3@....��lY�Z |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃饭太硬备用 | - | 0 | 122ms | 失败：ValueError: not json | head=����..JFIF..........��.�............ . . .... ................!...!.1&""&18/-/8D==DVQVpp�........... |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃肥猫备用 | 43 | 1 | 122ms | OK |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃摸鱼备用 | 100 | 0 | 122ms | OK |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃王二小备用 | 99 | 0 | 122ms | OK |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃饭太硬线路 | - | 0 | 122ms | 失败：ValueError: not json | head=����..JFIF..........��.�............ . . .... ................!...!.1&""&18/-/8D==DVQVpp�........... |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃肥猫线路 | 43 | 0 | 122ms | OK |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃摸鱼线路 | 100 | 0 | 122ms | OK |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃王二小线路 | 99 | 0 | 122ms | OK |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃短剧专线 | 35 | 0 | 122ms | OK |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃儿童专线 | - | 0 | 122ms | 失败：ValueError: not json | head=�PNG  . ... IHDR...x...�.....����....sRGB.��.�....sBIT....|.d�.. .IDATx���Y�e�u��[{8Ýr�.3@....��lY�Z |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃俊佬线路 | 24 | 0 | 122ms | OK |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃老刘备线路 | 234 | 142 | 122ms | OK |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃分享者线路 | 168 | 1 | 122ms | OK |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃高天流云线路 | 298 | 287 | 122ms | OK |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃香雅晴线路 | 48 | 35 | 122ms | OK |
| 肥猫 | 43 | 0 | 1766ms | OK |
| 饭太硬 | 49 | 48 | 444ms | OK |
| 小米 | 36 | 27 | 447ms | OK |
| 肥猫(iptv) | 61 | 36 | 380ms | OK |
| 菜妮丝 | 104 | 85 | 423ms | OK |
| 王二小(iptv) | 86 | 77 | 438ms | OK |
| 小虎斑 | 88 | 85 | 419ms | OK |
| 摸鱼儿 | 107 | 81 | 538ms | OK |
| PG | 106 | 91 | 367ms | OK |
| 欧歌 | 106 | 72 | 315ms | OK |
| 潇洒 | 160 | 105 | 406ms | OK |
| 天微 | 97 | 77 | 412ms | OK |
| 天天开心 | 126 | 90 | 466ms | OK |
| 香雅情(iptv) | 55 | 39 | 492ms | OK |
| 南风 | 78 | 56 | 349ms | OK |
| 骚零 | 37 | 17 | 273ms | OK |
| 白嫖 | 9 | 8 | 331ms | OK |
| OK | 76 | 71 | 380ms | OK |
| 戏曲音乐 | 10 | 10 | 361ms | OK |
| 短剧频道 | 35 | 33 | 256ms | OK |
| 少儿频道 | 30 | 30 | 344ms | OK |
| 动漫频道 | 19 | 16 | 232ms | OK |
| iptv365直播 | 4 | 4 | 422ms | OK |
| 老刘备(liucn) | 234 | 142 | 363ms | OK |
| 小马 | 62 | 35 | 181ms | OK |
| 影仓 | 33 | 31 | 136ms | OK |
| 小盒子单仓 | 123 | 85 | 1761ms | OK |
| 小盒子4K | 53 | 39 | 1019ms | OK |
| 小盒子多仓 / 🚀小盒子 | 123 | 0 | 5569ms | OK |
| 小盒子多仓 / 🐔肥猫 | - | 0 | 5569ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 小盒子多仓 / 🐟 摸 鱼 | - | 0 | 5569ms | 失败：URLError: <urlopen error [WinError 10060] 由于连接方在一段时间后没有正确答复或连接的主机没有反应，连接尝试失败。> |
| 小盒子多仓 / 🍯毒盒 | - | 0 | 5569ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 小盒子多仓 / 🍯PG线路 | - | 0 | 5569ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<!DOCTYPE html> <html class="devise-layout-html"> <head prefix="og: http://ogp.me/ns#"> <meta charse |
| 小盒子多仓 / 🍯影视仓 | - | 0 | 5569ms | 失败：HTTPError: HTTP Error 401:  |
| 小盒子多仓 / 🦆神仙线路 | - | 0 | 5569ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 小盒子多仓 / 🦆俊于 | 24 | 0 | 5569ms | OK |
| 小盒子多仓 / 😹影视资源 | - | 0 | 5569ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<!DOCTYPE html> <html><head> .<meta name="robots" content="noarchive">     <meta http-equiv="Content |
| 小盒子多仓 / 😹玄珠 | - | 0 | 5569ms | 失败：HTTPError: HTTP Error 403: Forbidden |
| 小盒子多仓 / 😹吾爱 | - | 0 | 5569ms | 失败：URLError: <urlopen error [WinError 10060] 由于连接方在一段时间后没有正确答复或连接的主机没有反应，连接尝试失败。> |
| 小盒子多仓 / 😹动漫城 | 27 | 23 | 5569ms | OK |
| 小盒子多仓 / 🚀喵影视 | - | 0 | 5569ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 小盒子多仓 / 🚀摸鱼 | - | 0 | 5569ms | 失败：URLError: <urlopen error [WinError 10060] 由于连接方在一段时间后没有正确答复或连接的主机没有反应，连接尝试失败。> |
| 小盒子多仓 / 🚀小马 | 62 | 0 | 5569ms | OK |
| 小盒子多仓 / 🦉飘零 | - | 0 | 5569ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 小盒子多仓 / 🐹dxawi | - | 0 | 5569ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 小盒子多仓 / 🍯HG | 10 | 6 | 5569ms | OK |
| 拾光多仓 / SVIP📚在线 | 246 | 201 | 1887ms | OK |
| 拾光多仓 / 备用📚在线 | - | 0 | 1887ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 拾光多仓 / VIP📚在线 | 246 | 154 | 1887ms | OK |
| 拾光多仓 / 小米📚在线 | - | 0 | 1887ms | 失败：URLError: <urlopen error [Errno 11002] getaddrinfo failed> |
| 拾光多仓 / 动漫城📚在线 | 27 | 0 | 1887ms | OK |
| 拾光多仓 / 喵影视📚在线 | - | 0 | 1887ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 拾光多仓 / 小脑斧📚在线 | - | 0 | 1887ms | 失败：HTTPError: HTTP Error 401:  |
| 拾光多仓 / 小虎斑📚在线 | 165 | 163 | 1887ms | OK |
| 拾光多仓 / 潇洒📚在线 | - | 0 | 1887ms | 失败：HTTPError: HTTP Error 404:  |
| 拾光多仓 / 肥猫📚在线 | - | 0 | 1887ms | 失败：URLError: <urlopen error [WinError 10060] 由于连接方在一段时间后没有正确答复或连接的主机没有反应，连接尝试失败。> |
| 拾光多仓 / 欧歌📚在线 | - | 0 | 1887ms | 失败：HTTPError: HTTP Error 403: Forbidden |
| 拾光多仓 / 乐哥📚在线 | - | 0 | 1887ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 拾光多仓 / 老虎📚在线 | - | 0 | 1887ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 拾光多仓 / Clun📚在线 | 110 | 88 | 1887ms | OK |
| 拾光多仓 / O  K📚在线 | - | 0 | 1887ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 拾光多仓 / 俊佬📚在线 | 24 | 0 | 1887ms | OK |
| 拾光多仓 / 短剧📚在线 | - | 0 | 1887ms | 失败：URLError: <urlopen error [WinError 10060] 由于连接方在一段时间后没有正确答复或连接的主机没有反应，连接尝试失败。> |
| 拾光多仓 / 驸马📚在线 | - | 0 | 1887ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 拾光多仓 / 南风📚在线 | 101 | 93 | 1887ms | OK |
| 拾光多仓 / 二小📚在线 | 99 | 0 | 1887ms | OK |
| 拾光多仓 / 毒盒📚在线 | - | 0 | 1887ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 拾光多仓 / 心魔📚在线 | 151 | 142 | 1887ms | OK |
| 拾光多仓 / D佬📚在线 | - | 0 | 1887ms | 失败：HTTPError: HTTP Error 401:  |
| 拾光多仓 / 小马📚在线 | 62 | 0 | 1887ms | OK |
| 拾光多仓 / 星辰📚在线 | - | 0 | 1887ms | 失败：HTTPError: HTTP Error 400: Bad Request |
| 拾光多仓 / 龙伊📚在线 | - | 0 | 1887ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<!DOCTYPE html> <html lang="en"> .<head> ..<meta name="360-analysis-id" content="1k1c1k1e39331c2v">  |
| 拾光多仓 / 寳盒📚在线 | 77 | 68 | 1887ms | OK |
| 拾光多仓 / 挺好📚在线 | 48 | 30 | 1887ms | OK |
| 拾光多仓 / 传说📚在线 | - | 0 | 1887ms | 失败：URLError: <urlopen error [WinError 10054] 远程主机强迫关闭了一个现有的连接。> |
| 拾光多仓 / 多多📚在线 | - | 0 | 1887ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 拾光多仓 / 分享📚在线 | - | 0 | 1887ms | 失败：ValueError: not json | head={ // 每日一言 (随机显示欢迎语) "dairyWords": [{     "name": "rating",     "request": {      "method": "GET",    |
| 拾光多仓 / 蓝天📚在线 | - | 0 | 1887ms | 失败：HTTPError: HTTP Error 423: Locked |
| 拾光多仓 / 青龙📚在线 | - | 0 | 1887ms | 失败：HTTPError: HTTP Error 423: Locked |
| 拾光多仓 / 黄金📚在线 | - | 0 | 1887ms | 失败：ValueError: not json | head=�PNG  . ... IHDR...�...�......�1?....sRGB.��.�....sBIT....|.d�.. .IDATx��I�e�u����Ϲ��/��l.I�4�T�T.<� |
| 拾光多仓 / 道长📚在线 | - | 0 | 1887ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 拾光多仓 / PG📚在线 | - | 0 | 1887ms | 失败：HTTPError: HTTP Error 403: Forbidden |
| 拾光多仓 / 真訫📚在线 | - | 0 | 1887ms | 失败：HTTPError: HTTP Error 403: Forbidden |
| 拾光多仓 / 琉芸📚在线 | - | 0 | 1887ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<!DOCTYPE html> <html class="devise-layout-html"> <head prefix="og: http://ogp.me/ns#"> <meta charse |
| 拾光多仓 / 月光📚在线 | 77 | 1 | 1887ms | OK |
| 拾光多仓 / 雷霆📚在线 | 1063 | 1046 | 1887ms | OK |
| 拾光多仓 / 小凯📚在线 | 28 | 17 | 1887ms | OK |
| 拾光多仓 / 公子📚在线 | - | 0 | 1887ms | 失败：URLError: <urlopen error [Errno 11002] getaddrinfo failed> |
| 拾光多仓 / 短剧📚在线 | - | 0 | 1887ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.1//EN" "http://www.w3.org/TR/xhtml11/DTD/xhtml11.dtd"> <h |
| 拾光多仓 / 特别📚在线 | - | 0 | 1887ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 拾光多仓 / 蜂蜜📚在线 | - | 0 | 1887ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<!DOCTYPE html> <html lang="en"> <head>     <meta charset="UTF-8">     <meta name="viewport" content |
| 拾光多仓 / 传说📚在线 | - | 0 | 1887ms | 失败：ValueError: not json | head=.//资源来自网络，南风的jar加上其他大神资源，介意请联系删除。  {  "sites":[          {"key":"t42直播转点播","name":"♥️Q群621399056","t |
| 拾光多仓 / 多多📚在线 | - | 0 | 1887ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<html> <head><title>404 Not Found</title></head> <body> <center><h1>404 Not Found</h1></center> <hr> |
| 拾光多仓 / 刺刺📚在线 | - | 0 | 1887ms | 失败：URLError: <urlopen error [WinError 10060] 由于连接方在一段时间后没有正确答复或连接的主机没有反应，连接尝试失败。> |
| 拾光多仓 / 剧场📚在线 | - | 0 | 1887ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 拾光多仓 / 听书📚在线 | - | 0 | 1887ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 拾光多仓 / CandyMu📚在线 | 64 | 57 | 1887ms | OK |
| 拾光多仓 / 欧歌备用📚在线 | - | 0 | 1887ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 拾光多仓 / 各种网盘📚在线 | - | 0 | 1887ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 拾光多仓 / 请勿贩卖📚在线 | 19 | 18 | 1887ms | OK |
| 挺好分享多仓 / 📛挺好分享 | 48 | 0 | 3122ms | OK |
| 挺好分享多仓 / 🍳挺好丨讴歌线路 | - | 0 | 3122ms | 失败：ConnectionResetError: [WinError 10054] 远程主机强迫关闭了一个现有的连接。 |
| 挺好分享多仓 / 🐯小虎斑线路 | 165 | 0 | 3122ms | OK |
| 挺好分享多仓 / 🚀One线路 | - | 0 | 3122ms | 失败：HTTPError: HTTP Error 403: Forbidden |
| 挺好分享多仓 / 🚀南风线路 | - | 0 | 3122ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 挺好分享多仓 / 🚀刘伟线路 | - | 0 | 3122ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<!DOCTYPE html> <html class="devise-layout-html"> <head prefix="og: http://ogp.me/ns#"> <meta charse |
| 挺好分享多仓 / 🚀剪影线路 | - | 0 | 3122ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<!DOCTYPE html> <html class="devise-layout-html"> <head prefix="og: http://ogp.me/ns#"> <meta charse |
| 挺好分享多仓 / 🚀讴歌线路 | - | 0 | 3122ms | 失败：ConnectionResetError: [WinError 10054] 远程主机强迫关闭了一个现有的连接。 |
| 挺好分享多仓 / 🚀小虎斑线 | - | 0 | 3122ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 挺好分享多仓 / 🚀小米线路 | - | 0 | 3122ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 挺好分享多仓 / 🚀王二小线 | 99 | 0 | 3122ms | OK |
| 挺好分享多仓 / 🚀潇洒专线 | - | 0 | 3122ms | 失败：HTTPError: HTTP Error 404:  |
| 挺好分享多仓 / 🚀摸鱼线路 | - | 0 | 3122ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<!-- 666223903253 --> <!DOCTYPE html> <html lang="en"> <head>     <meta charset="utf-8">     <meta n |
| 挺好分享多仓 / 🚀环宇轩线 | - | 0 | 3122ms | 失败：HTTPError: HTTP Error 401:  |
| 挺好分享多仓 / 🚀小苹果线 | - | 0 | 3122ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 挺好分享多仓 / 🚀驸马线路 | - | 0 | 3122ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 挺好分享多仓 / 🚀拾光线路 | - | 0 | 3122ms | 失败：HTTPError: HTTP Error 401:  |
| 挺好分享多仓 / 🚀宝盒线路 | - | 0 | 3122ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 挺好分享多仓 / 🚀小马线路 | 62 | 0 | 3122ms | OK |
| 挺好分享多仓 / 🚀俊佬在线 | 24 | 0 | 3122ms | OK |
| 挺好分享多仓 / 🚀分享者线 | - | 0 | 3122ms | 失败：ValueError: not json | head={ // 每日一言 (随机显示欢迎语) "dairyWords": [{     "name": "rating",     "request": {      "method": "GET",    |
| 挺好分享多仓 / 🚀老刘线路 | - | 0 | 3122ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 挺好分享多仓 / 🚀传说线路 | - | 0 | 3122ms | 失败：URLError: <urlopen error [WinError 10054] 远程主机强迫关闭了一个现有的连接。> |
| 挺好分享多仓 / 🚀蓝天线路 | - | 0 | 3122ms | 失败：HTTPError: HTTP Error 423: Locked |
| 挺好分享多仓 / 🚀高天流云 | 298 | 1 | 3122ms | OK |
| 挺好分享多仓 / 🚀俊佬线路 | 24 | 0 | 3122ms | OK |
| 挺好分享多仓 / 🚀毒盒线路 | - | 0 | 3122ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 挺好分享多仓 / 📛公众号丨挺好分享 | - | 0 | 3122ms | 失败：URLError: <urlopen error [WinError 10061] 由于目标计算机积极拒绝，无法连接。> |
| 挺好分享多仓 / 🌠公众号丨挺好专享 | - | 0 | 3122ms | 失败：URLError: <urlopen error [WinError 10061] 由于目标计算机积极拒绝，无法连接。> |
| 挺好分享多仓 / 🚀青龙影线 | - | 0 | 3122ms | 失败：HTTPError: HTTP Error 423: Locked |
| 挺好分享多仓 / 🍨饭硬专线 | - | 0 | 3122ms | 失败：ValueError: not json | head=����..JFIF..........��.�............ . . .... ................!...!.1&""&18/-/8D==DVQVpp�........... |
| 挺好分享多仓 / 🚀短剧大全 | - | 0 | 3122ms | 失败：URLError: <urlopen error [WinError 10060] 由于连接方在一段时间后没有正确答复或连接的主机没有反应，连接尝试失败。> |
| tvbox-probe 精选 | 102 | 15 | 540ms | OK |
| ysc-api 聚合 | 29 | 26 | 482ms | OK |
| 酒店电视 | 8 | 0 | 465ms | OK |
| 牛虎精选 | 198 | 118 | 578ms | OK |
| qist 家庭电视 | 153 | 49 | 537ms | OK |
| Inliang 自建综合 | 509 | 357 | 784ms | OK |
| 影视仓自用多仓 / Qist 自用点播 | 153 | 33 | 230ms | OK |
| 影视仓自用多仓 / 饭太硬（Qist维护） | 49 | 7 | 230ms | OK |
| 影视仓自用多仓 / 潇洒（Qist维护） | 111 | 5 | 230ms | OK |
| 影视仓自用多仓 / 高天流云 PG | 135 | 38 | 230ms | OK |
| 影视仓自用多仓 / 高天流云 FTY | 51 | 21 | 230ms | OK |
| 影视仓自用多仓 / Gaoops点播 | 52 | 15 | 230ms | OK |
| 影视仓自用多仓 / Ray（dxawi） | - | 0 | 230ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 影视仓自用多仓 / 王二小（维护镜像） | 99 | 0 | 230ms | OK |
| 影视仓自用多仓 / 544609136 合并仓（777站，含网盘/P2P） | 777 | 419 | 230ms | OK |
| 影视仓自用多仓 / Qist 综合仓（163站） | 154 | 1 | 230ms | OK |
| 影视仓自用多仓 / Jinenge 内置源（59站） | 59 | 13 | 230ms | OK |
| TV_Box 996 多仓 / 肥猫 | 43 | 0 | 11079ms | OK |
| TV_Box 996 多仓 / 王二小 | - | 0 | 11079ms | 失败：URLError: <urlopen error [WinError 10060] 由于连接方在一段时间后没有正确答复或连接的主机没有反应，连接尝试失败。> |
| TV_Box 996 多仓 / 老刘备 | 234 | 0 | 11079ms | OK |
| TV_Box 996 多仓 / 小马 | 62 | 0 | 11079ms | OK |
| TV_Box 996 多仓 / 4K小盒子 | 53 | 0 | 11079ms | OK |
| TV_Box 996 多仓 / 小盒子单仓 | 123 | 0 | 11079ms | OK |
| TV_Box 996 多仓 / 俊佬 | 24 | 0 | 11079ms | OK |
| TV_Box 996 多仓 / 喵喵 | 77 | 36 | 11079ms | OK |
| TV_Box 996 多仓 / 宝盒汇·月光宝盒 | - | 0 | 11079ms | 失败：ValueError: not json | head=242331323334353623246b5c5d2830751a9abb67b13cfc35a0fa2249a3fb03283679878f298fbbe0c5e7f8d83c2a9d8dbb6f |
| 每日同步聚合 | 1814 | 494 | 2736ms | OK |
| CatTV 自动配置 | 595 | 172 | 1807ms | OK |
| fans 配置聚合 / 家庭电视版（无直播·推荐） | 135 | 4 | 239ms | OK |
| fans 配置聚合 / 聚合大仓（片源最多） | 520 | 145 | 239ms | OK |
| fans 配置聚合 / 大合集 | 182 | 162 | 239ms | OK |
| fans 配置聚合 / 牛虎 | 161 | 4 | 239ms | OK |
| fans 配置聚合 / 采集站合集 | 36 | 10 | 239ms | OK |
| fans 配置聚合 / 电视自用 | 136 | 1 | 239ms | OK |
| fans 配置聚合 / 小而精 | 108 | 49 | 239ms | OK |
| fans 配置聚合 / 极简 | 58 | 45 | 239ms | OK |
| 智选多仓线路 | 217 | 89 | 1516ms | OK |
| 私人影院 | 109 | 42 | 1410ms | OK |

> 329 个站点的爬虫文件返回 404/410，已移出聚合搜索（仍可在站点列表中打开）。

## 站点排序（前 20，即首页与列表头部）

| # | 站点 | 分数 | 依据 |
| --- | --- | --- | --- |
| 1 | 自用·🎬360 资源 | 101.0 | http+34 影视+10 2源+3 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 2 | 牛虎·大众影视 | 101.0 | http+34 影视+10 3源+6 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 3 | 自用·360资源 | 98.0 | http+34 影视+10 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 4 | 自用·红牛影视② | 98.0 | http+34 影视+10 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 5 | 自用·🎬红牛资源┃超清极速 | 98.0 | http+34 影视+10 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 6 | 老刘·🎏百度┃采集 | 96.0 | http+34 影视+10 10源+6 播放实测通过+8 接口通+20 极速+6 |
| 7 | 老刘·🐯虎牙采集 | 96.0 | http+34 影视+10 7源+6 播放实测通过+8 接口通+20 极速+6 |
| 8 | 自用·360资源 | 95.0 | http+34 影视+10 搜索精准+12 播放实测通过+8 接口通+20 较快+3 |
| 9 | CatTV·[202ms|5] 金鹰影视 | 95.0 | http+34 影视+10 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 10 | 智选·红牛资源·hnm3u8 | 95.0 | http+34 影视+10 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 11 | 智选·红牛采集 | 95.0 | http+34 影视+10 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 12 | 潘多拉·41-番号资源 | 94.0 | http+34 无jar+8 影视+10 2源+3 播放实测通过+8 接口通+20 极速+6 |
| 13 | 拾光·360｜采集 | 92.0 | http+34 影视+10 11源+6 播放实测通过+8 接口通+20 极速+6 |
| 14 | 拾光·❤ikun资源 | 92.0 | http+34 影视+10 3源+6 播放实测通过+8 接口通+20 极速+6 |
| 15 | 拾光·❤光速资源 | 92.0 | http+34 影视+10 6源+6 播放实测通过+8 接口通+20 极速+6 |
| 16 | 拾光·巨量 | 采集 | 92.0 | http+34 影视+10 9源+6 播放实测通过+8 接口通+20 极速+6 |
| 17 | 拾光·无尽｜采集 | 92.0 | http+34 影视+10 6源+6 播放实测通过+8 接口通+20 极速+6 |
| 18 | 拾光·暴风 | 采集 | 92.0 | http+34 影视+10 9源+6 播放实测通过+8 接口通+20 极速+6 |
| 19 | 拾光·百度 | 采集 | 92.0 | http+34 影视+10 7源+6 播放实测通过+8 接口通+20 极速+6 |
| 20 | 拾光·魔都 | 采集 | 92.0 | http+34 影视+10 13源+6 播放实测通过+8 接口通+20 极速+6 |

排序口径：接口类型 + jar 成本 + 跨源收录 + CMS 探活/速度 + 搜索实测 − 工具类站点 − 搜索杂乱 − 爬虫失效，同分按源优先级。首页另需三类覆盖。
