export type ThemeKey = 'honglou' | 'xiyouji' | 'jinpingmei' | 'sanguo' | 'sanguozhi' | 'shuihu' | 'liaozhai' | 'fengshen' | 'shanhai' | 'bencao' | 'gangmu';

export interface ModulePreview {
  intro: string;
  dimensions: { title: string; desc: string }[];
  phases: string[];
  relatedDoc: string;
}

export interface BookModule {
  key: string;
  glyph: string;
  title: string;
  desc: string;
  href?: string;
  status: 'live' | 'planned';
  preview?: ModulePreview;
}

export interface BookTheme {
  theme: ThemeKey;
  essence: string;
  tagline: string;
  motifs: string[];
}

export const THEME_BY_SLUG: Record<string, BookTheme> = {
  honglou: {
    theme: 'honglou',
    essence: '一首没落贵族的挽歌',
    tagline: '钟鸣鼎食 · 终成虚话',
    motifs: ['绛珠还泪', '通灵宝玉', '大观园'],
  },
  xiyouji: {
    theme: 'xiyouji',
    essence: '一场浪漫的神魔修心之旅',
    tagline: '九九八十一难 · 明心见性',
    motifs: ['金箍棒', '八十一难', '取经路'],
  },
  jinpingmei: {
    theme: 'jinpingmei',
    essence: '一面照见晚明世情的照妖镜',
    tagline: '金银满箧 · 终归一梦',
    motifs: ['白银流转', '西门府', '市井百态'],
  },
  sanguo: {
    theme: 'sanguo',
    essence: '一盘乱世英雄的三分棋局',
    tagline: '滚滚长江 · 是非成败',
    motifs: ['桃园结义', '赤壁鏖兵', '三分归晋'],
  },
  sanguozhi: {
    theme: 'sanguozhi',
    essence: '一部据事直书的纪传史',
    tagline: '陈寿本文 · 裴注折叠',
    motifs: ['武帝纪', '隆中对', '裴松之注'],
  },
  shuihu: {
    theme: 'shuihu',
    essence: '一场官逼民反的聚义传奇',
    tagline: '替天行道 · 终归一梦',
    motifs: ['逼上梁山', '石碣排座次', '忠义招安'],
  },
  liaozhai: {
    theme: 'liaozhai',
    essence: '一部花妖狐鬼的孤愤之书',
    tagline: '青林黑塞 · 灯昏欲蕊',
    motifs: ['花妖狐鬼', '异史氏曰', '人鬼恩义'],
  },
  fengshen: {
    theme: 'fengshen',
    essence: '一榜商周神魔的封神谱',
    tagline: '阐截两教 · 姜尚封神',
    motifs: ['封神榜', '哪吒莲花', '渭水飞熊'],
  },
  shanhai: {
    theme: 'shanhai',
    essence: '一部山海绝域的博物图',
    tagline: '五藏山经 · 海外大荒',
    motifs: ['精卫填海', '夸父逐日', '西王母'],
  },
  bencao: {
    theme: 'bencao',
    essence: '一部三品本草的药典种子',
    tagline: '上中下品 · 玉石草木',
    motifs: ['三品应天地人', '七情合和', '丹沙玉泉'],
  },
  gangmu: {
    theme: 'gangmu',
    essence: '一部十六部本草的格物通典',
    tagline: '五十二卷 · 正名为纲',
    motifs: ['十六部为纲', '百病主治', '气味主治'],
  },
};

export function themeFor(slug: string | undefined): ThemeKey | undefined {
  return slug ? THEME_BY_SLUG[slug]?.theme : undefined;
}

/** 当前路径是否落在某功能模块下（顶栏高亮 / 上下文条） */
export function moduleIsActive(path: string, bookSlug: string, m: BookModule): boolean {
  const href = m.href;
  if (!href) return false;
  const norm = path.replace(/\/$/, '') || '/';
  const base = href.replace(/\/$/, '');
  if (norm === base) return true;
  if (m.key === 'read') return norm.startsWith(`/${bookSlug}/read`);
  if (m.key === 'zhuan') {
    return (
      (norm === `/${bookSlug}/zhuan` || norm.startsWith(`/${bookSlug}/zhuan/`)) &&
      !norm.includes('/zhuan/pei')
    );
  }
  if (m.key === 'pei') {
    return norm === `/${bookSlug}/zhuan/pei` || norm.startsWith(`/${bookSlug}/zhuan/pei`);
  }
  if (m.key === 'ping') {
    return norm === `/${bookSlug}/ping` || norm.startsWith(`/${bookSlug}/ping`);
  }
  if (m.key === 'yishi') {
    return norm === `/${bookSlug}/yishi` || norm.startsWith(`/${bookSlug}/yishi`);
  }
  if (m.key === 'edition') return norm.startsWith(`/${bookSlug}/compare`);
  if (m.key === 'maps') {
    if (bookSlug !== 'honglou') return false;
    if (norm === `/${bookSlug}/maps`) return true;
    if (norm === `/${bookSlug}/map`) return true;
    if (norm === `/${bookSlug}/manor`) return true;
    if (norm === `/${bookSlug}/digital-tour`) return true;
    if (norm === `/${bookSlug}/scene`) return true;
    if (norm === `/${bookSlug}/scene3d`) return true;
    if (norm === `/${bookSlug}/capital`) return true;
    return false;
  }
  if (m.key === 'route') return norm === `/${bookSlug}/route` || norm.startsWith(`/${bookSlug}/route/`);
  if (m.key === 'town') return norm === `/${bookSlug}/town` || norm.startsWith(`/${bookSlug}/town/`);
  if (m.key === 'campaign') {
    return norm === `/${bookSlug}/campaign` || norm.startsWith(`/${bookSlug}/campaign/`);
  }
  if (m.key === 'zhi') {
    return norm === `/${bookSlug}/zhi` || norm.startsWith(`/${bookSlug}/e/sgy-z-`);
  }
  if (m.key === 'items') {
    return (
      norm === `/${bookSlug}/items` ||
      norm.startsWith(`/${bookSlug}/items/`) ||
      norm === `/${bookSlug}/artifacts` ||
      norm.startsWith(`/${bookSlug}/artifacts/`) ||
      norm.startsWith(`/${bookSlug}/i/`)
    );
  }
  if (m.key === 'herbs') {
    return norm === `/${bookSlug}/herbs` || norm.startsWith(`/${bookSlug}/h/`);
  }
  if (m.key === 'yi') {
    return norm === `/${bookSlug}/yi`;
  }
  if (base !== `/${bookSlug}` && norm.startsWith(`${base}/`)) return true;
  return false;
}

export function activeModule(
  path: string,
  bookSlug: string,
  modules: BookModule[],
): BookModule | undefined {
  return modules.find((m) => m.status === 'live' && moduleIsActive(path, bookSlug, m));
}

function live(ok: boolean, slug: string, key: string, real: string): Pick<BookModule, 'status' | 'href'> {
  return ok ? { status: 'live', href: real } : { status: 'planned', href: `/${slug}/m/${key}` };
}

function honglouMapsModule(features: string[]): BookModule {
  const has = (f: string) => features.includes(f);
  return {
    key: 'maps',
    glyph: '图',
    title: '空间地图',
    desc: '大观园 · 宁荣两府 · 都外王公 · 数字文旅 · 2.5D / 3D 漫游',
    ...live(has('garden') || has('manor') || has('capital'), 'honglou', 'maps', '/honglou/maps'),
  };
}

function plan(slug: string, key: string): Pick<BookModule, 'status' | 'href'> {
  return { status: 'planned', href: `/${slug}/m/${key}` };
}

/** 本地 dev 时在模块栏追加维护台入口（生产构建不含） */
function withDevStudio(slug: string, modules: BookModule[]): BookModule[] {
  if (!import.meta.env.DEV) return modules;
  return [
    ...modules,
    {
      key: 'studio',
      glyph: '维',
      title: '维护台',
      desc: 'AGENTS 六命令 · 实体维护 · 批处理进化',
      status: 'live',
      href: `/${slug}/studio`,
    },
  ];
}

