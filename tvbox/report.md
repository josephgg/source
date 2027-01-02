# 构建报告

生成时间：2027-01-02T16:48:09+08:00

| 指标 | 数值 |
| --- | --- |
| 合并后站点数 | 5714 |
| 参与聚合搜索 | 4756 |
| 稳定精选站点数 | 9 |
| 实体剔除确认失效站 | 1517 |
| 解析源数量 | 36 |
| 直播源数量 | 12 |
| 跨源去重丢弃 | 7673 |
| 爬虫文件失效 | 64 |
| 搜索实测：关搜索 | 88 |
| 搜索实测：仅关快速搜索 | 0 |
| 成人内容（单列「成人·」分组，仅全量） | 102 |
| 剔除：域名黑名单 | 4 |
| 剔除：本机代理地址 | 9 |

## 稳定精选实测证据

仅保留最近 36 小时内连续两轮通过的源；HLS 抽检首/中/尾分片，直链校验媒体签名。

| 站点 | 类型 | 连续通过 | 分片抽检 | 抽检字节 | 耗时 |
| --- | --- | --- | --- | --- | --- |
| 影视·ikun | ok | 14 轮 | 3/1466 | 1299832 | 2354ms |
| 影视·360 | ok | 43 轮 | 3/970 | 2574352 | 14667ms |
| 影视·如意 | ok | 8 轮 | 3/40 | 3336812 | 5891ms |
| 影视·大众 | ok | 14 轮 | 3/874 | 1471696 | 2210ms |
| 影视·红牛 | ok | 9 轮 | 3/625 | 1055472 | 4409ms |
| 影视·66360* | ok | 9 轮 | 3/970 | 2574352 | 14630ms |
| 影视·猫眼资源CMS | ok | 2 轮 | 3/477 | 2669488 | 4176ms |
| 影视·猫眼B | ok | 2 轮 | 3/477 | 2669488 | 3843ms |
| 动漫·仓腾讯B站 | ok | 14 轮 | 3/337 | 4767079 | 3530ms |

## 各源状态

