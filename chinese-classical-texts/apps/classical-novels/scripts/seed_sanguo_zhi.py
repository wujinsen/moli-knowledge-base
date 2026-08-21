#!/usr/bin/env python3
"""写入三国演义智计谱 event 页（subtype=stratagem，id=sgy-z-*）。

不改 chapters/ 原文。运行：
  python scripts/seed_sanguo_zhi.py
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "src" / "content" / "events" / "三国演义"

# prev/next 在写出时按 chapters[0] 串联
ROWS: list[dict] = [
    {
        "id": "sgy-z-lianhuan-diao",
        "title": "连环计（貂蝉）",
        "aliases": ["王司徒巧使连环计"],
        "planner": "王允",
        "kind": "连环",
        "outcome": "成",
        "layer": "演",
        "moral": "混",
        "related": "sgy-e-fengyi",
        "chapters": [8, 9],
        "locations": ["长安"],
        "characters": ["貂蝉", "吕布", "董卓"],
        "summary": "王允使貂蝉许吕布、献董卓，离间义父子，吕布刺卓于朝门。",
        "source": "008.md",
        "body": """## 结论

王允明言「今欲用连环计」，先许嫁吕布，后献董卓，令二人反颜。计成，董卓死（第8–9回）。

## 出处

第8回回目「王司徒巧使连环计　董太师大闹凤仪亭」。王允对貂蝉曰：「今欲用连环计，先将汝许嫁吕布，后献与董卓；汝于中取便，谍间他父子反颜，令布杀卓。」貂蝉答「妾若不报大义，死于万刃之下」（第8回）。

## 史/演

貂蝉与凤仪亭为演义关目。董卓为吕布所杀有史；美人连环的铺叙属演。

## 道/术

除卓以救「倒悬之危」近义；以歌姬为饵则近术。标 **混**。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-lianhuan-diao](/sanguo/zhi?focus=sgy-z-lianhuan-diao)
- 战役：[/sanguo/campaign?event=sgy-e-fengyi](/sanguo/campaign?event=sgy-e-fengyi)
- [[貂蝉]] · [[吕布]] · [[董卓]]
""",
    },
    {
        "id": "sgy-z-erhu",
        "title": "二虎竞食",
        "aliases": ["二虎竞食之计"],
        "planner": "荀彧",
        "kind": "离间",
        "outcome": "败",
        "layer": "演",
        "moral": "术",
        "related": "",
        "chapters": [14],
        "locations": ["徐州", "小沛", "许昌"],
        "characters": ["刘备", "吕布", "曹操"],
        "summary": "荀彧教曹操诏封刘备为徐州牧，密书令杀吕布；刘备以为不义，计败。",
        "source": "014.md",
        "body": """## 结论

荀彧名其计曰「二虎竞食」：诏命实授徐州，密书教杀吕布。刘备不从，曰「亦是不义」（第14回）。

## 出处

第14回。荀彧曰：「彧有一计，名曰二虎竞食之计。」刘备对张飞：「他势穷而来投我，我若杀之，亦是不义。」后实告吕布，誓「不为此不义之事」。

## 史/演

曹操、刘备、吕布徐州纠葛有史影；具名「二虎竞食」与密书劝杀为演义铺叙。

## 道/术

以诏命与密书令同盟相残，标 **术**。刘备拒行，故计 **败**。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-erhu](/sanguo/zhi?focus=sgy-z-erhu)
- [[刘备]] · [[吕布]] · [[曹操]]
""",
    },
    {
        "id": "sgy-z-quhu",
        "title": "驱虎吞狼",
        "aliases": ["驱虎吞狼之计"],
        "planner": "荀彧",
        "kind": "离间",
        "outcome": "成",
        "layer": "演",
        "moral": "术",
        "related": "",
        "chapters": [14],
        "locations": ["徐州", "小沛"],
        "characters": ["刘备", "吕布", "曹操"],
        "summary": "二虎不成，荀彧再献驱虎吞狼：激袁术攻备，诏备讨术，吕布遂生异心。",
        "source": "014.md",
        "body": """## 结论

荀彧曰「又有一计，名曰驱虎吞狼之计」：暗报袁术，复假诏使刘备讨术，令吕布生异心（第14回）。后吕布袭徐州，计成。

