# -*- coding: utf-8 -*-
"""封神 S2 人物页：归山补齐 + 法宝主人 + 已有关目。不灌 365，不建十天君。"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "src/content/characters/封神演义"

PAGES: dict[str, str] = {
    "金吒.md": """---
id: 金吒
type: character
name: 金吒
aliases: []
gender: 男
book: 封神演义
faction: 阐教
first_appear: 第12回
status: 重要
tags:
- 阐教
- 陈塘关
relations:
- target: 李靖
  type: 父子
- target: 哪吒
  type: 兄弟
- target: 木吒
  type: 兄弟
summary: 陈塘关李靖长子。第12回点名。第100回与哪吒等七人归山。
weight: 60
结局: 第100回与李靖、哪吒等七人南郊归山，肉身成圣。不在封神榜。
---

## 身份

陈塘关李靖长子。本页是 **封神演义** 人物。

## 主要关系

- 父 [[李靖]]
- 弟 [[木吒]] · [[哪吒]]

## 关键情节

- 第12回与木吒并点名（第12回）。
- 第100回南郊归山（第100回）。

## 评析

归山七人之一。不在封神榜。勿写成西游托塔部将。对照 [[跨书哪吒对照]]。
""",
    "木吒.md": """---
id: 木吒
type: character
name: 木吒
aliases: []
gender: 男
book: 封神演义
faction: 阐教
first_appear: 第12回
status: 重要
tags:
- 阐教
- 陈塘关
relations:
- target: 李靖
  type: 父子
- target: 金吒
  type: 兄弟
- target: 哪吒
  type: 兄弟
summary: 陈塘关李靖次子。第12回点名。本页不是西游惠岸行者。
weight: 60
结局: 第100回与李靖、哪吒等七人南郊归山，肉身成圣。不在封神榜。
---

## 身份

陈塘关李靖次子。本页是 **封神演义** 人物，**不是**西游记木吒页。西游对照见 [/xiyouji/c/木吒](/xiyouji/c/木吒)。

## 主要关系

- 父 [[李靖]]
- 兄 [[金吒]]；弟 [[哪吒]]

## 关键情节

- 第12回与金吒并点名（第12回）。
- 第100回南郊归山（第100回）。

## 评析

归山七人之一。西游木吒是观音弟子惠岸，分书两页。对照 [[跨书哪吒对照]]。
""",
    "韦护.md": """---
id: 韦护
type: character
name: 韦护
aliases: []
gender: 男
book: 封神演义
faction: 阐教
first_appear: 第59回
status: 重要
tags:
- 阐教
relations:
- target: 姜子牙
  type: 同僚
  role: 助周
summary: 金庭山玉屋洞道行天尊门人。第59回下山助子牙。
weight: 60
结局: 第100回与李靖、哪吒等七人南郊归山，肉身成圣。不在封神榜。
---

## 身份

金庭山玉屋洞道行天尊门下。本页是 **封神演义** 人物。

## 主要关系

- 同僚 [[姜子牙]]

## 关键情节

- 第59回殷洪下山收四将一线，自报名下山助周（第59回）。
- 第100回南郊归山（第100回）。

## 评析

归山七人之一。不在封神榜。
""",
    "雷震子.md": """---
id: 雷震子
type: character
name: 雷震子
aliases: []
gender: 男
book: 封神演义
faction: 周
first_appear: 第10回
status: 重要
tags:
- 周
- 燕山
relations:
- target: 姬昌
  type: 父子
  role: 义子
- target: 姜子牙
  type: 同僚
summary: 姬昌燕山所收。云中子携去终南山。第100回归山。
weight: 70
结局: 第100回与李靖、哪吒等七人南郊归山，肉身成圣。不在封神榜。
---

## 身份

姬昌燕山所收雷震子，云中子携回终南山。本页是 **封神演义** 人物。

## 主要关系

- 义父 [[姬昌]]
- 同僚 [[姜子牙]]

## 关键情节

- 第10回姬伯燕山收雷震；云中子言七年後下山（第10回）。
- 第100回南郊归山（第100回）。

## 评析

归山七人之一。不在封神榜。
""",
    "女娲.md": """---
id: 女娲
type: character
name: 女娲
aliases:
- 女娲娘娘
gender: 女
book: 封神演义
first_appear: 第1回
status: 重要
tags:
- 女娲
relations:
- target: 纣王
  type: 敌对
summary: 第1回纣王进香题诗，女娲遣三妖。第97回缚三妖交子牙。
weight: 80
结局: 第97回缚狐狸、雉鸡、琵琶三妖，交子牙正法。不在封神榜。
---

