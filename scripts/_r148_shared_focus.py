from pathlib import Path
import re

ROOT = Path(r"C:\Users\edwar\Documents\GitHub\Across-Limbo")
AL = Path(r"C:\Users\edwar\Documents\Paradox Interactive\Hearts of Iron IV\mod\AL_HBS")
FRA = ROOT / "common/national_focus/TNW_FRA_FocusTree.txt"
SHARED = ROOT / "common/national_focus/TNW_SWI_shared_focus.txt"
ENG = ROOT / "common/national_focus/TNW_ENG_FocusTree.txt"
USA = ROOT / "common/national_focus/TNW_USA_FocusTree.txt"

# R147 报告中「开头 + 右半 = 英法美共享预留（31 个）」
SHARED_NAMES = {
    "英特纳雄耐尔", "铁幕时代的革命斗争",
    "围剿亚非拉的斯沃博达分子", "社会主义国际前哨", "支援东南亚成员",
    "促进欧洲各党的活跃", "打造地区革命辐射中心", "达喀尔战略",
    "堪培拉战略", "科尼亚战略", "里约战略", "关注叙利亚与伊拉克的新变化",
    "巩固的黎波里革命副中心", "追杀反动前政权余部", "针对帝国殖民地残余",
    "针对独立反社会主义政权", "巩固各成员的党际关系", "支持各成员的主观能动性",
    "构建西非包围网", "从世界边缘到革命中心", "制裁普拉塔河同盟",
    "反对东南亚的新兴反动民族主义", "以弱胜强的博弈", "动摇中非各政权",
    "支持马菲澳的群岛包围网", "插手缅甸与柬埔寨事物", "处理乌拉圭分裂",
    "多米诺效应", "接纳美洲流亡者", "加深与巴西的情报合作", "截断安第斯山战略",
}

def crlf(s):
    return s.replace("\r\n", "\n").replace("\n", "\r\n")

txt = crlf(FRA.read_text(encoding="utf-8")).replace("\r\n", "\n")
m_head = re.match(r"([\s\S]*?\tdefault = yes\n)", txt)
assert m_head, "missing focus_tree header"
head = m_head.group(1)
body = txt[m_head.end():]
assert body.endswith("}\n")
body = body[:-2]

# 解析所有 focus 块
pat = re.compile(r"\t### ([^\n]+)\n\tfocus = \{\n([\s\S]*?)\n\t\}")
blocks = []
for m in pat.finditer(body):
    name, b = m.group(1).strip(), m.group(2)
    fid = re.search(r"^\t\tid = (\S+)$", b, re.M).group(1)
    icon = re.search(r"^\t\ticon = (\S+)$", b, re.M).group(1)
    cost = re.search(r"^\t\tcost = (\S+)$", b, re.M).group(1)
    x = int(re.search(r"^\t\tx = (-?\d+)$", b, re.M).group(1))
    y = int(re.search(r"^\t\ty = (-?\d+)$", b, re.M).group(1))
    pres = re.findall(r"^\t\tprerequisite = \{ focus = (\S+) \}$", b, re.M)
    keep = [ln for ln in b.split("\n") if not re.match(r"^\t\t(id|icon|cost|x|y|prerequisite)\s*=", ln)]
    mex = re.findall(r"mutually_exclusive = \{([^}]*)\}", b, re.S)
    mex_ids = [x for grp in mex for x in re.findall(r"focus = (\S+)", grp)]
    blocks.append(dict(name=name, id=fid, icon=icon, cost=cost, x=x, y=y, pres=pres,
                       keep="\n".join(ln.replace("\t\t", "\t", 1) for ln in keep),
                       mex=mex_ids, raw=m.group(0)))
assert len(blocks) == 223
shared_blocks = [b for b in blocks if b["name"] in SHARED_NAMES]
assert len(shared_blocks) == 31
for b in shared_blocks:
    assert all(re.match(r"^\t+(mutually_exclusive = \{|\t*focus = [A-Za-z0-9_]+|\})", ln) for ln in b["keep"].split("\n") if ln), f"unexpected line in {b['name']}: {b['keep']}"
