# schema: annal

陈寿《三国志》+ 裴注，按卷切页。挂独立书目 `/sanguozhi/zhuan`（第五本书，史书，不是第五本演义），**不进** `chapters/`（那是演义原文）。人物对照仍用演义 `characters/`，`host` 现为 `三国演义`。

路径：`src/content/annals/三国志/<id>.md`

导入：`python scripts/import_sanguozhi.py`（底本 `raw/daizhige/史藏/正史/三国志.txt`，四库本）。

## 字段

| 字段 | 必填 | 说明 |
|------|------|------|
| `type` | ✅ | 固定 `annal` |
| `work` | ✅ | 固定 `三国志` |
| `host` | ✅ | 人物对照所挂的小说站，现为 `三国演义`（不改 66 卷 frontmatter） |
| `id` | ✅ | `wei-01`…`wei-30` / `shu-01`…`shu-15` / `wu-01`…`wu-20`；裴注表 `pei-biao` |
| `kind` | ✅ | `juan` 纪传卷 \| `memorial` 上表 |
| `juan` | ✅ | 全书卷次 1–65；上表为 0 |
| `part` | ✅ | `魏书` \| `蜀书` \| `吴书` \| `裴注` |
| `title` | ✅ | 卷题，如武帝纪 |
| `edition` | | 现为 `四库全书本` |
| `source` | | raw 路径 |
| `characters` | | **只链已有**演义人物 id，不新建关索 |
| `summary` | | ≤ 2 句 |

## 正文

四库底本。【】内裴注渲成折叠 / 短注；馆臣考证与乾隆改谥上谕不入库。原文只读；整理只动 frontmatter 与导入脚本。

四库本关羽谥作「忠义」，陈寿原作「壮缪」。阅读器须标明底本，不把关帝写入人物身份。

评曰抽成 `src/data/sanguozhi.ping.json`（`scripts/extract_sanguozhi_ping.py`，跳过 pei-fold），挂 `/sanguozhi/ping`。不改正文，不补撰缺卷。

人物图鉴 / 图谱复用演义人物 id 与摘要，**不建** `characters/三国志/`。卡片与图谱节点进本传纪传。关系：`scripts/build_sanguozhi_relations.py` → `src/data/三国志.relations.json`（去结拜等演义层）。

大事记用 JSON 策展 `src/data/sanguozhi.saga.json`，挂 `/sanguozhi/saga`。按纪传编年，**不进** `events/`（`/e/` 页绑回目与战役地图），不进战役地图。不含桃园仪式、华容义释、空城抚琴、七擒关目。

清人补表补志（万斯同、洪亮吉等）只做专题目录 `topics/三国志/清人补表补志目录.md`，**不写入** `annals/`，不开顶栏。
