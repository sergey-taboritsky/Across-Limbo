from pathlib import Path
import xml.etree.ElementTree as ET
import re

ROOT = Path(r"C:\Users\edwar\Documents\GitHub\Across-Limbo")
AL = Path(r"C:\Users\edwar\Documents\Paradox Interactive\Hearts of Iron IV\mod\AL_HBS")
DRAWIO = Path(r"C:\Users\edwar\Downloads\AL法国.drawio")
FRA = ROOT / "common/national_focus/TNW_FRA_FocusTree.txt"
LOC = ROOT / "localisation/simp_chinese/TNW_FRA_l_simp_chinese.yml"
GFX = ROOT / "interface/picture_gfx/TNW_goals.gfx"

# 7 处改名：旧本地化名称 -> drawio 新名称（沿用原 focus id 与全部效果）
RENAME = {
    "社会主义的国际前哨": "社会主义国际前哨",
    "追杀前政权余部": "追杀反动前政权余部",
    "党际关系配合外交战略": "巩固各成员的党际关系",
    "支持社会主义工人国际的主观能动性": "支持各成员的主观能动性",
    "加深与美利坚和巴西的情报合作": "加深与巴西的情报合作",
    "东南亚仲裁行动": "支援东南亚成员",
    "扩张全欧驻军": "促进欧洲各党的活跃",
}

