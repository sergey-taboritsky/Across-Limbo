# R140 · TWR「第五国际」机制剖析与 AL「社会主义工人国际」落地方案

> 性质：**设定／机制设计轮，零代码改动**。本轮只分析 `D:/steam/steamapps/workshop/content/394360/2204739234`（TWR，The New Order: The World Remade 类mod，工作坊 ID 2204739234）的第五国际机制，并给出 AL 社会主义工人国际的落地设计。未修改任何 `common/`、`events/`、`interface/`、`localisation/`、`descriptor.mod`，未 commit。
> 关联文档：`R139_法国外交机制双方案构思.md`（方案 A 账本）、`AL法国初步设定_1948开局_2026-11-29.md` §4.7 / §11 / R94 §3。
> 日期：2026-12-24

---

## 0. 一句话结论

TWR 的「第五国际」**不是** HOI4 1.16+ 的 `common/factions` 阵营系统，而是一套 **`scripted_gui`（动态成员名录面板）＋ 决议分类（针对选中成员执行动作）＋ 全局国家数组／国家 flag／国家变量（成员身份与意识形态状态）＋ 成员国内国策事件消费** 的"党际国际组织"机制。它的真正价值不在面板展示，而在**中心国对成员党路线的定向推动，能够被成员国内政事件与国策读取，从而横跨国界影响成员国内战与路线胜负**。

AL 的社会主义工人国际与它**形似而神不同**：都是"各国工人政党的松散名录＋中心国可执行的党际动作"，但 TWR 是**第三国际式集中领导＋印度单一霸权中心**，AL 裁定为**第二国际＋第二半国际式松散联合＋法国为创始核心与事实领袖＋下辖红色工会国际**。因此可以直接复用 TWR 的**技术骨架**（动态列表、选中数组、target_array 决议、defined_text 状态栏、生命周期 on_action），但**必须改造权力方向与动作类型**：不能照搬"中心强制推高/拉低成员党意识形态"，应改为"倡议—协商—响应"，并给红色工会国际留出工会侧通道。

---

## 1. TWR 第五国际机制总览

### 1.1 技术选型：为什么不用 `common/factions`

TWR 目录里确实有一整套 `common/factions/`（`goals/`、`icons/`、`member_upgrades/`、`rules/`、`templates/`），但那是 HOI4 1.16 阵营规则（call_to_war_rules、change_leader_rules、joining_rules、manpower_contribution_rule 等）的国别化配置，`templates/generic_factions.txt` 甚至是 `visible = { always = no }`、`available = { always = no }` 的空壳。第五国际**完全没有**使用这套阵营系统——它不创建 faction、不改阵营归属、不让成员党以国家身份加入军事阵营。

原因很直接：第五国际的成员是**各国共产党／工人党**，不是国家本身；同一个国家可能执政党是国际成员，而国家政府并不归属国际，甚至处于内战中。阵营系统以"国家"为最小单位，天生表达不了"党在国家之内"这层关系。TWR 的替代方案是把"党"映射到**国家 tag 上的一组 flag 与变量**，再在外面套一个决策面板。

### 1.2 组件清单与文件定位

