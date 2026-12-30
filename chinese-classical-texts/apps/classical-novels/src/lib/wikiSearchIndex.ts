/** 站内检索目录：只从 JSON 快照抽短字段，供 /search 在无 pagefind 时使用。 */

import charactersIndex from '../data/characters_index.json';
import topicsIndex from '../data/topics_index.json';
import locationsIndex from '../data/locations_index.json';
import itemsIndex from '../data/items_index.json';
import eventsIndex from '../data/events_index.json';
import chaptersIndex from '../data/chapters_index.json';
import herbsIndex from '../data/herbs_index.json';
import { SLUG_BY_BOOK, type SnapshotIndex } from './contentSnapshot';
import { characterHref } from './sna';
import { readChapterPath, defaultEditionForBook } from './editions';
import { kindLabel, type ItemKind } from './itemsKind';
import { zhuanHref, zhuanLabel, type ZhuanEntry } from './sanguozhi';
import { peiHref } from './peiIndex';
import { pingHref } from './pingIndex';
import { yishiHref, yishiReadHref } from './yishiIndex';
import sanguozhi from '../data/sanguozhi.json';
import peiCatalog from '../data/sanguozhi.pei.json';
import pingCatalogJson from '../data/sanguozhi.ping.json';
import yishiCatalogJson from '../data/liaozhai.yishi.json';
import sagaCatalogJson from '../data/sanguozhi.saga.json';
import { sagaEventHref, sagaHref } from './zhuanSaga';
import { ordinalLabel, readerUnitFor } from './readerUnit';
import type { SearchDoc } from './wikiSearch';

type CharRow = {
  id: string;
  type?: string;
  name: string;
  aliases?: string[];
  summary?: string;
  tags?: string[];
  book: string;
};

type TopicRow = {
  title: string;
  summary?: string;
  tags?: string[];
  book: string;
};

type LocRow = {
  id: string;
  name: string;
  aliases?: string[];
  summary?: string;
  tags?: string[];
  book: string;
};

type ItemRow = {
  id: string;
  name: string;
  summary?: string;
  tags?: string[];
  kind?: string;
  book: string;
};

type EventRow = {
  id: string;
  title: string;
  summary?: string;
  aliases?: string[];
  tags?: string[];
  book: string;
};

type HerbRow = {
  id: string;
  name: string;
  aliases?: string[];
  summary?: string;
  grade?: string;
  category?: string;
  book: string;
};

type ChapterRow = { number: number; title: string };

function walkBooks<T extends { book?: string }>(
  index: SnapshotIndex<T>,
  push: (slug: string, book: string, row: T) => void,
) {
  for (const [slug, pack] of Object.entries(index.books ?? {})) {
    const book = pack.book;
    for (const row of pack.entries ?? []) push(slug, book, row);
  }
}

function extra(...parts: (string | string[] | undefined)[]): string {
  return parts
    .flatMap((p) => (Array.isArray(p) ? p : p ? [p] : []))
    .filter(Boolean)
    .join(' ');
}