# 46 个新国策：drawio 名称 -> (focus id, 已注册图标)
NEW = {
    # 法国外交拓展：指导红色西非（9）
    "指导红色西非": ("FRA_guide_red_west_africa", "GFX_goal_generic_spreading_the_revolution"),
    "法语非洲的统一方案": ("FRA_unify_french_africa_plan", "GFX_goal_generic_union_agreement"),
    "直插敌后": ("FRA_strike_behind_enemy_lines", "GFX_goal_generic_anti_insurgency"),
    "统一马里和塞内加尔": ("FRA_unify_mali_and_senegal", "GFX_goal_generic_federalist_conference"),
    "几内亚和苏丹基建方案": ("FRA_guinea_sudan_infrastructure", "GFX_goal_generic_socialist_infrastructure"),
    "支援加纳人民阵线": ("FRA_support_ghana_popular_front", "GFX_goal_generic_solidarity"),
    "扩展联邦": ("FRA_expand_federation", "GFX_goal_generic_federalist_conference"),
    "包围伪第三共和国流亡政府": ("FRA_encircle_puppet_third_republic_exile", "GFX_goal_generic_conspiracy"),
    "全非洲人民的联合斗争": ("FRA_all_african_peoples_struggle", "GFX_goal_generic_goal_communist_world_revolution"),
    # 法国外交拓展：承担中欧的革命责任（15）
    "承担中欧的革命责任": ("FRA_bear_central_europe_revolutionary_duty", "GFX_goal_generic_spreading_the_revolution"),
    "延续与挪威工党的友谊": ("FRA_continue_norwegian_labour_friendship", "GFX_goal_generic_foreign_diplomacy"),
    "支持挪威共产党": ("FRA_support_norwegian_communist_party", "GFX_goal_generic_solidarity"),
    "激进化奥地利的社会民主政府": ("FRA_radicalize_austrian_social_democracy", "GFX_goal_generic_ideology_radical_socialist"),
    "为泛德意志左翼争取席位": ("FRA_seat_for_pan_german_left", "GFX_goal_generic_GBR_labour_party"),
    "缓和与瑞典的关系": ("FRA_ease_swedish_relations", "GFX_goal_generic_champagne_diplomacy"),
    "增加易北河驻军": ("FRA_increase_elbe_garrison", "GFX_goal_generic_army_soldier_2"),
    "德奥合并": ("FRA_anchluss", "GFX_goal_generic_flag_austria"),
    "支持芬兰自由化": ("FRA_support_finnish_liberalization", "GFX_goal_generic_democratic_socialism"),
    "稳定捷克的中立地位": ("FRA_stabilize_czech_neutrality", "GFX_goal_generic_new_treaty"),
    "支持成立北欧理事会": ("FRA_support_nordic_council", "GFX_goal_generic_federalist_conference"),
    "将触角伸向易北河对岸": ("FRA_reach_across_elbe", "GFX_goal_generic_army_cooperation"),
    "支援意大利的巴尔干战略": ("FRA_support_italian_balkan_strategy", "GFX_goal_generic_army_cooperation"),
    "支持旧社会民主党的左翼少数派": ("FRA_support_old_sdp_left_minority", "GFX_goal_generic_ideology_social_democrat"),
    "资助地下工人组织": ("FRA_fund_underground_worker_orgs", "GFX_goal_generic_conspiracy"),
    # 第三国际联合国策：开头 + 右半（英法美共享预留，22 个中 2 个新节点，其余为旧节点改名/迁移）
    "英特纳雄耐尔": ("FRA_internationale", "GFX_goal_generic_goal_communist_world_revolution"),
    "铁幕时代的革命斗争": ("FRA_revolutionary_struggle_iron_curtain_era", "GFX_goal_generic_revolution"),
    # 第三国际联合国策：左半（法国专属，20 个新节点）
    "马克思的法兰西化身": ("FRA_marxist_incarnation_in_france", "GFX_goal_generic_Communist_Discourse"),
    "国际政党的构思": ("FRA_concept_of_international_party", "GFX_goal_generic_party_bottle"),
    "保卫社会主义世界": ("FRA_defend_socialist_world", "GFX_goal_generic_socialist_army"),
    "收集友党意见": ("FRA_gather_fraternal_party_views", "GFX_goal_generic_speech"),
    "谴责媾和思想": ("FRA_condemn_reconciliationism", "GFX_goal_generic_treaty_fails"),
    "党的中心地位": ("FRA_central_role_of_the_party", "GFX_goal_generic_revolutionary_government"),
    "为社会主义团结做表率": ("FRA_set_example_of_socialist_unity", "GFX_goal_generic_solidarity"),
    "确立支部建立原则": ("FRA_establish_branch_principles", "GFX_goal_generic_Socialist_Law"),
    "调和民族党之间的分歧": ("FRA_mediate_national_party_disputes", "GFX_goal_generic_union_agreement"),
    "建立拉法格学院": ("FRA_establish_lafargue_academy", "GFX_goal_generic_military_academy"),
    "合并国际列宁学校和索邦大学": ("FRA_merge_lenin_school_sorbonne", "GFX_goal_generic_double_research"),
    "共产国际的诞生": ("FRA_birth_of_comintern", "GFX_goal_generic_goal_communist_world_revolution"),
    "正式化苏维埃俄国流亡政府": ("FRA_formalize_soviet_russian_exile_gov", "GFX_goal_generic_flag_russia"),
    "成立西语美洲总支部": ("FRA_spanish_american_branch", "GFX_goal_generic_flag_centroamerica"),
    "成立拉丁美洲总支部": ("FRA_latin_american_branch", "GFX_goal_generic_flag_brazil"),
    "强化社会主义反殖民委员会": ("FRA_strengthen_socialist_anti_colonial_committee", "GFX_goal_generic_bulwark_against_colonialism"),
    "为法伦斯泰尔注资": ("FRA_fund_phalanstery_international", "GFX_goal_generic_banking_legislation"),
    "非洲民主联盟": ("FRA_african_democratic_union", "GFX_goal_generic_solidarity"),
    "日本支部的统一问题": ("FRA_japanese_branch_unification", "GFX_goal_generic_flag_japan"),
    "推动欧洲的跨国党建": ("FRA_promote_transnational_party_building", "GFX_goal_generic_foreign_diplomacy"),
}

def clean(v):
    v = (v or "").replace("<br>", "").replace("\n", " ")
    return re.sub(r"<[^>]+>", "", v).strip()

def crlf(s):
    return s.replace("\r\n", "\n").replace("\n", "\r\n")