## 出处

第14回。操问「此计不成，奈何？」彧曰：「可暗令人往袁术处通问……公乃明诏刘备讨袁术。两边相并，吕布必生异心：此驱虎吞狼之计也。」

## 史/演

袁术、刘备、吕布互攻有史；计名与「假天子诏」的对白属演义。

## 道/术

假诏离间，标 **术**。与二虎对读：刘备守义则前计败，权术加码则后计成。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-quhu](/sanguo/zhi?focus=sgy-z-quhu)
- 上一计：[/sanguo/e/sgy-z-erhu](/sanguo/e/sgy-z-erhu)
- [[刘备]] · [[吕布]] · [[曹操]]
""",
    },
    {
        "id": "sgy-z-wuchao",
        "title": "乌巢烧粮",
        "aliases": ["劫乌巢孟德烧粮"],
        "planner": "许攸",
        "kind": "奇袭",
        "outcome": "成",
        "layer": "史核演饰",
        "moral": "混",
        "related": "sgy-e-guandu",
        "chapters": [30],
        "locations": ["官渡"],
        "characters": ["曹操", "袁绍"],
        "summary": "许攸弃袁投曹，献袭乌巢烧粮；曹操夜劫淳于琼，袁军遂溃。",
        "source": "030.md",
        "body": """## 结论

许攸献策：袁绍粮积乌巢，淳于琼无备，可诈称护粮而烧之。操自领五千夜袭，官渡遂定（第30回）。

## 出处

第30回回目「战官渡本初败绩　劫乌巢孟德烧粮」。许攸曰：「袁绍军粮辎重，尽积乌巢……乘间烧其粮草辎重，则绍军不三日将自乱矣。」

## 史/演

官渡烧粮有史核（《三国志》武帝纪、袁绍传）。许攸来奔、夜袭铺叙为演义层。

## 道/术

奇袭粮道是兵法正道；许攸因私怨叛主，故道德标 **混**。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-wuchao](/sanguo/zhi?focus=sgy-z-wuchao)
- 战役：[/sanguo/campaign?event=sgy-e-guandu](/sanguo/campaign?event=sgy-e-guandu)
- [[曹操]] · [[袁绍]]
""",
    },
    {
        "id": "sgy-z-shimian",
        "title": "十面埋伏",
        "aliases": ["十面埋伏之计"],
        "planner": "程昱",
        "kind": "疑兵",
        "outcome": "成",
        "layer": "演",
        "moral": "混",
        "related": "sgy-e-guandu",
        "chapters": [31],
        "locations": ["官渡"],
        "characters": ["曹操", "袁绍"],
        "summary": "程昱献十面埋伏，诱袁绍追至河上死战，仓亭大破袁军。",
        "source": "031.md",
        "body": """## 结论

程昱「献十面埋伏之计」，劝操退军河上，伏兵十队诱绍；袁军尸横遍野，绍吐血而走（第31回）。

## 出处

第31回。「程昱献十面埋伏之计，劝操退军于河上，伏兵十队，诱绍追至河上，『我军无退路，必将死战，可胜绍矣。』」

## 史/演

仓亭续战为演义铺叙；「十面埋伏」是小说计名，勿与楚汉典故坐实为史。

## 道/术

战场伏击近兵法；诱敌穷追近术。标 **混**。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-shimian](/sanguo/zhi?focus=sgy-z-shimian)
- [[曹操]] · [[袁绍]]
""",
    },
    {
        "id": "sgy-z-bowang",
        "title": "火烧博望",
        "aliases": ["博望坡军师初用兵"],
        "planner": "诸葛亮",
        "kind": "火攻",
        "outcome": "成",
        "layer": "演",
        "moral": "义",
        "related": "sgy-e-bowang",
        "chapters": [39],
        "locations": ["博望坡", "新野"],
        "characters": ["诸葛亮", "刘备", "赵云", "关羽", "张飞"],
        "summary": "诸葛亮初用兵，伏于豫山安林，博望坡火攻夏侯惇。",
        "source": "039.md",
        "body": """## 结论