| 层 | 文件（均相对 TWR 根目录） | 作用 |
|---|---|---|
| 决议分类 | `common/decisions/categories/RAJ_decision_categories.txt:47-60` | 定义 `fifth_internationale` 分类，挂 `scripted_gui = fifth_internationale_gui` |
| GUI 逻辑 | `common/scripted_guis/TWR_RAJ.txt:2-52` | 动态列表绑定、条目点击效果、感叹号触发条件 |
| GUI 布局 | `interface/TWR_RAJ.gui:3-137` | 名录窗口与单行成员条目（国旗、党名、国家影响力、意识形态、感叹号） |
| 脚本本地化 | `common/scripted_localisation/TWR_RAJ_scripted_localisation.txt:190-800` | `GetTAGInternationaleParty(Long)`、`GetInternationalePartyColour(Long)`、`GetInternationalePartyRelevance`、`GetInternationalePartyIdeology`、`GetInternationaleActionsAvailable` |
| 成员决议 | `common/decisions/TWR_India.txt:1940-2050` | 3 条面向选中成员的决议（推民族主义／推马列主义／训练准军事） |
| 启动效果 | `common/scripted_effects/TWR_RAJ_scripted_effects.txt:207-296` | `RAJ_start_fifth_internationale`、`RAJ_add_to_internationale`、`RAJ_dumb_sorting`、`RAJ_remove_from_internationale` |
| 启动事件 | `events/TWR_India.txt:1744-1778` | `india_forpol.102` 第三次世界代表大会，初始化国际并解锁分类；`india_forpol.103` 新闻事件 |
| 生命周期 | `common/on_actions/05_TWR_on_actions.txt:4791-4822`、`5375-5382` | 内战结束前成员资格从 `FROM` 转移给 `ROOT`；被吞并移出名录 |
| 文本 | `localisation/english/TWR_India_l_english.yml:2331-2390` | 分类名/说明、决议名、各党缩写与全称、relevance 与 ideology 各档文案 |
| 国策绑定 | `common/national_focus/TWR_India_shared.txt:2094,2158,2296,2322-2324` | 在对象国设置 `RAJ_ideology_pushes_enabled` / `RAJ_paramilitary_support_enabled`、吸纳新成员 |
| 下游消费 | `common/national_focus/TWR_Iraq.txt:3109,3231`、`events/TWR_Iran.txt:415-460` | 成员国国策 AI 权重与事件选项权重读取 `internationale_ideology` |

---

## 2. 数据层：成员身份是怎么存的

TWR 用了 **5 类互不冲突的状态载体**，全部挂在具体国家 scope 上，只有"显示顺序"用全局数组：

| 载体 | 类型 | 含义 | 初值／示例 |
|---|---|---|---|
| `communist_party_internationale_member` | 国家 flag | **成员资格本体**。判断"该国工人党是否为第五国际成员"的唯一真源 | 19 国在 `RAJ_start_fifth_internationale` 中一次性设置（YEM 一行被注释掉，另在 later focus 中动态加入） |
| `global.fifth_internationale_members` | 全局国家数组 | **仅用于 GUI 显示的名录**，不是成员资格真源；由 `RAJ_dumb_sorting` 按"大国→有可用动作→其余"三段重建 | 每国一条 |
| `internationale_party_member` | 国家 token 变量 | 该成员党所属派别，用来给党名着色与显示长名 | `token:bolshevik_leninist` / `token:marxist_leninist` / `token:socialist` |
| `internationale_ideology` | 国家数值变量（1–4） | **核心账本**：该党在"马列主义国际主义（1）↔ 民族主义（4）"光谱上的位置 | RAJ=4、CHI/VIN/CAM/LAO/TRA/ISR/MAD=3、MAL/PHI/MON/PER/IRQ/JOR=2、KOR/JAP/SYR/LEB/EGY=1 |
| `internationale_popularities_all` / `_s_rc` / `_rc_ml` | 国家 flag（3 个） | 该党在哪些意识形态上有群众基础，用于 relevance 计算与内战转移继承 | 决定 `GetInternationalePartyRelevance` 走哪条权重公式 |
| `RAJ_ideology_pushes_enabled` / `RAJ_paramilitary_support_enabled` | 国家 flag（对象国上） | **权限开关**：印度是否获准对该党执行对应动作 | 由印度外交国策在对象国 scope 设置，如 `IRA = { set_country_flag = RAJ_ideology_pushes_enabled }` |
| `internationale_selected_country_array` | 全局国家数组（单元素） | 玩家在名录中当前点选的成员 | 点击条目时 `clear_array` 后 `add_to_array = PREV` |
| `show_internationale` | 变量 | UI 刷新计数器 | 成员变动时 `add_to_variable = 1` |

