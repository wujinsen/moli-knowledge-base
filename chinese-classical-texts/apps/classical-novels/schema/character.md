# schema: character / monster

人物页放在 `src/content/characters/<书>/<id>.md`。`type: monster` 为妖怪（西游记），比 character 多几字段。

## 字段

| 字段 | 必填 | 说明 |
|------|------|------|
| `id` | ✅ | 规范名，全书唯一 |
| `type` | ✅ | `character` \| `monster` |
| `name` | ✅ | 显示名 |
| `book` | ✅ | 红楼梦 \| 金瓶梅 \| 西游记 \| 三国演义 \| 水浒传。**同名不同书是不同页**，禁止把金瓶 `武松` 改挂为水浒 |
| `aliases` | | 别名数组 |
| `gender` | | 性别 |
| `faction` | | 阵营 / 家族（图谱着色用） |
| `first_appear` | | 首次登场，如 `第1回` |
| `status` | | 主角 \| 重要 \| 配角 |
| `tags` | | 标签数组 |
| `arc` | | 一生轨迹节点数组（见下）；有节点时生成 `/lifeline/[id]` |
| `relations` | | 关系数组：`{ target, type, role? }` |
| `variants` | | 版本异文：`{ edition, claim, source? }` |
| `contradicts` | | 存在版本冲突的主题 id 数组 |
| `weight` | | 0–100，由 `/consolidate` 自动重算 |
| `summary` | | ≤ 2 句简介 |
| `name_i18n` | | 可选 `{ en?, ja? }` 显示名译文 |
| `summary_i18n` | | 可选 `{ en?, ja? }` 摘要译文 |
| `title_i18n` / `note_i18n` | | `arc` 节点可选英日字段 |

### 正文三语（layer C）

- 中文正文仍在同文件 `## 身份` 等 markdown 段。
- 英日正文 sidecar：`src/content-i18n/{en|ja}/characters/<书>/<id>.md`（topics/locations 等同理）。
- 缺 sidecar 时 UI 回退中文并提示。

批量：`python scripts/translate_wiki_i18n.py export` → 外译 → `apply`。

### `arc` 节点（可选）

驱动 `/[book]/lifeline/[id]` 命运曲线。每项：

| 子字段 | 说明 |
|--------|------|
| `chapter` | 对应回目（数字） |
| `stage` | `出场` \| `起` \| `转` \| `高光` \| `低谷` \| `结局` |
| `title` | 节点标题 |
| `note` | 情节说明（≤ 2 句） |
| `fortune` | 命运值 -100 ~ 100（可选） |
| `event` | 关联 saga 事件 id，如 `hlm-e-001`（可选） |

`stage: 结局` 节点优先用于图鉴「结局」提取（`outcome_extract.py`）。

水浒图鉴：`tags` 含 `座次-NN` 与星宿名（如 `天魁星`）；图鉴分组「星宿座次」「职司」。职司在 `src/data/水浒传.xing.json`（第71回计开），**不**写入身份栏。晁盖标 `未入石碣`。不要把金批品第写入身份。卡片副行显示「天魁星 · 座次 1」。专页 `/shuihu/xing`。

## 妖怪扩展字段（type: monster）

`洞府` `原型` `能力[]` `法宝[]` `结局` `收服者`

## 金瓶梅图鉴扩展（type: character）

`ximen_proximity`（亲缘 / 雇佣 / 利益交换 / 外人）· `靠山` · `依附` · `性格` · `喜好[]`（饮食/情欲/人物；**勿**填帮闲差事/店铺/部属）· `服饰[]`（**个人可辨**衣饰；**勿**填六房齐整共用如锦裙绣袄/大红妆花袍）· `关键物品[]`（物证/乐器/毒物/名场面饮食；**勿**填地点/情节链/人物 id/customs 凑分/结拜/宴饮）· `结局`

数据：`scripts/jpm_bestiary_fields.py` → `build_jpm_bestiary_json.py`（`filter_jpm_costume_ids` / `filter_jpm_keepsake_ids` / `filter_jpm_like_ids`）→ `jinpingmei.bestiary.json` · 清理 `prune_jpm_costumes.py` · `prune_jpm_likes.py` · `prune_jpm_keepsakes.py`

## 三国演义图鉴扩展

`性格` · `喜好[]`（技艺/饮食/名物/爱才，如酒、春秋、诗、音律、人才、赤兔、弓马；**勿**填性格词/计策/地望/职分，隐忍进 `性格` 不进喜好）· `关键物品[]`（**具名**兵器 / 名马 / 印绶，须等于 `artifacts/三国演义/` 的 `id`；**勿**填泛称「宝刀」「亮银枪」——毛本无此专名）· `结局`

## 西游记图鉴扩展

`性格` · `喜好[]`（饮食/人物/名物；地点仅白名单绑定如二郎神→灌江口；**勿**填 faction 驻地/职责词/部属）· `关键物品[]`（**主兵器**：`五众兵器` tag 或 `type: weapon` 且 owner 匹配；唐僧取经三宝例外；**勿**填地点/情节/职责链/人物 id；**妖怪用 `法宝[]`**）· `结局`