## 身份

女娲娘娘。本页写百回演义，不是创世神话考据页。进香与三妖是百回层，见 [[平话与史记]]。

## 主要关系

- 第1回因题诗与 [[纣王]] 敌对

## 关键情节

- 第1回纣王女娲宫进香（第1回）。
- 第97回缚三妖交子牙（第97回）。

## 评析

伐纣神魔缘起。不入封神榜。大事记 [女娲宫进香](/fengshen/e/fs-e-nvwa)。
""",
    "老子.md": """---
id: 老子
type: character
name: 老子
aliases:
- 太上老君
gender: 男
book: 封神演义
faction: 阐教
first_appear: 第44回
status: 重要
tags:
- 阐教
- 玄都洞
relations:
- target: 元始天尊
  type: 师兄弟
- target: 通天教主
  type: 师兄弟
summary: 玄都洞。第77回一爇化三清入诛仙。太极图见法宝页。
关键物品:
- 太极图
weight: 80
结局: 第77–78回破诛仙；第84回破万仙。教主一侧，不入封神榜。
---

## 身份

大罗宫玄都洞。本页是 **封神演义** 人物。

## 主要关系

- 师兄弟 [[元始天尊]] · [[通天教主]]

## 关键情节

- 第44回子牙魂游，点名玄都洞（第44回）。
- 第77回老子一爇化三清（第77回）。
- 第78回会破诛仙阵（第78回）。
- 第84回破万仙阵（第84回）。

## 评析

三清一侧。太极图见 [[太极图]]。不入封神榜。
""",
    "广成子.md": """---
id: 广成子
type: character
name: 广成子
aliases: []
gender: 男
book: 封神演义
faction: 阐教
first_appear: 第9回
status: 重要
tags:
- 阐教
- 十二仙
relations:
- target: 元始天尊
  type: 师徒
  role: 弟子
- target: 殷郊
  type: 师徒
  role: 师
summary: 九仙山桃源洞。第46回破金光阵。殷郊是其门人。
关键物品:
- 番天印
weight: 70
结局: 第46回破金光阵；第63–65回殷郊说反、岐山受犁锄。不在封神榜。
---

## 身份

九仙山桃源洞。阐教十二仙之一。本页是 **封神演义** 人物。

## 主要关系

- 师尊 [[元始天尊]]
- 徒 [[殷郊]]

## 关键情节

- 第9回与赤精子过朝歌，见殷郊、殷洪顶上红光（第9回）。
- 第46回广成子破金光阵（第46回）。
- 第63回申公豹说反殷郊（第63回）。
- 第65回殷郊岐山受犁锄（第65回）。

## 评析

番天印见 [[番天印]]。不入封神榜。
""",
    "陆压.md": """---
id: 陆压
type: character
name: 陆压
aliases: []
gender: 男
book: 封神演义
first_appear: 第48回
status: 重要
tags:
- 闲人
relations:
- target: 姜子牙
  type: 同僚
- target: 赵公明
  type: 敌对
summary: 西昆仑闲人。第48回献钉头七箭书射赵公明。
关键物品:
- 钉头七箭书
- 陆压葫芦
weight: 65
结局: 第48回献计射公明。不在封神榜。
---

## 身份

西昆仑闲人，姓陆名压。本页是 **封神演义** 人物。钉头七箭是小说咒杀，不是商周巫蛊信史。

## 主要关系

- 助 [[姜子牙]]
- 敌对 [[赵公明]]

## 关键情节

- 第48回陆压献计射公明（第48回）。
- 第49回公明死（第49回）。

## 评析

法宝见 [[钉头七箭书]] · [[陆压葫芦]]。不入封神榜。
""",
    "赵公明.md": """---
id: 赵公明
type: character
name: 赵公明
aliases: []
gender: 男
book: 封神演义
faction: 截教
first_appear: 第46回
status: 重要
tags:
- 截教
- 峨嵋
relations:
- target: 闻仲
  type: 朋友
- target: 云霄
  type: 姐妹
- target: 陆压
  type: 敌对
summary: 峨嵋山罗浮洞。闻仲请下山。钉头七箭而死。
关键物品:
- 定海珠
weight: 70
结局: 第48–49回钉头七箭而死。第99回封金龙如意正一龙虎玄坛真君。
---

## 身份

峨嵋山罗浮洞。截教。本页是 **封神演义** 人物。榜上神位见 [/fengshen/bang](/fengshen/bang)，不写入身份栏当祀典。

## 主要关系

