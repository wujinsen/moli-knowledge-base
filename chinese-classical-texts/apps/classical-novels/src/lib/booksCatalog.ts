import type { CollectionEntry } from 'astro:content';

/** 与 src/content/books/*.md frontmatter 同步；content store 不可用时作路由兜底 */
export type BookData = CollectionEntry<'books'>['data'];

export const BOOKS_CATALOG: BookData[] = [
  {
    book: '红楼梦',
    slug: 'honglou',
    author: '曹雪芹',
    chapter_count: 120,
    features: ['reader', 'graph', 'poems', 'items', 'food', 'medicine', 'costume', 'custom', 'diet', 'places', 'garden', 'manor', 'capital', 'scene', 'bestiary', 'compare', 'kaozheng', 'saga'],
    summary: '以贾府兴衰与宝黛爱情为主线的章回体长篇小说，存脂评本与程高本异文。',
  },
  {
    book: '西游记',
    slug: 'xiyouji',
    author: '吴承恩',
    chapter_count: 100,
    features: ['reader', 'graph', 'bestiary', 'items', 'nan', 'route', 'quanshi', 'kaozheng', 'compare', 'saga', 'poems'],
    summary: '唐僧师徒四人西天取经，历经九九八十一难的神魔小说。',
  },
  {
    book: '金瓶梅',
    slug: 'jinpingmei',
    author: '兰陵笑笑生',
    chapter_count: 100,
    features: ['reader', 'graph', 'bestiary', 'places', 'town', 'silver', 'items', 'food', 'medicine', 'costume', 'custom', 'diet', 'sna', 'compare', 'chain', 'kaozheng', 'saga', 'poems'],
    summary: '借《水浒》西门庆故事敷演而成的世情小说，写市井家庭兴衰。正文来自殆知阁词话本。',
  },
  {
    book: '三国演义',
    slug: 'sanguo',
    author: '罗贯中',
    chapter_count: 120,
    features: ['reader', 'graph', 'bestiary', 'places', 'campaign', 'jingzhou', 'hanzhong', 'liangcao', 'sima', 'zhongyi', 'saga', 'kaozheng', 'items', 'stratagem', 'compare', 'poems'],
    summary: '从黄巾起义到三分归晋的历史演义，以州郡攻伐与英雄际会写乱世棋局。正文来自殆知阁毛评本系统。',
  },
  {
    book: '三国志',
    slug: 'sanguozhi',
    author: '陈寿',
    chapter_count: 65,
    features: ['reader', 'graph', 'bestiary', 'saga'],
    summary: '陈寿纪传 65 卷，裴松之注折叠。四库本；按魏蜀吴读，不按 120 回切。',
  },
  {
    book: '水浒传',
    slug: 'shuihu',
    author: '施耐庵',
    chapter_count: 120,
    features: ['reader', 'graph', 'bestiary', 'places', 'saga', 'kaozheng', 'chain', 'compare', 'xing', 'items', 'jiu', 'qian', 'nvxing', 'pindi'],
    summary: '官逼民反、聚义梁山、招安征讨。阅读底本为殆知阁百二十回全传；金批七十回可对勘。田虎王庆标后增。与金瓶梅分书，不共用人物页。',
  },
  {
    book: '聊斋志异',
    slug: 'liaozhai',
    author: '蒲松龄',
    chapter_count: 496,
    features: ['reader', 'bestiary', 'kaozheng'],
    summary: '淄川蒲松龄文言短篇。阅读底本为殆知阁十二卷本（近铸雪斋，496 篇）。女聊斋与俚曲另见考证。',
  },
  {
    book: '封神演义',
    slug: 'fengshen',
    author: '待考',
    chapter_count: 100,
    features: ['reader', 'graph', 'bestiary', 'saga', 'kaozheng', 'bang', 'items', 'zhen'],
    summary: '商周伐纣神魔百回。阅读底本为殆知阁百回本。核是封神榜与阐截两教。与西游记分书，不共用哪吒页。作者许/陈/陆诸说存疑。',
  },
  {
    book: '山海经',
    slug: 'shanhai',
    author: '题禹益',
    chapter_count: 18,
    features: ['reader', 'bestiary', 'kaozheng', 'places'],
    summary: '先秦地理博物。阅读底本为殆知阁四库郭璞注十八卷。神兽、名山与海外大荒。袁珂校注与广注见考证。',
  },
  {
    book: '神农本草经',
    slug: 'bencao',
    author: '托名神农',
    chapter_count: 19,
    features: ['reader', 'herbs', 'kaozheng'],
    summary: '本草百科种子书。阅读底本为殆知阁白文。药材条目，不是红楼诊脉。纲目见 /gangmu。',
  },
  {
    book: '本草纲目',
    slug: 'gangmu',
    author: '李时珍',
    chapter_count: 52,
    features: ['reader', 'herbs', 'yi', 'kaozheng'],
    summary: '本草文献百科。殆知阁五十二卷。正名药材与序例、百病主治是目录，不是问病开方。与神农分书。',
  },
];

export function catalogBookBySlug(slug: string): BookData | undefined {
  return BOOKS_CATALOG.find((b) => b.slug === slug);
}