孔明分派关张赵云，博望坡后放火；夏侯惇轻敌入狭，曹军大败。后人诗「初出茅庐第一功」（第39回）。

## 出处

第39回回目「荆州城公子三求计　博望坡军师初用兵」。孔明令关平、刘封「预备引火之物，于博望坡后两边等候……便可放火矣。」李典曰：「倘彼用火攻，奈何？」

## 史/演

刘备新野抗曹有史影；孔明「初出茅庐」火烧博望为演义成名关目。

## 道/术

弱军拒侵，火攻破敌，标 **义**。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-bowang](/sanguo/zhi?focus=sgy-z-bowang)
- 战役：[/sanguo/campaign?event=sgy-e-bowang](/sanguo/campaign?event=sgy-e-bowang)
- [[诸葛亮]] · [[刘备]] · [[赵云]]
""",
    },
    {
        "id": "sgy-z-jianggan",
        "title": "群英会蒋干中计",
        "aliases": ["蒋干盗书"],
        "planner": "周瑜",
        "kind": "反间",
        "outcome": "成",
        "layer": "演",
        "moral": "术",
        "related": "sgy-e-chibi",
        "chapters": [45],
        "locations": ["柴桑", "赤壁"],
        "characters": ["周瑜", "曹操"],
        "summary": "周瑜利用蒋干盗假书，曹操误杀蔡瑁、张允，自毁水军将才。",
        "source": "045.md",
        "body": """## 结论

第45回回目即「三江口曹操折兵　群英会蒋干中计」。瑜设群英会，故遗蔡张通敌伪书，干盗归，操斩水军都督。

## 出处

第45回。孔明后谓鲁肃：「这条计只好弄蒋干。曹操虽被一时瞒过，必然便省悟，只是不肯认错耳。」（第46回追述）

## 史/演

赤壁前夕杀蔡瑁、张允及蒋干盗书，均属演义。

## 道/术

反间杀将，标 **术**。为后续苦肉、连环、火攻清障。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-jianggan](/sanguo/zhi?focus=sgy-z-jianggan)
- 战役：[/sanguo/campaign?event=sgy-e-chibi](/sanguo/campaign?event=sgy-e-chibi)
- [[周瑜]] · [[曹操]]
""",
    },
    {
        "id": "sgy-z-caochuan",
        "title": "草船借箭",
        "aliases": ["用奇谋孔明借箭"],
        "planner": "诸葛亮",
        "kind": "借箭",
        "outcome": "成",
        "layer": "演",
        "moral": "混",
        "related": "sgy-e-chibi",
        "chapters": [46],
        "locations": ["赤壁", "柴桑"],
        "characters": ["诸葛亮", "周瑜", "鲁肃", "曹操"],
        "summary": "周瑜以监造十万箭为难孔明；孔明大雾中草船受箭，如期交令。",
        "source": "046.md",
        "body": """## 结论

瑜限三日造箭，欲借军法杀孔明。孔明借鲁肃二十只船，束草青幔，雾中逼曹寨；曹军放箭，得箭还纳（第46回）。

## 出处

第46回回目「用奇谋孔明借箭　献密计黄盖受刑」。孔明曰：「只消三日，便可拜纳十万枝箭。」又嘱：「船上皆用青布为幔，各束草千余个……第三日包管有十万枝箭。」

## 史/演

草船借箭是小说关目，不见陈寿纪传。标 **演**。

## 道/术

自救兼济军需近义；亦是瑜亮相忌下的权变，标 **混**。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-caochuan](/sanguo/zhi?focus=sgy-z-caochuan)
- 战役：[/sanguo/campaign?event=sgy-e-chibi](/sanguo/campaign?event=sgy-e-chibi)
- [[诸葛亮]] · [[周瑜]] · [[鲁肃]]
""",
    },
    {
        "id": "sgy-z-kurou",
        "title": "苦肉计",
        "aliases": ["黄盖受刑"],
        "planner": "周瑜、黄盖",
        "kind": "苦肉",
        "outcome": "成",
        "layer": "演",
        "moral": "混",
        "related": "sgy-e-chibi",
        "chapters": [46, 47],
        "locations": ["柴桑", "赤壁"],
        "characters": ["周瑜", "曹操"],
        "summary": "黄盖自请火攻诈降，周瑜当众杖责，阚泽下书，操终信之。",
        "source": "046.md",
        "body": """## 结论