**关键设计点**：`global.fifth_internationale_members` 与 `communist_party_internationale_member` 解耦。`RAJ_dumb_sorting` 每次成员增删都会 `clear_array` 后按三段 `every_possible_country` 重新填充：第一段固定置顶 RAJ/CHI/VIN（"bigshots"），第二段放带 `RAJ_ideology_pushes_enabled` 或 `RAJ_paramilitary_support_enabled` 的"有动作可做"成员，第三段放其余成员。这样 GUI 里最值得操作的党永远浮在上面，而不需要给每个成员维护排序权重。

---

## 3. 展示层：名录面板与状态栏

### 3.1 决议分类与 scripted_gui

`fifth_internationale` 分类（`RAJ_decision_categories.txt:47`）：

```text
fifth_internationale = {
	icon = GFX_decision_cat_fifth_internationale
	picture = GFX_decision_cat_fifth_internationale_pic
	visible_when_empty = yes
	scripted_gui = fifth_internationale_gui
	priority = 200
	visible = {
		OR = { is_communist = yes  has_government = social_democrat }
		has_country_flag = RAJ_fifth_internationale_gui_available
	}
}
```

`visible_when_empty = yes` 是不可省略的关键——面板本身没有普通决议常驻，若不设这一项，决议页里不会出现这个分类。`visible` 用 `is_communist` 或 `social_democrat` 限定只有左翼政府能看，再加启动 flag。

`common/scripted_guis/TWR_RAJ.txt` 把 `dynamic_lists.fifth_internationale_members_grid` 绑定到 `array = global.fifth_internationale_members`、`entry_container = fifth_internationale_member_entry`、`change_scope = yes`（使条目内 `THIS` 指向该成员国）。条目点击效果：

```text
member_party_background_button_click = {
	ROOT = {
		clear_array = internationale_selected_country_array
		add_to_array = { internationale_selected_country_array = PREV }
		add_to_variable = { show_internationale = 1 }
	}
}
```

这里 `PREV` 是 dynamic list 条目对应的国家 scope，因此点击后 `internationale_selected_country_array` 只保留当前成员；所有成员决议用 `is_in_array = { array = internationale_selected_country_array value = FROM }` 做 `visible` 过滤，就会只对被点选的那一行显示。`triggers.exclamation_available_actions_visible` 则按 `has_country_flag = RAJ_ideology_pushes_enabled` 配合 `internationale_ideology` 阈值（非 ISR 需 <4、ISR 需 >1）决定该行是否亮黄色感叹号，形成"看得到有动作 → 点进去 → 执行"的引导。

### 3.2 GUI 布局与五行信息

`interface/TWR_RAJ.gui` 定义 `fifth_internationale_decision_ui`（400×310，可滚动 grid，单行 360×44）：国旗框（`member_country_flag` 用 `image = "[THIS.GetFlag]"` + `GFX_diplo_countrylist_flag_frame`）、感叹号、党名（`internationale_member_country_title_label` → `GetInternationalePartyColour`）、国家影响力（`internationale_member_national_relevance` → `GetInternationalePartyRelevance`）、意识形态（`internationale_member_ideology` → `GetInternationalePartyIdeology`）。悬浮 tooltip `internationale_member_party` 显示 `[THIS.GetName] - [GetInternationalePartyColourLong]` 加 `[GetInternationaleActionsAvailable]`。

### 3.3 五个 `defined_text` 函数

