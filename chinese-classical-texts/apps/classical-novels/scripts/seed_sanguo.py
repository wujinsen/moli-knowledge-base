#!/usr/bin/env python3
"""Seed 三国演义 wiki: 人物、州郡（经纬/城墙）、战役事件、index/log。

用法: python scripts/seed_sanguo.py
"""
from __future__ import annotations

from pathlib import Path

import yaml

from _common import CONTENT

BOOK = "三国演义"
CHAR_DIR = CONTENT / "characters" / BOOK
LOC_DIR = CONTENT / "locations" / BOOK
EV_DIR = CONTENT / "events" / BOOK


def dump_md(path: Path, fm: dict, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = "---\n" + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False) + "---\n\n" + body.strip() + "\n"
    path.write_text(text, encoding="utf-8")


LOCATIONS = [
    dict(id="涿郡", aliases=["涿县", "楼桑"], cat="郡城", faction="刘备", lat=39.485, lng=115.974, wall=2.4, ch=1,
         summary="刘备故乡。桃园结义在此。"),
    dict(id="洛阳", aliases=["洛都"], cat="都城", faction="汉廷", lat=34.62, lng=112.454, wall=8.0, ch=1,
         summary="东汉京都。董卓入京、迁都长安、后为司马氏受禅之地。"),
    dict(id="长安", aliases=[], cat="都城", faction="董卓", lat=34.266, lng=108.954, wall=7.0, ch=3,
         summary="西京。董卓迁都、李傕郭汜交兵、献帝播迁由此。"),
    dict(id="许昌", aliases=["许都"], cat="都城", faction="曹操", lat=34.036, lng=113.852, wall=5.2, ch=14,
         summary="曹操迎献帝都许。煮酒论英雄、衣带诏皆在此。"),
    dict(id="邺城", aliases=["邺"], cat="都城", faction="曹操", lat=36.351, lng=114.539, wall=6.0, ch=32,
         summary="冀州治所。曹操平袁后建为霸府，铜雀台在此。"),
    dict(id="官渡", aliases=[], cat="战场", faction="曹操", lat=34.72, lng=114.02, wall=0, ch=30,
         summary="曹操与袁绍决战处。乌巢烧粮后袁军崩溃。"),
    dict(id="白马", aliases=[], cat="关隘", faction="袁绍", lat=35.60, lng=114.87, wall=1.4, ch=25,
         summary="关羽斩颜良解白马之围处。"),
    dict(id="虎牢关", aliases=["汜水"], cat="关隘", faction="董卓", lat=34.755, lng=112.94, wall=1.3, ch=5,
         summary="十八路诸侯会盟后，三英战吕布于此。"),
    dict(id="汜水关", aliases=[], cat="关隘", faction="董卓", lat=34.73, lng=112.87, wall=1.1, ch=5,
         summary="华雄镇守、关羽温酒斩华雄处。"),
    dict(id="潼关", aliases=[], cat="关隘", faction="曹操", lat=34.613, lng=110.239, wall=1.6, ch=58,
         summary="马超报仇大战曹操处，渭水之战门户。"),
    dict(id="濮阳", aliases=[], cat="郡城", faction="吕布", lat=35.761, lng=115.029, wall=3.2, ch=11,
         summary="吕布据兖州与曹操反复争夺。"),
    dict(id="徐州", aliases=["彭城"], cat="郡城", faction="刘备", lat=34.261, lng=117.186, wall=4.2, ch=11,
         summary="陶谦三让刘备；后为吕布、曹操反复易手。"),
    dict(id="下邳", aliases=[], cat="郡城", faction="吕布", lat=34.311, lng=117.941, wall=3.6, ch=19,
         summary="吕布末路。白门楼殒命处。"),
    dict(id="小沛", aliases=["沛县"], cat="郡城", faction="刘备", lat=34.396, lng=117.331, wall=2.0, ch=16,
         summary="刘备寄寓、吕布辕门射戟处。"),
    dict(id="寿春", aliases=[], cat="郡城", faction="袁术", lat=32.317, lng=116.507, wall=3.5, ch=17,
         summary="袁术称帝之地，后为淮南重镇。"),
    dict(id="新野", aliases=[], cat="郡城", faction="刘备", lat=32.521, lng=112.360, wall=2.1, ch=35,
         summary="刘备依刘表屯兵处。徐庶走马荐诸葛。"),
    dict(id="宛城", aliases=["南阳"], cat="郡城", faction="曹操", lat=32.990, lng=112.528, wall=3.6, ch=16,
         summary="张绣据宛，曹操丧子之痛；后为南阳郡治。"),
    dict(id="襄阳", aliases=[], cat="郡城", faction="刘表", lat=32.009, lng=112.122, wall=5.0, ch=34,
         summary="刘表荆州治所。刘备跃马檀溪在其侧。"),
    dict(id="樊城", aliases=[], cat="郡城", faction="曹操", lat=32.044, lng=112.144, wall=3.2, ch=73,
         summary="关羽围樊、水淹七军处。"),
    dict(id="隆中", aliases=["卧龙岗"], cat="山岭", faction="刘备", lat=31.99, lng=112.02, wall=0, ch=37,
         summary="诸葛亮隐居。三顾茅庐、隆中对在此。"),
    dict(id="博望坡", aliases=[], cat="战场", faction="刘备", lat=32.85, lng=112.55, wall=0, ch=39,
         summary="诸葛亮初用兵，火烧博望。"),
    dict(id="长坂坡", aliases=["当阳"], cat="战场", faction="刘备", lat=30.821, lng=111.788, wall=0, ch=41,
         summary="赵云怀抱阿斗七进七出、张飞喝退曹军处。"),
    dict(id="江陵", aliases=["荆州", "南郡"], cat="都城", faction="刘备", lat=30.332, lng=112.238, wall=5.2, ch=41,
         summary="荆州治所。刘备借荆州、关羽失荆州的枢纽。"),
    dict(id="夏口", aliases=["汉口"], cat="郡城", faction="刘备", lat=30.57, lng=114.30, wall=3.0, ch=41,
         summary="刘备败走夏口，诸葛亮由此东下说孙权。"),
    dict(id="赤壁", aliases=[], cat="战场", faction="孙权", lat=29.725, lng=113.889, wall=0, ch=49,
         summary="周瑜火攻曹军处。三分局面由此奠定。"),
    dict(id="乌林", aliases=[], cat="战场", faction="曹操", lat=29.83, lng=113.70, wall=0, ch=50,
         summary="曹军水寨对岸，火烧连营后溃逃起点。"),
    dict(id="华容道", aliases=["华容"], cat="战场", faction="曹操", lat=29.53, lng=112.56, wall=0, ch=50,
         summary="关羽义释曹操处。"),
    dict(id="麦城", aliases=[], cat="关隘", faction="蜀汉", lat=30.82, lng=111.77, wall=1.5, ch=77,
         summary="关羽败走麦城、被擒于临沮。"),
    dict(id="建业", aliases=["建康", "秣陵"], cat="都城", faction="孙权", lat=32.060, lng=118.796, wall=6.2, ch=29,
         summary="孙权江东都城。后为六朝建康。"),
    dict(id="柴桑", aliases=[], cat="郡城", faction="孙权", lat=29.705, lng=115.992, wall=3.0, ch=44,
         summary="周瑜大都督府所在。诸葛亮舌战群儒由此。"),
    dict(id="合肥", aliases=["合淝"], cat="郡城", faction="曹操", lat=31.820, lng=117.227, wall=3.6, ch=53,
         summary="张辽威震逍遥津。江淮拉锯前线。"),
    dict(id="濡须口", aliases=["濡须"], cat="关隘", faction="孙权", lat=31.55, lng=117.85, wall=1.1, ch=68,
         summary="孙权筑坞拒曹的江北门户。"),
    dict(id="京口", aliases=[], cat="郡城", faction="孙权", lat=32.204, lng=119.452, wall=2.4, ch=29,
         summary="江东京口戍。孙权迁都前的江防重镇。"),
    dict(id="武昌", aliases=["鄂县"], cat="郡城", faction="孙权", lat=30.36, lng=114.89, wall=4.0, ch=82,
         summary="孙权一度都此，控长江中游。"),
    dict(id="成都", aliases=["益州"], cat="都城", faction="刘备", lat=30.659, lng=104.066, wall=7.2, ch=65,
         summary="蜀汉都城。刘备称帝、后主出降皆在此。"),
    dict(id="白帝城", aliases=["永安"], cat="关隘", faction="刘备", lat=31.044, lng=109.571, wall=2.0, ch=81,
         summary="刘备托孤处。控三峡西口。"),
    dict(id="汉中", aliases=["南郑"], cat="郡城", faction="刘备", lat=33.068, lng=107.023, wall=4.0, ch=72,
         summary="定军山战后刘备得汉中，称汉中王。"),
    dict(id="定军山", aliases=[], cat="战场", faction="刘备", lat=33.12, lng=106.94, wall=0, ch=71,
         summary="黄忠斩夏侯渊处。"),
    dict(id="剑阁", aliases=["剑门"], cat="关隘", faction="刘备", lat=32.288, lng=105.524, wall=1.2, ch=65,
         summary="入川天险。姜维拒钟会处。"),
    dict(id="葭萌关", aliases=[], cat="关隘", faction="刘备", lat=32.43, lng=105.84, wall=1.2, ch=62,
         summary="刘备入川前线。霍魏延守关。"),
    dict(id="涪城", aliases=[], cat="郡城", faction="刘备", lat=31.47, lng=104.68, wall=2.6, ch=62,
         summary="刘备入川驻兵处，庞统落凤坡在其侧。"),
    dict(id="雒城", aliases=[], cat="郡城", faction="刘备", lat=31.13, lng=104.40, wall=2.5, ch=64,
         summary="围雒久攻，庞统中箭。"),
    dict(id="祁山", aliases=[], cat="山岭", faction="蜀汉", lat=34.05, lng=105.30, wall=0, ch=97,
         summary="诸葛亮数出祁山伐魏的前进基地。"),
    dict(id="街亭", aliases=[], cat="战场", faction="蜀汉", lat=34.86, lng=105.67, wall=0, ch=95,
         summary="马谡失街亭，诸葛亮挥泪斩马谡。"),
    dict(id="五丈原", aliases=[], cat="战场", faction="蜀汉", lat=34.38, lng=107.85, wall=0, ch=104,
         summary="诸葛亮病逝、秋风五丈原。"),
    dict(id="陈仓", aliases=[], cat="关隘", faction="曹操", lat=34.36, lng=107.15, wall=2.0, ch=97,
         summary="郝昭拒诸葛亮处。"),
    dict(id="夷陵", aliases=["猇亭"], cat="战场", faction="孙权", lat=30.70, lng=111.286, wall=0, ch=84,
         summary="陆逊火烧连营，刘备大败。"),
    dict(id="滇池", aliases=["益州郡"], cat="州郡", faction="南蛮", lat=24.85, lng=102.68, wall=2.0, ch=87,
         summary="南中腹地。七擒孟获后期战场。"),
    dict(id="泸水", aliases=[], cat="津渡", faction="南蛮", lat=26.6, lng=101.8, wall=0, ch=88,
         summary="诸葛亮五月渡泸处。"),
    dict(id="冀州", aliases=["信都"], cat="州郡", faction="袁绍", lat=37.07, lng=114.50, wall=4.0, ch=7,
         summary="袁绍基业。公孙瓒、袁曹河北争夺的轴心。"),
    dict(id="南皮", aliases=[], cat="郡城", faction="袁绍", lat=38.04, lng=116.70, wall=2.4, ch=33,
         summary="袁谭败亡处。河北收官。"),
    dict(id="辽东", aliases=["襄平"], cat="州郡", faction="公孙", lat=41.12, lng=122.07, wall=3.0, ch=33,
         summary="公孙康斩袁尚袁熙以献曹操。"),
]