瑜曰「君若肯行此苦肉计，则江东之万幸也」；次日杖黄盖五十。阚泽识为苦肉，献诈降书（第46–47回）。

## 出处

第46回。瑜：「不受些苦，彼如何肯信？」盖愿行。孔明谓鲁肃：「不用苦肉计，何能瞒过曹操？」阚泽问盖：「将军莫非……苦肉计乎？」第47回回目有「阚泽密献诈降书」；操亦曾识破「苦肉计」而仍中连环。

## 史/演

黄盖火攻诈降有传说层；当众毒打、阚泽下书的完整「苦肉计」为演义。

## 道/术

破曹近义，以自残欺敌近术。标 **混**。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-kurou](/sanguo/zhi?focus=sgy-z-kurou)
- 战役：[/sanguo/campaign?event=sgy-e-chibi](/sanguo/campaign?event=sgy-e-chibi)
- [[周瑜]] · [[曹操]]
""",
    },
    {
        "id": "sgy-z-lianhuan-pang",
        "title": "庞统连环计",
        "aliases": ["铁索连舟"],
        "planner": "庞统",
        "kind": "连环",
        "outcome": "成",
        "layer": "演",
        "moral": "术",
        "related": "sgy-e-chibi",
        "chapters": [47],
        "locations": ["赤壁"],
        "characters": ["周瑜", "曹操"],
        "summary": "庞统随蒋干入曹营，教以铁环锁船，为火攻造不可散之势。",
        "source": "047.md",
        "body": """## 结论

庞统谓鲁肃：「欲破曹兵，须用火攻……除非献连环计，教他钉作一处。」操从之，大小船铁环连锁（第47回）。

## 出处

第47回回目「阚泽密献诈降书　庞统巧授连环计」。统曰：「若以大船小船各皆配搭……首尾用铁环连锁，上铺阔板。」后人诗：「若非庞统连环计，公瑾安能立大功？」岸上人扯住统：「黄盖用苦肉计……你又来献连环计。」

## 史/演

连环锁船、庞统献计为演义。赤壁用火有史核，锁船细节属演饰。

## 道/术

诈称救水军疾病而锁其退路，标 **术**。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-lianhuan-pang](/sanguo/zhi?focus=sgy-z-lianhuan-pang)
- 战役：[/sanguo/campaign?event=sgy-e-chibi](/sanguo/campaign?event=sgy-e-chibi)
- [[周瑜]] · [[曹操]]
""",
    },
    {
        "id": "sgy-z-dongfeng",
        "title": "借东风",
        "aliases": ["七星坛诸葛祭风"],
        "planner": "诸葛亮",
        "kind": "借风",
        "outcome": "成",
        "layer": "演",
        "moral": "混",
        "related": "sgy-e-chibi",
        "chapters": [49],
        "locations": ["赤壁", "柴桑"],
        "characters": ["诸葛亮", "周瑜", "曹操"],
        "summary": "孔明书「万事俱备，只欠东风」，南屏山七星坛祭风，东南风起，黄盖火船遂进。",
        "source": "049.md",
        "body": """## 结论

孔明密书十六字：「欲破曹公，宜用火攻；万事俱备，只欠东风。」于南屏山建七星坛；近夜东南风大起，黄盖火船撞寨（第49回）。

## 出处

第49回回目「七星坛诸葛祭风　三江口周瑜纵火」。瑜见旗脚飘西北，「霎时间东南风大起」。后人诗：「不是孔明施妙计，周郎安得逞才能？」

## 史/演

赤壁有风火之利或可以气象解；祭坛呼风是小说神异层。标 **演**，不得写成信史。

## 道/术