- [[闻仲]] 请其下山
- 妹 [[云霄]]
- 敌对 [[陆压]]

## 关键情节

- 第46回闻仲往峨嵋请赵公明（第46回）。
- 第47回祭定海珠；往三仙岛借金蛟剪（第47回）。
- 第48回陆压献计；第49回死（第48–49回）。

## 评析

定海珠、金蛟剪见法宝页。神位是小说封赠。
""",
    "云霄.md": """---
id: 云霄
type: character
name: 云霄
aliases: []
gender: 女
book: 封神演义
faction: 截教
first_appear: 第48回
status: 重要
tags:
- 截教
- 三霄
relations:
- target: 赵公明
  type: 姐妹
summary: 三仙岛。第50回与琼霄、碧霄摆天河阵。混元金斗是其宝。
关键物品:
- 混元金斗
- 金蛟剪
weight: 68
结局: 第51回天河阵破。第99回封感应世仙姑。
---

## 身份

三仙岛云霄。截教。第5回「冲透云霄」是云气，不是此人。本页是 **封神演义** 人物。

## 主要关系

- 兄 [[赵公明]]

## 关键情节

- 第48回公明临终唤云霄诸妹（第48回）。
- 第50回叁姑计摆天河阵（第50回）。
- 第51回老子、元始破阵（第51回）。

## 评析

第99回原文：混元金斗即人间之净桶。见 [[混元金斗]]。不把坑三姑写成民俗考据页。
""",
    "惧留孙.md": """---
id: 惧留孙
type: character
name: 惧留孙
aliases: []
gender: 男
book: 封神演义
faction: 阐教
first_appear: 第44回
status: 重要
tags:
- 阐教
- 十二仙
relations:
- target: 元始天尊
  type: 师徒
  role: 弟子
- target: 土行孙
  type: 师徒
  role: 师
summary: 夹龙山飞云洞。第45回以困仙绳破地烈阵。土行孙是其门人。
关键物品:
- 困仙绳
weight: 62
结局: 第45回破地烈阵。第44回名单夹注「後入释成佛」，不另建西游佛页。不在封神榜。
---

## 身份

夹龙山飞云洞。阐教十二仙之一。本页是 **封神演义** 人物。

## 主要关系

- 师尊 [[元始天尊]]
- 徒 [[土行孙]]

## 关键情节

- 第44回十二仙名单点名，夹注後入释成佛（第44回）。
- 第45回困仙绳破地烈阵（第45回）。
- 第68回作偈，知土行孙将死於张奎（第68回）。

## 评析

夹注不改挂西游。困仙绳见 [[困仙绳]]。不入封神榜。
""",
    "燃灯道人.md": """---
id: 燃灯道人
type: character
name: 燃灯道人
aliases:
- 燃灯
gender: 男
book: 封神演义
faction: 阐教
first_appear: 第14回
status: 重要
tags:
- 阐教
relations:
- target: 姜子牙
  type: 同僚
summary: 灵鹫山元觉洞。第14回见李靖。後议破十绝、会万仙。
weight: 75
结局: 第45回起议破十绝；第84回破万仙。不在封神榜。
---

## 身份

灵鹫山元觉洞燃灯道人。本页是 **封神演义** 人物。

## 主要关系

- 助 [[姜子牙]]

## 关键情节

- 第14回太乙请至陈塘，见李靖（第14回）。
- 第45回议破十绝阵（第45回）。
- 第84回破万仙阵（第84回）。

## 评析

十绝脊骨见 [[十绝阵]]。不入封神榜。
""",
    "殷郊.md": """---
id: 殷郊
type: character
name: 殷郊
aliases: []
gender: 男
book: 封神演义
faction: 商
first_appear: 第1回
status: 重要
tags:
- 商
- 太岁
relations:
- target: 纣王
  type: 父子
- target: 广成子
  type: 师徒
  role: 弟子
summary: 纣王子。广成子门人。第63回被申公豹说反，第65回岐山受犁锄。
weight: 70
结局: 第65回岐山受犁锄。第99回封值年岁君太岁。
---

## 身份

纣王之子。先在广成子门下，後说反伐周。faction 记说反後的商。底本第99回谢恩或作殷郏，wiki 用殷郊。

## 主要关系

- 父 [[纣王]]
- 师 [[广成子]]
- 说反关目见 [[申公豹]]

## 关键情节

- 第1回与殷洪参谒，女娲见顶上红光（第1回）。
- 第63回申公豹说反殷郊（第63回）。
- 第65回殷郊岐山受犁锄（第65回）。

