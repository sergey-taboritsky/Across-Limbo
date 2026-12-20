# R128 执行报告：科研槽清理 / 百分比2.5倍数 / cost重排 / 解锁决议组语法

日期：2026-12-19
验证：`_r128_verify.py` **39 PASS / 0 FAIL**
双写：仓库 + AL_HBS 字节一致；未改 descriptor；未 commit。

---

## 背景
游戏能正常启动（用户确认模组本身无崩溃），但指出四项效果/配置问题：
1. 科研槽给得太随意（11 处 `add_research_slot = 1`）；
2. 效果值太小（全填 1%/2%），要求一律 2.5% 整数倍；
3. 国策时长全 21 天（cost=3），要求 14–70 天、互斥等长、总计 300–350 cost；
4. 解锁决议组用错语法（截图显示"解锁权力平衡决议"）。

---

## 一、删除科研槽 + 开局 5 槽
- 删除 `TNW_FRA_FocusTree.txt` 中全部 **11 处** `add_research_slot = 1`（分布在：完成三年恢复、经济计划人民委员部、勘探撒哈拉×2(含ALG作用域)、开发撒哈拉油气×2(含ALG)、平行核算机构、完成被打断转型、错误指标问责、厂内专家话语权、要素效率考核）。
- `history/countries/FRA - France.txt`：`set_research_slots = 3` → **`set_research_slots = 5`**。
- 法国开局 5 科研槽，之后不再靠国策加槽。

## 二、所有效果改 2.5% 整数倍
映射规则：`0.01→0.025`（1%→2.5%）、`0.02→0.05`（2%→5%）、`0.03→0.05`（3%→5%）；负值同号处理。
| 文件 | 改动处数 |
|---|---|
| TNW_FRA_FocusTree.txt（`value =` 变量增量） | 23 |
| TNW_FRA_ideas.txt（dummy 显示值 + 3 个正面精神 modifier） | 14 |
| FRA_economic_decisions.txt（投资/储蓄/税率变量） | 3 |

- dummy idea 显示值与 `FRA_planned_*_var` 国策增量同步（如 dummy_3 生产速度 0.05 对应二五计划 `prod_speed_var = 0.05`）。
- 动态修正 `FRA_planned_economy_dm` 是 `var:` 引用，无需改（变量值来自国策）。
- 未额外叠加负面效果——用户表述为"如果担心超标**（可以）**配负面"，非强制；当前最大值 5%，未到 10% 量级。
- 修复了一个脚本 bug：ideas 首次替换出现 `=  = 0.025` 双等号，已从备份恢复并重做，最终全文件无双等号。

## 三、国策 cost 重排
约束：可点国策 2–10（14–70 天）；互斥组组内等长；所有 focus（互斥只计一次）总和 300–350；不能全同。

| 项 | 值 |
|---|---|
| focus 总数 | 177 |
| 事件国策（available=no，cost=0） | 5（保持 R119 设定） |
| 互斥组 | 11 组 / 23 focus，**组内全部等长** |
| 有效 focus（互斥只计一次） | 165 |
| **cost 总和** | **337** |
| cost 分布 | 2×158、3×11、4×2、6×1、0×5（事件） |

重点加成（体现"重大工程耗时久"）：
- `FRA_device_one_test` = 6（42 天，核试验）
- `FRA_thermonuclear_experiments` = 4（28 天）
- `FRA_european_unification` = 4（28 天）
- 二五计划 / 君士坦丁计划 / 撒哈拉油气 / 重启达摩克利斯 = 3（21 天）
- 互斥组按语义给 2 或 3（如核技术三选一 =3，双重军队 =3，其余 =2）。

## 四、解锁决议组语法
- `FRA_second_five_year_plan` 完成奖励：`unlock_decision_tooltip = FRA_second_five_year_plan_decisions`
  → **`unlock_decision_category_tooltip = FRA_second_five_year_plan_decision_category`**
- 依据：rulebook 1075–1080 行——`unlock_decision_category_tooltip` 作用于 `common/decisions/categories/*.txt` 的**类别**；`unlock_decision_tooltip` 作用于单个**决议**。截图显示"解锁权力平衡决议"是因为把 category 当 decision 引用，显示串了。
- 本地化键 `FRA_second_five_year_plan_decision_category: "第二个五年计划"` 已存在，无需新增。
- 规则记取：解锁整个决议组用 category_tooltip；已解锁组内新决议若需国策效果解锁，用 decision_tooltip。

---

## 验证与回归
- 本轮 `_r128_verify.py`：39 PASS / 0 FAIL。
- 回归：R125 156P、R123 61P、R127 36P、R126 25P、R115 23P 全过。
- 历史快照型 FAIL（本轮有意改动，非回归）：
  - R119 验证器检查"172 个 cost=3 / 总天数 9–11 年"——本轮改 cost 分配后不再成立；
  - R124 验证器检查旧 `unlock_decision_tooltip`——本轮改为 category_tooltip。

## 文件清单
- `common/national_focus/TNW_FRA_FocusTree.txt`（科研槽/百分比/cost/解锁）
- `common/ideas/TNW_FRA_ideas.txt`（dummy 显示值/正面精神）
- `common/decisions/FRA_economic_decisions.txt`（经济变量）
- `history/countries/FRA - France.txt`（开局 5 槽）
- 本地化无改动（category 键已存在）
- 备份：`_backup_round128/`；脚本：`_r128_apply.py` / `_r128_cost_plan.py` / `_r128_verify.py`