CHARACTERS = [
    dict(
        id="刘备", aliases=["刘玄德", "汉昭烈帝", "皇叔"], faction="蜀汉", status="主角",
        first="第1回", gender="男",
        relations=[
            {"target": "关羽", "type": "结拜"},
            {"target": "张飞", "type": "结拜"},
            {"target": "诸葛亮", "type": "君臣", "role": "主"},
            {"target": "赵云", "type": "君臣", "role": "主"},
            {"target": "曹操", "type": "敌对"},
        ],
        summary="中山靖王之后。桃园结义、三顾茅庐、入川称帝，仁德之君而夷陵折锐。",
        trait="仁德", likes=["人才"], keeps=["双股剑"],
        plot=[
            ("第1回", "涿郡桃园与关羽、张飞结义，起兵讨黄巾。"),
            ("第37回", "三顾隆中，得诸葛亮，隆中对定三分。"),
            ("第65回", "取成都，领益州牧。"),
            ("第80回", "即帝位于成都。"),
            ("第85回", "白帝城托孤，崩于永安。"),
        ],
    ),
    dict(
        id="关羽", aliases=["关云长", "美髯公", "汉寿亭侯"], faction="蜀汉", status="主角",
        first="第1回", gender="男",
        relations=[
            {"target": "张飞", "type": "结拜"},
            {"target": "刘备", "type": "结拜"},
            {"target": "曹操", "type": "敌对"},
        ],
        summary="桃园次兄。温酒斩华雄、过五关斩六将、水淹七军，败走麦城。",
        trait="义", likes=["春秋"], keeps=["青龙偃月刀", "赤兔马"],
        plot=[
            ("第5回", "温酒斩华雄。"),
            ("第25回", "屯土山约三事，斩颜良诛文丑。"),
            ("第27回", "千里走单骑，过五关斩六将。"),
            ("第50回", "华容道义释曹操。"),
            ("第74回", "水淹七军，擒于禁斩庞德。"),
            ("第77回", "败走麦城，遇害。"),
        ],
    ),
    dict(
        id="张飞", aliases=["张翼德"], faction="蜀汉", status="主角",
        first="第1回", gender="男",
        relations=[{"target": "刘备", "type": "结拜"}, {"target": "关羽", "type": "结拜"}],
        summary="桃园三弟。当阳桥喝退曹军，入川义释严颜，为关羽报仇前被部将所害。",
        trait="刚猛", likes=["酒"], keeps=["丈八点钢矛"],
        plot=[
            ("第1回", "桃园结义。"),
            ("第42回", "据水断桥，喝退曹军。"),
            ("第63回", "义释严颜。"),
            ("第81回", "为关羽报仇，范疆张达刺之。"),
        ],
    ),
    dict(
        id="赵云", aliases=["赵子龙", "常山赵子龙"], faction="蜀汉", status="主角",
        first="第7回", gender="男",
        relations=[{"target": "刘备", "type": "君臣", "role": "将"}],
        summary="常山人。公孙瓒旧部，后归刘备。长坂坡单骑救主，一身是胆。",
        trait="忠勇", likes=[], keeps=["亮银枪"],
        plot=[
            ("第7回", "磐河战公孙时初显。"),
            ("第41回", "长坂坡七进七出，怀抱阿斗。"),
            ("第71回", "汉水救黄忠，刘备赞一身是胆。"),
        ],
    ),
    dict(
        id="诸葛亮", aliases=["孔明", "卧龙", "武乡侯"], faction="蜀汉", status="主角",
        first="第36回", gender="男",
        relations=[
            {"target": "刘备", "type": "君臣", "role": "相"},
            {"target": "司马懿", "type": "敌对"},
        ],
        summary="琅琊阳都人。隆中对、赤壁联吴、入川、南征、北伐，鞠躬尽瘁死于五丈原。",
        trait="淡泊", likes=[], keeps=["羽扇", "木牛流马"],
        plot=[
            ("第38回", "隆中对，定跨有荆益、联吴抗曹之策。"),
            ("第49回", "赤壁借东风。"),
            ("第87回", "七擒孟获。"),
            ("第95回", "挥泪斩马谡。"),
            ("第104回", "星落五丈原。"),
        ],
    ),
    dict(
        id="曹操", aliases=["曹孟德", "魏武帝", "阿瞒"], faction="曹魏", status="主角",
        first="第1回", gender="男",
        relations=[
            {"target": "刘备", "type": "敌对"},
            {"target": "孙权", "type": "敌对"},
            {"target": "袁绍", "type": "仇敌"},
            {"target": "郭嘉", "type": "君臣", "role": "主"},
        ],
        summary="沛国谯人。挟天子以令诸侯，官渡破袁、赤壁受挫，开魏基业。",
        trait="雄猜", likes=["人才", "诗"], keeps=["倚天剑"],
        plot=[
            ("第4回", "谋刺董卓不成，献刀。"),
            ("第14回", "移驾许都。"),
            ("第21回", "煮酒论英雄。"),
            ("第30回", "官渡破袁绍。"),
            ("第50回", "赤壁大败，华容道逃生。"),
            ("第78回", "病死洛阳。"),
        ],
    ),
    dict(
        id="孙权", aliases=["孙仲谋", "吴大帝"], faction="东吴", status="主角",
        first="第15回", gender="男",
        relations=[
            {"target": "周瑜", "type": "君臣", "role": "主"},
            {"target": "刘备", "type": "敌对"},
            {"target": "曹操", "type": "敌对"},
        ],
        summary="孙坚次子孙策之弟。坐领江东，赤壁抗曹、夷陵破备，开吴基业。",
        trait="能断", likes=[], keeps=[],
        plot=[
            ("第29回", "继孙策领江东。"),
            ("第44回", "决策赤壁。"),
            ("第82回", "夷陵拒刘备。"),
        ],
    ),
    dict(
        id="周瑜", aliases=["周公瑾"], faction="东吴", status="重要",
        first="第15回", gender="男",
        relations=[{"target": "孙权", "type": "君臣", "role": "将"}, {"target": "诸葛亮", "type": "敌对"}],
        summary="庐江舒人。赤壁大都督，火攻破曹。气量之争见诸葛，病卒巴丘。",
        trait="量狭", likes=["音律"], keeps=[],
        plot=[
            ("第44回", "受命都督，与诸葛亮定火攻。"),
            ("第49回", "黄盖苦肉、连环、借箭后火烧赤壁。"),
            ("第57回", "既生瑜何生亮，卒于巴丘。"),
        ],
    ),
    dict(
        id="吕布", aliases=["吕奉先", "飞将"], faction="群雄", status="重要",
        first="第3回", gender="男",
        relations=[
            {"target": "董卓", "type": "认干亲"},
            {"target": "貂蝉", "type": "情人"},
            {"target": "刘备", "type": "敌对"},
            {"target": "曹操", "type": "仇敌"},
        ],
        summary="五原人。刺戟辕门、三英难敌，白门楼殒命。人中吕布、马中赤兔。",
        trait="反复", likes=["赤兔"], keeps=["方天画戟", "赤兔马"],
        plot=[
            ("第3回", "刺丁原，归董卓。"),
            ("第5回", "虎牢关战三英。"),
            ("第16回", "辕门射戟。"),
            ("第19回", "白门楼被缢。"),
        ],
    ),
    dict(
        id="貂蝉", aliases=["任红昌"], faction="汉廷", status="重要",
        first="第8回", gender="女",
        relations=[{"target": "吕布", "type": "情人"}],
        summary="王允府歌姬。连环计离间董卓吕布，凤仪亭定局。",
        likes=[], keeps=[],
        plot=[
            ("第8回", "王允授连环计，董卓吕布争凤仪亭。"),
            ("第9回", "吕布刺董卓。"),
        ],
    ),
    dict(
        id="董卓", aliases=["董仲颖"], faction="群雄", status="重要",
        first="第3回", gender="男",
        relations=[{"target": "吕布", "type": "认干亲"}],
        summary="西凉军阀。废少帝、焚洛阳、迁长安，为吕布所杀。",
        trait="专横", likes=[], keeps=["玉玺"],
        plot=[
            ("第3回", "入京废立。"),
            ("第6回", "焚洛阳迁长安。"),
            ("第9回", "郿坞被诛。"),
        ],
    ),
    dict(
        id="袁绍", aliases=["袁本初"], faction="群雄", status="重要",
        first="第5回", gender="男",
        relations=[{"target": "曹操", "type": "仇敌"}],
        summary="四世三公。盟主讨董，官渡大败，病亡。河北基业为曹操所吞。",
        trait="寡断", likes=[], keeps=[],
        plot=[
            ("第5回", "十八路诸侯盟主。"),
            ("第30回", "官渡败绩。"),
            ("第32回", "死后诸子争冀州。"),
        ],
    ),
    dict(
        id="司马懿", aliases=["司马仲达"], faction="曹魏", status="重要",
        first="第91回", gender="男",
        relations=[{"target": "诸葛亮", "type": "敌对"}],
        summary="河内温人。拒诸葛亮于渭南，空城计不敢进。后为晋室始祖。",
        trait="隐忍", likes=[], keeps=[],
        plot=[
            ("第95回", "街亭之役后逼近西城，空城计不敢入。"),
            ("第103回", "上方谷几乎被火，坚守不出。"),
            ("第104回", "诸葛亮卒，不敢追。"),
        ],
    ),
    dict(
        id="黄忠", aliases=["黄汉升"], faction="蜀汉", status="重要",
        first="第53回", gender="男",
        relations=[{"target": "刘备", "type": "君臣", "role": "将"}],
        summary="南阳人。长沙老将，定军山斩夏侯渊。五虎上将。",
        trait="骁勇", likes=["弓马"], keeps=["宝刀"],
        plot=[
            ("第53回", "长沙与关羽对刀，归刘备。"),
            ("第71回", "定军山斩夏侯渊。"),
        ],
    ),
    dict(
        id="鲁肃", aliases=["鲁子敬"], faction="东吴", status="重要",
        first="第29回", gender="男",
        relations=[{"target": "孙权", "type": "君臣", "role": "臣"}, {"target": "诸葛亮", "type": "朋友"}],
        summary="临淮东城人。联刘抗曹的主和派。单刀赴会陪关羽。",
        trait="宽厚", likes=[], keeps=[],
        plot=[
            ("第43回", "引诸葛亮见孙权。"),
            ("第66回", "单刀会。"),
        ],
    ),
    dict(
        id="陆逊", aliases=["陆伯言"], faction="东吴", status="重要",
        first="第68回", gender="男",
        relations=[{"target": "孙权", "type": "君臣", "role": "将"}],
        summary="吴郡人。夷陵火烧连营，破刘备。后为吴丞相。",
        trait="持重", likes=[], keeps=[],
        plot=[
            ("第83回", "拜大都督拒刘备。"),
            ("第84回", "火烧连营七百里。"),
        ],
    ),
    dict(
        id="郭嘉", aliases=["郭奉孝"], faction="曹魏", status="重要",
        first="第10回", gender="男",
        relations=[{"target": "曹操", "type": "君臣", "role": "谋士"}],
        summary="颍川人。曹操首席谋士。遗计定辽东，病卒于北征。",
        trait="通达", likes=[], keeps=[],
        plot=[
            ("第18回", "论袁绍十败曹操十胜。"),
            ("第33回", "遗计定辽东。"),
        ],
    ),
]