/**
 * 各书功能模块清单（依据 docs 学术映射）。
 * - core 模块按 features 开关决定 live/planned，并指向真实页面
 * - 未做模块固定 planned，并指向「模块预览页」/[book]/m/[key]（UI 标「未做」）
 */
export function modulesFor(slug: string, features: string[]): BookModule[] {
  const has = (f: string) => features.includes(f);
  switch (slug) {
    case 'honglou':
      return withDevStudio(slug, [
        { key: 'read', glyph: '读', title: '逐回精读', desc: '脂本优先 · 程高本续书', status: 'live', href: `/${slug}/read/zhiben` },
        { key: 'saga', glyph: '纲', title: '大事记', desc: '四大家族兴衰 · 宝黛悲剧链 · 脂程版本标注', ...live(has('saga'), slug, 'saga', `/${slug}/saga`) },
        { key: 'graph', glyph: '谱', title: '人物关系', desc: '四大家族 · 主仆 · 情感盟约', ...live(has('graph'), slug, 'graph', `/${slug}/graph`) },
        { key: 'bestiary', glyph: '鉴', title: '人物图鉴', desc: '十二钗 · 性格 · 喜好 · 名物互链', ...live(has('bestiary'), slug, 'bestiary', `/${slug}/bestiary`) },
        { key: 'places', glyph: '筑', title: '建筑图鉴', desc: '宁荣两府与大观园 · 匾额对联 · 107 处', ...live(has('places'), slug, 'places', `/${slug}/places`) },
        honglouMapsModule(features),
        { key: 'items', glyph: '物', title: '名物百科', desc: '饮食 · 医药 · 服饰 · 民俗 · 交叉检索', ...live(has('items'), slug, 'items', `/${slug}/items`) },
        {
          key: 'shi', glyph: '诗', title: '诗词意象', desc: '葬花吟 · 判词 · 花签隐喻', ...live(has('poems'), slug, 'shi', `/${slug}/shi`),
          preview: {
            intro:
              '《红楼梦》以「图谶式」笔法把人物结局藏进名字、诗词与器物。本模块把表层意象与其隐喻的人物命运关联起来，是区别于普通小说图谱的高阶文学维度。',
            dimensions: [
              { title: '判词曲子', desc: '太虚幻境十二钗判词与《红楼梦曲》→ 预示各人结局' },
              { title: '诗社作品', desc: '海棠诗、菊花诗、《葬花吟》→ 性格与命运的投射' },
              { title: '花签酒令', desc: '群芳夜宴花名签 → 黛玉芙蓉、宝钗牡丹的隐喻' },
              { title: '象征物互文', desc: '玉 / 金 / 竹 / 芙蓉 的意象网络（晴为黛影）' },
            ],
            phases: [
              'P1 ✅ 判词/曲 → 人物隐喻推论边（inference，见 guard_shi_p1.py）',
              'P2 ✅ 诗词 × 章回 × 人物交叉索引（/shi 交叉索引 · 读回/人物页反链）',
              'P3 ✅ 意象互文网络可视化（示例链路 · 分步面板 · ?chain= 深链）',
            ],
            relatedDoc: '红楼梦-知识图谱架构.md（文本意象与互文网络维度）',
          },
        },
        {
          key: 'edition', glyph: '勘', title: '版本对勘', desc: '脂砚斋本 vs 程高本双栏（前 80 回 + 续书议题）', ...live(has('compare'), slug, 'edition', `/${slug}/compare`),
          preview: {
            intro:
              '《红楼梦》以脂砚斋抄本（前 80 回，含批语）与程伟元、高鹗刊行的 120 回通行本并存。本模块在前 80 回提供双栏并排对勘，并标注回目异字、措辞差异与后四十回版本议题（探佚 vs 程高续书）。',
            dimensions: [
              { title: '双栏正文', desc: '脂本（含脂批层）↔ 程高净文，前 80 回同步滚动' },
              { title: '回目异文', desc: '同一回回目在脂程间的用字差异' },
              { title: '续书议题', desc: '黛玉结局、调包计、宝玉出家等 17 个矛盾承接页' },
              { title: '考证互链', desc: '对勘 ↔ 考证台版本学 ↔ 关系图谱矛盾边' },
            ],
            phases: [
              'J1 variants 实体 + 脂↔程 pair 配置',
              'J2 前 80 回双栏 + 异文锚点高亮',
              'J3 续书回目议题链 topic_id + 仅程高单栏阅读',
            ],
            relatedDoc: '红学分支与产品映射.md（成书与版本）',
          },
        },
        kaozhengModule(slug, has),
      ]);
    case 'xiyouji':
      return withDevStudio(slug, [
        { key: 'read', glyph: '读', title: '逐回精读', desc: '世德堂本 · 通本双版本', status: 'live', href: `/${slug}/read/1` },
        { key: 'saga', glyph: '纲', title: '大事记', desc: '修心主线 · 大闹天宫到五圣成真', ...live(has('saga'), slug, 'saga', `/${slug}/saga`) },
        { key: 'graph', glyph: '谱', title: '取经关系', desc: '师徒 · 神魔 · 降服与求援', ...live(has('graph'), slug, 'graph', `/${slug}/graph`) },
        { key: 'bestiary', glyph: '妖', title: '妖怪图鉴', desc: '五众神佛 · 妖王分组 · 性格法宝', ...live(has('bestiary'), slug, 'bestiary', `/${slug}/bestiary`) },
        { key: 'items', glyph: '宝', title: '法宝谱系', desc: '制造 · 拥有 · 克制关系', ...live(has('items'), slug, 'items', `/${slug}/items`) },
        {
          key: 'nan', glyph: '难', title: '八十一难', desc: '劫难单元时间轴', ...live(has('nan'), slug, 'nan', `/${slug}/nan`),
          preview: {
            intro:
              '取经历程由「九九八十一难」单元串成。本模块以劫难为线索，组织事件、妖魔、地点、法宝，并按前后置顺序还原完整西行时间轴。',
            dimensions: [
              { title: '劫难单元', desc: '标准化难目（三打白骨精、三调芭蕉扇…）与对应回目' },
              { title: '妖魔靠山', desc: '每难妖魔的本相 / 后台 / 结局（有背景 vs 无背景）' },
              { title: '法宝克制', desc: '难中关键法宝与克制关系（如定风丹克芭蕉扇）' },
              { title: '前后置顺序', desc: '劫难顺序边，串出完整西行时间轴' },
            ],
            phases: [
              '✅ X1 建 event 实体与回目锚点（81 难）',
              '✅ X2 难—妖—宝—地 四元关联（妖怪页收服者/原型连接）',
              '✅ X3 交互时间轴 + 收服者阵营/靠山难度统计（NanExplorer）',
            ],
            relatedDoc: '西游记-知识图谱架构.md（劫难 / 事件层）',
          },
        },
        {
          key: 'route', glyph: '图', title: '取经路线', desc: '凡间路线 + 神话地理双层示意', ...live(has('route'), slug, 'route', `/${slug}/route`),
          preview: {
            intro:
              '西行空间是「双层地理」：凡间取经线（长安→灵山）与神话异界（天界 / 幽冥 / 洞府）并置。本模块把每难发生地落到地图，支持凡间/神话图层切换。',
            dimensions: [
              { title: '凡间路线', desc: '长安、五行山、火焰山、车迟国… 途经国度' },
              { title: '神话坐标', desc: '天宫、灵山、地府、龙宫等异界' },
              { title: '事件落点', desc: '每难发生地与 location 实体绑定' },
              { title: '双层叠加', desc: '凡间 / 神话地理图层切换渲染' },
            ],
            phases: [
              '✅ X1 location 实体补全（26 凡间站 + 5 异界坐标）',
              '✅ X2 事件 — 地点绑定（按章回落点 + 难点叠加）',
              '✅ X3 ECharts 双层地图（凡间/神话图层切换 · 路段方位里数）',
            ],
            relatedDoc: '西游记-知识图谱架构.md（地理坐标层）',
          },
        },
        {
          key: 'quanshi', glyph: '诠', title: '诠释专题', desc: '内丹心性 · 政治隐喻 · 原型源流',
          ...live(has('quanshi'), slug, 'quanshi', `/${slug}/quanshi`),
          preview: {
            intro:
              '《西游记》自明清以来被反复「诠释」：道家读作内丹修炼，士人读作官场讽喻，学者考其原型源流。本模块把这些读法作为分层的「诠释」（inference）沉淀，并叠加「情境边」——变身/伪装等临时关系。',
            dimensions: [
              { title: '内丹心性', desc: '心猿意马、金公木母；刘一明《西游原旨》等丹道解' },
              { title: '政治隐喻', desc: '天庭官僚、有无背景的妖怪、对明代政治的讽喻' },
              { title: '原型源流', desc: '孙悟空（无支祁/哈奴曼之争）、唐僧=玄奘历史原型' },
              { title: '情境边', desc: '变身/伪装等 ephemeral 关系（六耳猕猴假冒、白骨精三变）' },
            ],
            phases: [
              '✅ X4 诠释专题 topic（内丹/政治/原型 + 刘一明《西游原旨》）',
              '✅ X4 情境边（scoped_relations）叠加到事件与诠释页',
              '✅ X4 六视角全覆盖（补民俗/叙事/宗教 lens）',
            ],
            relatedDoc: '西游学分支与产品映射.md（⑤ 诠释 + 情境边）',
          },
        },
        {
          key: 'shi', glyph: '丹', title: '丹道意象', desc: '心猿意马 · 五行生克 · 修心网络', ...live(has('poems'), slug, 'shi', `/${slug}/shi`),
          preview: {
            intro:
              '《西游记》自明清以来被读作内丹修炼的「证道书」。本模块把心猿（金）、意马、木母、黄婆（土）、婴儿（火）、姹女（水）等丹道符号连成修心网络，以五行生克为关系边，并把火焰山、通天河等地名作环境节点，联动 quanshi 内丹视角。',
            dimensions: [
              { title: '丹道意象', desc: '心猿/金公、意马、木母、黄婆、婴儿、姹女 → 五众与妖魔' },
              { title: '五行生克', desc: '金木相克/交并、黄婆调和、水火相济（降龙伏虎）' },
              { title: '回前诗 · 证道偈', desc: '回前诗与乌巢禅师《心经》等修心总纲' },
              { title: '环境节点', desc: '灵台方寸山、火焰山、通天河——特定丹道工夫的考验场' },
            ],
            phases: [
              '✅ X1 丹道意象 / 地名隐喻录入（41 条，标注 inference）',
              '✅ X2 五行生克关系边（相克/交并/调和/相济）',
              '✅ X3 五行修心网络（WuxingNetwork）+ quanshi 内丹专题互链',
            ],
            relatedDoc: '诗词意象模块借鉴规划.md（二、西游记借鉴方案）',
          },
        },
        kaozhengModule(slug, has),
        {
          key: 'edition', glyph: '勘', title: '版本对勘', desc: '世德堂本 vs 通本异文双栏（110 锚点 · 37 回）', ...live(has('compare'), slug, 'edition', `/${slug}/compare`),
        },
      ]);
    case 'jinpingmei':
      return withDevStudio(slug, [
        { key: 'read', glyph: '读', title: '逐回精读', desc: '词话 · 崇祯 · 竹坡三版本', status: 'live', href: `/${slug}/read/cihua` },
        { key: 'saga', glyph: '纲', title: '大事记', desc: '欲望兴衰主线 · 暴发到灰飞烟灭', ...live(has('saga'), slug, 'saga', `/${slug}/saga`) },
        { key: 'graph', glyph: '谱', title: '西门府社会网', desc: '妻妾 · 帮闲 · 政商利益', ...live(has('graph'), slug, 'graph', `/${slug}/graph`) },
        { key: 'bestiary', glyph: '鉴', title: '人物图鉴', desc: '妻妾帮闲 · 性格 · 靠山结局', ...live(has('bestiary'), slug, 'bestiary', `/${slug}/bestiary`) },
        { key: 'places', glyph: '府', title: '西门府', desc: '院落居所 · 店铺 · 县城市井', ...live(has('places'), slug, 'places', `/${slug}/places`) },
        { key: 'town', glyph: '图', title: '市井地图', desc: '清河 · 西门府 · 东京政商链示意', ...live(has('town'), slug, 'town', `/${slug}/town`) },
        {
          key: 'chain', glyph: '链', title: '发家衰败链', desc: '白银节点 · 情节转折 · 回目时间轴', ...live(has('chain'), slug, 'chain', `/${slug}/chain`),
          preview: {
            intro:
              '以 event 实体串联西门府从药铺发迹、政商攀升到暴亡散府的完整脉络，白银节点与情节节点前后置链接，可与白银流模块互证。',
            dimensions: [
              { title: '白银节点', desc: 'financial_event：药铺、放债、贿赂、遗产等' },
              { title: '情节节点', desc: 'plot：得官、丧礼、暴亡、散府' },
              { title: '前后置链', desc: 'prev/next 边，按回目排序渲染时间轴' },
              { title: '四阶段', desc: '发家根基 → 政商攀升 → 鼎盛极奢 → 衰败散府' },
            ],
            phases: [
              'P2 chain 时间轴 UI（本页）',
              'P3 交易芯片（金额+摘要）· ?event= 白银高亮 · build_chain.json',
              'P4 ?focus= 深链 · 四阶段筛选 · 图谱/SNA/白银流反链',
              'J6 financial_event 专题轨 · build_financial.json · 药铺与放债链 topic',
              'J7 金红跨书 topic · 世情与贵族衰败对比',
            ],
            relatedDoc: '金瓶梅.log.md · events/金瓶梅/',
          },
        },
        {
          key: 'silver', glyph: '银', title: '物价 · 白银流', desc: '交易记录 · 银两换算 · 资金流向', ...live(has('silver'), slug, 'silver', `/${slug}/silver`),
          preview: {
            intro:
              '《金瓶梅》对金钱描写精准到令人发指。本模块以「物质·金钱」为纬，记录每笔交易并把货币标准化为「两银」，可视化西门府的白银流向。',
            dimensions: [
              { title: '交易记录', desc: 'transaction 实体：标的 / 金额 / 来源 / 流向' },
              { title: '货币换算', desc: '银·钱·贯·文 → 统一「两银」，保留可溯源换算链' },
              { title: '资金池', desc: '放贷 / 送礼 / 经营三条白银流入流出' },
              { title: '物价对勘', desc: '同一物价在词话本 / 崇祯本的异文变动' },
            ],
            phases: [
              'J1 transaction / financial_event schema 落地',
              'J2 /ingest 货币换算标准化（amount_normalized）',
              'J3 白银流向桑基图 / 资金池条形图 · 专题轨筛选',
              'J4 构建期 silver.json · ?chapter= 回目筛选 · 累计曲线 · 衰败链 ?event= 互链',
              'J6 与 chain 专题轨 / financial_event 互证（本页 + /chain）',
            ],
            relatedDoc: '金瓶梅-知识图谱架构.md（§四–§六）',
          },
        },
        {
          key: 'litigation', glyph: '讼', title: '司法 · 诉讼推演', desc: '三级通关 · 腐败曲线 · 案件轨', ...live(has('litigation'), slug, 'litigation', `/${slug}/litigation`),
          preview: {
            intro:
              '把《大明律》当价目表：武松告状、花子虚争产、苗员外命案构成基层→跨区→国家级司法通关；腐败曲线与白银/衰败链互证。',
            dimensions: [
              { title: '基层', desc: '县衙贿审 · 何九瞒验 · 武松私刑' },
              { title: '跨区', desc: '花子虚争产 · 东京分上 · 资产洗劫' },
              { title: '国家级', desc: '苗案枉法 · 提刑千户 · 蔡党压巡按' },
              { title: '庇护真空', desc: '西门庆死后 · 陈经济争产反被敲诈' },
            ],
            phases: [
              'build_litigation_inference.py · jinpingmei.litigation-inference.json',
              '?chapter= 深链 · 与 chain/silver 互证',
              'topics/世情四横切面与社会推演 §4  synthesis',
            ],
            relatedDoc: '世情四横切面与社会推演.md',
          },
        },
        {
          key: 'material', glyph: '物', title: '物质百科', desc: '饮食 · 医药 · 服饰 · 交叉检索', ...live(has('items'), slug, 'material', `/${slug}/items`),
          preview: {
            intro:
              '提取《金瓶梅》的物质实体，会得到一部庞大的晚明生活百科——服饰、饮食、药材皆有极专业的描写，可作社会人类学切片。',
            dimensions: [
              { title: '服饰', desc: '材质 / 颜色 / 形制（如大红刻丝段子对衿圆领）' },
              { title: '饮食', desc: '珍馐做法、酒类、宴席成本' },
              { title: '药材', desc: '方剂、春药与晚明纵欲心理' },
              { title: '占有关系', desc: '物品与人物的持有 / 赠予链' },
            ],
            phases: [
              'J1 开启 items（dish / costume / medicine）feature',
              'J2 物—人—地交叉索引（byLocation · 地点 Tab · topics 互链）',
              'J3 物质消费与身份 / 经济关联分析',
            ],
            relatedDoc: '金瓶梅-知识图谱架构.md（物质与商品层）',
          },
        },
        {
          key: 'edition', glyph: '勘', title: '版本对勘', desc: '词话本 vs 崇祯本异文', ...live(has('compare'), slug, 'edition', `/${slug}/compare`),
          preview: {
            intro:
              '《金瓶梅》是部禁书，在地下秘密流传中被不断修改。本模块对勘三大版本系统的异文，追踪情节的删减与润色。',
            dimensions: [
              { title: '三大版本', desc: '词话本（说书痕迹）/ 崇祯本（文人润色）/ 张竹坡评本' },
              { title: '异文锚点', desc: '同一事件在不同版本的表述差异' },
              { title: '物价变动', desc: '某处物价在版本间是否改动' },
              { title: '删润标注', desc: '情节被删减还是润色，逐处标记' },
            ],
            phases: [
              'J1 chapter.edition 多版本并存',
              'J2 variants 异文标注（schema 已就绪）',
              'J3 双栏对勘视图（三对切换 · 异文高亮 · 同步滚动 · compare.json）',
              '✅ 21 锚点 · 回目/措辞/物价/批语 · 词话↔崇祯↔竹坡三对全覆盖',
            ],
            relatedDoc: '金学分支与产品映射.md · 金瓶梅-知识图谱架构.md',
          },
        },
        {
          key: 'shi', glyph: '谶', title: '名物谶纬', desc: '名字谶 · 物象流转 · 因果闭环', ...live(has('poems'), slug, 'shi', `/${slug}/shi`),
          preview: {
            intro:
              '《金瓶梅》的意象贴近肉身与世俗，以「谐音双关 + 物象隐喻」暗示宿命与家族盛衰。本模块把名字谶、物象谶、曲牌宝卷谶连成「欲起→聚敛→极盛→反噬→散尽」的因果报应闭环，并以张竹坡「冷热金针」标注边的冷热。',
            dimensions: [
              { title: '名字谶', desc: '金/瓶/梅、花子虚、陈经济（不经济）等人名的谐音宿命' },
              { title: '物象谶', desc: '雪狮子、葡萄架、胡僧药、鞋与簪——权力与欲望的信物' },
              { title: '曲牌宝卷谶', desc: '酒色财气歌、尼姑宝卷、盲女琵琶——文本内的命运画外音' },
              { title: '因果闭环', desc: '以西门庆为枢纽，李瓶儿之死为冷热转折，物象由向心聚敛转为离心崩解' },
            ],
            phases: [
              'P1 名字谶 / 物象谶 / 曲牌宝卷谶 录入（43 条 · inference 标注）',
              'P2 phase + temperature 冷热金针边 · 交叉索引五阶段筛选',
              'P3 因果闭环可视化（ShiKarmaLoop · shi-karma.json · 5 示例链）',
            ],
            relatedDoc: '诗词意象模块借鉴规划.md（三、金瓶梅借鉴方案）',
          },
        },
        {
          key: 'sna', glyph: '网', title: '社会网络分析', desc: '帮闲圈介数中心性 SNA', ...live(has('sna'), slug, 'sna', `/${slug}/sna`),
          preview: {
            intro:
              '把西门府的人际勾连作为社会网络，用图算法找出把控信息与利益流动的关键掮客——这是《金瓶梅》作为「社会人类学报告」的核心价值。',
            dimensions: [
              { title: '多类型关系网', desc: '妻妾 / 帮闲 / 政商 / 仆佣 多类型边' },
              { title: '介数中心性', desc: '定位「核心帮闲圈」关键节点（如应伯爵）' },
              { title: '利益距离', desc: '每人与西门府的亲缘 / 雇佣 / 利益交换距离' },
              { title: '派系社群', desc: '社群发现划分府内派系' },
            ],
            phases: [
              'J1 关系受控词表扩展（贿赂 / 帮闲 / 借贷 / 认干亲…）',
              'J2 SNA 介数/度中心性 · 双轴条形图 · 度×介数散点 · 派系筛选',
              'J3 中心性叠加关系图谱（SNA·介数/度 节点大小 · 侧栏指标）',
              'J5 build_sna.json · 帮闲圈 topic · 图谱/白银/衰败链联动',
            ],
            relatedDoc: '金瓶梅-知识图谱架构.md（§五 SNA）',
          },
        },
        kaozhengModule(slug, has),
      ]);
    case 'sanguo':
      return withDevStudio(slug, [
        { key: 'read', glyph: '读', title: '逐回精读', desc: '毛评本 120 回 · 嘉靖可对勘', status: 'live', href: `/${slug}/read/1` },
        { key: 'saga', glyph: '纲', title: '大事记', desc: '黄巾到归晋 · 战役链按回目串联', ...live(has('saga'), slug, 'saga', `/${slug}/saga`) },
        { key: 'graph', glyph: '谱', title: '人物关系', desc: '桃园结义 · 君臣师徒 · 魏蜀吴敌对', ...live(has('graph'), slug, 'graph', `/${slug}/graph`) },
        { key: 'bestiary', glyph: '鉴', title: '人物图鉴', desc: '蜀汉曹魏东吴 · 群雄 · 性格结局', ...live(has('bestiary'), slug, 'bestiary', `/${slug}/bestiary`) },
        { key: 'places', glyph: '城', title: '州郡图鉴', desc: '都城关隘战场 · 小说/沈校/今地', ...live(has('places'), slug, 'places', `/${slug}/places`) },
        {
          key: 'campaign',
          glyph: '图',
          title: '地理战役',
          desc: '东汉末州郡底图 · 城墙 · 桃园/长坂/赤壁交互',
          ...live(has('campaign'), slug, 'campaign', `/${slug}/campaign`),
          preview: {
            intro:
              '《三国演义》的空间是真实的东汉末州郡：黄河、长江、汉水分割战场，城池有墙，关隘控喉。默认演义层：城镇、城墙和战役事件落到比附今地，支持时间轴回放。底栏可切史地：只叠已有城点的兵争取向，不新建阴平江油 GIS。',
            dimensions: [
              { title: '写实地理', desc: '都城 / 郡城多边形城墙 · 关隘 · 江河层' },
              { title: '战役落点', desc: '桃园结义、三英战吕布、长坂坡、赤壁等事件钉在地图上' },
              { title: '路线回放', desc: '过五关、华容道等 map_route 沿线动画' },
              { title: '时间轴', desc: '按回目解锁事件与城池，魏蜀吴阵营筛选' },
              { title: '地理讹误', desc: '弹层挂小说 / 沈校 / 今地；沈校不写入势力染色' },
              { title: '史地开关', desc: '默认演义；?geo=shi 点亮合肥濡须汉中夷陵一类要地，走廊不落点' },
            ],
            phases: [
              'S1 导入 120 回原文 + 州郡经纬/城墙',
              'S2 Leaflet 战役地图（城墙、江河、事件交互）',
              'S3 大事记 / 人物关系 / 图鉴与地图互链',
              'S4 史地开关：宋杰取向叠层，不进小说 GIS',
            ],
            relatedDoc: '三国演义-知识图谱架构.md',
          },
        },
        {
          key: 'jingzhou',
          glyph: '荆',
          title: '荆州纵切',
          desc: '江陵易手 · 借荆失荆 · 隆中对破产',
          ...live(has('jingzhou'), slug, 'jingzhou', `/${slug}/jingzhou`),
          preview: {
            intro:
              '沿江陵这一座城把 120 回切成孕育、鼎立、逆转、尾声。小说「荆州」多等于江陵，不是东汉一州，也不做宋杰兵争 GIS。关目点回原文、战役染色与隆中对。',
            dimensions: [
              { title: '四阶段', desc: '投荆隆中赤壁 → 借荆入川还三郡 → 襄樊麦城 → 夷陵祁山' },
              { title: '江陵三截', desc: '第41回曹操 · 第52回刘备 · 第75回孙权' },
              { title: '毛评校正', desc: '投荆在第31回；还三郡不是照搬湘水划界；樊城不是梵城' },
              { title: '地图互链', desc: '每关目深链 /campaign?chapter= 与已有 milestone' },
            ],
            phases: [
              'S1 专题 + 16 关目 JSON + /sanguo/jingzhou',
              '不新建城点、不改 chapters、不进宋杰层',
            ],
            relatedDoc: '三国学分支与产品映射.md（荆州纵切）',
          },
        },
        {
          key: 'hanzhong',
          glyph: '汉',
          title: '汉中纵切',
          desc: '定军斩渊 · 沔阳称王 · 钟会取汉中',
          ...live(has('hanzhong'), slug, 'hanzhong', `/${slug}/hanzhong`),
          preview: {
            intro:
              '荆州是东线，汉中是西线。沿张鲁、曹操、刘备、钟会四截易手。小说汉中多等于南郑一带，不是斜谷骆谷阴平走廊。失守在第116回。',
            dimensions: [
              { title: '入局', desc: '出秦川 · 张鲁汉宁 · 操平汉中却不取蜀' },
              { title: '争汉', desc: '瓦口天荡 · 定军 · 汉水 · 鸡肋斜谷' },
              { title: '称王', desc: '沔阳坛 · 魏延守东川 · 同回关羽攻襄阳' },
              { title: '失守', desc: '出屯汉中 · 钟会分三谷 · 阳安关破' },
            ],
            phases: [
              'S1 专题 + 12 关目 JSON + /sanguo/hanzhong',
              '不新建阳平瓦口天荡 GIS，不把阴平写进汉中争夺',
            ],
            relatedDoc: '三国学分支与产品映射.md（汉中纵切）',
          },
        },
        {
          key: 'liangcao',
          glyph: '粮',
          title: '粮草纵切',
          desc: '乌巢烧粮 · 街亭粮道 · 木牛屯田',
          ...live(has('liangcao'), slug, 'liangcao', `/${slug}/liang`),
          preview: {
            intro:
              '沿烧粮、绝粮道、木牛、屯田把全书切成断粮、转运、体量。只收毛评具名关目。赤壁不是劫粮；许下屯田与国力七成不倒灌。',
            dimensions: [
              { title: '断粮', desc: '第26回饵敌 · 第30回乌巢烧积粮' },
              { title: '转运', desc: '街亭咽喉 · 坚壁待粮尽 · 木牛流马 · 渭滨屯田' },
              { title: '体量', desc: '分兵屯田 · 益州罢敝 · 失荆 · 沓中' },
              { title: '校正', desc: '毛评第10回是归农不是屯田；辛毗十年屯田曹丕不用' },
            ],
            phases: [
              'S1 专题 + 11 关目 JSON + /sanguo/liang',
              '不写成经济史户口表，不把木牛流马当机械图',
            ],
            relatedDoc: '三国学分支与产品映射.md（粮草纵切）',
          },
        },
        {
          key: 'sima',
          glyph: '司',
          title: '司马氏链',
          desc: '文学掾 · 高平陵 · 依样画葫芦',
          ...live(has('sima'), slug, 'sima', `/${slug}/sima`),
          preview: {
            intro:
              '盯懿、师、昭、炎四世，不盯刘备曹操。文学掾在第39回。废芳是师，弑髦是昭，受禅是炎。司马徽是另一人。不另造志传页。',
            dimensions: [
              { title: '潜伏', desc: '文学掾 · 得陇望蜀 · 止迁都 · 三马同槽 · 五路' },
              { title: '抗衡', desc: '削职 · 空城 · 上方谷 · 五丈原' },
              { title: '秉政', desc: '高平陵 · 嘱二子 · 政归司马氏' },
              { title: '代魏', desc: '废芳 · 弑髦 · 受禅 · 平吴' },
            ],
            phases: [
              'S1 专题 + 16 关目 JSON + /sanguo/sima',
              '不新建高平陵 GIS，不把淮南三叛当回目',
            ],
            relatedDoc: '三国学分支与产品映射.md（司马氏链）',
          },
        },
        {
          key: 'zhongyi',
          glyph: '义',
          title: '忠义关目链',
          desc: '桃园 · 华容 · 麦城 · 伐吴',
          ...live(has('zhongyi'), slug, 'zhongyi', `/${slug}/zhongyi`),
          preview: {
            intro:
              '跟踪「义」从桃园誓到伐吴私仇，再叠司马门假忠。降曹是土山约三事，不是无条件降。玉泉显圣不写入关羽身份。',
            dimensions: [
              { title: '结义', desc: '桃园 · 约三事 · 挂印 · 五关' },
              { title: '义绝', desc: '华容义释 · 单刀赴会' },
              { title: '殉裂', desc: '麦城 · 急兄仇雪弟恨 · 托孤出师' },
              { title: '假忠', desc: '高平陵 · 南阙 · 依样画葫芦' },
            ],
            phases: [
              'S1 专题 + 15 关目 JSON + /sanguo/zhongyi',
              '不把关帝写入身份，不开 quanshi',
            ],
            relatedDoc: '三国学分支与产品映射.md（忠义关目链）',
          },
        },
        {
          key: 'zhi',
          glyph: '计',
          title: '智计谱',
          desc: '连环苦肉空城 · 成败 · 史/演 · 道制约术',
          ...live(has('stratagem'), slug, 'zhi', `/${slug}/zhi`),
          preview: {
            intro:
              '《三国演义》篇幅以战争为主，却斗智优于斗力。智计谱把毛评本具名计谋做成可筛时间轴：献计者、成败、史/演分层，并用「道制约术」标义/术，避免做成厚黑目录。',
            dimensions: [
              { title: '献计与成败', desc: '王允连环、周瑜苦肉、陆逊连营；成 / 败 / 混' },
              { title: '史 / 演', desc: '乌巢、夷陵有史核；空城、草船、借东风属演义层' },
              { title: '道制约术', desc: '利民讨贼为义；美人作饵、背信离间为术或混' },
              { title: '战役互链', desc: '赤壁、街亭等计链回地理战役 milestone' },
            ],
            phases: [
              'S1 二十一计种子 + /sanguo/zhi 筛选时间轴',
              'S2 人物页与战役事件互链',
              'S3 已补职官外交八计（二十九计）',
              'S4 已补将佐八计（三十七计；回目计名，不套三十六计空名）',
            ],
            relatedDoc: '三国学分支与产品映射.md（§七 智计谱）',
          },
        },
        {
          key: 'items',
          glyph: '器',
          title: '兵器名物',
          desc: '刀枪马玺 · 檄表诏 · 演义层标注',
          ...live(has('items'), slug, 'items', `/${slug}/items`),
          preview: {
            intro:
              '三国的名物不是衣食园子，而是战场上的具名刀枪、名马、印诏、军器，以及檄表诏对这类告语文体。青龙偃月、方天画戟多属演义层；史传不同处写在各页「史/演」，不改正文。全文仍在章回，名物页只摘起句。',
            dimensions: [
              { title: '兵器', desc: '青龙偃月、方天画戟、蛇矛、双股剑、青釭 / 倚天' },
              { title: '名马', desc: '赤兔流转（卓→布→操→羽）；的卢跃檀溪' },
              { title: '印诏', desc: '传国玉玺、衣带诏、汉寿亭侯印' },
              { title: '告语', desc: '讨董檄、陈琳檄、衣带诏、隆中对、出师表、后出师表、先主遗诏' },
              { title: '职官', desc: '州牧太守混称、行军教授、汉寿亭侯；挂目录折叠，不开民俗顶栏' },
              { title: '军器谋具', desc: '木牛流马、连弩、锦囊、羽扇' },
            ],
            phases: [
              'S1 十六件种子 artifacts + 人物关键物品对齐',
              'S2 /sanguo/items 复用西游法宝页（标题改为兵器名物）',
              'S3 告语七篇已入；只收原文具名器，泛称刀枪不建页',
            ],
            relatedDoc: '三国学分支与产品映射.md（§六 兵器名物）',
          },
        },
        {
          key: 'shi',
          glyph: '诗',
          title: '后人有诗',
          desc: '临江仙 · 回评诗 · 人物吟 · 引古人',
          ...live(has('poems'), slug, 'shi', `/${slug}/shi`),
          preview: {
            intro:
              '毛评本几乎每回插「后人有诗赞曰」。本模块只收关目名篇与毛本标志（卷首《临江仙》），不做成全回诗库。分层：后人有诗 / 人物吟 / 引古人 / 毛本卷首。不套丹道五行、葬花判词、冷热金针。',
            dimensions: [
              { title: '毛本卷首', desc: '《临江仙》杨慎词；嘉靖无此词' },
              { title: '后人有诗', desc: '斩华雄、华容、空城、彝陵、分合古风等关目赞' },
              { title: '人物吟', desc: '孔明「大梦谁先觉」、曹操横槊《短歌行》' },
              { title: '引古人', desc: '杜牧赤壁、杜白元挽孔明；只记毛本署谁' },
            ],
            phases: [
              'S1 二十条关目诗 + /sanguo/shi',
              'S2 读回 / 人物页反链（shi_index）',
              'S3 《读三国志法》见考证台芯片 / topics/读三国志法，不与回评诗混页',
            ],
            relatedDoc: '三国学分支与产品映射.md（§三 回评诗）',
          },
        },
        {
          key: 'edition',
          glyph: '勘',
          title: '版本对勘',
          desc: '嘉靖壬午 240 则 vs 毛评 120 回（两则合一回）',
          ...live(has('compare'), slug, 'edition', `/${slug}/compare`),
          preview: {
            intro:
              '版本学上嘉靖通俗演义与毛评是两套系统。对勘左栏嘉靖、右栏毛评；按毛评回数对齐（第 N 回 = 嘉靖则 2N−1 + 2N），不把毛本回目倒灌嘉靖。',
            dimensions: [
              { title: '结构', desc: '240 则单句则目 ↔ 120 回对偶回目' },
              { title: '卷首', desc: '嘉靖无《临江仙》；毛本杨慎词开篇' },
              { title: '删润', desc: '论赞、奏疏、曹操出场赞辞：嘉靖详、毛本删' },
              { title: '用字', desc: '张飞益德（嘉靖）vs 翼德（毛评）' },
            ],
            phases: [
              'S1 导入嘉靖 240 则并按 2:1 合成对勘回',
              'S2 /sanguo/compare 双栏 + 回目/删润锚点',
              'S3 志传未进阅读器（花关索专题只链）；平话只链成书链，不对勘',
            ],
            relatedDoc: '三国学分支与产品映射.md（§一 版本学）',
          },
        },
        kaozhengModule(slug, has),
      ]);
    case 'shuihu':
      return withDevStudio(slug, [
        { key: 'read', glyph: '读', title: '逐回精读', desc: '百二十回全传 · 田虎王庆标后增', status: 'live', href: `/${slug}/read/1` },
        { key: 'saga', glyph: '纲', title: '大事记', desc: '逼上梁山 · 聚义招安 · 征辽方腊', ...live(has('saga'), slug, 'saga', `/${slug}/saga`) },
        { key: 'chain', glyph: '链', title: '逼上梁山链', desc: '十二条上山路径 · 官逼/失陷/义从/计赚', ...live(has('chain'), slug, 'chain', `/${slug}/chain`) },
        {
          key: 'jiu',
          glyph: '酒',
          title: '酒纵切',
          desc: '市井散酒 · 草料场 · 浔阳楼 · 菊花会',
          ...live(has('jiu'), slug, 'jiu', `/${slug}/jiu`),
          preview: {
            intro:
              '饮酒是身份与场面，不是菜谱。八条关目：五台醉闹、草料场买酒、三碗不过冈、十字坡、快活林、浔阳楼、菊花之会、黄封御酒。不采原文没有的「蓝尾酒」。',
            dimensions: [
              { title: '市井', desc: '五台、景阳冈、十字坡、快活林' },
              { title: '郁结', desc: '草料场没买酒处；浔阳楼题反诗' },
              { title: '秩序', desc: '菊花之会是寨里酒；招安是天子御酒' },
            ],
            phases: ['专题 + JSON + /shuihu/jiu', '不开红楼宴，不套金瓶酒账'],
            relatedDoc: '水浒学分支与产品映射.md（酒纵切）',
          },
        },
        {
          key: 'qian',
          glyph: '钱',
          title: '金钱纵切',
          desc: '打点 · 疏财 · 军粮 · 不套金瓶 SNA',
          ...live(has('qian'), slug, 'qian', `/${slug}/qian`),
          preview: {
            intro:
              '银两是潜规则。打点挂刑律与柴进书银；疏财是宋江及时雨；军粮走生辰纲、祝家庄、大名开库。不另开银两模块，不建白银 SNA。',
            dimensions: [
              { title: '打点', desc: '使钱、两封书、二十五两、杀威棒可寄下' },
              { title: '疏财', desc: '仗义疏财；外宅楼房满头珠翠' },
              { title: '军粮', desc: '十万贯生辰纲；庄院府库；计开钱粮' },
            ],
            phases: ['专题 + JSON + /shuihu/qian', '挂刑律，不开银两顶栏'],
            relatedDoc: '水浒学分支与产品映射.md（金钱纵切）',
          },
        },
        {
          key: 'nvxing',
          glyph: '女',
          title: '女性纵切',
          desc: '祸水线 · 女将 · 李师师 · 分书不混金瓶',
          ...live(has('nvxing'), slug, 'nvxing', `/${slug}/nv`),
          preview: {
            intro:
              '女角少。祸水：林娘子、阎婆惜、潘金莲、潘巧云、贾氏。女将：孙二娘、顾大嫂、扈三娘。招安交际：金翠莲被救、李师师上厅行首。分书不改挂金瓶页。',
            dimensions: [
              { title: '祸水', desc: '外宅、杀嫂、翠屏山；林娘子自缢不上山' },
              { title: '女将', desc: '十字坡、登州劫狱、扈三娘嫁王英' },
              { title: '交际', desc: '金翠莲是鲁达起因；李师师暗里取事' },
            ],
            phases: ['专题 + JSON + /shuihu/nv', '按出场补独立人物页'],
            relatedDoc: '水浒学分支与产品映射.md（女性纵切）',
          },
        },
        { key: 'graph', glyph: '谱', title: '人物关系', desc: '结拜同僚 · 职司可筛 · 不套桃园', ...live(has('graph'), slug, 'graph', `/${slug}/graph`) },
        { key: 'bestiary', glyph: '鉴', title: '人物图鉴', desc: '天罡地煞 · 职司可筛 · 分书不共用金瓶', ...live(has('bestiary'), slug, 'bestiary', `/${slug}/bestiary`) },
        { key: 'xing', glyph: '碣', title: '石碣 · 职司', desc: '星宿座次 · 计开编制 · 不是判词', ...live(has('xing'), slug, 'xing', `/${slug}/xing`) },
        { key: 'pindi', glyph: '品', title: '金批品第', desc: '读法等第 · 粗鲁对照 · 不写入身份', ...live(has('pindi'), slug, 'pindi', `/${slug}/pindi`) },
        { key: 'places', glyph: '地', title: '地点图鉴', desc: '水泊山岭 · 州县配所 · 酒肆庄院', ...live(has('places'), slug, 'places', `/${slug}/places`) },
        {
          key: 'items',
          glyph: '律',
          title: '刑律刺配',
          desc: '刺字 · 配军 · 文状 · 枷锁 · 具名兵器',
          ...live(has('items'), slug, 'items', `/${slug}/items`),
          preview: {
            intro:
              '水浒的官逼常走一套小说刑具：文状、脊杖、刺面金印、护身枷、牢城营、杀威棒。六条入 customs（institution），挂名物目录折叠「刑律」。具名兵器五件同页折叠，泛称刀枪不建页。不是法律百科，不启用红楼/金瓶民俗顶栏。',
            dimensions: [
              { title: '刺配', desc: '林冲沧州、杨志大名、武松孟州、宋江江州；高俅自己先迭配出界' },
              { title: '刺字', desc: '徒流脸上打金印（第8回自注）' },
              { title: '配军', desc: '牢城营管营差拨；柴进庄接流配' },
              { title: '文状', desc: '告状、招状、申解、海捕文书' },
              { title: '枷锁', desc: '长枷收监、七斤半护身枷；水火棍押解' },
              { title: '杀威棒', desc: '初到配军一百棒；人情可寄下' },
            ],
            phases: [
              'S1 六条 foundation + /shuihu/artifacts 折叠刑律',
              '人物页链制度，不改正文',
              '具名兵器五件：禅杖、古定剑、雁翎甲、关胜刀、林冲蛇矛。泛称不建页',
            ],
            relatedDoc: '水浒学分支与产品映射.md（§三 刑律刺配）',
          },
        },
        {
          key: 'edition',
          glyph: '勘',
          title: '版本对勘',
          desc: '金批七十回 vs 百二十回全传（楔子＝第1回）',
          ...live(has('compare'), slug, 'edition', `/${slug}/compare`),
          preview: {
            intro:
              '阅读底本仍是百二十回全传。对勘左栏金批、右栏全传；金批按全传回次对齐（楔子＝第1回，金批第 N 回＝第 N+1 回）。72 回起金批无，走全传单栏。不是独立容与堂百回。',
            dimensions: [
              { title: '回次', desc: '金批楔子对全传第1回；其后错一位' },
              { title: '腰斩', desc: '金批第70回惊恶梦对全传第71回排座次；无招安后半' },
              { title: '读法', desc: '《读第五才子书法》综述专题，不进 chapters' },
              { title: '分书', desc: '武松杀嫂对照金瓶，不共用人物页' },
            ],
            phases: [
              'S3 导入金批 71 回 + /shuihu/compare',
              '策展异文锚点，不做全本 auto-diff',
              '简本 / 梅氏古本后置',
            ],
            relatedDoc: '水浒学分支与产品映射.md（§S3）',
          },
        },
        kaozhengModule(slug, has),
      ]);
    case 'sanguozhi':
      return withDevStudio(slug, [
        {
          key: 'zhuan',
          glyph: '志',
          title: '纪传阅读',
          desc: '陈寿 65 卷 · 裴注折叠 · 魏蜀吴',
          status: 'live',
          href: `/${slug}/zhuan`,
        },
        {
          key: 'bestiary',
          glyph: '鉴',
          title: '人物图鉴',
          desc: '魏蜀吴本传 · 卡片进纪传',
          status: 'live',
          href: `/${slug}/bestiary`,
        },
        {
          key: 'graph',
          glyph: '谱',
          title: '人物关系',
          desc: '君臣同僚 · 合传同卷 · 无桃园',
          status: 'live',
          href: `/${slug}/graph`,
        },
        {
          key: 'saga',
          glyph: '纲',
          title: '大事记',
          desc: '纪传编年 · 不含桃园华容空城七擒',
          ...live(has('saga'), slug, 'saga', `/${slug}/saga`),
        },
        {
          key: 'pei',
          glyph: '注',
          title: '裴注四例',
          desc: '补阙备异惩妄论辩 · 引书筛 · 互见',
          status: 'live',
          href: `/${slug}/zhuan/pei`,
        },
        {
          key: 'ping',
          glyph: '评',
          title: '评曰',
          desc: '陈寿卷末史论 · 魏蜀吴',
          status: 'live',
          href: `/${slug}/ping`,
        },
        {
          key: 'yanyi',
          glyph: '演',
          title: '三国演义',
          desc: '毛评 120 回 · 史传对照',
          status: 'live',
          href: '/sanguo',
        },
      ]);
    case 'liaozhai':
      return withDevStudio(slug, [
        {
          key: 'read',
          glyph: '读',
          title: '逐篇精读',
          desc: '十二卷本 496 篇',
          status: 'live',
          href: `/${slug}/read/1`,
        },
        {
          key: 'bestiary',
          glyph: '鉴',
          title: '人物妖怪图鉴',
          desc: '狐 · 鬼 · 花妖 · 精 · 仙 · 人',
          ...live(has('bestiary'), slug, 'bestiary', `/${slug}/bestiary`),
        },
        {
          key: 'yishi',
          glyph: '曰',
          title: '异史氏曰',
          desc: '篇末议论索引 · 不是陈寿评曰',
          status: 'live',
          href: `/${slug}/yishi`,
        },
        kaozhengModule(slug, has),
      ]);
    case 'fengshen':
      return withDevStudio(slug, [
        {
          key: 'read',
          glyph: '读',
          title: '逐回精读',
          desc: '殆知阁百回本 · 第99回封神',
          status: 'live',
          href: `/${slug}/read/1`,
        },
        {
          key: 'saga',
          glyph: '纲',
          title: '大事记',
          desc: '女娲进香 · 伐纣 · 封神列国',
          ...live(has('saga'), slug, 'saga', `/${slug}/saga`),
        },
        {
          key: 'graph',
          glyph: '谱',
          title: '阐截关系',
          desc: '阐教 · 截教 · 商 · 周',
          ...live(has('graph'), slug, 'graph', `/${slug}/graph`),
        },
        {
          key: 'bestiary',
          glyph: '鉴',
          title: '人物图鉴',
          desc: '两教神仙 · 商周君臣 · 分书不共用西游',
          ...live(has('bestiary'), slug, 'bestiary', `/${slug}/bestiary`),
        },
        {
          key: 'bang',
          glyph: '榜',
          title: '封神榜',
          desc: '第99回神位表 · 不是商周祀典',
          ...live(has('bang'), slug, 'bang', `/${slug}/bang`),
        },
        {
          key: 'items',
          glyph: '宝',
          title: '法宝谱系',
          desc: '十绝破阵 · 诛仙四剑 · 分书不共用西游',
          ...live(has('items'), slug, 'items', `/${slug}/items`),
        },
        {
          key: 'zhen',
          glyph: '阵',
          title: '阵谱',
          desc: '十绝 · 诛仙 · 万仙 · 不是军阵图',
          ...live(has('zhen'), slug, 'zhen', `/${slug}/zhen`),
        },
        kaozhengModule(slug, has),
      ]);
    case 'shanhai':
      return withDevStudio(slug, [
        {
          key: 'read',
          glyph: '读',
          title: '逐经精读',
          desc: '四库郭璞注十八卷',
          status: 'live',
          href: `/${slug}/read/1`,
        },
        {
          key: 'bestiary',
          glyph: '鉴',
          title: '神兽图鉴',
          desc: '兽 · 鸟 · 神 · 人',
          ...live(has('bestiary'), slug, 'bestiary', `/${slug}/bestiary`),
        },
        {
          key: 'places',
          glyph: '山',
          title: '名山图鉴',
          desc: '昆仑 · 不周 · 玉山 · 不是今地 GIS',
          ...live(has('places'), slug, 'places', `/${slug}/places`),
        },
        kaozhengModule(slug, has),
      ]);
    case 'bencao':
      return withDevStudio(slug, [
        {
          key: 'read',
          glyph: '读',
          title: '逐部精读',
          desc: '殆知阁白文 · 序录 + 十八部品',
          status: 'live',
          href: `/${slug}/read/1`,
        },
        {
          key: 'herbs',
          glyph: '药',
          title: '药材目录',
          desc: '三品 × 六部 · 不是红楼方剂',
          ...live(has('herbs'), slug, 'herbs', `/${slug}/herbs`),
        },
        kaozhengModule(slug, has),
      ]);
    case 'gangmu':
      return withDevStudio(slug, [
        {
          key: 'read',
          glyph: '读',
          title: '逐卷精读',
          desc: '殆知阁五十二卷 · 序例到人部',
          status: 'live',
          href: `/${slug}/read/1`,
        },
        {
          key: 'herbs',
          glyph: '药',
          title: '药材目录',
          desc: '十六部正名 · 不是红楼方剂',
          ...live(has('herbs'), slug, 'herbs', `/${slug}/herbs`),
        },
        {
          key: 'yi',
          glyph: '医',
          title: '医学内容',
          desc: '序例格子 · 百病主治 · 不是开方',
          ...live(has('yi'), slug, 'yi', `/${slug}/yi`),
        },
        kaozhengModule(slug, has),
      ]);
    default:
      return [];
  }
}

