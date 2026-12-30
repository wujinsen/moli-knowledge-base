import { entityLabels, pageLabels } from './entity-labels';
import { graphLabels } from './graph-labels';
import { readerLabels } from './reader-labels';
import { moduleCopy } from './module-copy';
import type { BookSlug, SiteLocale } from './types';

const bookMeta = {
  honglou: {
    tagline: { zh: '钟鸣鼎食 · 终成虚话', en: 'Bells & tripods · all turns to void', ja: '鐘鳴鼎食 · 終に虚話' },
    editionNote: {
      zh: ' · 脂本优先 · 程高本续书',
      en: ' · Zhiping first · Chen-Gao continuation',
      ja: ' · 脂本優先 · 程高本続編',
    },
  },
  jinpingmei: {
    tagline: { zh: '金银满箧 · 终归一梦', en: 'Gold & silver fill the chest · one dream in the end', ja: '金銀満箧 · 結局は一夢' },
    editionNote: {
      zh: ' · 词话本优先 · 三版本',
      en: ' · Cihua first · three editions',
      ja: ' · 詞話本優先 · 三版本',
    },
  },
  xiyouji: {
    tagline: { zh: '九九八十一难 · 明心见性', en: 'Eighty-one trials · see your true mind', ja: '九九八十一難 · 明心見性' },
    editionNote: { zh: '', en: '', ja: '' },
  },
  sanguo: {
    tagline: { zh: '滚滚长江 · 是非成败', en: 'The river rolls on · rise and fall turn to void', ja: '滾滾長江 · 是非成敗' },
    editionNote: { zh: ' · 毛评本 · 可对勘嘉靖', en: ' · Mao commentary · Jiajing compare', ja: ' · 毛評本 · 嘉靖対勘可' },
  },
  sanguozhi: {
    tagline: { zh: '陈寿本文 · 裴注折叠', en: 'Chen Shou’s text · Pei notes folded', ja: '陳寿本文 · 裴注を折りたたみ' },
    editionNote: { zh: ' · 四库本 · 65 卷', en: ' · Siku edition · 65 juan', ja: ' · 四庫本 · 65 巻' },
  },
  shuihu: {
    tagline: { zh: '替天行道 · 终归一梦', en: 'Act for Heaven · one dream in the end', ja: '替天行道 · 終に一夢' },
    editionNote: { zh: ' · 百二十回全传 · 金批可对勘', en: ' · 120-chapter recension · Jinpi compare', ja: ' · 百二十回全伝 · 金批対勘可' },
  },
  liaozhai: {
    tagline: { zh: '青林黑塞 · 灯昏欲蕊', en: 'Green woods, black passes · the lamp gutters', ja: '青林黒塞 · 灯昏く蕊とならんとす' },
    editionNote: { zh: ' · 十二卷本', en: ' · 12-juan recension', ja: ' · 十二巻本' },
  },
  fengshen: {
    tagline: { zh: '阐截两教 · 姜尚封神', en: 'Chan and Jie · Jiang Shang invests the gods', ja: '闡截両教 · 姜尚封神' },
    editionNote: { zh: ' · 百回本 · 作者存疑', en: ' · 100-chapter recension · authorship debated', ja: ' · 百回本 · 作者は未決' },
  },
  shanhai: {
    tagline: { zh: '五藏山经 · 海外大荒', en: 'Five mountain classics · seas and wilderness', ja: '五蔵山経 · 海外大荒' },
    editionNote: { zh: ' · 四库郭璞注十八卷', en: ' · Siku Guo Pu 18 juan', ja: ' · 四庫郭璞注十八巻' },
  },
  bencao: {
    tagline: { zh: '三品应天地人 · 白文药条', en: 'Three grades · plain-text materia medica', ja: '三品応天地人 · 白文の薬条' },
    editionNote: { zh: ' · 殆知阁白文', en: ' · Daizhige plain text', ja: ' · 殆知閣白文' },
  },
  gangmu: {
    tagline: { zh: '十六部为纲 · 五十二卷', en: 'Sixteen divisions · fifty-two juan', ja: '十六部を綱とす · 五十二巻' },
    editionNote: { zh: ' · 殆知阁五十二卷', en: ' · Daizhige 52 juan', ja: ' · 殆知閣五十二巻' },
  },
} as const;

