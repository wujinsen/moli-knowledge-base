# schema: event（劫难 / 情节 / 白银 / 大事记 / 智计）

实体页放在 `src/content/events/<书>/<id>.md`。

| subtype | 书 | 模块 |
|---------|-----|------|
| `tribulation` | 西游记 | `/xiyouji/nan` 八十一难 |
| `financial` / `plot` | 金瓶梅 | `/jinpingmei/chain` |
| `milestone` | 四书 + 水浒 + 封神 | `/<slug>/saga`；三国演义另挂战役地图 |
| （JSON 路径，非 event） | 水浒传 | `/shuihu/chain` 逼上梁山十二条路径，见 `src/data/水浒传.chain.json`。**不要**建 financial/plot |
| `stratagem` | 三国演义 | `/sanguo/zhi` 智计谱 |

《三国志》大事记**不走**本 schema：用 `src/data/sanguozhi.saga.json` 策展，挂 `/sanguozhi/saga`。不要建 `events/三国志/`，以免生成 `/sanguozhi/e/`、绑 `chapters` 回目或漏进战役地图。轴是纪传编年，不是 120 回。

## 智计谱字段（三国）

| 字段 | 说明 |
|------|------|
| `planner` | 献计者，可无人物页（荀彧、许攸、庞统） |
| `stratagem_kind` | 原文计类：连环 / 苦肉 / 反间 / 火攻 / 空城 / 职官 / 外交 …；不套三十六计空名 |
| `outcome` | `成` \| `败` \| `混` |
| `layer` | `史` \| `演` \| `史核演饰` |
| `moral` | `义` \| `术` \| `混`（道制约术） |
| `related_event` | 可选，战役 milestone id（如 `sgy-e-chibi`） |

id 用 `sgy-z-*`，不要复用 `sgy-e-*`。不要填 `map_route`，以免污染战役地图。

## 正文骨架（智计）

`## 结论` `## 出处` `## 史/演` `## 道/术` `## 相关链接`

计名以毛评本原文为准，不套后起「三十六计」空名。