| 函数 | 判据与输出 |
|---|---|
| `GetTAGInternationaleParty` / `Long` | 按 `original_tag` 给特定国家映射专属党名（如 `RAJ_internationale_party_1` = INC），其余按 `internationale_party` 变量或 `country_culture\|internationale_party_1` 走通用键 |
| `GetInternationalePartyColour` / `Long` | 按 `internationale_party_member` token 给三段着色：socialist `§R`、bolshevik_leninist `§r`、marxist_leninist `§l` |
| `GetInternationalePartyRelevance` | **7 档**：`§GRuling Party`（`has_government` 或群众基础 >20）、`§7In Coalition`（`is_in_coalition_with_*`）、`§tActive Insurgency`（内战/特定国家条件）、`§6Influential`、`§YModerate`、`§OMinor`、`§8Inconsequential`；其中 Influential 档用 `set_temp_variable` + `add_to_temp_variable` 累加 `party_popularity_100@<ideology>` 再 `check_variable > 20`，真正把"党在国内力量"可视化 |
| `GetInternationalePartyIdeology` | 按 `internationale_ideology` 分 4 档：`>3` 民族主义主导、`=3` 民族主义倾向、`=2` 国际主义倾向、其余马列主义主导 |
| `GetInternationaleActionsAvailable` | 有 `RAJ_ideology_pushes_enabled` 时显示 `§YWe might have available actions related to this party.§!`，否则空串 |

---

## 4. 交互层：3 条"对成员党执行"的决议

`common/decisions/TWR_India.txt:1940-2050` 中 `fifth_internationale` 分类下只有 3 条决议，全部 `allowed = { tag = RAJ }`、`target_array = global.fifth_internationale_members`、`visible = { is_in_array = { array = internationale_selected_country_array value = FROM } }`、`days_remove = 180`，构成最小可用闭环：

| 决议 | `target_trigger` | 成本 | `remove_effect` |
|---|---|---|---|
| `RAJ_push_country_national_communism` | 非 ISR + `RAJ_ideology_pushes_enabled` + `internationale_ideology < 4` | `cost = 50` | `add_to_variable = { FROM.internationale_ideology = 1 }` |
| `RAJ_push_country_marxism` | ISR + `RAJ_ideology_pushes_enabled` + `internationale_ideology > 2` | `cost = 50` | `add_to_variable = { FROM.internationale_ideology = -1 }` |
| `RAJ_party_paramilitary_support` | `RAJ_paramilitary_support_enabled`（另对 IRQ/YEM 有国策阶段额外排除） | 自定义成本 `custom_cost_trigger = { has_equipment = { infantry_equipment > 499 } }` + `custom_cost_text`，`fire_only_once = yes` | `set_country_flag = RAJ_has_paramilitary_support`，`hidden_effect` 扣 `add_equipment_to_stockpile infantry_equipment -500` |

注意 `remove_effect` 而非 `complete_effect`：配合 `days_remove = 180`，语义是"执行后要经过 180 天才能真正落地/再次可用"，并且 tooltip 用 `custom_effect_tooltip` 说明"某党将被推向民族主义/马列主义、某党准军事将受训"。`ai_will_do = { base = 200 }` 让 AI 印度也会主动使用这套机制。

另一个细节：`RAJ_push_country_marxism` 的 `target_trigger` 限定 `tag = ISR`，说明**以色列是个特例**——在 TWR 设定里当地的马列派反而最亲印度，所以反向推动。这种"按对象国定制推动方向"是 TWR 机制灵活性的体现。

---

## 5. 生命周期与下游消费

### 5.1 生成、增删、内战与吞并

- **初始化**：`india_forpol.102`（第三次世界代表大会）执行 `RAJ_start_fifth_internationale` → 给 19 国逐一设 `communist_party_internationale_member` + `internationale_party_member` + `internationale_ideology` + 部分 `internationale_popularities_*`，末尾 `hidden_effect = { RAJ_dumb_sorting = yes }`；同时 `set_country_flag = RAJ_fifth_internationale_gui_available` 与 `unlock_decision_category_tooltip = fifth_internationale`。
- **动态加入**：国策（如 `RAJ_ForPol_The_Sands_are_Red` 对 YEM/OMA）或事件（`india_forpol` 对 GNA/MLI/VOL）调用 `RAJ_add_to_internationale`，并在对象国补齐党派 token 与 ideology。
- **除名**：`RAJ_remove_from_internationale` 清成员 flag 并重新排序。
- **内战与吞并**：`on_civil_war_end_before_annexation`（`05_TWR_on_actions.txt:4791-4822`）若 `FROM` 在成员数组中，则 `remove_from_array FROM` + `add_to_array ROOT`，并按 `FROM` 的 `internationale_popularities_*` 让 `ROOT` 继承对应群众基础 flag，最后把 `internationale_party_member` 与 `internationale_ideology` 复制给 `ROOT`；`on_annex`（`:5375-5382`）则直接把被吞并国移出数组。这一条非常关键：**它保证了"党在国际里的席位"跟随革命胜利者转移，而不是跟着旧政权陪葬**。

