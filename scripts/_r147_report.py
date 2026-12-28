from pathlib import Path
import ast
import re

ROOT = Path(r"C:\Users\edwar\Documents\GitHub\Across-Limbo")
src = (ROOT / "scripts/_r147_install.py").read_text(encoding="utf-8")
m = re.search(r"NEW = (\{[\s\S]*?\n\})\n", src)
NEW = ast.literal_eval(m.group(1))
m2 = re.search(r"RENAME = (\{[\s\S]*?\n\})\n", src)
RENAME = ast.literal_eval(m2.group(1))

t = (ROOT / "common/national_focus/TNW_FRA_FocusTree.txt").read_text(encoding="utf-8").replace("\r\n", "\n")
pos = {}
for mm in re.finditer(r"### ([^\n]+)\n\tfocus = \{\n\t\tid = (\S+)[\s\S]*?\n\t\tx = (-?\d+)\n\t\ty = (-?\d+)\n\t\}", t):
    pos[mm.group(1)] = (mm.group(2), int(mm.group(3)), int(mm.group(4)))

# 连通性划分
import xml.etree.ElementTree as ET
mg = ET.parse(r"C:\Users\edwar\Downloads\AL法国.drawio").getroot().find("diagram/mxGraphModel/root")
cells = mg.findall("mxCell"); by = {c.get("id"): c for c in cells}
def cl(v): return re.sub(r"<[^>]+>", "", (v or "").replace("<br>", "").strip())
adj = {}
for c in cells:
    if c.get("edge") == "1":
        adj.setdefault(cl(by[c.get("source")].get("value")), []).append(cl(by[c.get("target")].get("value")))
def reach(s):
    out, stack = set(), [s]
    while stack:
        x = stack.pop()
        if x in out: continue
        out.add(x); stack += adj.get(x, [])
    return out
shared = reach("铁幕时代的革命斗争") | {"英特纳雄耐尔"}
excl = reach("马克思的法兰西化身")
diplo = reach("铁幕时代") - (shared | excl)

lines = []
lines.append("# R147 法国新国策与第三国际联合国策装填 · 执行报告\n")
lines.append("## 1. 数据来源与总体规模\n")
lines.append("- 输入：`C:/Users/edwar/Downloads/AL法国.drawio`（第 1 页，223 个国策节点 / 301 条前置连线）。")
lines.append("- 目标：`common/national_focus/TNW_FRA_FocusTree.txt`（单一 `focus_tree`、id = `FRA_initial`，`default = yes`，`continuous_focus_position = { x = 100 y = 2000 }`）。")
lines.append("- 结果：**223 focus / 301 prerequisite**，与 drawio 坐标、名称、前置图 1:1 一致；新增 46 个国策本地化（含 `_desc`）共 92 条键。\n")

lines.append("## 2. 三类改动\n")
lines.append("1. **46 个新国策**：仅 `id / cost = 2 / icon / prerequisite / x / y`，**未安排任何效果**（无 `completion_reward` / `available` / `allow_branch` / 自定义提示）。")
lines.append("2. **177 个既有国策保留**：id、cost、icon 与全部 `completion_reward`（91 处）逐行原样保留；同步 drawio 新坐标与前置连线。")
lines.append("3. **7 处名称微调（沿用原 id 与效果）**：\n")
lines.append("| 旧本地化名 | drawio 新名 | focus id |")
lines.append("|---|---|---|")
for old, new in RENAME.items():
    lines.append(f"| {old} | {new} | {pos[new][0]} |")
lines.append("")
lines.append("4. **22 个既有国策坐标迁移**：原第三国际分支整体从 y=7..13 下移至 y=15..21、x 左移 6~8，为新增的「指导红色西非 / 承担中欧的革命责任」两分支腾出空间。\n")

lines.append("## 3. 最下方第三国际联合国策分区（51 个节点）\n")
lines.append("- **开头 + 右半（英法美共享预留，31 个）**：`英特纳雄耐尔` 为总起点；`铁幕时代的革命斗争` 及右半共 30 个，涵盖围剿斯沃博达、社会主义国际前哨、四大战略（达喀尔/堪培拉/科尼亚/里约）、追杀反动前政权余部、党际关系、西非包围网、多米诺效应、接纳美洲流亡者、截断安第斯山战略等。")
lines.append("  - 其中本轮新增 2 个：`FRA_internationale`（英特纳雄耐尔）、`FRA_revolutionary_struggle_iron_curtain_era`（铁幕时代的革命斗争）；其余 29 个为原有国策迁移/改名。")
lines.append("  - 目前在法国树中均为普通 `focus`，**未挂 `shared_focus`**；待 ENG/USA 树建立后，再按 `shared_focus = { FRA = ... ENG = ... USA = ... }` 逐条挂载，跨国解锁沿用 `global.SWI_*` 状态桥。")
lines.append("- **左半（法国专属，20 个）**：从 `马克思的法兰西化身` 出发，包括国际政党的构思、保卫社会主义世界、拉法格学院、合并国际列宁学校和索邦大学、共产国际的诞生、正式化苏维埃俄国流亡政府、西语美洲/拉丁美洲总支部、反殖民委员会、为法伦斯泰尔注资、非洲民主联盟、日本支部的统一问题、推动欧洲的跨国党建等，全部为本轮新增。\n")
lines.append("### 英法美共享预留清单（31）\n")
lines.append("、".join(sorted(shared)) + "\n")
lines.append("### 法国专属清单（20）\n")
lines.append("、".join(sorted(excl)) + "\n")
lines.append("### 法国外交拓展线新增（24，从「铁幕时代」分出）\n")
lines.append("、".join(sorted(diplo - {"铁幕时代"})) + "\n")

lines.append("## 4. 46 个新国策 ID / 图标 / 坐标对照\n")
lines.append("| 中文名 | focus id | icon | x,y |")
lines.append("|---|---|---|---|")
for name, (fid, icon) in sorted(NEW.items(), key=lambda kv: (pos[kv[0]][1], pos[kv[0]][2])):
    lines.append(f"| {name} | {fid} | {icon} | {pos[name][1]},{pos[name][2]} |")
lines.append("")

lines.append("## 5. 校验与落位\n")
lines.append("- 独立校验 `scripts/_r147_verify.py`：**26 PASS / 0 FAIL**（223 focus、301 prerequisite、223 唯一名称、坐标/前置图与 drawio 完全一致、无悬空前置、779 张已注册图标全覆盖、177 旧国策正文效果逐行一致、46 新国策零效果、本地化键全覆盖且旧键无损）。")
lines.append("- 编码与双写：`common/national_focus/TNW_FRA_FocusTree.txt` 无 BOM + 纯 CRLF；`localisation/simp_chinese/TNW_FRA_l_simp_chinese.yml` 单 BOM + 纯 CRLF；仓库与 `AL_HBS` 字节一致。")
lines.append("- 未改 `descriptor.mod`，未留备份，未 commit。\n")

(ROOT / "dev_file/R147_法国新国策与第三国际联合国策装填_执行报告.md").write_bytes(
    ("\n".join(lines)).replace("\n", "\r\n").encode("utf-8")
)
print("report written", len(lines), "lines")