破曹近义；瑜随即遣人斩孔明，智与忌并存。标 **混**。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-dongfeng](/sanguo/zhi?focus=sgy-z-dongfeng)
- 战役：[/sanguo/campaign?event=sgy-e-chibi](/sanguo/campaign?event=sgy-e-chibi)
- 考证：[/sanguo/topics/史传与演义](/sanguo/topics/史传与演义)
- [[诸葛亮]] · [[周瑜]]
""",
    },
    {
        "id": "sgy-z-huarong",
        "title": "华容义释",
        "aliases": ["关云长义释曹操"],
        "planner": "诸葛亮",
        "kind": "义释",
        "outcome": "混",
        "layer": "演",
        "moral": "义",
        "related": "sgy-e-huarong",
        "chapters": [50],
        "locations": ["华容道"],
        "characters": ["关羽", "曹操", "诸葛亮", "刘备"],
        "summary": "孔明算定曹操走华容；关羽念旧放曹，军令状当斩，玄德劝免。",
        "source": "050.md",
        "body": """## 结论

孔明伏关羽于华容。操偏走小路，果遇云长；云长「义重如山」，放操过去。回营请死，孔明欲按军法（第50回）。

## 出处

第50回回目「诸葛亮智算华容　关云长义释曹操」。操曰「虚则实之」而走华容。程昱曰云长「信义素著」。后人诗：「只为当初恩义重，放开金锁走蛟龙。」

## 史/演

华容义释是文学设计，用于完成「义」主题。赤壁败退有史，放曹无信史。见 `史传与演义`。

## 道/术

关羽以私恩废公，在军令为败、在「义绝」为成，故成败标 **混**，道德标 **义**。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-huarong](/sanguo/zhi?focus=sgy-z-huarong)
- 战役：[/sanguo/campaign?event=sgy-e-huarong](/sanguo/campaign?event=sgy-e-huarong)
- [[关羽]] · [[曹操]] · [[诸葛亮]]
""",
    },
    {
        "id": "sgy-z-meiren",
        "title": "美人计招亲",
        "aliases": ["吴国太佛寺看新郎"],
        "planner": "周瑜",
        "kind": "美人",
        "outcome": "败",
        "layer": "演",
        "moral": "术",
        "related": "",
        "chapters": [54, 55],
        "locations": ["京口", "建业"],
        "characters": ["周瑜", "刘备", "孙权", "赵云"],
        "summary": "周瑜以孙权妹为饵赚刘备过江换荆州；吴国太骂「美人计」，弄假成真。",
        "source": "054.md",
        "body": """## 结论

瑜计：托名招亲拘刘备换荆州。国太大骂：「却将我女儿为名，使美人计！」甘露寺认亲，计败，刘备反得孙夫人（第54–55回）。

## 出处

第54回。权曰「此是周瑜之计……要他把荆州来换」。国太：「直恁无条计策去取荆州，却将我女儿为名，使美人计！」乔国老：「若用此计，便得荆州，也被天下人耻笑。」

## 史/演

孙刘联姻有史核；「美人计」赚刘备过江、甘露寺看新郎为演义。

## 道/术

以妹为饵夺地，原文即标美人计，道德为 **术**，结局 **败**。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-meiren](/sanguo/zhi?focus=sgy-z-meiren)
- [[周瑜]] · [[刘备]] · [[孙权]] · [[赵云]]
""",
    },
    {
        "id": "sgy-z-moji",
        "title": "抹书反间",
        "aliases": ["曹操抹书问韩遂"],
        "planner": "贾诩、曹操",
        "kind": "反间",
        "outcome": "成",
        "layer": "史核演饰",
        "moral": "术",
        "related": "",
        "chapters": [59],
        "locations": ["潼关", "长安"],
        "characters": ["曹操"],
        "summary": "贾诩教曹操伪许割地，阵前叙旧、涂抹书信，令马超疑韩遂，西凉自溃。",
        "source": "059.md",
        "body": """## 结论

贾诩曰「用反间计，令韩、马相疑」。操单骑会韩遂，又作书「于要害处自行涂抹」，超索书生疑，西凉内乱（第59回）。

## 出处

第59回回目「许褚裸衣斗马超　曹操抹书问韩遂」。诩：「兵不厌诈，可伪许之；然后用反间计。」操后自言：「吾乃巧用反间……正所谓疾雷不及掩耳。」

## 史/演

渭南离间韩遂、马超有史影；抹书、阵前叙旧的戏剧化为演义。标 **史核演饰**。

## 道/术