## 评析

专题 [[申公豹说反]]。神位见 [/fengshen/bang](/fengshen/bang)。
""",
    "黄天化.md": """---
id: 黄天化
type: character
name: 黄天化
aliases: []
gender: 男
book: 封神演义
faction: 周
first_appear: 第31回
status: 重要
tags:
- 周
- 丙灵
relations:
- target: 黄飞虎
  type: 父子
- target: 姜子牙
  type: 同僚
summary: 黄飞虎之子。清虚道德真君门人。第69回金鸡岭死於高继能。
weight: 65
结局: 第69回金鸡岭被高继能刺死。第99回封管理三山正神丙灵公。
---

## 身份

武成王黄飞虎之子。本页是 **封神演义** 人物。

## 主要关系

- 父 [[黄飞虎]]
- 同僚 [[姜子牙]]

## 关键情节

- 第31回真君遣下山救父（第31回）。
- 第69回金鸡岭先行，被高继能刺死，灵魂赴封神台（第69回）。

## 评析

神位见 [/fengshen/bang](/fengshen/bang)。
""",
    "土行孙.md": """---
id: 土行孙
type: character
name: 土行孙
aliases: []
gender: 男
book: 封神演义
faction: 周
first_appear: 第52回
status: 重要
tags:
- 周
- 地行
relations:
- target: 惧留孙
  type: 师徒
  role: 弟子
- target: 邓婵玉
  type: 夫妻
- target: 姜子牙
  type: 同僚
summary: 惧留孙门人。第55回归周。第87回与邓婵玉阵亡。
weight: 62
结局: 第87回土行孙夫妻阵亡。第99回封土府星。
---

## 身份

夹龙山飞云洞惧留孙门人。地行。faction 记归周後的周。本页是 **封神演义** 人物。

## 主要关系

- 师 [[惧留孙]]
- 妻 [[邓婵玉]]
- 同僚 [[姜子牙]]

## 关键情节

- 第52回绝龙岭一线，申公豹遇土行孙（第52回）。
- 第55回土行孙归服西岐（第55回）。
- 第68回惧留孙作偈，言其将死於张奎（第68回）。
- 第87回土行孙夫妻阵亡（第87回）。

## 评析

困仙绳是其师宝，见 [[惧留孙]]。神位见 [/fengshen/bang](/fengshen/bang)。
""",
    "崇黑虎.md": """---
id: 崇黑虎
type: character
name: 崇黑虎
aliases:
- 曹州侯
gender: 男
book: 封神演义
faction: 周
first_appear: 第3回
status: 重要
tags:
- 周
- 五岳
relations:
- target: 黄飞虎
  type: 同僚
- target: 姬发
  type: 君臣
summary: 崇侯虎之弟，曹州侯。後归周。第86回渑池与五岳同亡。
weight: 65
结局: 第86回渑池县被张奎所斩。第99回封南岳衡山司天昭圣大帝。
---

## 身份

曹州侯崇黑虎，崇侯虎之弟。faction 记归周後的周。本页是 **封神演义** 人物。

## 主要关系

- 同僚 [[黄飞虎]]
- 君臣 [[姬发]]

## 关键情节

- 第3回姬昌解围一线，出场助兄（第3回）。
- 第86回渑池县五岳归天（第86回）。

## 评析

与黄飞虎同回归天。神位见 [/fengshen/bang](/fengshen/bang)。
""",
    "邓婵玉.md": """---
id: 邓婵玉
type: character
name: 邓婵玉
aliases:
- 邓氏婵玉
gender: 女
book: 封神演义
faction: 周
first_appear: 第41回
status: 重要
tags:
- 周
relations:
- target: 土行孙
  type: 夫妻
summary: 邓九公之女。後归周，为土行孙妻。第87回夫妻阵亡。
weight: 55
结局: 第87回土行孙夫妻阵亡。第99回封六合星（榜作邓氏婵玉）。
---

## 身份

叁山关邓九公之女。faction 记归周後的周。榜上作邓氏婵玉。本页是 **封神演义** 人物。

## 主要关系

- 夫 [[土行孙]]

## 关键情节

- 第41回点名连胜南伯侯（第41回）。
- 第55回归周一线；第56回与土行孙成亲（第55–56回）。
- 第87回土行孙夫妻阵亡（第87回）。

## 评析

神位见 [/fengshen/bang](/fengshen/bang)。
""",
}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, text in PAGES.items():
        path = OUT / name
        path.write_text(text, encoding="utf-8")
        print("wrote", path.name)


if __name__ == "__main__":
    main()