# 1. 解析 drawio
mg = ET.parse(DRAWIO).getroot().find("diagram/mxGraphModel/root")
cells = mg.findall("mxCell")
by_id = {c.get("id"): c for c in cells}
draw = {}
for c in cells:
    if c.get("vertex") == "1":
        g = c.find("mxGeometry")
        x = int(float(g.get("x", 0)) / 120)
        y = int(float(g.get("y", 0)) / 100)
        name = clean(c.get("value"))
        assert name not in draw, f"duplicate vertex name {name}"
        draw[name] = (x, y)
draw_edges = []
for c in cells:
    if c.get("edge") == "1":
        s, t = by_id[c.get("source")], by_id[c.get("target")]
        draw_edges.append((clean(s.get("value")), clean(t.get("value"))))
assert len(draw) == 223 and len(draw_edges) == 301
assert all(s in draw and t in draw for s, t in draw_edges)

# 2. 解析现有 focus 文件（保留效果）
old_txt = crlf(FRA.read_text(encoding="utf-8")).replace("\r\n", "\n")
blocks = []
for m in re.finditer(r"### ([^\n]+)\n\tfocus = \{\n([\s\S]*?)\n\t\}", old_txt):
    name, body = m.group(1).strip(), m.group(2)
    lines = body.split("\n")
    fid = re.search(r"^\t\tid = (\S+)$", body, re.M).group(1)
    icon = re.search(r"^\t\ticon = (\S+)$", body, re.M).group(1)
    cost = re.search(r"^\t\tcost = (\S+)$", body, re.M).group(1)
    # 按花括号深度提取除 id/icon/cost/x/y/prerequisite 之外的完整字段块（含多行 completion_reward / available / mutually_exclusive）
    keep = []
    i = 0
    while i < len(lines):
        ln = lines[i]
        fm = re.match(r"^\t\t([A-Za-z0-9_]+)\s*=", ln)
        if not fm:
            i += 1
            continue
        depth = ln.count("{") - ln.count("}")
        chunk = [ln]
        while depth > 0:
            i += 1
            chunk.append(lines[i])
            depth += lines[i].count("{") - lines[i].count("}")
        if fm.group(1) not in ("id", "icon", "cost", "x", "y", "prerequisite"):
            keep.append("\n".join(chunk))
        i += 1
    blocks.append(dict(name=name, id=fid, icon=icon, cost=cost, keep=keep))
assert len(blocks) == 177
name_to_id = {b["name"]: b["id"] for b in blocks}
for old_name, new_name in RENAME.items():
    assert old_name in name_to_id and new_name in draw
    name_to_id[new_name] = name_to_id.pop(old_name)
assert set(NEW).isdisjoint(name_to_id)
name_to_id.update({k: v[0] for k, v in NEW.items()})
assert set(name_to_id) == set(draw), (set(draw) - set(name_to_id), set(name_to_id) - set(draw))
assert len(set(name_to_id.values())) == 223
by_id_focus = {b["id"]: b for b in blocks}

# 3. 校验图标注册
reg = set(re.findall(r'name\s*=\s*"(GFX_goal_[^"]+)"', GFX.read_text(encoding="utf-8", errors="ignore")))
assert all(icon in reg for _, icon in NEW.values()), set(icon for _, icon in NEW.values()) - reg

# 4. 生成新焦点文件
header = """# FRA 法兰西公社联邦国策全图（由 AL法国.drawio 1:1 转写）
# R100 生成，R102/R105/R112 迭代；R147 全量装填最终版 drawio：223 focus / 301 prerequisite
# 其中 177 个既有国策保留原 id / cost / icon / completion_reward，同步 drawio 坐标与前置；
# 46 个新国策仅含 id / cost / icon / prerequisite / x / y，不安排任何效果。
# 最下方第三国际联合国策：开头「英特纳雄耐尔」与右半「铁幕时代的革命斗争」分支为英法美共享预留，
# 左半「马克思的法兰西化身」分支为法国专属；待 ENG/USA 树完成后再挂 shared_focus。
# 横向 120=1、纵向 100=1。
focus_tree = {
	continuous_focus_position = { x = 100 y = 2000 }
	id = FRA_initial
	country = {
		factor = 0
		modifier = {
			add = 10
			tag = FRA
		}
	}
	default = yes
"""
pres_by_id = {fid: [] for fid in name_to_id.values()}
for s, t in draw_edges:
    pres_by_id[name_to_id[t]].append(name_to_id[s])