反间同盟，标 **术**。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-moji](/sanguo/zhi?focus=sgy-z-moji)
- [[曹操]]
""",
    },
    {
        "id": "sgy-z-dandao",
        "title": "单刀赴会",
        "aliases": ["关云长单刀赴会"],
        "planner": "关羽",
        "kind": "外交",
        "outcome": "成",
        "layer": "演",
        "moral": "义",
        "related": "",
        "chapters": [66],
        "locations": ["江陵"],
        "characters": ["关羽", "鲁肃", "孙权"],
        "summary": "鲁肃陆口设宴索荆州；关羽单刀过江，握肃至岸，吴伏兵不敢动。",
        "source": "066.md",
        "body": """## 结论

云长曰「单刀赴会」。肃庭后伏刀斧，云长谈笑自若，后挽肃至船，吕蒙、甘宁不敢出。肃叹「此计又不成」（第66回）。

## 出处

第66回回目「关云长单刀赴会　伏皇后为国捐生」。平谏「亲蹈虎狼之穴」；云长引蔺相如渑池。后人诗：「单刀赴会敢平欺。」

## 史/演

鲁肃索荆州、江上会晤有史与戏曲层（关汉卿《单刀会》）；小说「单刀」场面是演义。关羽拒还荆州，吴计败。崇拜分层见 [[关羽崇拜]]。

## 道/术

赴会守信、不堕吴伏，标 **义**。鲁肃索地的伏杀则是对方之术。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-dandao](/sanguo/zhi?focus=sgy-z-dandao)
- [[关羽]] · [[鲁肃]] · [[孙权]] · [[关羽崇拜]]
""",
    },
    {
        "id": "sgy-z-shuiyan",
        "title": "水淹七军",
        "aliases": ["关云长放水淹七军"],
        "planner": "关羽",
        "kind": "水攻",
        "outcome": "成",
        "layer": "史核演饰",
        "moral": "义",
        "related": "sgy-e-fan",
        "chapters": [74],
        "locations": ["樊城"],
        "characters": ["关羽"],
        "summary": "于禁屯罾口川，关羽堰水口，秋雨放襄江，七军皆没，威震华夏。",
        "source": "074.md",
        "body": """## 结论

关公望见樊北山谷屯兵，知「于禁必为我擒」。堰住水口，待水发「放水一淹」。于禁降，庞德被擒（第74回）。

## 出处

第74回回目「庞令明抬榇决死战　关云长放水淹七军」。公曰：「于禁七军不屯于广易之地，而聚于罾口川……待水发时，乘高就船，放水一淹。」后人诗：「关公神算谁能及，华夏威名万古传。」

## 史/演

水淹于禁、俘庞德有史核。堰口、罾口川的细写为演义。标 **史核演饰**。

## 道/术

拒魏救樊、讨贼拓土，标 **义**。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-shuiyan](/sanguo/zhi?focus=sgy-z-shuiyan)
- 战役：[/sanguo/campaign?event=sgy-e-fan](/sanguo/campaign?event=sgy-e-fan)
- [[关羽]]
""",
    },
    {
        "id": "sgy-z-lianying",
        "title": "火烧连营",
        "aliases": ["夷陵火攻"],
        "planner": "陆逊",
        "kind": "火攻",
        "outcome": "成",
        "layer": "史核演饰",
        "moral": "混",
        "related": "sgy-e-yiling",
        "chapters": [83, 84],
        "locations": ["夷陵", "白帝城"],
        "characters": ["陆逊", "刘备", "孙权", "赵云"],
        "summary": "陆逊坚守待蜀兵移营林中，东南风起火烧连营，刘备奔白帝。",
        "source": "084.md",
        "body": """## 结论

逊待刘备移营「山林密处」，谓「取之正在今日」。初更东南风，御营左右火发，连营皆着。后人诗「持矛举火破连营」（第83–84回）。

## 出处

第83回陆逊令坚守；先主移营近溪傍涧。第84回魏主笑「岂有连营七百里」；吴兵放火，先主仅百余人入白帝城。

## 史/演

夷陵/猇亭火攻破刘备有史核。七百里连营、东南风与赵云来救为演义铺叙。

## 道/术