### 5.2 跨国耦合：成员国内政真正读取 `internationale_ideology`

TWR 没有把这套系统做成自娱自乐的计分板。`common/national_focus/TWR_Iraq.txt:3109,3231` 中，伊拉克两条路线国策 `IRQ_follow_the_indian_model` 与对立路线的 `ai_will_do` 直接按 `internationale_ideology = 3` / `>3` / `<2` 加 2、1000、10000 倍权重；`events/TWR_Iran.txt:415-460` 中，伊朗人民党选择"正统马列"还是"贴近波塞主义"的事件选项 AI 权重同样读取 `internationale_ideology` 阈值与对应全局 flag。

于是整条因果链闭合：**印度外交国策给对象国开权限 → 印度在第五国际面板花 50 政治力量推动该党路线 ±1 → 该数值被对象国自己的国策与事件读取 → 对象国路线与领导人发生变化 → 反向改变国际阵营格局**。这是这套机制比"单纯加好感度"高明的地方，也是 AL 最该借鉴的部分。

---

## 6. AL 社会主义工人国际：相同点与必须改造点

### 6.1 对照表

| 维度 | TWR 第五国际 | AL 社会主义工人国际（设定裁定） | 处理 |
|---|---|---|---|
| 组织性质 | 第三国际式集中领导，印度为唯一霸权中心 | **第二国际＋第二半国际式松散联合**，各国工人党以代表大会与执行机构协调，非集中指挥；法国是创始核心与事实领袖 | 保留名录＋面板骨架，**改写权力方向** |
| 成员单位 | 各国共产党／工人党（映射在国家 tag 上） | 各国工人政党；另有**红色工会国际**统管各国革命工会与工团组织，在法国对应 CGTU 支部 | 成员层可复用；工会侧需单独通道 |
| 光谱 | 一维：马列国际主义 ↔ 苏巴斯式民族共产主义 | 多维：国际革命 vs 国家巩固、党际自主 vs 法国核心、对俄路线（特雷特强硬／苏瓦林各党自主／动员系亲近莫斯科式集中） | 单变量 `swi_leaning_var` 不够，须叠加对俄路线与凝聚力账本 |
| 中心国动作 | 定向推动成员党 ±1、训练准军事 | 应改为**代表大会倡议／党际联络／工会团结／成员资格评审**，响应由成员党自主决定 | 决议类型换血，不照搬"强推" |
| 意识形态 token | `bolshevik_leninist` / `marxist_leninist` / `socialist` | AL 已有 `communist`（Marxism、Marxism_Leninism、Committee_Communism、Left_wing_communism 等）、`syndicalism`、`socialism`、`Social_democracy` 四大左翼组与数十子意识形态 | 改用 AL 现有子意识形态 token，绝不引入 TWR 意识形态名 |
| 法国特有约束 | 无 | 铁律 27 基础四类额度已用 10/17；R139 方案 A 已有外交资本／国际威望／对俄张力／国际凝聚力／全球触达五本账；已有 `FRA_influence_third_international_decision`、社工国际收紧评审／重视制度革新互斥国策 | 必须并入 R139 账本，不另造平行体系 |

### 6.2 可直接复用的技术件