shared_ids = {b["id"] for b in shared_blocks}
assert all(p in shared_ids for b in shared_blocks for p in b["pres"]), "shared prerequisite outside shared set"
assert all(p in shared_ids for b in shared_blocks for p in b["mex"]), "shared mutually_exclusive outside shared set"
ordered = sorted(shared_blocks, key=lambda b: (b["y"], b["x"]))

# 1. 顶层共享定义文件
sh = ["# 第三国际联合国策 · 英法美共享焦点定义（AL法国.drawio 最下方右半 + 开头）\n",
      "# R148 生成：31 个 shared_focus，全部零效果；FRA / ENG / USA 三棵树各自挂载。\n",
      "# 坐标沿用 drawio；法国专属左半仍保留在 TNW_FRA_FocusTree.txt 的普通 focus 中。\n"]
for b in ordered:
    sh.append(f"### {b['name']}\n")
    sh.append("shared_focus = {\n")
    sh.append(f"\tid = {b['id']}\n")
    sh.append(f"\ticon = {b['icon']}\n")
    sh.append(f"\tcost = {b['cost']}\n")
    for p in b["pres"]:
        sh.append(f"\tprerequisite = {{ focus = {p} }}\n")
    if b["keep"]:
        sh.append(b["keep"] + "\n")
    sh.append(f"\tx = {b['x']}\n")
    sh.append(f"\ty = {b['y']}\n")
    sh.append("}\n")
shared_txt = crlf("".join(sh))

# 2. 法国树：移除 31 个普通 focus，改为挂载
mount = ["\t### ===== 第三国际联合国策：英法美共享（31 个，定义见 TNW_SWI_shared_focus.txt）=====\n"]
mount += [f"\tshared_focus = {b['id']}\n" for b in ordered]
mount.append("\n")
new_body = pat.sub(lambda m: "" if m.group(1).strip() in SHARED_NAMES else m.group(0), body)
new_body = re.sub(r"\n{3,}", "\n\n", new_body).lstrip("\n")
fra_header = head.replace(
    "# R100 生成，R102/R105/R112 迭代；R147 全量装填最终版 drawio：223 focus / 301 prerequisite",
    "# R100 生成，R102/R105/R112 迭代；R147 全量装填 drawio；R148 将第三国际右半 31 个升级为 shared_focus"
)
fra_txt = crlf(fra_header + "".join(mount) + new_body + "}\n")

# 3. ENG / USA 最小树：只挂 31 个共享焦点
def nation_tree(tag, rid):
    s = [f"# {tag} 国策树 · 第三国际联合国策（英法美共享预留）\n",
         "# R148 生成：仅挂载 TNW_SWI_shared_focus.txt 中的 31 个共享焦点，其余专属内容待补。\n",
         "focus_tree = {\n",
         f"\tid = {rid}\n",
         "\tcountry = {\n",
         "\t\tfactor = 0\n",
         "\t\tmodifier = {\n",
         "\t\t\tadd = 10\n",
         f"\t\t\ttag = {tag}\n",
         "\t\t}\n",
         "\t}\n",
         "\tdefault = yes\n",
         "\t### ===== 第三国际联合国策：英法美共享（31 个）=====\n"]
    s += [f"\tshared_focus = {b['id']}\n" for b in ordered]
    s.append("\tcontinuous_focus_position = { x = 100 y = 2000 }\n")
    s.append("}\n")
    return crlf("".join(s))

eng_txt = nation_tree("ENG", "ENG_initial")
usa_txt = nation_tree("USA", "USA_initial")

for base in (ROOT, AL):
    for rel, data in (
        ("common/national_focus/TNW_SWI_shared_focus.txt", shared_txt),
        ("common/national_focus/TNW_FRA_FocusTree.txt", fra_txt),
        ("common/national_focus/TNW_ENG_FocusTree.txt", eng_txt),
        ("common/national_focus/TNW_USA_FocusTree.txt", usa_txt),
    ):
        (base / rel).write_bytes(data.encode("utf-8"))

print("OK: 31 shared_focus defined; FRA 192 focus + 31 mounts; ENG/USA 31 mounts each")