吴国自救近义；刘备为关张报仇而丧师，火攻是战场手段。标 **混**。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-lianying](/sanguo/zhi?focus=sgy-z-lianying)
- 战役：[/sanguo/campaign?event=sgy-e-yiling](/sanguo/campaign?event=sgy-e-yiling)
- [[陆逊]] · [[刘备]] · [[孙权]] · [[赵云]]
""",
    },
    {
        "id": "sgy-z-kongcheng",
        "title": "空城计",
        "aliases": ["西城退敌"],
        "planner": "诸葛亮",
        "kind": "空城",
        "outcome": "成",
        "layer": "演",
        "moral": "义",
        "related": "sgy-e-jieting",
        "chapters": [95],
        "locations": ["街亭", "祁山"],
        "characters": ["诸葛亮", "司马懿"],
        "summary": "街亭既失，孔明在西城大开四门，焚香操琴；司马懿疑有伏，退兵。",
        "source": "095.md",
        "body": """## 结论

孔明剩二千五百军，隐旌旗，开四门扫地，披鹤氅焚香操琴。懿曰「亮平生谨慎，不曾弄险」，两路退去。孔明自言「不得已而用之」（第95回）。

## 出处

第95回。孔明传令「大开四门……吾自有计」，「引二小童携琴一张，于城上敌楼前，凭栏而坐，焚香操琴」。后人诗：「瑶琴三尺胜雄师，诸葛西城退敌时。」（原文无「空城计」三字，关目即此。）

## 史/演

《三国志》记街亭之败与退兵，无抚琴退懿。空城是小说，见 `史传与演义`。第101回另有司马懿「看空城」追张郃，勿与西城此计混为一谈。

## 道/术

保民退敌、不得已弄险，标 **义**。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-kongcheng](/sanguo/zhi?focus=sgy-z-kongcheng)
- 战役：[/sanguo/campaign?event=sgy-e-jieting](/sanguo/campaign?event=sgy-e-jieting)
- 考证：[/sanguo/topics/史传与演义](/sanguo/topics/史传与演义)
- [[诸葛亮]] · [[司马懿]]
""",
    },
    {
        "id": "sgy-z-zengzao",
        "title": "增灶退兵",
        "aliases": ["添灶而行"],
        "planner": "诸葛亮",
        "kind": "疑兵",
        "outcome": "成",
        "layer": "演",
        "moral": "义",
        "related": "",
        "chapters": [100],
        "locations": ["祁山"],
        "characters": ["诸葛亮", "司马懿"],
        "summary": "后主召还，孔明每日退军添灶；懿数灶疑有增兵，不敢追。",
        "source": "100.md",
        "body": """## 结论

孔明：「每日退军，添灶而行。」杨仪问何故不减灶；孔明料懿必数灶，见增则不敢追。懿后果叹「孔明效虞诩之法」（第100回）。

## 出处

第100回。孔明曰：「假如营内一千兵，却掘二千灶……每日退军，添灶而行。」杨仪：「昔孙膑……用添兵减灶之法……今丞相退兵，何故增灶？」

## 史/演

增灶效虞诩、与孙膑减灶对读，是小说兵法演示。标 **演**。

## 道/术

奉诏全师而退，不折一人，标 **义**。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-zengzao](/sanguo/zhi?focus=sgy-z-zengzao)
- [[诸葛亮]] · [[司马懿]]
""",
    },
    {
        "id": "sgy-z-shangfang",
        "title": "上方谷火攻",
        "aliases": ["葫芦谷"],
        "planner": "诸葛亮",
        "kind": "火攻",
        "outcome": "败",
        "layer": "演",
        "moral": "混",
        "related": "sgy-e-wuzhang",
        "chapters": [103],
        "locations": ["祁山", "五丈原"],
        "characters": ["诸葛亮", "司马懿"],
        "summary": "孔明诱司马懿入上方谷，地雷干柴齐发；骤雨浇灭，懿得脱。",
        "source": "103.md",
        "body": """## 结论

孔明令马岱塞断葫芦谷后路，魏延诈败诱懿入谷。火起，懿抱二子哭；「忽然狂风大作……骤雨倾盆」，火灭。孔明叹「谋事在人，成事在天」（第103回）。

