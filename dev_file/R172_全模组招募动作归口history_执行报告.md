# R172 全模组招募动作归口 history 执行报告

## 0. 需求与结论

> 等下，你是说开局未招募吗？仔细排查一遍整个模组，把history文件之外的招募动作（只有招募动作本身）挪到历史文件里。我强调一百次了

结论：

1. **全模组扫描（`common/`、`events/`、`decisions/`、`history/` 等全部 `.txt/.yml/.info`，排除脚本与文档目录）**：`history/` 之外共 4 条 `recruit_character`，分布在 3 个文件；另有 `create_country_leader` / `create_operative_leader` 零命中，`add_character` 命中全部是 `add_character_flag`（角色旗标，非招募）。
2. **4 条招募动作已全部归口 `history/countries/`**，处理后全模组 `history/` 之外 `recruit_character` 为 **0**。
3. **只挪招募动作本身**：`set_country_leader`、`add_unit_leader_role`、`remove_unit_leader_role`、国策与事件的其他效果一律未动。
4. 同步修正 R171 的装填与校验脚本（原本把木元伝一、有吉浩二的 `recruit_character` 写进了国策，违反归口口径），R171 与 R172 校验均 0 FAIL。

## 1. 逐条归口明细

| 原位置（history 之外） | 招募动作 | 目标 history 文件 | 处理 |
|---|---|---|---|
| `common/national_focus/TNW_JAP_FocusTree.txt:2119`（《美式军事指导》） | `recruit_character = JAP_Kimoto_Denichi` | `history/countries/JAP - Japan.txt`（`JAP_Shiino_Etsuro` 之后） | 移入 history，追加至招募列表尾部 |
| `common/national_focus/TNW_JAP_FocusTree.txt:2120`（《美式军事指导》） | `recruit_character = JAP_Ariyoshi_Koji` | `history/countries/JAP - Japan.txt`（同上） | 移入 history，追加至招募列表尾部 |
| `events/TNW_CHA_events.txt:19`（`CHA_event.1` 选项 a） | `recruit_character = CHA_Gabriel_Lisette` | `history/countries/CHA - Chad.txt:91` | history 已有同条招募（1939.1.1 块内），删除事件内重复行 |
| `events/TNW_KNR_events.txt:28`（`TNW_KNR.1` 选项 c） | `KNR = { recruit_character = KOR_Ji_Cheong_Cheon }` | `history/countries/KNR - North Korea.txt`（`KNR_Baek_Sun_Yup` 之后） | 移入 KNR 历史文件招募列表；KOR 历史文件第 14 行原本已有同一角色 |

保留未动的配套效果：
- `common/national_focus/TNW_JAP_FocusTree.txt`：美式军事指导国策的 `add_unit_leader_role = { character = JAP_Jack_Shirai ... }` 及全部 16 条 `add_unit_leader_role` 职位授予；
- `events/TNW_CHA_events.txt`：`set_country_leader = CHA_Gabriel_Lisette` 及其政体/旗帜/新闻效果；
- `events/TNW_KNR_events.txt`：`set_country_leader = KOR_Ji_Cheong_Cheon` 及其政体/旗帜效果。

`JAP - Japan.txt` 首条 `recruit_character = CHI_Zhu_De` 位置未变，开局领袖结算顺序不受影响；两条新增行插在招募列表尾部。

## 2. 口径纠偏与遗留提示

R171 报告里"国策获取 17 张"的表述不严谨：其中 2 张（木元伝一、有吉浩二）当时是国策内 `recruit_character`，现已归口 history；其余 15 张是国策 `add_unit_leader_role` 授予将领职位，角色卡本身**并未在 `history/countries/JAP - Japan.txt` 中招募**。

当前 JAP 角色覆盖：108 张角色卡，history 招募 24 张（`JAP_` 前缀 24 + 外标签 `CHI_` 2，共 26 行）；16 条国策职位授予涉及 16 人，其中 15 人不在 history 招募列表；余下 69 张为无获取路径的空壳卡。本轮按"只有招募动作本身"的要求未补写新的招募行，如需把这 15 人也纳入开局招募，可另行处理。

## 3. 双写与校验

仓库 `Across-Limbo` 与游戏模组 `AL_HBS` 全部 7 个改动文件字节一致；history 文件保持单 BOM + 纯 CRLF，common/events 保持无 BOM + 纯 CRLF，括号配平。

- `scripts/_r172_verify.py`：**70 PASS / 0 FAIL**（全模组 history 之外零 `recruit_character`、4 条目标招募行、其他效果保留、开局首招募不变、编码与双写）
- `scripts/_r171_verify.py`：**175 PASS / 0 FAIL**（同步修正后回归）

同步修正：`scripts/_r171_apply.py`、`scripts/_r171_verify.py`；新增：`scripts/_r172_recruit_to_history.py`、`scripts/_r172_verify.py`。