export function buildSearchCatalog(): SearchDoc[] {
  const docs: SearchDoc[] = [];

  walkBooks(charactersIndex as SnapshotIndex<CharRow>, (slug, book, row) => {
    docs.push({
      href: characterHref(slug, row.id),
      title: row.name,
      kind: row.type === 'monster' ? '妖怪' : '人物',
      book,
      slug,
      summary: row.summary ?? '',
      extra: extra(row.id, row.aliases, row.tags),
    });
  });

  walkBooks(topicsIndex as SnapshotIndex<TopicRow>, (slug, book, row) => {
    docs.push({
      href: `/${slug}/topics/${encodeURIComponent(row.title)}`,
      title: row.title,
      kind: '主题',
      book,
      slug,
      summary: row.summary ?? '',
      extra: extra(row.tags),
    });
  });

  walkBooks(locationsIndex as SnapshotIndex<LocRow>, (slug, book, row) => {
    docs.push({
      href: `/${slug}/l/${encodeURIComponent(row.id)}`,
      title: row.name,
      kind: '地点',
      book,
      slug,
      summary: row.summary ?? '',
      extra: extra(row.id, row.aliases, row.tags),
    });
  });

  walkBooks(herbsIndex as SnapshotIndex<HerbRow>, (slug, book, row) => {
    docs.push({
      href: `/${slug}/h/${encodeURIComponent(row.id)}`,
      title: row.name,
      kind: '药材',
      book,
      slug,
      summary: row.summary ?? '',
      extra: extra(row.id, row.aliases, row.grade, row.category),
    });
  });

  walkBooks(itemsIndex as SnapshotIndex<ItemRow>, (slug, book, row) => {
    const kind = (row.kind ?? 'artifact') as ItemKind;
    docs.push({
      href: `/${slug}/i/${encodeURIComponent(row.id)}`,
      title: row.name,
      kind: kindLabel(kind, book),
      book,
      slug,
      summary: row.summary ?? '',
      extra: extra(row.id, row.tags, kind),
    });
  });

  walkBooks(eventsIndex as SnapshotIndex<EventRow>, (slug, book, row) => {
    docs.push({
      href: `/${slug}/e/${encodeURIComponent(row.id)}`,
      title: row.title,
      kind: '事件',
      book,
      slug,
      summary: row.summary ?? '',
      extra: extra(row.id, row.aliases, row.tags),
    });
  });

  const chapterBooks = (chaptersIndex as { books: Record<string, Record<string, ChapterRow[]>> }).books;
  for (const [book, editions] of Object.entries(chapterBooks ?? {})) {
    const slug = SLUG_BY_BOOK[book];
    if (!slug) continue;
    const ed = defaultEditionForBook(book);
    const rows = editions[ed] ?? Object.values(editions)[0] ?? [];
    for (const ch of rows) {
      docs.push({
        href: readChapterPath(slug, book, ch.number, ed),
        title: `${ordinalLabel(ch.number, readerUnitFor(book))} ${ch.title}`,
        kind:
          readerUnitFor(book) === '篇'
            ? '篇目'
            : readerUnitFor(book) === '经'
              ? '经目'
              : readerUnitFor(book) === '部'
                ? '部品'
                : '回目',
        book,
        slug,
        summary: '',
        extra: `${ch.number} ${ed}`,
      });
    }
  }

  const juan = (sanguozhi as { juan: ZhuanEntry[] }).juan ?? [];
  for (const row of juan) {
    docs.push({
      href: zhuanHref(row.id),
      title: zhuanLabel(row),
      kind: '纪传',
      book: '三国志',
      slug: 'sanguozhi',
      summary: row.title,
      extra: extra(row.id, row.part, row.characters),
    });
  }

  const pei = peiCatalog as {
    notes: { id: string; title: string; kind: string; summary: string; cited?: string }[];
    seealso: { id: string; title: string; summary: string }[];
  };
  for (const n of pei.notes ?? []) {
    docs.push({
      href: peiHref({ tab: 'notes', kind: n.kind, focus: n.id }),
      title: n.title,
      kind: '裴注',
      book: '三国志',
      slug: 'sanguozhi',
      summary: n.summary,
      extra: extra(n.kind, n.cited, '裴注'),
    });
  }
  for (const s of pei.seealso ?? []) {
    docs.push({
      href: peiHref({ tab: 'seealso', focus: s.id }),
      title: s.title,
      kind: '互见',
      book: '三国志',
      slug: 'sanguozhi',
      summary: s.summary,
      extra: '纪传 互见',
    });
  }

  const ping = pingCatalogJson as {
    ping: { juan: string; title: string; part: string; excerpt: string }[];
  };
  docs.push({
    href: pingHref(),
    title: '评曰索引',
    kind: '评曰',
    book: '三国志',
    slug: 'sanguozhi',
    summary: '陈寿卷末史论，按魏蜀吴列。',
    extra: '评曰 史论',
  });
  for (const p of ping.ping ?? []) {
    docs.push({
      href: zhuanHref(p.juan),
      title: `评曰 · ${p.title}`,
      kind: '评曰',
      book: '三国志',
      slug: 'sanguozhi',
      summary: p.excerpt,
      extra: extra(p.part, '评曰'),
    });
  }

  const yishi = yishiCatalogJson as {
    yishi: { n: number; juan: number; title: string; excerpt: string }[];
    note?: string;
  };
  docs.push({
    href: yishiHref(),
    title: '异史氏曰索引',
    kind: '异史氏曰',
    book: '聊斋志异',
    slug: 'liaozhai',
    summary: '蒲松龄篇末议论，按十二卷列。不是陈寿评曰。',
    extra: extra('异史氏曰', yishi.note, '篇末'),
  });
  for (const y of yishi.yishi ?? []) {
    docs.push({
      href: yishiReadHref(y.n),
      title: `异史氏曰 · ${y.title}`,
      kind: '异史氏曰',
      book: '聊斋志异',
      slug: 'liaozhai',
      summary: y.excerpt,
      extra: extra(`卷${y.juan}`, '第' + String(y.n) + '篇', '异史氏曰'),
    });
  }

  const saga = sagaCatalogJson as {
    events: { id: string; title: string; summary: string; when?: string; caution?: string; phase?: string }[];
    note?: string;
  };
  docs.push({
    href: sagaHref(),
    title: '三国志 · 大事记',
    kind: '大事记',
    book: '三国志',
    slug: 'sanguozhi',
    summary: '陈寿纪传编年。不含桃园、华容、空城、七擒关目。',
    extra: extra('纲', saga.note, '编年'),
  });
  for (const e of saga.events ?? []) {
    docs.push({
      href: sagaEventHref(e.id),
      title: e.title,
      kind: '大事记',
      book: '三国志',
      slug: 'sanguozhi',
      summary: e.summary,
      extra: extra(e.id, e.when, e.phase, e.caution, '大事记'),
    });
  }

  docs.push({
    href: '/sanguo/jingzhou',
    title: '荆州纵切',
    kind: '主题',
    book: '三国演义',
    slug: 'sanguo',
    summary: '沿江陵易手：孕育、鼎立、逆转、尾声。小说荆州多等于江陵城。',
    extra: '借荆州 失荆州 隆中对 白衣渡江 夷陵 江陵',
  });

  docs.push({
    href: '/shuihu/jiu',
    title: '酒纵切',
    kind: '主题',
    book: '水浒传',
    slug: 'shuihu',
    summary: '市井散酒、草料场、浔阳楼、菊花会与招安御酒。不采蓝尾酒。',
    extra: '三碗不过冈 浔阳楼 菊花之会 五台山 快活林 黄封御酒 透瓶香',
  });

  docs.push({
    href: '/shuihu/qian',
    title: '金钱纵切',
    kind: '主题',
    book: '水浒传',
    slug: 'shuihu',
    summary: '打点、疏财、军粮。挂刑律，不建金瓶白银 SNA。',
    extra: '柴进 仗义疏财 生辰纲 杀威棒 及时雨 大名府',
  });

  docs.push({
    href: '/shuihu/nv',
    title: '女性纵切',
    kind: '主题',
    book: '水浒传',
    slug: 'shuihu',
    summary: '祸水线、女将、李师师。分书不把金瓶人物页当水浒页。',
    extra: '阎婆惜 潘金莲 潘巧云 扈三娘 李师师 林娘子',
  });

  docs.push({
    href: '/shuihu/pindi',
    title: '金批品第',
    kind: '主题',
    book: '水浒传',
    slug: 'shuihu',
    summary: '读法点名三十二人等第与六人粗鲁对照。评点图层，不写入身份。',
    extra: '武松上上 宋江下下 李逵 鲁达 时迁 粗鲁 粗卤',
  });

  docs.push({
    href: '/fengshen/lieguo',
    title: '列国',
    kind: '主题',
    book: '封神演义',
    slug: 'fengshen',
    summary: '第100回分封列国。小说层，不是商周封建信史。正文自称七十二国，具名不凑。飞廉恶来是续封，不是列国。',
    extra: '鲁 齐 燕 宋 微子 箕子 周公 营邱 镐京 七十二',
  });

  docs.push({
    href: '/fengshen/bang',
    title: '封神榜',
    kind: '主题',
    book: '封神演义',
    slug: 'fengshen',
    summary: '第99回神位表。小说层，不是商周祀典。第100回飞廉恶来是续封，不是列国。',
    extra: '姜子牙 闻仲 黄飞虎 申公豹 赵公明 三霄 365',
  });

  docs.push({
    href: '/fengshen/zhen',
    title: '阵谱',
    kind: '主题',
    book: '封神演义',
    slug: 'fengshen',
    summary: '十绝、诛仙、万仙。烈阵从底本。戮仙底本或作戳仙。',
    extra: '秦完 赵江 金光圣母 红沙 陆压 武王 多宝 金灵圣母 诛仙 万仙',
  });

  docs.push({
    href: '/fengshen/items',
    title: '法宝谱系',
    kind: '主题',
    book: '封神演义',
    slug: 'fengshen',
    summary: '十绝破阵具名宝、哪吒莲花四宝、诛仙四剑。与西游风火轮、乾坤袋分书。',
    extra: '打神鞭 乾坤圈 定海珠 金蛟剪 太极图 九龙神火罩 诛仙剑 七宝妙树 乾坤袋',
  });

  docs.push({
    href: '/sanguo/hanzhong',
    title: '汉中纵切',
    kind: '主题',
    book: '三国演义',
    slug: 'sanguo',
    summary: '入局、争汉、称王、失守。南郑一带，不是斜谷骆谷阴平走廊。失守在第116回。',
    extra: '定军山 汉中王 鸡肋 张鲁 钟会 沔阳 出秦川',
  });

  docs.push({
    href: '/sanguo/sima',
    title: '司马氏链',
    kind: '主题',
    book: '三国演义',
    slug: 'sanguo',
    summary: '懿师昭炎：潜伏、抗衡、秉政、代魏。文学掾在第39回。',
    extra: '高平陵 废曹芳 南阙 受禅 司马懿 司马炎 三马同槽',
  });

  docs.push({
    href: '/sanguo/topics/英雄时代与门阀收割',
    title: '英雄时代与门阀收割',
    kind: '主题',
    book: '三国演义',
    slug: 'sanguo',
    summary: '前半英雄角逐、后半司马门收割。装病出山与九品机制不倒灌毛评。',
    extra: '司马懿 九品中正 高平陵 陈群 蒋济 鹰视狼顾 文学掾',
  });

  docs.push({
    href: '/sanguo/liang',
    title: '粮草纵切',
    kind: '主题',
    book: '三国演义',
    slug: 'sanguo',
    summary: '断粮、转运、体量。乌巢烧粮、街亭粮道、木牛屯田。赤壁不是劫粮。',
    extra: '乌巢 街亭 木牛流马 屯田 益州罢敝 沓中 粮尽 六出祁山',
  });

  docs.push({
    href: '/sanguo/topics/战略天花板',
    title: '战略天花板',
    kind: '主题',
    book: '三国演义',
    slug: 'sanguo',
    summary: '六出是回数。底层是益州罢敝加山路半径。后设户口不倒灌。',
    extra: '北伐 秦岭 斜谷 木牛 出师表 益州罢敝 坚壁',
  });

  docs.push({
    href: '/sanguo/zhongyi',
    title: '忠义关目链',
    kind: '主题',
    book: '三国演义',
    slug: 'sanguo',
    summary: '桃园、约三事、华容、麦城、伐吴。义收成私仇，再叠司马门假忠。关帝不写入身份。',
    extra: '桃园结义 华容义释 败走麦城 急兄仇 玉泉 出师表',
  });

  docs.push({
    href: '/sanguo/zhi',
    title: '智计谱',
    kind: '主题',
    book: '三国演义',
    slug: 'sanguo',
    summary: '三十七计。种子、职官外交、将佐。不套三十六计空名。',
    extra: '空城 苦肉 连环 逸待劳 百骑 席间 斩孙綝 计取桂阳',
  });

  docs.push({
    href: '/sanguo/campaign?geo=shi',
    title: '史地层',
    kind: '主题',
    book: '三国演义',
    slug: 'sanguo',
    summary: '战役地图可切史地。只叠已有城点，不新建阴平江油 GIS。',
    extra: '宋杰 合肥 濡须 汉中 夷陵 兵争要地',
  });

  docs.push({
    href: '/shanhai/bestiary',
    title: '神兽图鉴',
    kind: '主题',
    book: '山海经',
    slug: 'shanhai',
    summary: '兽、鸟、神、人。',
    extra: '狌狌 精卫 西王母 形天 夸父 烛龙 九尾狐 帝江',
  });

  docs.push({
    href: '/shanhai/places',
    title: '名山图鉴',
    kind: '主题',
    book: '山海经',
    slug: 'shanhai',
    summary: '昆仑、不周、玉山。经文地理，不是今地 GIS。',
    extra: '招摇山 发鸠山 钟山 三危山 会稽山',
  });

  docs.push({
    href: '/bencao/herbs',
    title: '药材目录',
    kind: '主题',
    book: '神农本草经',
    slug: 'bencao',
    summary: '三品 × 六部。条目是药，不是红楼方剂。',
    extra: '丹沙 玉泉 甘草 五石脂 上品 中品 下品',
  });

  docs.push({
    href: '/gangmu/herbs',
    title: '药材目录',
    kind: '主题',
    book: '本草纲目',
    slug: 'gangmu',
    summary: '十六部正名。条目是药，不是红楼方剂。',
    extra: '人参 甘草 丹砂 雨水 十六部',
  });
  docs.push({
    href: '/gangmu/yi',
    title: '医学内容',
    kind: '主题',
    book: '本草纲目',
    slug: 'gangmu',
    summary: '序例格子与百病主治。不是问病开方。',
    extra: '十剂 气味阴阳 诸风 伤寒 消渴',
  });

  return docs;
}