## 出处

第103回回目「上方谷司马受困　五丈原诸葛禳星」。孔明：「若司马懿追到，任他入谷，便将地雷干柴一齐放起火来。」后人诗：「武侯妙计如能就，安得山河属晋朝！」

## 史/演

上方谷火司马是演义；五丈原对峙有史核。标 **演**。

## 道/术

灭懿以讨贼近义；地雷火谷近术。天雨使计 **败**，道德标 **混**。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-shangfang](/sanguo/zhi?focus=sgy-z-shangfang)
- 战役：[/sanguo/campaign?event=sgy-e-wuzhang](/sanguo/campaign?event=sgy-e-wuzhang)
- [[诸葛亮]] · [[司马懿]]
""",
    },
    {
        "id": "sgy-z-jinnang",
        "title": "锦囊斩魏延",
        "aliases": ["锦囊计"],
        "planner": "诸葛亮",
        "kind": "锦囊",
        "outcome": "成",
        "layer": "演",
        "moral": "混",
        "related": "sgy-e-wuzhang",
        "chapters": [104, 105],
        "locations": ["五丈原", "汉中"],
        "characters": ["诸葛亮"],
        "summary": "孔明临终授杨仪锦囊、马岱密计；魏延反时，马岱应声斩之。",
        "source": "104.md",
        "body": """## 结论

孔明嘱杨仪：「我死，魏延必反；待其反时……方开此囊。」第105回杨仪拆囊，延马上叫「谁敢杀我」，马岱斩于马下（第104–105回）。

## 出处

第104回回目「陨大星汉丞相归天　见木像魏都督丧胆」；第105回「武侯预伏锦囊计」。孔明「授与一锦囊」。后人诗：「锦囊遗计人难料，却见成功在马前。」

## 史/演

魏延与杨仪冲突有史；锦囊、反骨、马上三呼为演义。标 **演**。

## 道/术

预防内乱近义；以密计斩宿将近术。标 **混**。

## 相关链接

- 智计谱：[/sanguo/zhi?focus=sgy-z-jinnang](/sanguo/zhi?focus=sgy-z-jinnang)
- 战役：[/sanguo/campaign?event=sgy-e-wuzhang](/sanguo/campaign?event=sgy-e-wuzhang)
- 名物：[/sanguo/i/锦囊](/sanguo/i/锦囊)
- [[诸葛亮]]
""",
    },
]


def yaml_list(key: str, items: list) -> str:
    if not items:
        return f"{key}: []\n"
    lines = [f"{key}:"]
    for x in items:
        lines.append(f"- {x}")
    return "\n".join(lines) + "\n"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    ordered = sorted(ROWS, key=lambda r: (r["chapters"][0], r["id"]))
    for i, row in enumerate(ordered):
        row["prev"] = ordered[i - 1]["id"] if i else ""
        row["next"] = ordered[i + 1]["id"] if i + 1 < len(ordered) else ""

    for row in ordered:
        loc = yaml_list("locations", row["locations"])
        chs = yaml_list("chapters", row["chapters"])
        chars = yaml_list("characters", row["characters"])
        aliases = yaml_list("aliases", row["aliases"])
        related = f"related_event: {row['related']}\n" if row["related"] else ""
        prev = f"prev: {row['prev']}\n" if row["prev"] else ""
        nxt = f"next: {row['next']}\n" if row["next"] else ""
        fm = f"""---
id: {row['id']}
type: event
book: 三国演义
subtype: stratagem
title: {row['title']}
{aliases}planner: {row['planner']}
stratagem_kind: {row['kind']}
outcome: {row['outcome']}
layer: {row['layer']}
moral: {row['moral']}
{related}{chs}{loc}{chars}{prev}{nxt}tags:
- 智计
- {row['kind']}
summary: {row['summary']}
source: chapters/三国演义/{row['source']}
---

{row['body'].rstrip()}
"""
        path = OUT / f"{row['id']}.md"
        path.write_text(fm, encoding="utf-8")
        print(f"  wrote {path.name}")
    print(f"{len(ordered)} stratagems → {OUT}")


if __name__ == "__main__":
    main()