EVENTS = [
    dict(id="sgy-e-taoyuan", title="桃园结义", kind="结义", ch=[1], loc=["涿郡"],
         chars=["刘备", "关羽", "张飞"], route=["涿郡"],
         summary="刘备、关羽、张飞于涿郡桃园祭告天地，誓同生死。全书义的起点。"),
    dict(id="sgy-e-hulao", title="三英战吕布", kind="会战", ch=[5], loc=["虎牢关", "汜水关"],
         chars=["刘备", "关羽", "张飞", "吕布"], route=["汜水关", "虎牢关"],
         summary="关羽斩华雄后，刘关张于虎牢关力战吕布，诸侯震动。"),
    dict(id="sgy-e-fengyi", title="凤仪亭连环计", kind="计谋", ch=[8, 9], loc=["长安"],
         chars=["貂蝉", "吕布", "董卓"], route=["长安"],
         summary="王允使貂蝉离间董卓、吕布，吕布刺董于朝门。"),
    dict(id="sgy-e-baimen", title="白门楼斩吕布", kind="攻城", ch=[19], loc=["下邳"],
         chars=["曹操", "刘备", "吕布"], route=["小沛", "下邳"],
         summary="曹操决沂泗灌下邳，吕布被缚，白门楼殒命。"),
    dict(id="sgy-e-zhujiu", title="青梅煮酒论英雄", kind="外交", ch=[21], loc=["许昌"],
         chars=["曹操", "刘备"], route=["许昌"],
         summary="曹操于许都青梅煮酒，指刘备为英雄，备失箸。"),
    dict(id="sgy-e-wuguan", title="过五关斩六将", kind="奇袭", ch=[26, 27], loc=["许昌", "洛阳", "汜水关"],
         chars=["关羽"], route=["许昌", "洛阳", "汜水关", "徐州"],
         summary="关羽挂印封金，千里寻兄，过关斩将。"),
    dict(id="sgy-e-guandu", title="官渡之战", kind="会战", ch=[30], loc=["官渡", "白马"],
         chars=["曹操", "袁绍", "关羽"], route=["白马", "官渡"],
         summary="曹操奇袭乌巢烧粮，以少胜多破袁绍，北方渐定。"),
    dict(id="sgy-e-longzhong", title="三顾茅庐", kind="外交", ch=[37, 38], loc=["隆中", "新野"],
         chars=["刘备", "诸葛亮", "关羽", "张飞"], route=["新野", "隆中"],
         summary="刘备三访隆中，诸葛亮隆中对，跨有荆益、联吴抗曹。"),
    dict(id="sgy-e-bowang", title="火烧博望坡", kind="会战", ch=[39], loc=["博望坡", "新野"],
         chars=["诸葛亮", "刘备", "赵云"], route=["新野", "博望坡"],
         summary="诸葛亮初用兵，诱曹军入博望放火。"),
    dict(id="sgy-e-changban", title="赵子龙长坂坡救主", kind="奇袭", ch=[41, 42], loc=["长坂坡"],
         chars=["赵云", "张飞", "刘备"], route=["襄阳", "长坂坡", "江陵"],
         summary="曹操追击，赵云七进七出怀抱阿斗；张飞据水断桥。"),
    dict(id="sgy-e-chibi", title="赤壁鏖兵", kind="会战", ch=[49, 50], loc=["赤壁", "乌林", "柴桑"],
         chars=["周瑜", "诸葛亮", "曹操", "孙权"], route=["柴桑", "赤壁", "乌林", "华容道"],
         summary="苦肉连环借箭之后，周瑜火攻、孔明借风，曹军溃于乌林。"),
    dict(id="sgy-e-huarong", title="华容道义释曹操", kind="计谋", ch=[50], loc=["华容道"],
         chars=["关羽", "曹操"], route=["乌林", "华容道"],
         summary="诸葛亮算定华容，关羽念旧义放走曹操。"),
    dict(id="sgy-e-ruchuan", title="刘备入川取成都", kind="攻城", ch=[60, 65], loc=["葭萌关", "涪城", "雒城", "成都"],
         chars=["刘备", "诸葛亮"],
         route=["江陵", "葭萌关", "涪城", "雒城", "成都"],
         summary="刘备应刘璋之请入川，反客为主，围雒取成都。"),
    dict(id="sgy-e-dingjun", title="定军山斩夏侯渊", kind="会战", ch=[71], loc=["定军山", "汉中"],
         chars=["黄忠", "刘备", "曹操"], route=["汉中", "定军山"],
         summary="法正策黄忠居高临下，斩夏侯渊，汉中归备。"),
    dict(id="sgy-e-fan", title="水淹七军", kind="会战", ch=[74], loc=["樊城"],
         chars=["关羽"], route=["江陵", "樊城"],
         summary="关羽决襄江，于禁庞德全军被淹，威震华夏。"),
    dict(id="sgy-e-maicheng", title="败走麦城", kind="陨落", ch=[76, 77], loc=["麦城", "江陵"],
         chars=["关羽"], route=["江陵", "麦城"],
         summary="吕蒙袭荆州，关羽退麦城，被擒遇害。"),
    dict(id="sgy-e-yiling", title="夷陵之战", kind="会战", ch=[83, 84], loc=["夷陵", "白帝城"],
         chars=["刘备", "陆逊", "孙权"], route=["成都", "白帝城", "夷陵"],
         summary="刘备为关张报仇连营，陆逊火攻，备退白帝。"),
    dict(id="sgy-e-qinqin", title="七擒孟获", kind="会战", ch=[87, 90], loc=["泸水", "滇池"],
         chars=["诸葛亮"], route=["成都", "泸水", "滇池"],
         summary="诸葛亮南征，七擒七纵孟获，南中平。"),
    dict(id="sgy-e-jieting", title="失街亭", kind="会战", ch=[95], loc=["街亭", "祁山"],
         chars=["诸葛亮", "司马懿"], route=["祁山", "街亭"],
         summary="马谡违令失街亭，诸葛亮空城计退司马懿，挥泪斩马谡。"),
    dict(id="sgy-e-wuzhang", title="秋风五丈原", kind="陨落", ch=[103, 104], loc=["五丈原"],
         chars=["诸葛亮", "司马懿"], route=["祁山", "五丈原"],
         summary="诸葛亮病逝军中，遗计退司马懿，星落五丈原。"),
    dict(id="sgy-e-guiyi", title="三分归一统", kind="外交", ch=[119, 120], loc=["洛阳", "成都", "建业"],
         chars=["司马懿"], route=["成都", "建业", "洛阳"],
         summary="邓艾入成都、王濬平吴，三分归晋。司马炎受禅于洛阳。"),
]


