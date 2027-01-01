# R171 JAP 未装事件、人物传记补装与角色获取路径核查报告

## 0. 需求与结论

> 三个没装的事件装上，然后没装的人物介绍也装上，缺乏的角色你看下是不是后面通过国策或者其他事件获取的

结论：

1. **三条事件已逐字装填**：`JAP_event.413` 阪神教育事件、`JAP_event.414` 下关暴乱、`JAP_event.415` 海烈号事件；标题、正文、选项文案全部取自 `事件文本(1) (3).docx`，日期/条件触发，复用仓内统一 `GFX_event_JAP_taiwannanbowan`。
2. **七篇人物传记已逐字装填**：平泽荣一、今泉善一、久喜胜一、鹿岛宗二郎、木元伝一、内山光雄、宫内谦吉；取自 `社会主义日本军事架构.docx`，挂到各自 `desc` 键。木元伝一、有吉浩二原无角色卡，已补卡并接入《美式军事指导》。
3. **角色获取核查（关键纠偏）**：此前"8 个军事国策 `recruit_character` 未装"的判断**不成立**——模组用的是 HOI4 的 `add_unit_leader_role = { character = ... }`，8 个军事国策里已经接了 16 条角色授予（15 名开局未招募人物）。真正的问题只有三处：
   - 木元伝一、有吉浩二（美式军事指导）：文档中列名但**全仓无角色卡、无接线**，本轮补齐；
   - 内山光雄、木村壮重、宫内谦吉（耸立的桅杆）：接线存在，但 `JAP_naval_polls_high` 的 `allow_branch = { has_country_flag = JAP_Nigata_invasion_ended_flag }` 所依赖的旗标**全仓只被读取、从未被 set**，因此实际不可达；
   - 久保田英一、前田光繁（转向派海军条目）：文档明确写"等后续海军国策搓出来再解锁"，目前无对应国策，`JAP_Kubota_Eiichi` 为定义但未招募的空壳卡。

## 1. 三条事件装填明细

| ID | 标题 | 触发 | 选项 |
|---|---|---|---|
| `JAP_event.413` | 阪神教育事件 | `tag = JAP`、`date = 1948.4.26`、`has_completed_focus = JAP_Socialist_Education_Law` | 撤回查封令并保障朝鲜语民族教育 / 阶级高于民族，维持统一学制 |
| `JAP_event.414` | 下关暴乱 | `tag = JAP`、`date = 1948.9.20` | 这是反击反动渗透的正当行动 / 这是一场外国发起的暴乱 |
| `JAP_event.415` | 海烈号事件 | `tag = JAP`、`date = 1949.1.1` | 但这么多的货物是从哪来的？（原文收尾句按仓内 R31 惯例转为选项） |

均为 `is_triggered_only = no` + `fire_only_once = yes`，正文段落间 `\n\n`、未增删一字（含原文"这这批走私货物"笔误、"尹槿,"半角逗号等照录）。选项不附加自撰数值效果，与 `JAP_event.301` 等同批 R31 事件口径一致。

## 2. 七篇人物传记与角色卡明细

| 角色 ID | 人物 | 传记键 | 来源段落 | 本地化已有名 |
|---|---|---|---|---|
| `JAP_Hirasawa_Eiichi` | 平泽荣一 | `JAP_Hirasawa_Eiichi_desc` | 1925年出生于新潟县小千谷…协助组建其情报部门。 | ✓ |
| `JAP_Iizumi_Zenichi` | 今泉善一 | `JAP_Iizumi_Zenichi_desc` | 1911年出生于爱知县新城市…工兵指挥工作。 | ✓ |
| `JAP_Kuzen_Shokichi` | 久喜胜一（久善胜一） | `JAP_Kuzen_Shokichi_desc` | 1932年非常时期社会党军事局…输送紧缺弹药。 | ✓ |
| `JAP_Kashima_Sojiro` | 鹿岛宗二郎 | `JAP_Kashima_Sojiro_desc` | 1904年6月13日出生于东京…始终未曾平息。 | ✓ |
| `JAP_Kimoto_Denichi` | 木元伝一 | `JAP_Kimoto_Denichi_desc` | 1906年3月出生于夏威夷瓦胡岛…建立联络。 | R171 新增 |
| `JAP_Uchiyama_Mitsuo` | 内山光雄 | `JAP_Uchiyama_Mitsuo_desc` | 1921年9月23日出生于石川县…北方海岸线的防务 | ✓ |
| `JAP_Miyauchi_Kenkichi` | 宫内谦吉 | `JAP_Miyauchi_Kenkichi_desc` | 1901年10月28日出生于山口县…海军政委工作。 | ✓ |

另补 `JAP_Ariyoshi_Koji`（有吉浩二）角色卡与名称键；两张新卡挂入 `JAP_american_military_direction` 的 `completion_reward`：

```text
recruit_character = JAP_Kimoto_Denichi
recruit_character = JAP_Ariyoshi_Koji
```

至此 `社会主义日本军事架构.docx` 中 **16 篇传记全部装齐**（原有 9 篇 + 本轮 7 篇），字符逐字校验通过。

## 3. 角色获取路径全量核查

`common/characters/TNW_JAP_characters.txt` 共 108 张角色卡；开局 `history/countries/JAP - Japan.txt` 招募 22 张 JAP 卡（另 2 张 CHI 卡）；国策授予 17 张；其余 69 张为"策划案具名人物，无职位"空壳卡，无任何获取路径。