| 源 | 站点 | 新增 | 耗时 | 状态 |
| --- | --- | --- | --- | --- |
| 高天流云 | 298 | 295 | 120ms | OK |
| 老刘备 | 234 | 229 | 184ms | OK |
| 分享者 | 168 | 164 | 158ms | OK |
| 王二小放牛娃 | 99 | 98 | 2113ms | OK |
| 香雅晴 | 48 | 46 | 166ms | OK |
| 俊佬 | 24 | 23 | 1324ms | OK |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃饭太硬线路 | - | 0 | 6525ms | 失败：ValueError: not json | head=����..JFIF..........��.�............ . . .... ................!...!.1&""&18/-/8D==DVQVpp�........... |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃肥猫线路 | 43 | 39 | 6525ms | OK |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃摸鱼线路 | 100 | 96 | 6525ms | OK |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃王二小线路 | 99 | 0 | 6525ms | OK |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃短剧专线 | - | 0 | 6525ms | 失败：URLError: <urlopen error timed out> |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃儿童专线 | - | 0 | 6525ms | 失败：ValueError: not json | head=�PNG  . ... IHDR...x...�.....����....sRGB.��.�....sBIT....|.d�.. .IDATx���Y�e�u��[{8Ýr�.3@....��lY�Z |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃饭太硬备用 | - | 0 | 6525ms | 失败：ValueError: not json | head=����..JFIF..........��.�............ . . .... ................!...!.1&""&18/-/8D==DVQVpp�........... |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃肥猫备用 | 43 | 1 | 6525ms | OK |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃摸鱼备用 | 100 | 0 | 6525ms | OK |
| 无邪 / 💚无邪优选仓🍭热门推荐🍭 / 🚀无邪┃王二小备用 | 99 | 0 | 6525ms | OK |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃饭太硬线路 | - | 0 | 6525ms | 失败：ValueError: not json | head=����..JFIF..........��.�............ . . .... ................!...!.1&""&18/-/8D==DVQVpp�........... |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃肥猫线路 | 43 | 0 | 6525ms | OK |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃摸鱼线路 | 100 | 0 | 6525ms | OK |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃王二小线路 | 99 | 0 | 6525ms | OK |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃短剧专线 | - | 0 | 6525ms | 失败：URLError: <urlopen error timed out> |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃儿童专线 | - | 0 | 6525ms | 失败：ValueError: not json | head=�PNG  . ... IHDR...x...�.....����....sRGB.��.�....sBIT....|.d�.. .IDATx���Y�e�u��[{8Ýr�.3@....��lY�Z |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃俊佬线路 | 24 | 0 | 6525ms | OK |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃老刘备线路 | 234 | 142 | 6525ms | OK |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃分享者线路 | 168 | 1 | 6525ms | OK |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃高天流云线路 | 298 | 287 | 6525ms | OK |
| 无邪 / 💛无邪聚合仓🍭聚合全网🍭 / 💎无邪┃香雅晴线路 | 48 | 35 | 6525ms | OK |
| 肥猫 | 43 | 0 | 368ms | OK |
| 饭太硬 | 49 | 48 | 80ms | OK |
| 小米 | 36 | 27 | 97ms | OK |
| 肥猫(iptv) | 61 | 36 | 76ms | OK |
| 菜妮丝 | 104 | 85 | 71ms | OK |
| 王二小(iptv) | 86 | 77 | 96ms | OK |
| 小虎斑 | 88 | 85 | 82ms | OK |
| 摸鱼儿 | 107 | 81 | 114ms | OK |
| PG | 106 | 91 | 90ms | OK |
| 欧歌 | 106 | 72 | 100ms | OK |
| 潇洒 | 160 | 105 | 106ms | OK |
| 天微 | 97 | 77 | 95ms | OK |
| 天天开心 | 126 | 90 | 104ms | OK |
| 香雅情(iptv) | 55 | 39 | 103ms | OK |
| 南风 | 78 | 56 | 100ms | OK |
| 骚零 | 37 | 17 | 101ms | OK |
| 白嫖 | 9 | 8 | 87ms | OK |
| OK | 76 | 71 | 71ms | OK |
| 戏曲音乐 | 10 | 10 | 92ms | OK |
| 短剧频道 | 35 | 35 | 57ms | OK |
| 少儿频道 | 30 | 30 | 85ms | OK |
| 动漫频道 | 19 | 16 | 86ms | OK |
| iptv365直播 | 4 | 4 | 61ms | OK |
| 老刘备(liucn) | 234 | 142 | 486ms | OK |
| 小马 | 62 | 35 | 7838ms | OK |
| 影仓 | 33 | 31 | 665ms | OK |
| 小盒子单仓 | 123 | 85 | 468ms | OK |
| 小盒子4K | 53 | 39 | 217ms | OK |
| 小盒子多仓 / 🚀小盒子 | 123 | 0 | 7613ms | OK |
| 小盒子多仓 / 🐔肥猫 | - | 0 | 7613ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 小盒子多仓 / 🐟 摸 鱼 | 100 | 0 | 7613ms | OK |
| 小盒子多仓 / 🍯毒盒 | - | 0 | 7613ms | 失败：URLError: <urlopen error [Errno -5] No address associated with hostname> |
| 小盒子多仓 / 🍯PG线路 | - | 0 | 7613ms | 失败：HTTPError: HTTP Error 403: Forbidden |
| 小盒子多仓 / 🍯影视仓 | - | 0 | 7613ms | 失败：HTTPError: HTTP Error 401:  |
| 小盒子多仓 / 🦆神仙线路 | - | 0 | 7613ms | 失败：URLError: <urlopen error [Errno -2] Name or service not known> |
| 小盒子多仓 / 🦆俊于 | 24 | 0 | 7613ms | OK |
| 小盒子多仓 / 😹影视资源 | - | 0 | 7613ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<!DOCTYPE html> <html><head> .<meta name="robots" content="noarchive">     <meta http-equiv="Content |
| 小盒子多仓 / 😹玄珠 | - | 0 | 7613ms | 失败：HTTPError: HTTP Error 403: Forbidden |
| 小盒子多仓 / 😹吾爱 | - | 0 | 7613ms | 失败：URLError: <urlopen error timed out> |
| 小盒子多仓 / 😹动漫城 | 27 | 23 | 7613ms | OK |
| 小盒子多仓 / 🚀喵影视 | - | 0 | 7613ms | 失败：URLError: <urlopen error [Errno -5] No address associated with hostname> |
| 小盒子多仓 / 🚀摸鱼 | 100 | 0 | 7613ms | OK |
| 小盒子多仓 / 🚀小马 | 62 | 0 | 7613ms | OK |
| 小盒子多仓 / 🦉飘零 | - | 0 | 7613ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 小盒子多仓 / 🐹dxawi | - | 0 | 7613ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 小盒子多仓 / 🍯HG | 10 | 6 | 7613ms | OK |
| 拾光多仓 / SVIP📚在线 | 246 | 201 | 2510ms | OK |
| 拾光多仓 / 备用📚在线 | - | 0 | 2510ms | 失败：URLError: <urlopen error [Errno -2] Name or service not known> |
| 拾光多仓 / VIP📚在线 | 246 | 154 | 2510ms | OK |
| 拾光多仓 / 小米📚在线 | - | 0 | 2510ms | 失败：URLError: <urlopen error [Errno -3] Temporary failure in name resolution> |
| 拾光多仓 / 动漫城📚在线 | 27 | 0 | 2510ms | OK |
| 拾光多仓 / 喵影视📚在线 | - | 0 | 2510ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 拾光多仓 / 小脑斧📚在线 | - | 0 | 2510ms | 失败：HTTPError: HTTP Error 401:  |
| 拾光多仓 / 小虎斑📚在线 | 139 | 137 | 2510ms | OK |
| 拾光多仓 / 潇洒📚在线 | - | 0 | 2510ms | 失败：HTTPError: HTTP Error 404:  |
| 拾光多仓 / 肥猫📚在线 | - | 0 | 2510ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<!DOCTYPE html> <html lang="en"> <head> <meta charset="utf-8"> <meta name="viewport" content="width= |
| 拾光多仓 / 欧歌📚在线 | - | 0 | 2510ms | 失败：HTTPError: HTTP Error 403: Forbidden |
| 拾光多仓 / 乐哥📚在线 | - | 0 | 2510ms | 失败：URLError: <urlopen error [Errno -2] Name or service not known> |
| 拾光多仓 / 老虎📚在线 | - | 0 | 2510ms | 失败：URLError: <urlopen error [Errno -2] Name or service not known> |
| 拾光多仓 / Clun📚在线 | 110 | 88 | 2510ms | OK |
| 拾光多仓 / O  K📚在线 | - | 0 | 2510ms | 失败：URLError: <urlopen error [Errno -5] No address associated with hostname> |
| 拾光多仓 / 俊佬📚在线 | 24 | 0 | 2510ms | OK |
| 拾光多仓 / 短剧📚在线 | - | 0 | 2510ms | 失败：URLError: <urlopen error timed out> |
| 拾光多仓 / 驸马📚在线 | - | 0 | 2510ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 拾光多仓 / 南风📚在线 | 101 | 93 | 2510ms | OK |
| 拾光多仓 / 二小📚在线 | 99 | 0 | 2510ms | OK |
| 拾光多仓 / 毒盒📚在线 | - | 0 | 2510ms | 失败：URLError: <urlopen error [Errno -5] No address associated with hostname> |
| 拾光多仓 / 心魔📚在线 | 151 | 142 | 2510ms | OK |
| 拾光多仓 / D佬📚在线 | - | 0 | 2510ms | 失败：HTTPError: HTTP Error 401:  |
| 拾光多仓 / 小马📚在线 | 62 | 0 | 2510ms | OK |
| 拾光多仓 / 星辰📚在线 | - | 0 | 2510ms | 失败：HTTPError: HTTP Error 403: Forbidden |
| 拾光多仓 / 龙伊📚在线 | - | 0 | 2510ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<!DOCTYPE html> <html lang="en"> .<head> ..<meta name="360-analysis-id" content="1k1c1k1e39331c2v">  |
| 拾光多仓 / 寳盒📚在线 | 77 | 68 | 2510ms | OK |
| 拾光多仓 / 挺好📚在线 | 48 | 30 | 2510ms | OK |
| 拾光多仓 / 传说📚在线 | - | 0 | 2510ms | 失败：URLError: <urlopen error [Errno 104] Connection reset by peer> |
| 拾光多仓 / 多多📚在线 | - | 0 | 2510ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 拾光多仓 / 分享📚在线 | - | 0 | 2510ms | 失败：ValueError: not json | head={ // 每日一言 (随机显示欢迎语) "dairyWords": [{     "name": "rating",     "request": {      "method": "GET",    |
| 拾光多仓 / 蓝天📚在线 | - | 0 | 2510ms | 失败：HTTPError: HTTP Error 423: Locked |
| 拾光多仓 / 青龙📚在线 | - | 0 | 2510ms | 失败：HTTPError: HTTP Error 423: Locked |
| 拾光多仓 / 黄金📚在线 | - | 0 | 2510ms | 失败：ValueError: not json | head=�PNG  . ... IHDR...�...�......�1?....sRGB.��.�....sBIT....|.d�.. .IDATx��I�e�u����Ϲ��/��l.I�4�T�T.<� |
| 拾光多仓 / 道长📚在线 | - | 0 | 2510ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 拾光多仓 / PG📚在线 | - | 0 | 2510ms | 失败：HTTPError: HTTP Error 403: Forbidden |
| 拾光多仓 / 真訫📚在线 | - | 0 | 2510ms | 失败：HTTPError: HTTP Error 403: Forbidden |
| 拾光多仓 / 琉芸📚在线 | - | 0 | 2510ms | 失败：HTTPError: HTTP Error 403: Forbidden |
| 拾光多仓 / 月光📚在线 | 77 | 1 | 2510ms | OK |
| 拾光多仓 / 雷霆📚在线 | 1063 | 1046 | 2510ms | OK |
| 拾光多仓 / 小凯📚在线 | 28 | 17 | 2510ms | OK |
| 拾光多仓 / 公子📚在线 | - | 0 | 2510ms | 失败：URLError: <urlopen error [Errno -2] Name or service not known> |
| 拾光多仓 / 短剧📚在线 | - | 0 | 2510ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.1//EN" "http://www.w3.org/TR/xhtml11/DTD/xhtml11.dtd"> <h |
| 拾光多仓 / 特别📚在线 | - | 0 | 2510ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 拾光多仓 / 蜂蜜📚在线 | - | 0 | 2510ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<!DOCTYPE html> <html lang="en"> <head>     <meta charset="UTF-8">     <meta name="viewport" content |
| 拾光多仓 / 传说📚在线 | - | 0 | 2510ms | 失败：ValueError: not json | head=.//资源来自网络，南风的jar加上其他大神资源，介意请联系删除。  {  "sites":[          {"key":"t42直播转点播","name":"♥️Q群621399056","t |
| 拾光多仓 / 多多📚在线 | - | 0 | 2510ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<html> <head><title>404 Not Found</title></head> <body> <center><h1>404 Not Found</h1></center> <hr> |
| 拾光多仓 / 刺刺📚在线 | - | 0 | 2510ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 拾光多仓 / 剧场📚在线 | - | 0 | 2510ms | 失败：URLError: <urlopen error [Errno -2] Name or service not known> |
| 拾光多仓 / 听书📚在线 | - | 0 | 2510ms | 失败：URLError: <urlopen error [Errno -2] Name or service not known> |
| 拾光多仓 / CandyMu📚在线 | 64 | 57 | 2510ms | OK |
| 拾光多仓 / 欧歌备用📚在线 | - | 0 | 2510ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 拾光多仓 / 各种网盘📚在线 | - | 0 | 2510ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 拾光多仓 / 请勿贩卖📚在线 | 19 | 18 | 2510ms | OK |
| 挺好分享多仓 / 📛挺好分享 | 48 | 0 | 4324ms | OK |
| 挺好分享多仓 / 🍳挺好丨讴歌线路 | - | 0 | 4324ms | 失败：HTTPError: HTTP Error 403: Forbidden |
| 挺好分享多仓 / 🐯小虎斑线路 | 139 | 0 | 4324ms | OK |
| 挺好分享多仓 / 🚀One线路 | - | 0 | 4324ms | 失败：HTTPError: HTTP Error 403: Forbidden |
| 挺好分享多仓 / 🚀南风线路 | - | 0 | 4324ms | 失败：URLError: <urlopen error [Errno -2] Name or service not known> |
| 挺好分享多仓 / 🚀刘伟线路 | - | 0 | 4324ms | 失败：HTTPError: HTTP Error 403: Forbidden |
| 挺好分享多仓 / 🚀剪影线路 | - | 0 | 4324ms | 失败：HTTPError: HTTP Error 403: Forbidden |
| 挺好分享多仓 / 🚀讴歌线路 | 12 | 5 | 4324ms | OK |
| 挺好分享多仓 / 🚀小虎斑线 | - | 0 | 4324ms | 失败：URLError: <urlopen error [Errno -2] Name or service not known> |
| 挺好分享多仓 / 🚀小米线路 | - | 0 | 4324ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 挺好分享多仓 / 🚀王二小线 | 99 | 0 | 4324ms | OK |
| 挺好分享多仓 / 🚀潇洒专线 | - | 0 | 4324ms | 失败：HTTPError: HTTP Error 404:  |
| 挺好分享多仓 / 🚀摸鱼线路 | - | 0 | 4324ms | 失败：ValueError: not json（返回的是图片/二进制，不是配置） | head=<!-- 886363719084 --> <!DOCTYPE html> <html lang="en"> <head>     <meta charset="utf-8">     <meta n |
| 挺好分享多仓 / 🚀环宇轩线 | - | 0 | 4324ms | 失败：HTTPError: HTTP Error 401:  |
| 挺好分享多仓 / 🚀小苹果线 | - | 0 | 4324ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 挺好分享多仓 / 🚀驸马线路 | - | 0 | 4324ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 挺好分享多仓 / 🚀拾光线路 | - | 0 | 4324ms | 失败：HTTPError: HTTP Error 401:  |
| 挺好分享多仓 / 🚀宝盒线路 | - | 0 | 4324ms | 失败：URLError: <urlopen error [Errno -2] Name or service not known> |
| 挺好分享多仓 / 🚀小马线路 | 62 | 0 | 4324ms | OK |
| 挺好分享多仓 / 🚀俊佬在线 | 24 | 0 | 4324ms | OK |
| 挺好分享多仓 / 🚀分享者线 | - | 0 | 4324ms | 失败：ValueError: not json | head={ // 每日一言 (随机显示欢迎语) "dairyWords": [{     "name": "rating",     "request": {      "method": "GET",    |
| 挺好分享多仓 / 🚀老刘线路 | - | 0 | 4324ms | 失败：URLError: <urlopen error [Errno -2] Name or service not known> |
| 挺好分享多仓 / 🚀传说线路 | - | 0 | 4324ms | 失败：URLError: <urlopen error [Errno 104] Connection reset by peer> |
| 挺好分享多仓 / 🚀蓝天线路 | - | 0 | 4324ms | 失败：HTTPError: HTTP Error 423: Locked |
| 挺好分享多仓 / 🚀高天流云 | 298 | 1 | 4324ms | OK |
| 挺好分享多仓 / 🚀俊佬线路 | 24 | 0 | 4324ms | OK |
| 挺好分享多仓 / 🚀毒盒线路 | - | 0 | 4324ms | 失败：URLError: <urlopen error [Errno -5] No address associated with hostname> |
| 挺好分享多仓 / 📛公众号丨挺好分享 | - | 0 | 4324ms | 失败：URLError: <urlopen error [Errno 111] Connection refused> |
| 挺好分享多仓 / 🌠公众号丨挺好专享 | - | 0 | 4324ms | 失败：URLError: <urlopen error [Errno 111] Connection refused> |
| 挺好分享多仓 / 🚀青龙影线 | - | 0 | 4324ms | 失败：HTTPError: HTTP Error 423: Locked |
| 挺好分享多仓 / 🍨饭硬专线 | - | 0 | 4324ms | 失败：ValueError: not json | head=����..JFIF..........��.�............ . . .... ................!...!.1&""&18/-/8D==DVQVpp�........... |
| 挺好分享多仓 / 🚀短剧大全 | - | 0 | 4324ms | 失败：URLError: <urlopen error timed out> |
| tvbox-probe 精选 | 77 | 8 | 142ms | OK |
| ysc-api 聚合 | 29 | 26 | 130ms | OK |
| 酒店电视 | 8 | 1 | 135ms | OK |
| 牛虎精选 | 198 | 117 | 116ms | OK |
| qist 家庭电视 | 153 | 54 | 141ms | OK |
| Inliang 自建综合 | 509 | 357 | 129ms | OK |
| 影视仓自用多仓 / Qist 自用点播 | 153 | 38 | 107ms | OK |
| 影视仓自用多仓 / 饭太硬（Qist维护） | 49 | 7 | 107ms | OK |
| 影视仓自用多仓 / 潇洒（Qist维护） | 106 | 5 | 107ms | OK |
| 影视仓自用多仓 / 高天流云 PG | 135 | 38 | 107ms | OK |
| 影视仓自用多仓 / 高天流云 FTY | 51 | 21 | 107ms | OK |
| 影视仓自用多仓 / Gaoops点播 | 52 | 15 | 107ms | OK |
| 影视仓自用多仓 / Ray（dxawi） | - | 0 | 107ms | 失败：HTTPError: HTTP Error 404: Not Found |
| 影视仓自用多仓 / 王二小（维护镜像） | 99 | 0 | 107ms | OK |
| 影视仓自用多仓 / 544609136 合并仓（777站，含网盘/P2P） | 777 | 421 | 107ms | OK |
| 影视仓自用多仓 / Qist 综合仓（163站） | 154 | 1 | 107ms | OK |
| 影视仓自用多仓 / Jinenge 内置源（59站） | 59 | 13 | 107ms | OK |
| TV_Box 996 多仓 / 肥猫 | 43 | 0 | 501ms | OK |
| TV_Box 996 多仓 / 王二小 | 99 | 0 | 501ms | OK |
| TV_Box 996 多仓 / 老刘备 | 234 | 0 | 501ms | OK |
| TV_Box 996 多仓 / 小马 | 62 | 0 | 501ms | OK |
| TV_Box 996 多仓 / 4K小盒子 | 53 | 0 | 501ms | OK |
| TV_Box 996 多仓 / 小盒子单仓 | 123 | 0 | 501ms | OK |
| TV_Box 996 多仓 / 俊佬 | 24 | 0 | 501ms | OK |
| TV_Box 996 多仓 / 喵喵 | 77 | 37 | 501ms | OK |
| TV_Box 996 多仓 / 宝盒汇·月光宝盒 | - | 0 | 501ms | 失败：ValueError: not json | head=242331323334353623246b5c5d2830751a9abb67b13cfc35a0fa2249a3fb03283679878f298fbbe0c5e7f8d83c2a9d8dbb6f |
| 每日同步聚合 | 1814 | 494 | 489ms | OK |
| CatTV 自动配置 | 3 | 1 | 275ms | OK |
| fans 配置聚合 / 家庭电视版（无直播·推荐） | 135 | 4 | 73ms | OK |
| fans 配置聚合 / 聚合大仓（片源最多） | 520 | 145 | 73ms | OK |
| fans 配置聚合 / 大合集 | 182 | 162 | 73ms | OK |
| fans 配置聚合 / 牛虎 | 162 | 3 | 73ms | OK |
| fans 配置聚合 / 采集站合集 | 36 | 11 | 73ms | OK |
| fans 配置聚合 / 电视自用 | 136 | 1 | 73ms | OK |
| fans 配置聚合 / 小而精 | 108 | 49 | 73ms | OK |
| fans 配置聚合 / 极简 | 58 | 50 | 73ms | OK |
| 智选多仓线路 | 217 | 92 | 234ms | OK |
| 私人影院 | 109 | 45 | 196ms | OK |

> 329 个站点的爬虫文件返回 404/410，已移出聚合搜索（仍可在站点列表中打开）。

## 站点排序（前 20，即首页与列表头部）

| # | 站点 | 分数 | 依据 |
| --- | --- | --- | --- |
| 1 | 拾光·❤ikun资源 | 104.0 | http+34 影视+10 4源+6 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 2 | fans·360资源站采集接口 | 103.0 | http+34 无jar+8 影视+10 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 3 | 拾光·360｜采集 | 101.0 | http+34 影视+10 11源+6 搜索精准+12 播放实测通过+8 接口通+20 较快+3 |
| 4 | 拾光·ikun | 采集 | 101.0 | http+34 影视+10 2源+3 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 5 | 拾光·如意｜采集 | 101.0 | http+34 影视+10 3源+6 搜索精准+12 播放实测通过+8 接口通+20 较快+3 |
| 6 | 小盒4K·🐓┃爱坤┃资源 | 101.0 | http+34 影视+10 4源+6 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 7 | 牛虎·大众影视 | 101.0 | http+34 影视+10 3源+6 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 8 | 自用·360资源 | 98.0 | http+34 影视+10 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 9 | 自用·360资源 | 98.0 | http+34 影视+10 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 10 | 自用·如意资源 | 98.0 | http+34 影视+10 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 11 | 自用·红牛影视② | 98.0 | http+34 影视+10 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 12 | 自用·🍀如意资源 | 98.0 | http+34 影视+10 2源+3 搜索精准+12 播放实测通过+8 接口通+20 较快+3 |
| 13 | 自用·🎬红牛资源┃超清极速 | 98.0 | http+34 影视+10 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 14 | 自建·🍀｜360｜采集 | 98.0 | http+34 影视+10 3源+6 搜索精准+12 播放实测通过+8 接口通+20 较快+3 |
| 15 | fans·淘片资源 | 95.0 | http+34 无jar+8 影视+10 搜索精准+12 接口通+20 极速+6 |
| 16 | 同步·🅱️iKun资源 | 95.0 | http+34 影视+10 搜索精准+12 播放实测通过+8 接口通+20 较快+3 |
| 17 | 同步·🅱️爱坤影视 | 95.0 | http+34 影视+10 2源+3 搜索精准+12 播放实测通过+8 接口通+20 较快+3 |
| 18 | 智选·红牛资源·hnm3u8 | 95.0 | http+34 影视+10 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 19 | 智选·红牛采集 | 95.0 | http+34 影视+10 搜索精准+12 播放实测通过+8 接口通+20 极速+6 |
| 20 | 分享·💖分享卫士 | 92.5 | http+34 14源+6 搜索精准+12 播放实测通过+8 接口通+20 较快+3 |

排序口径：接口类型 + jar 成本 + 跨源收录 + CMS 探活/速度 + 搜索实测 − 工具类站点 − 搜索杂乱 − 爬虫失效，同分按源优先级。首页另需三类覆盖。