def write_locations() -> int:
    n = 0
    for loc in LOCATIONS:
        appear = [f"第{loc['ch']}回"]
        fm = {
            "id": loc["id"],
            "type": "location",
            "name": loc["id"],
            "aliases": loc["aliases"],
            "book": BOOK,
            "category": loc["cat"],
            "faction": loc["faction"],
            "geo": {"lat": loc["lat"], "lng": loc["lng"]},
            "wall_km": loc["wall"],
            "first_appear": f"第{loc['ch']}回",
            "appear_in": appear,
            "tags": [loc["cat"], loc["faction"]],
            "summary": loc["summary"],
        }
        body = f"## 位置\n\n比附今地坐标约 {loc['lat']:.3f}°N, {loc['lng']:.3f}°E。城垣尺度 `{loc['wall']}` km 为示意，非考古实测。\n\n## 在书中\n\n{loc['summary']}（第{loc['ch']}回）\n"
        dump_md(LOC_DIR / f"{loc['id']}.md", fm, body)
        n += 1
    return n


def write_characters() -> int:
    n = 0
    for c in CHARACTERS:
        fm = {
            "id": c["id"],
            "type": "character",
            "name": c["id"],
            "aliases": c["aliases"],
            "gender": c["gender"],
            "book": BOOK,
            "faction": c["faction"],
            "first_appear": c["first"],
            "status": c["status"],
            "tags": [c["faction"]],
            "relations": c["relations"],
            "summary": c["summary"],
        }
        if c.get("trait"):
            fm["性格"] = c["trait"]
        likes = [x for x in (c.get("likes") or []) if x]
        if likes:
            fm["喜好"] = likes
        if c.get("keeps"):
            fm["关键物品"] = c["keeps"]
        rel_lines = "\n".join(f"- [[{r['target']}]]（{r['type']}）" for r in c["relations"])
        plot_lines = "\n".join(f"- {ch}：{note}" for ch, note in c["plot"])
        body = f"## 身份\n\n{c['summary']}\n\n## 主要关系\n\n{rel_lines}\n\n## 关键情节\n\n{plot_lines}\n\n## 评析\n\n见大事记与地理战役地图互链。\n"
        dump_md(CHAR_DIR / f"{c['id']}.md", fm, body)
        n += 1
    return n


