# R129 执行报告：数值就近改整数 / 清理 custom_effect_tooltip / 补国策 desc 与决议名

日期：2026-12-19
验证：`scripts/_r129_verify.py` **445 PASS / 0 FAIL**
双写：仓库 + AL_HBS 字节一致；四文件字节规约全对；未改 descriptor；未 commit。

---

## 一、需求与诊断

用户对 R128 的三项纠错：

1. **数值**：不再拘泥 2.5% 整数倍，"2.5 一半改成 2、一半改成 3"，只要整数、别太小。
2. **tooltip 滥用**：用户截图（`FRA_fyp_wallonia_integration`）指出——只有"不自动显示的变量计算"才该用 `custom_effect_tooltip` 隐藏原本效果改自定义描述；国库资金、发展度两个变量驱动系统真需要自定义 tt；地图外工厂这类有正常描述的决议不该乱改。
3. **本地化**：截图中决议列表显示原始 key（`FRA_fyp_build_arms` 等），且国策无 desc。用户要求：法国国策 desc 键全部建好、每条 desc 紧跟在国策名正下方、具体介绍留空；参考别国国策"名+描述"写法。

诊断确认：
- R128 引入 19 处 `0.025`：12 处国策变量增量 + 5 处 dummy idea 显示值 + 1 处精神 modifier + 1 处税率。dummy 显示值必须与国策增量严格同步。
- 13 个决议把原生效果全塞进 `hidden_effect` 并配自定义 tt；其中只有 3 个发展度变量 + 6 个国库资金变量属于"不自动显示、需要 tt"，其余 10 个（4 地图外工厂 + 6 地块建设）有原生描述。
- 177 个 focus 全缺 `_desc`、13 个决议全缺 name+desc；另有 10 个 `FRA_fyp_*_tt` 在清理后成为无引用键。
- R128 遗留：`FRA_fyp_invest_tt/savings_tt` 写"+2%"，但实际 `value=0.05`（+5%）。

## 二、数值就近改整数（按变量组分配，保证 dummy 同步）

映射原则：同一变量的所有增量取同一整数，避免 dummy 显示值与国策增量脱节。

| 变量 | 处数 | 0.025 → | 对应 dummy idea 显示值 |
|---|---|---|---|
| `FRA_planned_eff_gain_var` | 5 | **0.02** | dummy_6 `production_factory_efficiency_gain_factor` → 0.02 |
| `FRA_planned_consumer_goods_var` | 1 | **0.02** | dummy_5 `consumer_goods_factor` → 0.02 |
| `FRA_planned_research_var` | 2 | **0.03** | dummy_4 `research_speed_factor` → 0.03 |
| `FRA_planned_ind_cap_var` | 3 | **0.03** | dummy_1 `industrial_capacity_factory` → 0.03 |
| `FRA_planned_prod_speed_var` | 1 | **0.03** | dummy_2 `production_speed_buildings_factor` → 0.03 |

- 国策增量 12 处：6 处取 0.02、6 处取 0.03，符合"一半一半"。
- 精神 `FRA_Legacy_of_Levose_Cachin` 的 `communist_drift` 0.025 → **0.03**。
- 决议 `FRA_fyp_tax` 的 `tax_from_company_rate` -0.025 → **-0.03**。
- 同步修正 tt 文本：`FRA_fyp_tax_tt` -1%→-3%；`FRA_fyp_invest_tt`/`savings_tt` 陈旧 +2%→+5%（与实际 `value=0.05` 一致）。

dummy idea 的 `name` 与动态修正同名，仅作 `effect_tooltip` 显示幅度，绝不实际添加——同步后显示值与实际增量一致。

## 三、custom_effect_tooltip 清理（13 个决议）

只保留"不自动显示的变量计算"使用自定义 tt；有原生描述的裸写。

**4 个地图外工厂决议**（`build_arms/civil/dockyard/infra`）：删 `custom_effect_tooltip` + `hidden_effect`，`add_political_power` 与 `add_offsite_building` 裸写，走原生 tooltip。

**3 个发展度变量决议**（`invest/savings/tax`）：`add_political_power` 移出 `hidden_effect` 裸写；`add_to_variable` 保留在 `hidden_effect` 配 `custom_effect_tooltip`（发展度变量驱动，不自动显示）。

**6 个固定地块建设决议**（`wallonia/central_hills/marseille/lorraine/lehavre/paris`）：删自定义地理描述 tt；`add_political_power` 与 `random_owned_state{建造}` 裸写（原生显示）；`add_to_variable capital_reserves` 保留在 `hidden_effect` 配 `FRA_capital_cost_N_tt`（国库资金变量）。

结果：`hidden_effect` 由 13 处降为 9 处（3 发展度 + 6 国库）；`custom_effect_tooltip` 仅剩 9 处，全部为变量驱动。

## 四、本地化补齐

- **177 个国策**：每条 name 键正下方紧邻插入 `<id>_desc:0 ""`，格式与国策名 `<id>:0 "..."` 配对（参照 INS 写法）。具体内容按用户要求全部留空。
- **13 个决议**：在 category 键后补 `<id>: "中文名"` + `<id>_desc: ""`。中文名取自原 tt 描述（如"建设军工厂""瓦隆工业整合"），非臆造。
- **删 10 个无引用 tt**：`FRA_fyp_build_*_tt` ×4、`FRA_fyp_<地块>_tt` ×6。
- **保留** 3 个发展度 tt + 国库资金 check/cost 系列 tt。

## 五、字节规约与文件清单

| 文件 | 规约 | 字节 |
|---|---|---|
| `TNW_FRA_FocusTree.txt` | 无 BOM / CRLF | 67166 |
| `TNW_FRA_ideas.txt` | 无 BOM / CRLF | 6311 |
| `FRA_economic_decisions.txt` | 无 BOM / CRLF | 9708 |
| `TNW_FRA_l_simp_chinese.yml` | 单 BOM / CRLF / 键前单空格 / 根键 `l_simp_chinese:` | 67147 |

四文件仓库与 AL_HBS 字节完全一致，无双 CR、无游离 LF。

脚本：`scripts/_r129_apply.py`（主，focus/idea/loc）、`_r129_decisions_fix.py`（决议精确重写）、`_r129_desc_fmt_fix.py`（desc `:0` 格式）、`_r129_verify.py`（验证）。
备份：按用户约定未在仓库保留 `_backup_round129/`，改前四文件已在过程中用完即删；回退依据本报告与脚本可复现。

## 六、验证与回归

- 本轮 `_r129_verify.py`：445 PASS / 0 FAIL（双写、字节规约、数值、dummy 同步、tooltip 结构、括号平衡、177 desc 紧邻、13 决议名、tt 增删、tt 数值同步）。
- 回归通过：R126 25P、R127 36P、R118 32P、R123 61P。
- 历史快照型 FAIL（本轮有意改动，非回归）：
  - R128 验证器写死"必须 2.5 整数倍"——本轮用户明确推翻该规则；
  - R124 验证器检查已被本轮删除的 `FRA_fyp_build_arms_tt`。

## 七、过程修正说明

首次执行 `_r129_apply.py` 的决议块解析逻辑漏写了 6 个 fixed-site 决议的 id 行并导致括号不平衡，已立即从 `_backup_round129/` 恢复，改用逐决议精确字符串重写的 `_r129_decisions_fix.py` 重做（13 id 完整、括号 143/143 平衡）。另有一次 tt 数值同步写入产生双重 CR，已规范化为单 CRLF。最终验证全部通过。
