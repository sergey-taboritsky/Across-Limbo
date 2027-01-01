# R176 执行报告：浅沼线改为 debug 事件触发、常规永久锁住

> 范围：撤销 R175 的常规进线入口，浅沼稻次郎路线在河上丈太郎路线完工前常规永久锁住，仅 debug 触发。
> 双写：`Across-Limbo` ↔ `AL_HBS`；编码：`common/**` 与 `events/**` 无 BOM + CRLF，`localisation/**` 单 BOM + CRLF。

## 1. 背景与口径

设计稿中「革新统一」的进线链是：1951 工团实验失败 → 为了罢工权的战争 → 人民电力丑闻 → 河上丈太郎勾结北日本当局引军入东京 → 远东委员会拟军管 → 浅沼稻次郎游说成功。

目前**河上丈太郎路线尚未实装**，因此 R175 接在「1951 实验失败 + 宇野二十八日论战」之后的常规入口会让玩家在没有剧情铺垫的情况下直接跳进浅沼线。本轮按要求改为：

- 常规情况下**永久锁住**，无任何可见入口、无自动/AI 触发源；
- 仅作为 **debug 事件**保留，供调试与预览；
- 等河上路线完工后再补正式进线接口，树本身不动。

## 2. 改动明细

| 文件 | 处理 |
|---|---|
| `common/decisions/JAP_decision.txt` | 删除 `JAP_asanuma_entry_category` 与 `JAP_asanuma_convene_unity_congress` 整块（含 `JAP_experiment_failure_flag`、`JAP_Uno_debate_28_days`、`has_game_rule` 门控与 `country_event = { id = JAP_event.416 }` 触发） |
| `events/TNW_JAP_events.txt` | `JAP_event.416`「危难时刻的游说」保留为 `is_triggered_only = yes` 的纯 debug 事件；删去 `ai_chance` 与 `JAP_socialist_future_path` 规则加权；选项 a 设 `JAP_asanuma_route_flag`，选项 b 设 `JAP_asanuma_trusteeship_flag`；头部注释标明「常规永久锁住；仅控制台 event JAP_event.416 触发；待河上丈太郎路线完工后再接正式接口」 |
| `common/national_focus/TNW_JAP_FocusTree.txt` | 30 个焦点、坐标、连线与效果**全部不动**；两个根焦点 `JAP_asanuma_hour_of_peril`（危难时刻）、`JAP_asanuma_dispatch_delegation`（派出代表团）继续保留 `allow_branch = { has_country_flag = JAP_asanuma_route_flag }`；注释同步标明常规永久锁住 |
| `localisation/simp_chinese/TNW_JAP_l_simp_chinese.yml` | 清理悬空键 `JAP_asanuma_convene_unity_congress` 与 `_desc`；事件 416 的 `.t/.d/.a/.b` 全部保留 |
| `scripts/_r175_asanuma.py`、`scripts/_r175_verify.py` | 同步改掉装填口径与断言，保证 R175 脚本与现网一致 |

## 3. 调试触发与后续接口

- **debug 触发**：控制台输入 `event JAP_event.416`，选「接受浅沼承诺，撤回军管方案，启动革新统一」设置 `JAP_asanuma_route_flag`，两个根焦点 `allow_branch` 随即放行整条 30 焦点分支；选另一项设置 `JAP_asanuma_trusteeship_flag`（预留永久性托管档，不解锁树）。
- **常规锁死验证**：全模组 `common/`、`events/`、`decisions/`、`history/`、`localisation/` 扫描，`country_event` / `news_event` 指向 `JAP_event.416` 为零，`set_country_flag = JAP_asanuma_route_flag` 除事件 416 外为零；`JAP_asanuma_entry_category` 与 `JAP_asanuma_convene_unity_congress` 全仓零命中。
- **后续正式接口**：河上路线完工后，只需在对应失败结局事件/国策里加一行 `country_event = { id = JAP_event.416 days = 1 }`，即可复用现有事件、旗标与 `allow_branch` 门控，无需重画或重接浅沼树。

## 4. 校验

- `scripts/_r176_verify.py`：**47 PASS / 0 FAIL**（零触发源、零旗标旁路、两个根焦点 `allow_branch`、30 焦点完整、悬空键清零、编码与双写字节一致）。
- `scripts/_r175_verify.py`：**543 PASS / 0 FAIL**（drawio 坐标、37 条前置、1 条互斥、图标、效果、本地化回归）。
- 改动已双写至 `AL_HBS`，`scripts/_r176_debug_gate.py`、`scripts/_r176_verify.py` 同步双写。
