# 构建报告

生成时间：2026-11-30T17:06:09+08:00

| 指标 | 数值 |
| --- | --- |
| 合并后站点数 | 4704 |
| 参与聚合搜索 | 4107 |
| 稳定精选站点数 | 7 |
| 实体剔除确认失效站 | 172 |
| 解析源数量 | 36 |
| 直播源数量 | 12 |
| 跨源去重丢弃 | 2940 |
| 爬虫文件失效 | 23 |
| 搜索实测：关搜索 | 32 |
| 搜索实测：仅关快速搜索 | 0 |
| 剔除：成人内容 | 0 |
| 剔除：域名黑名单 | 2 |
| 剔除：本机代理地址 | 9 |

## 稳定精选实测证据

仅保留最近 36 小时内连续两轮通过的源；HLS 抽检首/中/尾分片，直链校验媒体签名。

| 站点 | 类型 | 连续通过 | 分片抽检 | 抽检字节 | 耗时 |
| --- | --- | --- | --- | --- | --- |
| 影视·360 | ok | 12 轮 | 3/958 | 911648 | 13535ms |
| 影视·创享 | ok | 9 轮 | 3/625 | 1055472 | 7254ms |
| 影视·ikun | ok | 21 轮 | 3/1466 | 1300960 | 14727ms |
| 影视·如意 | ok | 27 轮 | 3/40 | 3336812 | 13983ms |
| 影视·分享魔都 | ok | 24 轮 | 3/20 | 2200164 | 12409ms |
| 动漫·魔都 | ok | 24 轮 | 3/20 | 2200164 | 13030ms |
| 动漫·仓腾讯B站 | ok | 27 轮 | 3/337 | 4767079 | 9844ms |

## 各源状态