def write_events() -> int:
    n = 0
    ids = [e["id"] for e in EVENTS]
    for i, e in enumerate(EVENTS):
        fm = {
            "id": e["id"],
            "type": "event",
            "book": BOOK,
            "subtype": "milestone",
            "title": e["title"],
            "chapters": e["ch"],
            "locations": e["loc"],
            "characters": e["chars"],
            "map_route": e["route"],
            "prev": ids[i - 1] if i else None,
            "next": ids[i + 1] if i + 1 < len(ids) else None,
            "tags": [e["kind"], "战役"],
            "summary": e["summary"],
            "source": f"chapters/三国演义/{e['ch'][0]:03d}.md",
        }
        fm = {k: v for k, v in fm.items() if v is not None}
        loc_links = "、".join(f"[[{x}]]" for x in e["loc"])
        char_links = "、".join(f"[[{x}]]" for x in e["chars"])
        body = (
            f"## 结论\n\n{e['summary']}\n\n"
            f"## 论据（带出处）\n\n第{e['ch'][0]}回。地点：{loc_links}。人物：{char_links}。\n\n"
            f"## 相关链接\n\n地理战役：`/sanguo/campaign?event={e['id']}`\n"
        )
        dump_md(EV_DIR / f"{e['id']}.md", fm, body)
        n += 1
    return n