function booksFor(locale: SiteLocale) {
  const home = {
    zh: {
      honglou: {
        essence: '一首没落贵族的挽歌',
        summary: '以贾府兴衰与宝黛爱情为主线的章回体长篇小说，存脂评本与程高本异文。',
        motifs: ['绛珠还泪', '通灵宝玉', '大观园'],
      },
      xiyouji: {
        essence: '一场浪漫的神魔修心之旅',
        summary: '唐僧师徒西天取经，八十一难历劫修心，神魔与人性并写的长篇神魔小说。',
        motifs: ['金箍棒', '八十一难', '取经路'],
      },
      jinpingmei: {
        essence: '一面照见晚明世情的照妖镜',
        summary: '以西门庆家族与市井网络写晚明世态，金银、欲望与衰败交织的长篇章回小说。',
        motifs: ['白银流转', '西门府', '市井百态'],
      },
      sanguo: {
        essence: '一盘乱世英雄的三分棋局',
        summary: '从黄巾起义到三分归晋，以州郡攻伐与英雄际会写东汉末至西晋的历史演义。',
        motifs: ['桃园结义', '青龙偃月', '赤壁鏖兵'],
      },
      sanguozhi: {
        essence: '一部据事直书的纪传史',
        summary: '陈寿《三国志》65 卷，裴松之注折叠。四库本；按魏蜀吴纪传读。',
        motifs: ['武帝纪', '隆中对', '裴松之注'],
      },
      shuihu: {
        essence: '一场官逼民反的聚义传奇',
        summary: '从误走妖魔到蓼儿洼聚义，写逼上梁山、招安征讨。百二十回全传；与金瓶梅分书。',
        motifs: ['逼上梁山', '石碣排座次', '忠义招安'],
      },
      liaozhai: {
        essence: '一部花妖狐鬼的孤愤之书',
        summary: '淄川蒲松龄文言短篇。殆知阁十二卷本 496 篇。',
        motifs: ['花妖狐鬼', '异史氏曰', '人鬼恩义'],
      },
      fengshen: {
        essence: '一榜商周神魔的封神谱',
        summary: '武王伐纣神魔百回。核是封神榜与阐截两教。与西游记分书。',
        motifs: ['封神榜', '哪吒莲花', '渭水飞熊'],
      },
      shanhai: {
        essence: '一部山海绝域的博物图',
        summary: '先秦地理博物。四库郭璞注十八卷。神兽、名山与海外大荒。',
        motifs: ['精卫填海', '夸父逐日', '西王母'],
      },
      bencao: {
        essence: '一部托名神农的本草种子',
        summary: '殆知阁白文《神农本草经》。药材条目，不是红楼诊脉。纲目见 /gangmu。',
        motifs: ['上品养命', '七情合和', '丹沙玉泉'],
      },
      gangmu: {
        essence: '一部十六部本草的格物通典',
        summary: '李时珍《本草纲目》五十二卷。正名药材与序例、百病主治是目录，不是问病开方。',
        motifs: ['十六部为纲', '百病主治', '气味主治'],
      },
    },
    en: {
      honglou: {
        essence: 'An elegy for a declining aristocratic house',
        summary:
          'A chapter novel centered on the Jia clan’s rise and fall and the Ba–Dai bond, with Zhiping and Chen-Gao textual variants.',
        motifs: ['Crimson Pearl’s tears', 'Magic Jade', 'Grand View Garden'],
      },
      xiyouji: {
        essence: 'A romantic journey of gods, demons, and self-cultivation',
        summary:
          'Tripitaka’s pilgrimage westward through eighty-one tribulations—a long religious fantasy of trial and awakening.',
        motifs: ['Iron Staff', '81 tribulations', 'The road west'],
      },
      jinpingmei: {
        essence: 'A mirror held up to late-Ming society',
        summary:
          'The Ximen household and urban networks expose desire, silver, and decay in a full-length worldly novel.',
        motifs: ['Silver in motion', 'Ximen mansion', 'Street life'],
      },
      sanguo: {
        essence: 'A chessboard of heroes in a fractured age',
        summary:
          'From the Yellow Turban uprising to the Jin reunification: a historical romance of cities, campaigns, and sworn brotherhood.',
        motifs: ['Peach Garden oath', 'Red Cliffs', 'Three kingdoms, one Jin'],
      },
      sanguozhi: {
        essence: 'A documentary chronicle in biographical form',
        summary: 'Chen Shou’s Sanguozhi in 65 juan, with Pei Songzhi’s notes folded. Siku edition.',
        motifs: ['Annals of Emperor Wu', 'Longzhong Plan', 'Pei’s commentary'],
      },
      shuihu: {
        essence: 'A tale of forced rebellion and marsh brotherhood',
        summary:
          'From loosed stars to the marsh at Liao’erwa: forced to Liangshan, amnesty, and campaigns. 120-chapter recension; separate from Jin Ping Mei.',
        motifs: ['Forced to Liangshan', 'The stone tablet ranks', 'Loyalty and amnesty'],
      },
      liaozhai: {
        essence: 'A book of solitary indignation among foxes and ghosts',
        summary:
          'Pu Songling’s classical tales. Daizhige 12-juan recension, 496 pieces.',
        motifs: ['Fox, ghost, flower', 'The Historian of the Strange says', 'Human–ghost bonds'],
      },
      fengshen: {
        essence: 'A canon of gods invested after the Shang–Zhou war',
        summary:
          'A hundred-chapter gods-and-demons novel of King Wu’s campaign. Nucleus: the Investiture list and the Chan/Jie schools. Separate from Journey to the West.',
        motifs: ['Investiture list', 'Nezha’s lotus body', 'The flying-bear dream'],
      },
      shanhai: {
        essence: 'A gazetteer of mountains, seas, and strange beings',
        summary:
          'A pre-Qin geographic bestiary in 18 juan, Guo Pu’s Siku commentary. Beasts, named mountains, and the wilderness beyond the seas.',
        motifs: ['Jingwei filling the sea', 'Kuafu chasing the sun', 'Queen Mother of the West'],
      },
      bencao: {
        essence: 'A seed materia medica attributed to Shennong',
        summary:
          'Daizhige plain-text Shennong Bencao Jing. Herb entries, not Honglou prescriptions. Bencao Gangmu is a separate book.',
        motifs: ['Superior drugs nourish life', 'Seven affections', 'Cinnabar and jade spring'],
      },
      gangmu: {
        essence: 'A encyclopedic materia medica in sixteen divisions',
        summary:
          'Li Shizhen’s Bencao Gangmu in 52 juan. Named drugs and medical headings are a catalogue, not a clinic.',
        motifs: ['Sixteen divisions', 'Drugs for all diseases', 'Qi, flavor, indications'],
      },
    },
    ja: {
      honglou: {
        essence: '没落する貴族の挽歌',
        summary: '賈府の興亡と宝黛の恋を軸とする章回小説。脂評本と程高本の異文を収録。',
        motifs: ['絳珠返涙', '通霊宝玉', '大観園'],
      },
      xiyouji: {
        essence: '神魔と修心のロマンな旅',
        summary: '唐僧一行の西天取经、八十一難を経た修行の長編神魔小説。',
        motifs: ['金箍棒', '八十一難', '取经路'],
      },
      jinpingmei: {
        essence: '晚明の世相を映す鏡',
        summary: '西门庆家と市井のネットワークで欲望・銀・衰败を描く長篇章回小説。',
        motifs: ['白銀の流れ', '西門府', '市井百態'],
      },
      sanguo: {
        essence: '乱世英雄の三分棋局',
        summary: '黄巾の乱から三分帰晋まで、州郡攻伐と英雄の際会を描く歴史演義。',
        motifs: ['桃園結義', '赤壁の戦い', '三分帰晋'],
      },
      sanguozhi: {
        essence: '据事直書の紀伝体史書',
        summary: '陳寿『三国志』65巻。裴松之注を折りたたみ。四庫本。',
        motifs: ['武帝紀', '隆中対', '裴松之注'],
      },
      shuihu: {
        essence: '官逼民反の聚義の伝奇',
        summary: '妖魔を放ち梁山に聚義し、招安と征討へ。百二十回全伝。金瓶梅とは分書。',
        motifs: ['逼上梁山', '石碣の座次', '忠義と招安'],
      },
      liaozhai: {
        essence: '花妖狐鬼の孤憤の書',
        summary: '淄川の蒲松齢による文言短篇。殆知閣十二巻本 496 篇。',
        motifs: ['花妖狐鬼', '異史氏曰', '人鬼の恩義'],
      },
      fengshen: {
        essence: '商周を封神する神魔の譜',
        summary: '武王伐紂の神魔百回。核は封神榜と闡截両教。西遊記とは分書。',
        motifs: ['封神榜', '哪吒の蓮花', '渭水の飛熊'],
      },
      shanhai: {
        essence: '山海の絶域を記す博物の図',
        summary: '先秦の地理博物。四庫郭璞注十八巻。神獣・名山と海外大荒。',
        motifs: ['精衛填海', '夸父逐日', '西王母'],
      },
      bencao: {
        essence: '神農に仮託された本草の種子',
        summary: '殆知閣白文『神農本草経』。薬材条目であり、紅楼の方剤ではない。綱目は別書。',
        motifs: ['上品養命', '七情合和', '丹沙玉泉'],
      },
      gangmu: {
        essence: '十六部の本草による格物の通典',
        summary: '李時珍『本草綱目』五十二巻。正名薬材と序例・百病主治は目録であり、問病開方ではない。',
        motifs: ['十六部を綱とす', '百病主治', '気味主治'],
      },
    },
  }[locale];

  return (['honglou', 'xiyouji', 'jinpingmei', 'sanguo', 'sanguozhi', 'shuihu', 'liaozhai', 'fengshen', 'shanhai', 'bencao', 'gangmu'] as BookSlug[]).reduce(
    (acc, slug) => {
      acc[slug] = {
        ...home[slug],
        tagline: bookMeta[slug].tagline[locale],
        editionNote: bookMeta[slug].editionNote[locale],
      };
      return acc;
    },
    {} as Record<
      BookSlug,
      {
        essence: string;
        summary: string;
        motifs: string[];
        tagline: string;
        editionNote: string;
      }
    >,
  );
}