| 源 | 站点 | 新增 | 耗时 | 状态 |
| --- | --- | --- | --- | --- |
| 高天流云 | 298 | 295 | 351ms | OK |
| 老刘备 | 234 | 229 | 666ms | OK |
| 分享者 | 168 | 164 | 770ms | OK |
| 王二小放牛娃 | 95 | 94 | 714ms | OK |
| 香雅晴 | 48 | 46 | 552ms | OK |
| 俊佬 | 24 | 23 | 150ms | OK |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃饭太硬线路 | - | 0 | 2772ms | 失败：ValueError: not json | head=����..JFIF..........��.�............ . . .... ................!...!.1&""&18/-/8D==DVQVpp�........... |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃肥猫线路 | - | 0 | 2772ms | 失败：HTTPError: HTTP Error 522: Connection Timeout with Origin Server |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃摸鱼线路 | 104 | 102 | 2772ms | OK |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃王二小线路 | 95 | 0 | 2772ms | OK |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃短剧专线 | 35 | 35 | 2772ms | OK |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃儿童专线 | - | 0 | 2772ms | 失败：ValueError: not json | head=�PNG  . ... IHDR...x...�.....����....sRGB.��.�....sBIT....|.d�.. .IDATx���Y�e�u��[{8Ýr�.3@....��lY�Z |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃饭太硬备用 | - | 0 | 2772ms | 失败：ValueError: not json | head=����..JFIF..........��.�............ . . .... ................!...!.1&""&18/-/8D==DVQVpp�........... |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃肥猫备用 | - | 0 | 2772ms | 失败：HTTPError: HTTP Error 522: Connection Timeout with Origin Server |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃摸鱼备用 | 104 | 0 | 2772ms | OK |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃王二小备用 | 95 | 0 | 2772ms | OK |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃饭太硬线路 | - | 0 | 2772ms | 失败：ValueError: not json | head=����..JFIF..........��.�............ . . .... ................!...!.1&""&18/-/8D==DVQVpp�........... |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃肥猫线路 | - | 0 | 2772ms | 失败：HTTPError: HTTP Error 522: Connection Timeout with Origin Server |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃摸鱼线路 | 104 | 0 | 2772ms | OK |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃王二小线路 | 95 | 0 | 2772ms | OK |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃短剧专线 | 35 | 0 | 2772ms | OK |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃儿童专线 | - | 0 | 2772ms | 失败：ValueError: not json | head=�PNG  . ... IHDR...x...�.....����....sRGB.��.�....sBIT....|.d�.. .IDATx���Y�e�u��[{8Ýr�.3@....��lY�Z |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃俊佬线路 | 24 | 0 | 2772ms | OK |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃老刘备线路 | 234 | 142 | 2772ms | OK |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃分享者线路 | 168 | 1 | 2772ms | OK |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃高天流云线路 | 298 | 287 | 2772ms | OK |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃香雅晴线路 | 48 | 35 | 2772ms | OK |
| 肥猫 | - | 0 | 35801ms | 失败：HTTPError: HTTP Error 522: Connection Timeout with Origin Server |
| 饭太硬 | 49 | 48 | 328ms | OK |
| 小米 | 36 | 30 | 321ms | OK |
| 肥猫(iptv) | 61 | 48 | 471ms | OK |
| 菜妮丝 | 104 | 85 | 380ms | OK |
| 王二小(iptv) | 86 | 77 | 527ms | OK |
| 小虎斑 | 88 | 85 | 497ms | OK |
| 摸鱼儿 | 107 | 81 | 340ms | OK |
| PG | 106 | 91 | 401ms | OK |
| 欧歌 | 106 | 73 | 342ms | OK |
| 潇洒 | 160 | 105 | 312ms | OK |
| 天微 | 97 | 77 | 297ms | OK |
| 天天开心 | 126 | 90 | 368ms | OK |
| 香雅情(iptv) | 55 | 39 | 349ms | OK |
| 南风 | 78 | 56 | 281ms | OK |
| 骚零 | 37 | 17 | 325ms | OK |
| 白嫖 | 9 | 8 | 206ms | OK |
| OK | 76 | 71 | 302ms | OK |
| 戏曲音乐 | 10 | 10 | 381ms | OK |
| 短剧频道 | 35 | 33 | 285ms | OK |
| 少儿频道 | 30 | 30 | 512ms | OK |
| 动漫频道 | 19 | 16 | 464ms | OK |
| iptv365直播 | 4 | 4 | 215ms | OK |
| 老刘备(liucn) | 234 | 142 | 207ms | OK |
| 小马 | 62 | 35 | 98ms | OK |
| 创享影视 | 9 | 9 | 211ms | OK |
| 影仓 | 28 | 27 | 104ms | OK |
| 小盒子单仓 | 54 | 34 | 1119ms | OK |
| 小盒子4K | 53 | 35 | 658ms | OK |
| 小盒子多仓 / 🚀小盒子 | 54 | 0 | 5560ms | OK |
| 小盒子多仓 / 🐔肥猫 | - | 0 | 5560ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 小盒子多仓 / 🐟 摸 鱼 | 104 | 0 | 5560ms | OK |
| 小盒子多仓 / 🍯毒盒 | - | 0 | 5560ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 小盒子多仓 / 🍯PG线路 | - | 0 | 5560ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<!DOCTYPE html> <html class="devise-layout-html"> <head prefix="og: http://ogp.me/ns#"> <meta charse |
| 小盒子多仓 / 🍯影视仓 | - | 0 | 5560ms | 失败：HTTPError: HTTP Error 401:  |
| 小盒子多仓 / 🦆神仙线路 | - | 0 | 5560ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 小盒子多仓 / 🦆俊于 | 24 | 0 | 5560ms | OK |
| 小盒子多仓 / 😹影视资源 | - | 0 | 5560ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<!DOCTYPE html> <html><head> .<meta name="robots" content="noarchive">     <meta http-equiv="Content |
| 小盒子多仓 / 😹玄珠 | - | 0 | 5560ms | 失败：HTTPError: HTTP Error 403: Forbidden |
| 小盒子多仓 / 😹吾爱 | - | 0 | 5560ms | 失败：URLError: <urlopen error [WinError 10060] 由于连接方在一段时间后没有正确答复或连接的主机没有反应，连接尝试失败。> |
| 小盒子多仓 / 😹动漫城 | 27 | 23 | 5560ms | OK |
| 小盒子多仓 / 🚀喵影视 | - | 0 | 5560ms | 失败：URLError: <urlopen error [Errno 11002] getaddrinfo failed> |
| 小盒子多仓 / 🚀摸鱼 | 104 | 0 | 5560ms | OK |
| 小盒子多仓 / 🚀小马 | 62 | 0 | 5560ms | OK |
| 小盒子多仓 / 🦉飘零 | - | 0 | 5560ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 小盒子多仓 / 🐹dxawi | 48 | 14 | 5560ms | OK |
| 小盒子多仓 / 🍯HG | 10 | 6 | 5560ms | OK |
| 拾光多仓 / SVIP📚在线 | 246 | 201 | 1902ms | OK |
| 拾光多仓 / 备用📚在线 | - | 0 | 1902ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 拾光多仓 / VIP📚在线 | - | 0 | 1902ms | 失败：HTTPError: HTTP Error 503: Service Unavailable |
| 拾光多仓 / 小米📚在线 | - | 0 | 1902ms | 失败：URLError: <urlopen error [Errno 11002] getaddrinfo failed> |
| 拾光多仓 / 动漫城📚在线 | 27 | 0 | 1902ms | OK |
| 拾光多仓 / 喵影视📚在线 | - | 0 | 1902ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 拾光多仓 / 小脑斧📚在线 | - | 0 | 1902ms | 失败：HTTPError: HTTP Error 401:  |
| 拾光多仓 / 小虎斑📚在线 | 145 | 143 | 1902ms | OK |
| 拾光多仓 / 潇洒📚在线 | - | 0 | 1902ms | 失败：HTTPError: HTTP Error 404:  |
| 拾光多仓 / 肥猫📚在线 | - | 0 | 1902ms | 失败：URLError: <urlopen error [WinError 10060] 由于连接方在一段时间后没有正确答复或连接的主机没有反应，连接尝试失败。> |
| 拾光多仓 / 欧歌📚在线 | - | 0 | 1902ms | 失败：HTTPError: HTTP Error 403: Forbidden |
| 拾光多仓 / 乐哥📚在线 | - | 0 | 1902ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 拾光多仓 / 老虎📚在线 | - | 0 | 1902ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 拾光多仓 / Clun📚在线 | 101 | 84 | 1902ms | OK |
| 拾光多仓 / O  K📚在线 | - | 0 | 1902ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 拾光多仓 / 俊佬📚在线 | 24 | 0 | 1902ms | OK |
| 拾光多仓 / 短剧📚在线 | - | 0 | 1902ms | 失败：URLError: <urlopen error [WinError 10060] 由于连接方在一段时间后没有正确答复或连接的主机没有反应，连接尝试失败。> |
| 拾光多仓 / 驸马📚在线 | - | 0 | 1902ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 拾光多仓 / 南风📚在线 | 96 | 88 | 1902ms | OK |
| 拾光多仓 / 二小📚在线 | 95 | 0 | 1902ms | OK |
| 拾光多仓 / 毒盒📚在线 | - | 0 | 1902ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 拾光多仓 / 心魔📚在线 | 151 | 142 | 1902ms | OK |
| 拾光多仓 / D佬📚在线 | - | 0 | 1902ms | 失败：HTTPError: HTTP Error 401:  |
| 拾光多仓 / 小马📚在线 | 62 | 0 | 1902ms | OK |
| 拾光多仓 / 星辰📚在线 | - | 0 | 1902ms | 失败：HTTPError: HTTP Error 403: Forbidden |
| 拾光多仓 / 龙伊📚在线 | - | 0 | 1902ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<!DOCTYPE html> <html lang="en"> .<head> ..<meta name="360-analysis-id" content="1k1c1k1e39331c2v">  |
| 拾光多仓 / 寳盒📚在线 | 77 | 67 | 1902ms | OK |
| 拾光多仓 / 挺好📚在线 | 48 | 30 | 1902ms | OK |
| 拾光多仓 / 传说📚在线 | - | 0 | 1902ms | 失败：URLError: <urlopen error [WinError 10054] 远程主机强迫关闭了一个现有的连接。> |
| 拾光多仓 / 多多📚在线 | - | 0 | 1902ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 拾光多仓 / 分享📚在线 | - | 0 | 1902ms | 失败：ValueError: not json | head={ // 每日一言 (随机显示欢迎语) "dairyWords": [{     "name": "rating",     "request": {      "method": "GET",    |
| 拾光多仓 / 蓝天📚在线 | - | 0 | 1902ms | 失败：HTTPError: HTTP Error 423: Locked |
| 拾光多仓 / 青龙📚在线 | - | 0 | 1902ms | 失败：HTTPError: HTTP Error 423: Locked |
| 拾光多仓 / 黄金📚在线 | - | 0 | 1902ms | 失败：ValueError: not json | head=�PNG  . ... IHDR...�...�......�1?....sRGB.��.�....sBIT....|.d�.. .IDATx��I�e�u����Ϲ��/��l.I�4�T�T.<� |
| 拾光多仓 / 道长📚在线 | - | 0 | 1902ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 拾光多仓 / PG📚在线 | - | 0 | 1902ms | 失败：HTTPError: HTTP Error 403: Forbidden |
| 拾光多仓 / 真訫📚在线 | - | 0 | 1902ms | 失败：HTTPError: HTTP Error 403: Forbidden |
| 拾光多仓 / 琉芸📚在线 | - | 0 | 1902ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<!DOCTYPE html> <html class="devise-layout-html"> <head prefix="og: http://ogp.me/ns#"> <meta charse |
| 拾光多仓 / 月光📚在线 | 77 | 1 | 1902ms | OK |
| 拾光多仓 / 雷霆📚在线 | 1063 | 1045 | 1902ms | OK |
| 拾光多仓 / 小凯📚在线 | 28 | 15 | 1902ms | OK |
| 拾光多仓 / 公子📚在线 | - | 0 | 1902ms | 失败：URLError: <urlopen error [WinError 10060] 由于连接方在一段时间后没有正确答复或连接的主机没有反应，连接尝试失败。> |
| 拾光多仓 / 短剧📚在线 | - | 0 | 1902ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.1//EN" "http://www.w3.org/TR/xhtml11/DTD/xhtml11.dtd"> <h |
| 拾光多仓 / 特别📚在线 | - | 0 | 1902ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 拾光多仓 / 蜂蜜📚在线 | - | 0 | 1902ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<!DOCTYPE html> <html lang="en"> <head>     <meta charset="UTF-8">     <meta name="viewport" content |
| 拾光多仓 / 传说📚在线 | - | 0 | 1902ms | 失败：ValueError: not json | head=.//资源来自网络，南风的jar加上其他大神资源，介意请联系删除。  {  "sites":[          {"key":"t42直播转点播","name":"♥️Q群621399056","t |
| 拾光多仓 / 多多📚在线 | - | 0 | 1902ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<html> <head><title>404 Not Found</title></head> <body> <center><h1>404 Not Found</h1></center> <hr> |
| 拾光多仓 / 刺刺📚在线 | - | 0 | 1902ms | 失败：HTTPError: HTTP Error 502: Bad Gateway |
| 拾光多仓 / 剧场📚在线 | - | 0 | 1902ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 拾光多仓 / 听书📚在线 | - | 0 | 1902ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 拾光多仓 / CandyMu📚在线 | 64 | 57 | 1902ms | OK |
| 拾光多仓 / 欧歌备用📚在线 | - | 0 | 1902ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 拾光多仓 / 各种网盘📚在线 | - | 0 | 1902ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 拾光多仓 / 请勿贩卖📚在线 | 19 | 18 | 1902ms | OK |
| 挺好分享多仓 / 📛挺好分享 | 48 | 0 | 3122ms | OK |
| 挺好分享多仓 / 🍳挺好丨讴歌线路 | - | 0 | 3122ms | 失败：ConnectionResetError: [WinError 10054] 远程主机强迫关闭了一个现有的连接。 |
| 挺好分享多仓 / 🐯小虎斑线路 | 145 | 0 | 3122ms | OK |
| 挺好分享多仓 / 🚀One线路 | - | 0 | 3122ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<!-- 784366781727 --> <!DOCTYPE html> <html lang="en"> <head>     <meta charset="utf-8">     <meta n |
| 挺好分享多仓 / 🚀南风线路 | - | 0 | 3122ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 挺好分享多仓 / 🚀刘伟线路 | - | 0 | 3122ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<!DOCTYPE html> <html class="devise-layout-html"> <head prefix="og: http://ogp.me/ns#"> <meta charse |
| 挺好分享多仓 / 🚀剪影线路 | - | 0 | 3122ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<!DOCTYPE html> <html class="devise-layout-html"> <head prefix="og: http://ogp.me/ns#"> <meta charse |
| 挺好分享多仓 / 🚀讴歌线路 | - | 0 | 3122ms | 失败：ConnectionResetError: [WinError 10054] 远程主机强迫关闭了一个现有的连接。 |
| 挺好分享多仓 / 🚀小虎斑线 | - | 0 | 3122ms | 失败：URLError: <urlopen error [Errno 11001] getaddrinfo failed> |
| 挺好分享多仓 / 🚀小米线路 | - | 0 | 3122ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 挺好分享多仓 / 🚀王二小线 | 95 | 0 | 3122ms | OK |
| 挺好分享多仓 / 🚀潇洒专线 | - | 0 | 3122ms | 失败：HTTPError: HTTP Error 404:  |
| 挺好分享多仓 / 🚀摸鱼线路 | - | 0 | 3122ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<!-- 237766982519 --> <!DOCTYPE html> <html lang="en"> <head>     <meta charset="utf-8">     <meta n |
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
| tvbox-probe 精选 | 106 | 5 | 590ms | OK |
| ysc-api 聚合 | 52 | 44 | 514ms | OK |
| 酒店电视 | 8 | 1 | 626ms | OK |

> 72 个站点的爬虫文件返回 404/410，已移出聚合搜索（仍可在站点列表中打开）。

## 站点排序（前 20，即首页与列表头部）

| # | 站点 | 分数 | 依据 |
| --- | --- | --- | --- |
| 1 | 创享·🌟 创享影视 | 103.0 | http+34 无jar+8 影视+10 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 2 | 拾光·360｜采集 | 101.0 | http+34 影视+10 2源+3 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 3 | 拾光·❤ikun资源 | 101.0 | http+34 影视+10 2源+3 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 4 | 欧歌·🤣魔都┃动漫 | 101.0 | http+34 影视+10 2源+3 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 5 | 拾光·ikun | 采集 | 98.0 | http+34 影视+10 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 6 | 拾光·如意｜采集 | 98.0 | http+34 影视+10 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 7 | 分享·💖分享卫士 | 95.5 | http+34 6源+6 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 8 | 拾光·创享 | 采集 | 95.0 | http+34 影视+10 搜索精准+12 播放实测通过+8 接口通+20 较快+3 |
| 9 | 小盒4K·🐓┃爱坤┃资源 | 95.0 | http+34 影视+10 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 10 | 分享·💖分享如意 | 92.5 | http+34 2源+3 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 11 | 分享·💝分享魔都 | 89.5 | http+34 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 12 | 小盒仓·IK | 85.0 | http+34 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 13 | 小马·红牛资源(切) | 68.0 | http+34 影视+10 8源+6 搜索精准+12 默认线路播不了-25 接口通+20 极速+6 |
| 14 | 老刘·🐉┃索尼┃高清 | 62.0 | http+34 影视+10 9源+6 |
| 15 | 创享·📡 金鹰 | 60.0 | http+34 无jar+8 搜索精准+12 默认线路播不了-25 接口通+20 极速+6 |
| 16 | 拾光·盘搜|集合 | 58.0 | http+34 工具-22 搜索精准+12 接口通+20 极速+6 |
| 17 | 创享·📡 红牛 | 57.0 | http+34 无jar+8 搜索精准+12 默认线路播不了-25 接口通+20 较快+3 |
| 18 | 分享·🇨🇳分享综艺 | 56.5 | http+34 影视+10 2源+3 |
| 19 | 分享·💖分享在线 | 56.5 | http+34 影视+10 2源+3 |
| 20 | 分享·💝分享电影 | 56.5 | http+34 影视+10 2源+3 |

排序口径：接口类型 + jar 成本 + 跨源收录 + CMS 探活/速度 + 搜索实测 − 工具类站点 − 搜索杂乱 − 爬虫失效，同分按源优先级。首页另需三类覆盖。