### 3.1 军事架构文档 24 名独立人物逐人核对

| 人物 | 角色卡 | 开局 | 后续获取路径 | 备注 |
|---|---|---|---|---|
| 绀野与次郎 | ✓ | ✓ | 元帅，开局在列 | 传记已装 |
| 细谷松太 | ✓ | ✓ | — | 传记已装 |
| 市川诚 | ✓ | ✓ | — | 传记已装 |
| 增山太助 | ✓ | ✓ | — | 传记已装 |
| 椎野悦朗 | ✓ | ✓ | 文档标注《独立空军建设》，但开局已在列 | 传记已装 |
| 坂口喜一郎 | ✓ | ✓ | — | 传记已装 |
| 林敬三 | ✓ | ✗ | `JAP_reorganize_military_bureau` 重组军事局 | `add_unit_leader_role` |
| 山崎小五郎 | ✓ | ✗ | `JAP_reinvite_imperial_officers` 启用旧士官 | 同上 |
| 衣笠骏雄 | ✓ | ✗ | `JAP_reinvite_imperial_officers` 启用旧士官 | 同上 |
| 鹿岛宗二郎 | ✓ | ✗ | `JAP_independent_worker_airforce` 独立空军建设 | 同上；PNG 存在但未注册 GFX |
| 相泽重明 | ✓ | ✗ | `JAP_military_revolution_fervor` 革命热情 | 同上 |
| 平泽荣一 | ✓ | ✗ | `JAP_military_revolution_fervor` 革命热情 | 同上，附 `JAP_decryption` 解密特质；文档"产别倾向70%"条件简化为随国策直接获得 |
| 长谷川浩 | ✓ | ✗ | `JAP_trust_military_bureau` 信任军事局 | 同上 |
| 大冢有章 | ✓ | ✗ | `JAP_trust_military_bureau` 信任军事局 | 同上 |
| 今泉善一 | ✓ | ✗ | `JAP_trust_military_bureau` 信任军事局 | 同上 |
| 久善胜一（久喜胜一） | ✓ | ✗ | `JAP_trust_military_bureau` 信任军事局 | 同上；文档"军事局倾向70%"条件简化为随国策直接获得 |
| 前田光繁 | ✓ | ✗ | `JAP_chinese_military_direction` 中式军事指导 | 同上 |
| 小林武夫 | ✓ | ✗ | `JAP_chinese_military_direction` 中式军事指导 | 同上 |
| 木元伝一 | ✓（R171 补卡） | ✗ | `JAP_american_military_direction` 美式军事指导 | 本轮 `recruit_character` 接通 |
| 有吉浩二 | ✓（R171 补卡） | ✗ | `JAP_american_military_direction` 美式军事指导 | 本轮 `recruit_character` 接通 |
| 内山光雄 | ✓ | ✗ | `JAP_naval_polls_high` 耸立的桅杆 | **实际不可达**（见 3.2） |
| 木村壮重 | ✓ | ✗ | `JAP_naval_polls_high` 耸立的桅杆 | **实际不可达** |
| 宫内谦吉 | ✓ | ✗ | `JAP_naval_polls_high` 耸立的桅杆 | **实际不可达** |
| 久保田英一 | ✓ | ✗ | 无 | 文档预留"等后续海军国策"，尚无该海军国策 |

> 文档中海军栏再次列出"前田光繁（转向派）"，与陆军中式指导的前田光繁同名重复，视为文档重复列项。

### 3.2 需后续处理的三处缺口（本轮未擅自改树）

1. `JAP_Nigata_invasion_ended_flag` 仅出现在 `JAP_posthumous_analysis_of_Nigata_battle` 与 `JAP_naval_polls_high` 的 `allow_branch` 中，全仓无 `set_country_flag`，导致整条海军分支及三名桅杆派将领被锁死。该旗标关联未落实的"下越/新潟战役"剧情，建议先定夺剧情入口再解除门禁，不要直接删 `allow_branch`。
2. 平泽荣一、久善胜一的"军改倾向 70% 解锁"目前是随革命热情/信任军事局国策直接授予，未建军改倾向百分比变量。
3. 鹿岛宗二郎的 `gfx/characters/JAP_Kashima_Sojiro.png` 已存在，但未在 `interface/picture_gfx/TNW_characters_portraits.gfx` 注册；另有 69 张策划案具名空壳卡无招募路径。

## 4. 校验与文件

- `scripts/_r171_verify.py`：**166 PASS / 0 FAIL**（三条事件逐字、七篇传记逐字、两张新卡与名称键、美式军事指导接线、全部 `desc` 键非空引用、括号平衡、无重复本地化键、`common/**` 无 BOM 纯 CRLF、`localisation/**` 单 BOM 纯 CRLF、仓库与 `AL_HBS` 双写字节一致）。
- 改动文件：`events/TNW_JAP_events.txt`、`common/characters/TNW_JAP_characters.txt`、`common/national_focus/TNW_JAP_FocusTree.txt`、`localisation/simp_chinese/TNW_JAP_l_simp_chinese.yml`；辅助脚本 `scripts/_r171_apply.py`、`scripts/_r171_verify.py`、`scripts/_r171_dryrun.py`；提取文本 `dev_file/_r171_event_texts.txt`、`dev_file/_r171_military_arch.txt`。
- 全部双写至 `AL_HBS`，未动 `descriptor.mod`、未留备份、未 commit。