export const messages = {
  zh: {
    siteTitle: '古典名著知识库',
    search: '检索',
    pageTitle: '首页',
    subtitle: '中 国 古 典 名 著 · 知 识 图 谱',
    title: '古典名著',
    lead1: '以 raw 只读真相源为根，LLM 维护的人物、关系、名物与版本图谱。',
    lead2: '一部贵族挽歌，一程神魔修心，一榜商周封神，一面世情照妖镜，一盘三分棋局，一部纪传史，一场梁山聚义，一部花妖狐鬼，一部山海博物，一部本草经，一部本草纲目。',
    booksMissingTitle: '书目卡片未加载',
    booksMissingBody:
      '开发模式下 Astro 内容库写入失败（常见于 Windows 上多个 dev 进程争用 .astro/data-store.json）。请在项目目录执行 npm run dev:clean，只保留一个 dev 实例；或使用 npm run build && npm run preview。',
    enter: '入 →',
    footer: '数据由 LLM 按 AGENTS.md 维护 · 原文只读真相源 · 事实与推论分层',
    chapterUnit: '回',
    taleUnit: '篇',
    juanUnit: '卷',
    jingUnit: '经',
    buUnit: '部',
    nav: { canon: '典籍', search: '检索', modules: '探索模块' },
    ui: {
      exploreModules: '探索模块',
      chapterIndex: '回目目录',
      taleIndex: '篇目目录',
      juanIndex: '纪传目录',
      jingIndex: '经目目录',
      buIndex: '部品目录',
      fullTextSearch: '全文检索',
      planned: '未做',
      searchTitle: '站内检索',
      searchLead: '检索人物、回目、主题、地点、名物与三国志纪传 / 裴注 / 评曰、聊斋异史氏曰。不依赖全量 pagefind 索引。',
      contentNote:
        '章回原文保持中文（真相源）。wiki 条目随 ingest 逐步补齐英日译文；缺译时回退中文。',
      itemsFoldHint: '分类已折叠 — 点击「全部展开」查看名物卡片',
      itemsEmpty: '本书暂无名物实体页。',
      itemsExtraPrefix: '医药、饮食、服饰、民俗规章实体（共',
      itemsExtraSuffix: '条）',
      kaozhengEmpty: '尚无考证专题。请在 src/content/topics/ 下新建 category: 考证 的 topic。',
      searchPlaceholder: '搜索人物 / 回目 / 主题…',
      readSanguozhi: '阅读三国志 · 武帝纪',
    },
    entity: entityLabels.zh,
    pages: pageLabels.zh,
    graph: graphLabels.zh,
    reader: readerLabels.zh,
    books: booksFor('zh'),
    modules: moduleCopy.zh,
  },
  en: {
    siteTitle: 'Classical Novels Wiki',
    search: 'Search',
    pageTitle: 'Home',
    subtitle: 'C L A S S I C A L · N O V E L S · K N O W L E D G E · G R A P H',
    title: 'Classical Novels',
    lead1: 'Built on read-only source texts, with LLM-curated characters, relations, artifacts, and edition graphs.',
    lead2: 'An aristocratic elegy, a spiritual pilgrimage, an investiture of gods, a worldly mirror, a chessboard of three kingdoms, a documentary chronicle, a marsh rebellion, fox-ghost tales, a mountain-sea gazetteer, and a materia medica.',
    booksMissingTitle: 'Book cards failed to load',
    booksMissingBody:
      'Content collection sync failed in dev (often multiple dev processes on Windows). Run npm run dev:clean and keep one dev server, or npm run build && npm run preview.',
    enter: 'Enter →',
    footer: 'Curated by LLM per AGENTS.md · Read-only sources · Facts separated from inference',
    chapterUnit: 'ch.',
    taleUnit: 'tale',
    juanUnit: 'juan',
    jingUnit: 'classic',
    buUnit: 'section',
    nav: { canon: 'Canon', search: 'Search', modules: 'Modules' },
    ui: {
      exploreModules: 'Explore modules',
      chapterIndex: 'Chapter index',
      taleIndex: 'Tale index',
      juanIndex: 'Annals index',
      jingIndex: 'Classic index',
      buIndex: 'Section index',
      fullTextSearch: 'Full-text search',
      planned: 'Planned',
      searchTitle: 'Site search',
      searchLead: 'Search characters, chapters, topics, places, artifacts, Sanguozhi annals / Pei notes / appraisals, and Liaozhai Yishi-shi yue. No full Pagefind index required.',
      contentNote:
        'Chapter source text stays in Chinese. Wiki entries gain EN/JA over time; missing translations fall back to Chinese.',
      itemsFoldHint: 'Sections collapsed — click Expand all to show item cards',
      itemsEmpty: 'No artifact entries for this book yet.',
      itemsExtraPrefix: 'Medicine, food, costume & custom entities (',
      itemsExtraSuffix: ' total)',
      kaozhengEmpty: 'No textual-research topics yet. Add topics with category: 考证 under src/content/topics/.',
      searchPlaceholder: 'Search characters / chapters / topics…',
      readSanguozhi: 'Read Sanguozhi · Annals of Emperor Wu',
    },
    entity: entityLabels.en,
    pages: pageLabels.en,
    graph: graphLabels.en,
    reader: readerLabels.en,
    books: booksFor('en'),
    modules: moduleCopy.en,
  },
  ja: {
    siteTitle: '古典小説ナレッジベース',
    search: '検索',
    pageTitle: 'ホーム',
    subtitle: '中 国 古 典 小 説 · 知 識 グ ラ フ',
    title: '古典名著',
    lead1: '只読の原文を根拠に、LLM が人物・関係・名物・版本を整理した知識图谱。',
    lead2: '貴族の挽歌、神魔の修行の旅、商周の封神、晚明世情を映す鏡、三分の棋局、紀伝の史書、梁山の聚義、花妖狐鬼、山海の博物、本草経。',
    booksMissingTitle: '書目カードを読み込めません',
    booksMissingBody:
      '開発モードでコンテンツ同期に失敗しました（Windows で dev 複数起動時に多い）。npm run dev:clean の後 dev を1つにするか、npm run build && npm run preview を使ってください。',
    enter: '入る →',
    footer: 'AGENTS.md に従い LLM が維持 · 原文は只読 · 事実と推論を分離',
    chapterUnit: '回',
    taleUnit: '篇',
    juanUnit: '巻',
    jingUnit: '経',
    buUnit: '部',
    nav: { canon: '典籍', search: '検索', modules: 'モジュール' },
    ui: {
      exploreModules: 'モジュール',
      chapterIndex: '回目一覧',
      taleIndex: '篇目一覧',
      juanIndex: '紀伝目録',
      jingIndex: '経目一覧',
      buIndex: '部品一覧',
      fullTextSearch: '全文検索',
      planned: '未実装',
      searchTitle: 'サイト内検索',
      searchLead: '人物・回目・トピック・地名・名物、および三国志紀伝／裴注／評曰、聊斎の異史氏曰を検索。Pagefind の全量索引は不要。',
      contentNote:
        '章回原文は中国語のまま（真相源）。wiki は ingest に随い英日訳を追加；未訳は中国語にフォールバック。',
      itemsFoldHint: '分類が折りたたまれています — 「全部展开」でカードを表示',
      itemsEmpty: '名物エントリはまだありません。',
      itemsExtraPrefix: '医薬・飲食・服飾・民俗エントリ（計',
      itemsExtraSuffix: '件）',
      kaozhengEmpty: '考証トピックがありません。src/content/topics/ に category: 考证 の topic を追加してください。',
      searchPlaceholder: '人物 / 回目 / トピックを検索…',
      readSanguozhi: '三国志を読む · 武帝紀',
    },
    entity: entityLabels.ja,
    pages: pageLabels.ja,
    graph: graphLabels.ja,
    reader: readerLabels.ja,
    books: booksFor('ja'),
    modules: moduleCopy.ja,
  },
} as const satisfies Record<SiteLocale, Record<string, unknown>>;

export type SiteMessages = (typeof messages)[SiteLocale];