1. `scripted_gui` + `dynamic_lists` + `entry_container` + `change_scope = yes` 的名录面板（AL 已有 `TNW_FRA_gui.txt` 等 20 份 scripted_gui 范式，完全兼容）。
2. `global.swi_members` 显示数组 + 单元素 `swi_selected_country_array` 选中数组 + `target_array` 决议过滤。
3. `defined_text` 五件套（党名着色、执政/联合执政/在野/内战 relevance、路线光谱、可用动作提示）。
4. `on_civil_war_end_before_annexation` 的席位继承逻辑与 `on_annex` 移出逻辑——AL 有大量内战与政权更迭剧情（法共、INS、MAL、JAP 等），这条直接适用。
5. 成员国内国策/事件读取中心国写入的变量，实现跨国路线耦合。

---

## 7. AL 落地方案：社会主义工人国际机制（R141 待执行）

> 命名约定统一用 `SWI_`（Socialist Workers' International），所有新增文件与键均以 `TNW_SWI_` 或 `SWI_` 前缀，避免与既有 `FRA_` 冲突；法国侧账本沿用 R139 方案 A 的变量名。

### 7.1 数据层

| 名称 | 类型／范围 | 含义与初值 | Reader |
|---|---|---|---|
| `SWI_member` | 国家 flag | 成员资格真源。开局按 §4.7 社会主义阵营与工人执政国初始化（FRA/ENG/ITA/USA/SWE/... 具体名单待用户裁定）；另设 `SWI_observer` 观察员 flag | 名录排序、`visible`、成员决议 `target_trigger` |
| `global.swi_members` | 全局国家数组 | GUI 显示名录，由 `TNW_SWI_resort_effect` 按"法国/核心国→有可用动作→其余"三段重建 | `scripted_gui.dynamic_lists` |
| `swi_selected_country_array` | 全局国家数组（单元素） | 当前点选成员 | 所有 SWI 决议的 `visible` |
| `swi_party_token` | 国家 token 变量 | 成员党派别，取 AL 现有子意识形态，如 `token:Marxism_Leninism`、`token:Committee_Communism`、`token:Popular_Front`、`token:Classical_Syndicalism` | `GetSWIPartyColour`、`GetSWIPartyName` |
| `swi_leaning_var` | 国家数值变量 0–4 | 该党在"国际主义／法国核心协调（0）↔ 各国自主／民族路线（4）"上的位置。**与 TWR 相反，中心国不直接强改此值**；只由成员党自己的国策/事件或响应倡议时自主调整 | `GetSWILeaning`、成员国内国策/事件条件、`SWI_congress_response` |
| `swi_rus_line_var` | 国家数值变量 −100..+100 | 对 RUS（萨文科夫政权／莫斯科经委会）的路线立场，负值亲近、正值对抗；与法国 `FRA_rus_line_tension_var` 对应但**允许成员国与法国不一致** | 代表大会议题表决、党内派系事件、对俄观点修正 |
| `swi_congress_mandate_flag` | 国家 flag | 法国是否具备召开下一届代表大会／提出议题的资格（`FRA_support_socialist_workers_international_initiative` 等解锁） | 倡议类决议 `allowed` |
| `swi_envoy_active_flag` / `swi_rtui_solidarity_flag` | 对象国 flag | 法国已派驻党际联络官／已给予红色工会国际团结援助 | relevance 与决议互斥、月度效果 |

> 不设 `internationale_popularities_*` 一类冗余 flag：AL 可直接在 `defined_text` 里读 `party_popularity_100@<AL子意识形态>`，减少状态同步风险（遵守铁律 14.6 死变量禁令）。

### 7.2 展示层与文件清单