数据：`scripts/xyj_bestiary_fields.py` → `build_xyj_bestiary_json.py`（`filter_xyj_like_ids`）→ `xiyouji.bestiary.json` · 清理 `prune_xyj_likes.py` · `prune_xyj_keepsakes.py`

## 红楼梦图鉴扩展（type: character）

`性格` · `喜好[]`（性情/技艺/人名/具体饮食；**勿**填地点/宴事/诊脉链/主仆部属）· `服饰[]` · `关键物品[]`（**图鉴展示为「信物」**：可触佩饰/首饰/物证；**勿**填地点/情节链/机构名/人物 id/`customs` 礼仪链，情节见 `topics/`）· `结局`

数据：`scripts/hlm_bestiary_fields.py` → `build_hlm_bestiary_json.py`（经 `filter_hlm_keepsake_ids` / `filter_hlm_like_ids`）→ `hongloumeng.bestiary.json` · 同步 `seed_hlm_bestiary.py` · 清理 `prune_hlm_keepsakes.py` · `prune_hlm_likes.py`

## 图鉴分组（三书共用）

各书 `src/data/<书>.bestiary.json` 可含 `groups`：`{ "组名": ["人物id", ...] }`。页面由 `src/lib/bestiaryGroups.ts` 统一解析；未配置 `groups` 时回退 `faction` 分组。

| 书 | 数据文件 | 校验 |
|----|----------|------|
| 红楼梦 | `hongloumeng.bestiary.json` | `validate_bestiary_groups.py` |
| 金瓶梅 | `jinpingmei.bestiary.json` | 同上 |
| 西游记 | `xiyouji.bestiary.json` | 同上（人物+妖怪统一分组） |

### 分类规则

`groups` 是**人工编排的名册**，不是按某个字段自动算出来的。划分维度是「**身份等级 + 所属支系/线索 + 与主角的亲疏**」的混合：

- **顺序即渲染顺序**：`groups` 里组的先后，就是图鉴页分区从上到下的顺序；组内人物按 `weight` 降序排。
- **兜底组**：未列入任何组的人物，由 `groupByCatalog` 归入末尾的「其他人物 / 其他」（`restLabel`）。
- **去重**：一个 id 只应出现在一个组里；`validate_bestiary_groups.py` 会拦下重复。
- 编排数据由各书脚本生成：红楼 `hlm_bestiary_fields.py` 的 `GROUPS` → `build_hlm_bestiary_json.py`；金瓶 / 西游同理。

红楼梦现有 8 组及其收录规则（示例）：

| 组 | 收录规则 |
|----|----------|
| 金陵十二钗 | 严格按太虚幻境「正册十二钗」名单（仅 12 人） |
| 宝玉与近侍 | 贾宝玉本人 + 怡红院贴身丫鬟小厮 |
| 尊长与主子 | 荣国府与薛家的长辈 / 主子辈 |
| 宁国府 | 宁国府一支 |
| 丫鬟与近侍 | 其他各房的丫鬟仆妇（非怡红院） |
| 清客房官仆 | 清客相公、大夫、僧道、管家仆役 |
| 族亲与外客 | 贾府旁支子弟 + 外面来往的世家王公 |
| 楔子与刘姥姥线 | 第一回神话楔子 + 刘姥姥进府线 |

> 「宝玉与近侍」与「丫鬟与近侍」的切分依据：**服侍对象是否为宝玉 / 怡红院**（晴雯入前者、紫鹃入后者）。

### 图鉴卡片字段语义（三书 · 防复发）

图鉴页 `喜好` / `关键物品`（红楼称「信物」）须符合 `_item_wiki.py` 过滤规则；**礼仪链 / 帮闲差事 / 部属关系** 不得填入。

| 校验层 | 命令 |
|--------|------|
| 人物 frontmatter | `lint_report.py <书>` → `图鉴 · 人物喜好/信物` |
| bestiary.json fields | 同上 → `图鉴 · JSON fields 语义` |
| 三书汇总 | `python scripts/audit_bestiary_semantics.py` |
| 批量清理 | `prune_*_likes.py` · `prune_*_keepsakes.py` → `build_*_bestiary_json.py` |

情节性礼仪（如巧哥儿名、扮青儿、帮闲凑分）写入 `topics/` 或 customs 名物页，**不**写入人物图鉴 card 字段。

### 页面交互

图鉴页 `src/pages/[book]/bestiary.astro`：每个分组渲染为可折叠的 `<details class="bestiary-group">`（默认展开），顶部「全部人物名录」上方有一条**全部展开 / 全部折叠**总控（`[data-bestiary-expand]`，纯客户端脚本切换所有分组的 `open`）。

## 示例

见 `src/content/characters/西游记/孙悟空.md`（character）与 `白骨精.md`（monster）。
