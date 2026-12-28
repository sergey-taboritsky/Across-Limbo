# R149 共享国策 SWI_ 前缀统一、本地化迁出与分区复核 · 执行报告
## 0. 对三条质疑的核对结论
1. **英美树没有装「马克思的法兰西化身」那条线**：ENG / USA 各 31 行 `shared_focus = SWI_*`，全部来自 drawio「英特纳雄耐尔 → 铁幕时代的革命斗争」右半；「马克思的法兰西化身」及其 19 个下级共 20 个节点只在 FRA 树中以普通 `focus` 存在，一个都没进 ENG/USA。此前观感误导的根因是 31 个共享 ID 沿用了 `FRA_` 前缀（见第 3 条）。
2. **已用 HOI4 原生共享国策 `shared_focus`**：顶层 `shared_focus = { id = SWI_* ... }` 定义一次，FRA / ENG / USA 三棵树内各写 `shared_focus = SWI_*` 挂载（原版 `baltic_shared.txt`、`toa_shared_military_branch.txt` 的 `SMB_army` 实证写法）。未用 `joint_focus`，因为它是「任一国完成即全体同步」，不适用于三国并行推进不同国策。
3. **共享前置 ID 确为 FRA_ 且不合理，已全部改正**：31 个共享定义的 `id` / `prerequisite` / `mutually_exclusive`、三树挂载行、法国左半跨区前置，以及 62 条本地化键，全部由 `FRA_*` 统一改为 `SWI_*`。

## 1. 改动文件（仓库与 `AL_HBS` 双写字节一致）
| 文件 | 改动 |
|---|---|
| `common/national_focus/TNW_SWI_shared_focus.txt` | 31 个顶层 `shared_focus` 的 id / 前置 / 互斥全部 `FRA_` → `SWI_`，头注释更新 |
| `common/national_focus/TNW_FRA_FocusTree.txt` | 31 行挂载改 `SWI_*`；法国左半 `FRA_marxist_incarnation_in_france` 跨区前置改为 `SWI_internationale`；192 个法国专属普通 `focus` 原样 |
| `common/national_focus/TNW_ENG_FocusTree.txt` / `TNW_USA_FocusTree.txt` | 31 行挂载改 `SWI_*`，其余仍空白 |
| `localisation/simp_chinese/TNW_SWI_shared_focus_l_simp_chinese.yml`（新建） | 62 行共享国策本地化（31 组 `:0` 名称 + `_desc:0 ""`），单 BOM + 纯 CRLF |
| `localisation/simp_chinese/TNW_FRA_l_simp_chinese.yml` | 迁出上述 62 行，只保留法国专属国策本地化 |

## 2. 分区核对：法国专属左半 20 个（仅 FRA 树普通 focus）

| 中文名 | id |
|---|---|
| 非洲民主联盟 | FRA_african_democratic_union |
| 共产国际的诞生 | FRA_birth_of_comintern |
| 党的中心地位 | FRA_central_role_of_the_party |
| 国际政党的构思 | FRA_concept_of_international_party |
| 谴责媾和思想 | FRA_condemn_reconciliationism |
| 保卫社会主义世界 | FRA_defend_socialist_world |
| 确立支部建立原则 | FRA_establish_branch_principles |
| 建立拉法格学院 | FRA_establish_lafargue_academy |
| 正式化苏维埃俄国流亡政府 | FRA_formalize_soviet_russian_exile_gov |
| 为法伦斯泰尔注资 | FRA_fund_phalanstery_international |
| 收集友党意见 | FRA_gather_fraternal_party_views |
| 日本支部的统一问题 | FRA_japanese_branch_unification |
| 成立拉丁美洲总支部 | FRA_latin_american_branch |
| 马克思的法兰西化身 | FRA_marxist_incarnation_in_france |
| 调和民族党之间的分歧 | FRA_mediate_national_party_disputes |
| 合并国际列宁学校和索邦大学 | FRA_merge_lenin_school_sorbonne |
| 推动欧洲的跨国党建 | FRA_promote_transnational_party_building |
| 为社会主义团结做表率 | FRA_set_example_of_socialist_unity |
| 成立西语美洲总支部 | FRA_spanish_american_branch |
| 强化社会主义反殖民委员会 | FRA_strengthen_socialist_anti_colonial_committee |

## 3. 英法美共享右半 31 个（`SWI_*`，三树各挂一行）