| 文件 | 内容 |
|---|---|
| `common/decisions/categories/TNW_SWI_decision_categories.txt` | `SWI_congress_decision_category`：`visible_when_empty = yes`、`scripted_gui = TNW_SWI_members_gui`、`priority = 200`、`visible = { has_global_flag = SWI_active_flag }`；法国可见条件复用 `FRA_diplomatic_apparatus_active_flag` 或新增 `SWI_congress_open_flag` |
| `common/scripted_guis/TNW_SWI_gui.txt` | `dynamic_lists` 绑定 `global.swi_members`；点击写 `swi_selected_country_array`；`triggers.exclamation_available_actions_visible` 按 `SWI_congress_mandate_flag` + `swi_leaning_var` 阈值亮感叹号 |
| `interface/TNW_SWI.gui` | 名录窗口与单行条目（国旗、党名、国家影响力、路线倾向、感叹号），沿用 TWR 的 360×44 条目比例，字体与底图用 AL 既有 `GFX_tiled_bg`、`GFX_diplo_countrylist_flag_frame` |
| `common/scripted_localisation/TNW_SWI_scripted_localisation.txt` | `GetSWIPartyName` / `Long`、`GetSWIPartyColour`、`GetSWIRole`（执政党／联合执政／议会反对派／内战／在野／无足轻重）、`GetSWILeaning`、`GetSWIActionsAvailable` |

### 7.3 交互层：法国可执行的四类动作（取代 TWR 的"定向推动"）

所有决议 `allowed = { original_tag = FRA }`、`target_array = global.swi_members`、`visible = { is_in_array = { array = swi_selected_country_array value = FROM } }`、`days_remove = 180`：

| 决议 | 设定依据 | 成本 | 效果 |
|---|---|---|---|
| `SWI_send_party_envoy_decision` | 党际外交处／党际关系配合外交战略 | PP −15、`FRA_diplomatic_capital_var` −6 | 对象国挂 `swi_envoy_active_flag`；`FRA_camp_cohesion_var` +3；`add_opinion_modifier` 党际联络正修正；动员系 +1 |
| `SWI_rtui_solidarity_decision` | 红色工会国际／CGTU 半官方第二渠道 | PP −10、`FRA_diplomatic_capital_var` −5、必要时装备库存 | 对象国挂 `swi_rtui_solidarity_flag`；`FRA_faction_union_central_power_var` +2、`FRA_faction_migrant_workers_power_var` +1；`FRA_camp_cohesion_var` +2 |
| `SWI_propose_congress_thesis_decision` | 社会主义工人国际代表大会／"支持社工国际主观能动性" | `FRA_international_prestige_var` ≥ 阈值 + PP −20 + 资本 −10 | 向对象国提出议题（普遍裁军／反殖民统一阵线／对俄路线／组织革新），触发对象国 `SWI_congress_response_event.x`；由对象国按自身 `swi_leaning_var` 与 `swi_rus_line_var` 自主选择接受/折中/拒绝；结果回写 `FRA_camp_cohesion_var` 与 `FRA_international_prestige_var` |
| `SWI_membership_review_decision` | 社工国际：收紧成员资格评审 ↔ 重视制度革新 | PP −15、资本 −4 | 对观察员或争议成员执行准入/除名；`FRA_leaning_shift_var` 按评审方向 ±；与既有两条互斥国策的 `unlock_decision_tooltip` 衔接 |

**关键差异**：TWR 的 `remove_effect` 直接 `add_to_variable = { FROM.internationale_ideology = ±1 }`；AL 改为**触发对象国事件，由对象国自己决定 `swi_leaning_var` 是否变化**。这样既保留了"面板→跨国耦合"的玩法骨架，又不违背"第二国际＋第二半国际式松散联合"的组织裁定。

### 7.4 生命周期与下游消费

- **启动**：`events/TNW_FRA_events.txt` 新增 `FRA_diplo_event.0`（社工国际执行委员会改组／第四次代表大会筹备），设 `SWI_active_flag`、批量初始化 `SWI_member` + `swi_party_token` + `swi_leaning_var` + `swi_rus_line_var`，调用 `TNW_SWI_resort_effect`，`unlock_decision_category_tooltip = SWI_congress_decision_category`。
- **增删**：`TNW_SWI_add_member_effect` / `TNW_SWI_remove_member_effect` 供 FRA 国策与事件调用，内部都调用 `TNW_SWI_resort_effect`。
- **on_action**：`common/on_actions/TNW_SWI_on_actions.txt` 处理 `on_civil_war_end_before_annexation` 席位随革命胜出方转移（含 `swi_party_token`、`swi_leaning_var`、`swi_rus_line_var` 继承）与 `on_annex` 移出；`on_monthly` 按 `swi_envoy_active_flag` / `swi_rtui_solidarity_flag` 结算观点修正并刷新 `FRA_camp_cohesion_var`（有 reader，不产生死变量）。
- **成员国内消费**：成员国国策/事件读 `swi_leaning_var` 与 `swi_rus_line_var` 控制 `ai_will_do` 与选项条件（对标 TWR 的 IRQ/PER 用法）；首轮优先接入 FRA、JAP、MAL、INS、AFF、AST、TUR、EGY 等已有树国家，逐国确认具体挂钩点后再写。