def write_index_log() -> None:
    loc_list = "\n".join(f"- [{x['id']}](locations/三国演义/{x['id']}.md) — {x['summary']}" for x in LOCATIONS)
    char_list = "\n".join(f"- [{x['id']}](characters/三国演义/{x['id']}.md) — {x['summary']}" for x in CHARACTERS)
    ev_list = "\n".join(f"- [{x['title']}](events/三国演义/{x['id']}.md) — 第{x['ch'][0]}回" for x in EVENTS)
    index = f"""# 三国演义 · 知识库目录（index）

> 内容目录：每页一行链接 + 一句话摘要。

## 模块
- [逐回精读](/sanguo/read/1) — 毛评本 120 回
- [地理战役](/sanguo/campaign) — 州郡城墙 + 战役事件交互
- [大事记](/sanguo/saga) — 黄巾到归晋
- [人物关系](/sanguo/graph) · [人物图鉴](/sanguo/bestiary) · [州郡图鉴](/sanguo/places)

## 人物
{char_list}

## 州郡 / 战场
{loc_list}

## 战役事件
{ev_list}
"""
    (CONTENT / "三国演义.index.md").write_text(index, encoding="utf-8")
    log = """## [2026-08-19] ingest | 三国演义 书目接入 + 地理战役地图

- 原文：殆知阁 `集藏/演义/三国演义.txt`（毛评本系统 120 回）导入 `chapters/三国演义/`。
- 种子：人物、州郡经纬/城墙、战役事件（桃园、虎牢、长坂、赤壁等）。
- 功能：`/sanguo/campaign` Leaflet 写实地理底图 + 城墙多边形 + 事件回放。
"""
    (CONTENT / "三国演义.log.md").write_text(log, encoding="utf-8")


def main() -> None:
    n_loc = write_locations()
    n_ch = write_characters()
    n_ev = write_events()
    write_index_log()
    print(f"[三国演义] 地点 {n_loc} · 人物 {n_ch} · 事件 {n_ev} → {CONTENT}")


if __name__ == "__main__":
    main()