ordered = sorted(draw.items(), key=lambda kv: (kv[1][1], kv[1][0]))
out = [header]
for name, (x, y) in ordered:
    fid = name_to_id[name]
    is_new = name in NEW
    b = by_id_focus.get(fid) if not is_new else None
    icon = NEW[name][1] if is_new else by_id_focus[fid]["icon"]
    cost = "2" if is_new else by_id_focus[fid]["cost"]
    out.append(f"\t### {name}\n")
    out.append("\tfocus = {\n")
    out.append(f"\t\tid = {fid}\n")
    out.append(f"\t\tcost = {cost}\n")
    out.append(f"\t\ticon = {icon}\n")
    if not is_new:
        keep = by_id_focus[fid]["keep"]
        if keep:
            out.append("\n".join(keep) + "\n")
    for p in pres_by_id[fid]:
        out.append(f"\t\tprerequisite = {{ focus = {p} }}\n")
    out.append(f"\t\tx = {x}\n")
    out.append(f"\t\ty = {y}\n")
    out.append("\t}\n")
out.append("}\n")
new_focus_txt = crlf("".join(out))

# 5. 本地化：改名同步 + 新增条目
loc_raw = LOC.read_bytes()
assert loc_raw[:3] == b"\xef\xbb\xbf"
loc_txt = crlf(loc_raw.decode("utf-8-sig")).replace("\r\n", "\n")
loc_lines = loc_txt.split("\n")
# 按 key 建立行索引
idx = {}
for i, ln in enumerate(loc_lines):
    m = re.match(r"^ (FRA_[A-Za-z0-9_]+):0 \"", ln)
    if m:
        idx[m.group(1)] = i
for old_name, new_name in RENAME.items():
    fid = name_to_id[new_name]
    assert fid in idx, f"missing loc key {fid}"
    loc_lines[idx[fid]] = f' {fid}:0 "{new_name}"'
add = []
for name in sorted(NEW, key=lambda n: (draw[n][1], draw[n][0])):
    fid, _ = NEW[name]
    assert fid not in idx, f"loc key collision {fid}"
    add.append(f' {fid}:0 "{name}"')
    add.append(f' {fid}_desc:0 ""')
loc_txt = "\n".join(loc_lines) + "\n" + "\n".join(add) + "\n"
new_loc_bytes = b"\xef\xbb\xbf" + crlf(loc_txt).encode("utf-8")

# 6. 双写
for base in (ROOT, AL):
    (base / "common/national_focus/TNW_FRA_FocusTree.txt").write_bytes(new_focus_txt.encode("utf-8"))
    (base / "localisation/simp_chinese/TNW_FRA_l_simp_chinese.yml").write_bytes(new_loc_bytes)

# 7. 自检
check_txt = new_focus_txt.replace("\r\n", "\n")
assert check_txt.count("\n\tfocus = {\n") == 223
assert check_txt.count("\t\tprerequisite = { focus = ") == 301
assert check_txt.count("\t\tcompletion_reward = {") == 91
new_ids = {v[0] for v in NEW.values()}
for m in re.finditer(r"\tfocus = \{\n([\s\S]*?)\n\t\}", check_txt):
    body = m.group(1)
    fid = re.search(r"^\t\tid = (\S+)", body, re.M).group(1)
    if fid in new_ids:
        for bad in ("completion_reward", "available", "allow_branch", "custom_effect_tooltip"):
            assert bad not in body, f"new focus {fid} has {bad}"
assert new_focus_txt.count("\r\n") > 0 and new_focus_txt.replace("\r\n", "").count("\n") == 0
assert new_loc_bytes[:3] == b"\xef\xbb\xbf" and new_loc_bytes.replace(b"\r\n", b"").count(b"\n") == 0
print("OK: 223 focus / 301 prerequisite / 91 rewards preserved / 46 new / 7 renamed")
print("new loc lines", len(add))