### 7.5 与 R139 方案 A 的账本衔接

| R139 方案 A 账本 | 本机制消费方式 |
|---|---|
| `FRA_international_prestige_var` + `FRA_int_prestige_1..4` | 决定能否提出代表大会议题，以及议题被接受的概率修正 |
| `FRA_camp_cohesion_var` | 每次联络/援助/议题响应后变动，作为社工国际整体向心力 |
| `FRA_diplomatic_capital_var` | 四类决议的统一硬通货 |
| `FRA_rus_line_tension_var` | 与成员国的 `swi_rus_line_var` 做差值比较，决定对俄议题在社工国际内是凝聚还是撕裂 |
| `FRA_faction_*_power_var` | 红色工会国际团结决议反馈给工会中央理事会与移民工委会，不另建派系变量 |
| `FRA_global_reach_var` / 8 区域支点 | 作为 `SWI_send_party_envoy_decision` 的区域覆盖上限与月度额外观点修正系数 |

### 7.6 字节规约与验证口径

- 所有 `common/**`：无 BOM、纯 CRLF；`localisation/**`：单 BOM、纯 CRLF；仓库与 `AL_HBS` 双写字节一致。
- 一国一本地化文件：法国新增键全部并入 `localisation/simp_chinese/TNW_FRA_l_simp_chinese.yml`；成员国内事件文案并入各自唯一 yml，不新建同 TAG 第二文件。
- 专项验证器 `_r141_verify.py` 需覆盖：① 全部 `SWI_*` 决议与新增变量、flag 均有 reader；② `global.swi_members` Init/resort 与成员资格 flag 一致；③ `defined_text` 每个 `localization_key` 都有对应本地化；④ 所有新增 `icon` 在 `TNW_goals.gfx` / `TNW_goals_shine.gfx` 已注册；⑤ 编码与双写一致；⑥ 回归 R139/R138/R133/R135/R136/R137/R130-R132 全部 0 FAIL。

---

## 8. 需要你拍板的三处设定裁定

1. **成员范围**：社工国际名录是按"社会主义阵营与工人执政国"列出（约 10–15 国，贴合 R139 §4.7 法/英/意/美/瑞/土/希一极），还是按"凡存在合法工人政党的有树国家"广列（含观察员与在野党，更接近 TWR 的 19 国规模）？
2. **法国的权力边界**：确认采用本方案第 7.3 节的"倡议—协商—响应"（松散联合，不直接改成员党数值），还是你希望保留 TWR 式"法国可定向推动成员党路线 ±1"的强干预动作（需要设定上给法国执行委员会额外授权）？
3. **红色工会国际的呈现**：并进社工国际名录面板作为"工会侧一栏"，还是另起一个独立的 `scripted_gui` 面板（与 CGTU／移民工委会权力账本对接）？

确认后我按 R141 实装，并同时把 R139 方案 A 中外交线 41 条国策的对应段落接入这套社工国际账本。

---

## 9. 本轮改动清单

- 新增：`dev_file/R140_TWR第五国际机制剖析与社工国际落地方案.md`（本文）
- 代码改动：**0**（未动 `common/`、`events/`、`interface/`、`localisation/`、`descriptor.mod`，未 commit，仓库内未留备份）