/** 考证台模块（四书共用）：成书史 / 版本学 / 作者公案 / 假说卡（inference 分层） */
function kaozhengModule(slug: string, has: (f: string) => boolean): BookModule {
  const descBySlug: Record<string, string> = {
    honglou: '版本（脂/程）· 曹家成书 · 探佚公案',
    jinpingmei: '三版本对勘 · 兰陵笑笑生公案',
    xiyouji: '世德堂成书 · 吴承恩/丘处机公案',
    sanguo: '毛评 / 嘉靖对勘 · 罗贯中成书 · 史传与演义',
    shuihu: '百二十回全传 · 金批对勘 · 招安公案 · 忠义题署',
    liaozhai: '十二卷本 · 青柯亭 · 女聊斋与俚曲',
    fengshen: '百回本 · 许/陈/陆诸说 · 平话只链',
    shanhai: '四库郭注十八卷 · 禹益假说 · 校注只链',
    bencao: '殆知阁白文 · 托名神农 · 孙星衍/纲目另书',
    gangmu: '殆知阁五十二卷 · 李时珍 · 与神农分书',
  };
  const sanguoPreview = {
    intro:
      '三国考证台把「史传 / 话本 / 嘉靖演义 / 毛评通行」四层分开。罗贯中编次、毛氏评改、桃园仪式与空城计等一律作为假说卡，挂证据链，不写成信史；地理战役地图默认落的是演义关目。',
    dimensions: [
      { title: '成书史', desc: '陈寿裴注 → 至治平话（只链）→ 嘉靖演义 → 毛评 120 回' },
      { title: '版本学', desc: '嘉靖 240 则 vs 毛评对偶回目；/sanguo/compare 双栏' },
      { title: '史传与演义', desc: '陈寿 / 裴注 / 演义三层关目对照；人物页史传节' },
      { title: '纪传阅读', desc: '独立书 /sanguozhi · 65 卷 + 裴注折叠' },
      { title: '裴注四例', desc: '/sanguozhi/zhuan/pei 四例 + 引书筛 + 纪传互见；策展，非全注分类' },
      { title: '评曰', desc: '/sanguozhi/ping 陈寿卷末史论索引' },
      { title: '人物图鉴', desc: '/sanguozhi/bestiary 魏蜀吴本传卡片，进纪传，不复制演义页' },
      { title: '人物关系', desc: '/sanguozhi/graph 君臣同僚合传；无桃园结拜' },
      { title: '大事记', desc: '/sanguozhi/saga 纪传编年；不含桃园/华容/空城/七擒；不进战役地图' },
      { title: '书法', desc: '崩殂薨卒 · 高贵乡公本文卒 vs 裴注刺帝；topics/书法' },
      { title: '补表补志', desc: '清人目录 · 二十五史补编；不入库、不开顶栏' },
      { title: '史层纵切', desc: '屯田 / 走廊 / 九品 / 锦盐 / 南中；渠率在注，不开顶栏' },
      { title: '司马无专传', desc: '无宣帝纪；图谱按本传进节点；不入库晋书' },
      { title: '作者公案', desc: '罗贯中编次主流；毛氏是评改者；施耐庵说存疑' },
      { title: '读三国志法', desc: '三绝 / 避犯 / 虚实；综述专题 + 芯片，不进 /shi' },
      { title: '关羽崇拜', desc: '国士 → 义绝 → 玉泉建庙；关帝不写入人物身份' },
      { title: '三国志平话', desc: '至治讲史近源；只链 raw，不进阅读器、不对勘' },
    ],
    phases: [
      '成书源流 / 平话节点 / 嘉靖与毛评 / 史传与演义关目对照 / 纪传入库 / 裴注四例与互见 / 作者公案 / 读三国志法 / 关羽崇拜 topic 落地',
      '假说卡（hypotheses）录入，标注 stance 与证据',
      '与地理战役地图深链（演义层，不伪装历史 GIS）',
    ],
    relatedDoc: '三国学分支与产品映射.md · 三国志学分支与产品映射.md',
  };
  const defaultPreview = {
    intro:
      '考证台汇集一部书的「身世之谜」：成书源流、版本系统、作者公案。所有作者归属、探佚结论一律作为分层的「假说卡」（inference）呈现，挂证据链，绝不写成事实。',
    dimensions: [
      { title: '成书史', desc: '从素材到定本的演化（增删、话本、对勘）' },
      { title: '版本学', desc: '版本系统与异文（脂/程、词话/崇祯/竹坡、世德堂…）' },
      { title: '作者公案', desc: '作者归属诸说，逐条标可信度与证据' },
      { title: '假说卡', desc: 'inference 分层：主流 / 存疑 / 少数 / 已弃' },
    ],
    phases: [
      '成书史 / 版本学 / 作者公案 topic 落地',
      '假说卡（hypotheses）录入，标注 stance 与证据',
      '与版本对勘 / 探佚图谱矛盾边互链',
    ],
    relatedDoc: '红学/西游学/金学 分支与产品映射.md（考证台）',
  };
  return {
    key: 'kaozheng',
    glyph: '考',
    title: '考证台',
    desc: descBySlug[slug] ?? '成书史 · 版本学 · 作者公案',
    ...live(has('kaozheng'), slug, 'kaozheng', `/${slug}/kaozheng`),
    preview: slug === 'sanguo' ? sanguoPreview : defaultPreview,
  };
}
