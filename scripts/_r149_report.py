# -*- coding: utf-8 -*-
"""生成 R149 执行报告。"""
from pathlib import Path
import re

ROOT = Path(r"C:\Users\edwar\Documents\GitHub\Across-Limbo")
sh = (ROOT / "common/national_focus/TNW_SWI_shared_focus.txt").read_text(encoding="utf-8-sig").replace("\r\n", "\n")
fra = (ROOT / "common/national_focus/TNW_FRA_FocusTree.txt").read_text(encoding="utf-8-sig").replace("\r\n", "\n")
eng = (ROOT / "common/national_focus/TNW_ENG_FocusTree.txt").read_text(encoding="utf-8-sig").replace("\r\n", "\n")
usa = (ROOT / "common/national_focus/TNW_USA_FocusTree.txt").read_text(encoding="utf-8-sig").replace("\r\n", "\n")

shared = {}
for m in re.finditer(r"### ([^\n]+)\nshared_focus = \{\n([\s\S]*?)\n\}", sh):
    b = m.group(2)
    fid = re.search(r"^\tid = (\S+)$", b, re.M).group(1)
    pres = re.findall(r"^\tprerequisite = \{ focus = (\S+) \}$", b, re.M)
    shared[fid] = (m.group(1), pres)
assert len(shared) == 31

# 法国树中 y>=13 的普通 focus（含核能与左半 20 个）
fr_only = []
for m in re.finditer(r"### ([^\n]+)\n\tfocus = \{\n([\s\S]*?)\n\t\}", fra):
    b = m.group(2)
    y = int(re.search(r"^\t\ty = (-?\d+)$", b, re.M).group(1))
    if y >= 13:
        fr_only.append((m.group(1), re.search(r"^\t\tid = (\S+)$", b, re.M).group(1)))
# 左半 20 个为 drawio 中「马克思的法兰西化身」可达集合，按名称表过滤
left_names = set("马克思的法兰西化身 国际政党的构思 保卫社会主义世界 收集友党意见 谴责媾和思想 党的中心地位 为社会主义团结做表率 确立支部建立原则 调和民族党之间的分歧 建立拉法格学院 合并国际列宁学校和索邦大学 共产国际的诞生 正式化苏维埃俄国流亡政府 成立西语美洲总支部 成立拉丁美洲总支部 强化社会主义反殖民委员会 为法伦斯泰尔注资 非洲民主联盟 日本支部的统一问题 推动欧洲的跨国党建".split())
left = [(n, i) for n, i in fr_only if n in left_names]
assert len(left) == 20

lines = []
lines.append("# R149 共享国策 SWI_ 前缀统一、本地化迁出与分区复核 · 执行报告\n")
lines.append("## 0. 对三条质疑的核对结论\n")
lines.append("1. **英美树没有装「马克思的法兰西化身」那条线**：ENG / USA 各 31 行 `shared_focus = SWI_*`，全部来自 drawio「英特纳雄耐尔 → 铁幕时代的革命斗争」右半；「马克思的法兰西化身」及其 19 个下级共 20 个节点只在 FRA 树中以普通 `focus` 存在，一个都没进 ENG/USA。此前观感误导的根因是 31 个共享 ID 沿用了 `FRA_` 前缀（见第 3 条）。\n")
lines.append("2. **已用 HOI4 原生共享国策 `shared_focus`**：顶层 `shared_focus = { id = SWI_* ... }` 定义一次，FRA / ENG / USA 三棵树内各写 `shared_focus = SWI_*` 挂载（原版 `baltic_shared.txt`、`toa_shared_military_branch.txt` 的 `SMB_army` 实证写法）。未用 `joint_focus`，因为它是「任一国完成即全体同步」，不适用于三国并行推进不同国策。\n")
lines.append("3. **共享前置 ID 确为 FRA_ 且不合理，已全部改正**：31 个共享定义的 `id` / `prerequisite` / `mutually_exclusive`、三树挂载行、法国左半跨区前置，以及 62 条本地化键，全部由 `FRA_*` 统一改为 `SWI_*`。\n")
lines.append("\n## 1. 改动文件（仓库与 `AL_HBS` 双写字节一致）\n")
lines.append("| 文件 | 改动 |\n|---|---|\n")
lines.append("| `common/national_focus/TNW_SWI_shared_focus.txt` | 31 个顶层 `shared_focus` 的 id / 前置 / 互斥全部 `FRA_` → `SWI_`，头注释更新 |\n")
lines.append("| `common/national_focus/TNW_FRA_FocusTree.txt` | 31 行挂载改 `SWI_*`；法国左半 `FRA_marxist_incarnation_in_france` 跨区前置改为 `SWI_internationale`；192 个法国专属普通 `focus` 原样 |\n")
lines.append("| `common/national_focus/TNW_ENG_FocusTree.txt` / `TNW_USA_FocusTree.txt` | 31 行挂载改 `SWI_*`，其余仍空白 |\n")
lines.append("| `localisation/simp_chinese/TNW_SWI_shared_focus_l_simp_chinese.yml`（新建） | 62 行共享国策本地化（31 组 `:0` 名称 + `_desc:0 \"\"`），单 BOM + 纯 CRLF |\n")
lines.append("| `localisation/simp_chinese/TNW_FRA_l_simp_chinese.yml` | 迁出上述 62 行，只保留法国专属国策本地化 |\n")
lines.append("\n## 2. 分区核对：法国专属左半 20 个（仅 FRA 树普通 focus）\n\n")
lines.append("| 中文名 | id |\n|---|---|\n")
for n, i in sorted(left, key=lambda x: (x[1])):
    lines.append(f"| {n} | {i} |\n")
lines.append("\n## 3. 英法美共享右半 31 个（`SWI_*`，三树各挂一行）\n\n")
lines.append("| 中文名 | 新 ID | 旧 ID | 前置 |\n|---|---|---|---|\n")
for fid, (name, pres) in sorted(shared.items(), key=lambda kv: (kv[1][0], kv[0])):
    old = "FRA_" + fid[4:]
    lines.append(f"| {name} | {fid} | {old} | {', '.join(pres) if pres else '-'} |\n")
lines.append("\n## 4. 校验与编码\n\n")
lines.append("- `scripts/_r147_verify.py`：**31 PASS / 0 FAIL**（合并本地化后 223 焦点、坐标/前置图与 drawio 1:1、旧效果逐行保留、新焦点零效果）。\n")
lines.append("- `scripts/_r148_verify.py`：**48 PASS / 0 FAIL**（31 顶层共享定义、三树挂载集合一致且全为 `SWI_`、无 `FRA_` 共享残留、前置/互斥闭合、本地化覆盖、零效果、图标全注册、编码与双写）。\n")
lines.append("- `common/**` 无 BOM + 纯 CRLF，`localisation/**` 单 BOM + 纯 CRLF；无备份、未改 `descriptor.mod`、未 commit。\n")

out = ROOT / "dev_file/R149_共享国策SWI前缀统一与分区复核_执行报告.md"
out.write_bytes("".join(lines).replace("\n", "\r\n").encode("utf-8"))
print("wrote", out, "shared", len(shared), "left", len(left))
