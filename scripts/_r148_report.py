from pathlib import Path
import re

ROOT = Path(r"C:\Users\edwar\Documents\GitHub\Across-Limbo")
sh = (ROOT / "common/national_focus/TNW_SWI_shared_focus.txt").read_text(encoding="utf-8").replace("\r\n", "\n")
rows = []
for m in re.finditer(r"### ([^\n]+)\nshared_focus = \{\n([\s\S]*?)\n\}", sh):
    b = m.group(2)
    fid = re.search(r"^\tid = (\S+)$", b, re.M).group(1)
    icon = re.search(r"^\ticon = (\S+)$", b, re.M).group(1)
    x = int(re.search(r"^\tx = (-?\d+)$", b, re.M).group(1))
    y = int(re.search(r"^\ty = (-?\d+)$", b, re.M).group(1))
    pres = re.findall(r"^\tprerequisite = \{ focus = (\S+) \}$", b, re.M)
    mex = [z for g in re.findall(r"mutually_exclusive = \{([^}]*)\}", b, re.S) for z in re.findall(r"focus = (\S+)", g)]
    rows.append((y, x, m.group(1), fid, icon, pres, mex))
rows.sort()

L = []
L.append("# R148 英美共享国策树建置与三树共享挂载 · 执行报告\n")
L.append("## 1. 目标与机制\n")
L.append("- 用户指令：为 ENG / USA 建好国策树，内容**只包括第三国际右半边的国策**，其余专属部分待后续补写。")
L.append("- 依据原版实证（`baltic_shared.txt`、`toa_shared_military_branch.txt`、`abdacom_shared_branch.txt`、`australia_taog.txt`）：HOI4 共享国策为「**顶层 `shared_focus = { id = ... }` 定义一次 + 各国 `focus_tree` 内 `shared_focus = <ID>` 挂载**」；每个挂载国各自付 cost、各自计时、各自完成，正好支持「英法美三国同时进行同一棵树的不同国策」。")
L.append("- 全部采用 `shared_focus`，未用 `joint_focus`（后者为任一国完成即全体同步，不适用于三国并行分工）。\n")

L.append("## 2. 文件落位\n")
L.append("| 文件 | 内容 |")
L.append("|---|---|")
L.append("| `common/national_focus/TNW_SWI_shared_focus.txt`（新建） | 31 个顶层 `shared_focus = {}` 定义，沿用 R147 的 `FRA_*` ID 以复用既有本地化键；全部零效果，含 `icon / cost = 2 / prerequisite / mutually_exclusive / x / y` |")
L.append("| `common/national_focus/TNW_FRA_FocusTree.txt` | 将第三国际右半 31 个普通 `focus = {}` 替换为 `shared_focus = <ID>` 挂载；其余 192 个国策（含法国专属左半 20 个）原地不动 |")
L.append("| `common/national_focus/TNW_ENG_FocusTree.txt`（新建） | `focus_tree = { id = ENG_initial, country.modifier.tag = ENG, default = yes }`，仅挂载 31 个共享焦点 |")
L.append("| `common/national_focus/TNW_USA_FocusTree.txt`（新建） | 同上，`id = USA_initial`、`tag = USA`，仅挂载 31 个共享焦点 |")
L.append("| `localisation/simp_chinese/TNW_FRA_l_simp_chinese.yml` | 31 个焦点名与 `_desc` 键已在 R147 写入，本地化键全局生效，本轮无需新增或迁移 |\n")

L.append("## 3. 共享焦点清单（31 个，按 drawio 坐标排序）\n")
L.append("| 中文名 | id | icon | x,y | 前置数 | 互斥 |")
L.append("|---|---|---|---|---|---|")
for y, x, name, fid, icon, pres, mex in rows:
    L.append(f"| {name} | {fid} | {icon} | {x},{y} | {len(pres)} | {', '.join(mex) if mex else '-'} |")
L.append("")
L.append("结构：`英特纳雄耐尔` 为唯一总根 → `铁幕时代的革命斗争` 与 `围剿亚非拉的斯沃博达分子` 两路展开，右半 30 个节点共 35 条前置连线、4 组互斥（8 条互斥引用）。其余 192 个法国国策与这 31 个共享焦点之间仅有 1 条跨区前置：法国专属左半的 `FRA_marxist_incarnation_in_france` 以前置引用 `FRA_internationale`。\n")

L.append("## 4. 效果与后续扩展\n")
L.append("- 31 个共享焦点**全部零效果**（R147 中本就全部无 `completion_reward`），因此升级为共享定义不会让 ENG/USA 意外执行法国专属奖励。")
L.append("- 坐标沿用 drawio 的 x=16..45、y=13..21，三国一致；ENG/USA 的 x<16 或 y<13 区域保持完全空白，供后续补写两国专属内容，不会与共享树重叠。")
L.append("- 后续要加入效果时，按 R142 结论在顶层 `shared_focus` 中写 `completion_reward`，跨国解锁只通过 `global.SWI_*` 状态桥传递（不能靠 `has_completed_focus` 跨国家传递）；共同里程碑可另建 `joint_focus` 并同样在三国树内挂载。")
L.append("- ID 命名沿用 R147 的 `FRA_*` 以便复用本地化；若日后要统一改 `SWI_` 前缀，只需同步重命名共享定义、三树挂载行、前置/互斥引用与本地化键。\n")

L.append("## 5. 校验与编码\n")
L.append("- 中途发现并修复 R147 遗留的多行 `prerequisite` 残余行（破坏花括号配平），改为按花括号深度提取完整字段块后，从 HEAD 基线重跑 R147→R148 全链路。")
L.append("- `scripts/_r147_verify.py`：**27 PASS / 0 FAIL**；`scripts/_r148_verify.py`：**36 PASS / 0 FAIL**（31 共享定义、三树挂载集合一致、223 合并焦点与 drawio 名称/坐标/前置图 1:1、无悬空前置、图标全注册、零效果、花括号配平、本地化覆盖）。")
L.append("- 4 份国策文件均无 BOM + 纯 CRLF，仓库与 `AL_HBS` 字节一致；未改 `descriptor.mod`，未留备份，未 commit。\n")

(ROOT / "dev_file/R148_英美共享国策树建置与共享挂载_执行报告.md").write_bytes(
    ("\n".join(L)).replace("\n", "\r\n").encode("utf-8")
)
print("report written", len(L), "lines")