| 中文名 | 新 ID | 旧 ID | 前置 |
|---|---|---|---|
| 从世界边缘到革命中心 | SWI_from_world_periphery_to_revolutionary_center | FRA_from_world_periphery_to_revolutionary_center | SWI_suppress_svoboda_in_asia_africa_latin_america |
| 以弱胜强的博弈 | SWI_weak_overpowering_strong_gamble | FRA_weak_overpowering_strong_gamble | SWI_sanction_plata_alliance, SWI_oppose_new_reactionary_nationalism_in_sea |
| 促进欧洲各党的活跃 | SWI_expand_pan_european_garrisons | FRA_expand_pan_european_garrisons | SWI_socialist_international_outpost |
| 关注叙利亚与伊拉克的新变化 | SWI_monitor_syria_iraq_changes | FRA_monitor_syria_iraq_changes | SWI_konya_strategy |
| 制裁普拉塔河同盟 | SWI_sanction_plata_alliance | FRA_sanction_plata_alliance | SWI_from_world_periphery_to_revolutionary_center |
| 加深与巴西的情报合作 | SWI_deepen_us_brazil_intelligence_cooperation | FRA_deepen_us_brazil_intelligence_cooperation | SWI_handle_uruguayan_split |
| 动摇中非各政权 | SWI_destabilize_central_african_regimes | FRA_destabilize_central_african_regimes | SWI_build_west_african_encirclement |
| 反对东南亚的新兴反动民族主义 | SWI_oppose_new_reactionary_nationalism_in_sea | FRA_oppose_new_reactionary_nationalism_in_sea | SWI_from_world_periphery_to_revolutionary_center |
| 围剿亚非拉的斯沃博达分子 | SWI_suppress_svoboda_in_asia_africa_latin_america | FRA_suppress_svoboda_in_asia_africa_latin_america | SWI_revolutionary_struggle_iron_curtain_era |
| 堪培拉战略 | SWI_canberra_strategy | FRA_canberra_strategy | SWI_build_regional_revolutionary_radiation_center |
| 处理乌拉圭分裂 | SWI_handle_uruguayan_split | FRA_handle_uruguayan_split | SWI_weak_overpowering_strong_gamble |
| 多米诺效应 | SWI_domino_effect | FRA_domino_effect | SWI_support_mafiao_archipelago_encirclement, SWI_intervene_in_burma_cambodia |
| 巩固各成员的党际关系 | SWI_party_relations_support_foreign_strategy | FRA_party_relations_support_foreign_strategy | SWI_suppress_svoboda_in_asia_africa_latin_america |
| 巩固的黎波里革命副中心 | SWI_consolidate_tripoli_revolutionary_subcenter | FRA_consolidate_tripoli_revolutionary_subcenter | SWI_konya_strategy |
| 截断安第斯山战略 | SWI_cut_andean_strategy | FRA_cut_andean_strategy | SWI_handle_uruguayan_split |
| 打造地区革命辐射中心 | SWI_build_regional_revolutionary_radiation_center | FRA_build_regional_revolutionary_radiation_center | SWI_southeast_asia_arbitration_action, SWI_expand_pan_european_garrisons |
| 接纳美洲流亡者 | SWI_accept_americas_exiles | FRA_accept_americas_exiles | SWI_handle_uruguayan_split |
| 插手缅甸与柬埔寨事物 | SWI_intervene_in_burma_cambodia | FRA_intervene_in_burma_cambodia | SWI_weak_overpowering_strong_gamble |
| 支持各成员的主观能动性 | SWI_support_socialist_workers_international_initiative | FRA_support_socialist_workers_international_initiative | SWI_party_relations_support_foreign_strategy |
| 支持马菲澳的群岛包围网 | SWI_support_mafiao_archipelago_encirclement | FRA_support_mafiao_archipelago_encirclement | SWI_weak_overpowering_strong_gamble |
| 支援东南亚成员 | SWI_southeast_asia_arbitration_action | FRA_southeast_asia_arbitration_action | SWI_socialist_international_outpost |
| 构建西非包围网 | SWI_build_west_african_encirclement | FRA_build_west_african_encirclement | SWI_target_imperial_colonial_remnants, SWI_target_independent_anti_socialist_regimes |
| 社会主义国际前哨 | SWI_socialist_international_outpost | FRA_socialist_international_outpost | SWI_revolutionary_struggle_iron_curtain_era |
| 科尼亚战略 | SWI_konya_strategy | FRA_konya_strategy | SWI_build_regional_revolutionary_radiation_center |
| 英特纳雄耐尔 | SWI_internationale | FRA_internationale | - |
| 达喀尔战略 | SWI_dakar_strategy | FRA_dakar_strategy | SWI_build_regional_revolutionary_radiation_center |
| 追杀反动前政权余部 | SWI_pursue_former_regime_remnants | FRA_pursue_former_regime_remnants | SWI_suppress_svoboda_in_asia_africa_latin_america |
| 里约战略 | SWI_rio_strategy | FRA_rio_strategy | SWI_build_regional_revolutionary_radiation_center |
| 针对帝国殖民地残余 | SWI_target_imperial_colonial_remnants | FRA_target_imperial_colonial_remnants | SWI_pursue_former_regime_remnants |
| 针对独立反社会主义政权 | SWI_target_independent_anti_socialist_regimes | FRA_target_independent_anti_socialist_regimes | SWI_party_relations_support_foreign_strategy, SWI_target_imperial_colonial_remnants |
| 铁幕时代的革命斗争 | SWI_revolutionary_struggle_iron_curtain_era | FRA_revolutionary_struggle_iron_curtain_era | SWI_internationale |

## 4. 校验与编码

- `scripts/_r147_verify.py`：**31 PASS / 0 FAIL**（合并本地化后 223 焦点、坐标/前置图与 drawio 1:1、旧效果逐行保留、新焦点零效果）。
- `scripts/_r148_verify.py`：**48 PASS / 0 FAIL**（31 顶层共享定义、三树挂载集合一致且全为 `SWI_`、无 `FRA_` 共享残留、前置/互斥闭合、本地化覆盖、零效果、图标全注册、编码与双写）。
- `common/**` 无 BOM + 纯 CRLF，`localisation/**` 单 BOM + 纯 CRLF；无备份、未改 `descriptor.mod`、未 commit。
