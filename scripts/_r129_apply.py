# -*- coding: utf-8 -*-
"""
R129: 数值就近改整数 / 清理 custom_effect_tooltip 滥用 / 补国策desc+决议name
- 数值: R128 引入的 19 处 0.025 按变量组就近取 0.02 或 0.03 (6:6 国策增量), dummy 同步
- tooltip: 只保留国库资金/发展度变量的 custom_effect_tooltip, 建设/工厂类裸写
- 本地化: 177 focus 补 <id>_desc: "" 紧跟 name 下方; 13 决议补 name+desc; 删 10 个无效 tt
字节规约: common 无BOM+CRLF+tab; localisation 单BOM+CRLF+键前单空格; 仓库+AL_HBS 双写
"""
import os, re

REPO = r'C:/Users/edwar/Documents/GitHub/Across-Limbo'
ALHBS = r'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'

F_FOCUS = 'common/national_focus/TNW_FRA_FocusTree.txt'
F_IDEA  = 'common/ideas/TNW_FRA_ideas.txt'
F_DEC   = 'common/decisions/FRA_economic_decisions.txt'
F_LOC   = 'localisation/simp_chinese/TNW_FRA_l_simp_chinese.yml'


def read(p):
    b = open(p, 'rb').read()
    if b.startswith(b'\xef\xbb\xbf'):
        b = b[3:]
    return b.decode('utf-8').replace('\r\n', '\n')


def write_common(p, s):
    open(p, 'wb').write(s.replace('\n', '\r\n').encode('utf-8'))


def write_loc(p, s):
    open(p, 'wb').write(b'\xef\xbb\xbf' + s.replace('\n', '\r\n').encode('utf-8'))


def sub_assert(s, old, new, n, label):
    c = s.count(old)
    assert c == n, '%s: expect %d occurrences, got %d' % (label, n, c)
    return s.replace(old, new)


# ---------------- 1. FocusTree 数值 ----------------
focus = read(os.path.join(REPO, F_FOCUS))
# 按变量组分配 (6处0.02 / 6处0.03), 同组统一以保证 dummy 同步
focus = sub_assert(focus, 'var = FRA_planned_eff_gain_var value = 0.025',
                          'var = FRA_planned_eff_gain_var value = 0.02', 5, 'eff_gain 0.02')
focus = sub_assert(focus, 'var = FRA_planned_consumer_goods_var value = 0.025',
                          'var = FRA_planned_consumer_goods_var value = 0.02', 1, 'consumer 0.02')
focus = sub_assert(focus, 'var = FRA_planned_research_var value = 0.025',
                          'var = FRA_planned_research_var value = 0.03', 2, 'research 0.03')
focus = sub_assert(focus, 'var = FRA_planned_ind_cap_var value = 0.025',
                          'var = FRA_planned_ind_cap_var value = 0.03', 3, 'ind_cap 0.03')
focus = sub_assert(focus, 'var = FRA_planned_prod_speed_var value = 0.025',
                          'var = FRA_planned_prod_speed_var value = 0.03', 1, 'prod_speed 0.03')
assert '0.025' not in focus, 'focus 仍有 0.025 残留'

# ---------------- 2. ideas 数值 (dummy + 精神) ----------------
idea = read(os.path.join(REPO, F_IDEA))
pairs = [
    ('communist_drift = 0.025', 'communist_drift = 0.03', 1, '雪月遗产 drift'),
    ('industrial_capacity_factory = 0.025', 'industrial_capacity_factory = 0.03', 1, 'dummy_1 ind_cap'),
    ('production_speed_buildings_factor = 0.025', 'production_speed_buildings_factor = 0.03', 1, 'dummy_2 prod_speed'),
    ('research_speed_factor = 0.025', 'research_speed_factor = 0.03', 1, 'dummy_4 research'),
    ('consumer_goods_factor = 0.025', 'consumer_goods_factor = 0.02', 1, 'dummy_5 consumer'),
    ('production_factory_efficiency_gain_factor = 0.025', 'production_factory_efficiency_gain_factor = 0.02', 1, 'dummy_6 eff_gain'),
]
for a, b, n, label in pairs:
    idea = sub_assert(idea, a, b, n, label)
assert '0.025' not in idea, 'idea 仍有 0.025 残留'

# ---------------- 3. decisions: 数值 + tooltip 重写 ----------------
dec = read(os.path.join(REPO, F_DEC))
dec = sub_assert(dec, 'var = tax_from_company_rate value = -0.025',
                      'var = tax_from_company_rate value = -0.03', 1, 'tax rate')

# 3a. 四个地图外工厂决议: 删自定义tt + hidden_effect 裸写 (原生效果正常显示)
offsite = [
    ('FRA_fyp_build_arms',    '-15', 'arms_factory',      'arms'),
    ('FRA_fyp_build_civil',   '-15', 'industrial_complex','civil'),
    ('FRA_fyp_build_dockyard','-15', 'dockyard',          'dockyard'),
    ('FRA_fyp_build_infra',   '-10', 'infrastructure',    'infra'),
]
for did, pp, btype, tag in offsite:
    old = ('\t\tcomplete_effect = {\n'
           '\t\t\tcustom_effect_tooltip = %s_tt\n'
           '\t\t\thidden_effect = {\n'
           '\t\t\t\tadd_political_power = %s\n'
           '\t\t\t\tadd_offsite_building = { type = %s level = 1 }\n'
           '\t\t\t}\n'
           '\t\t}') % (did, pp, btype)
    new = ('\t\tcomplete_effect = {\n'
           '\t\t\tadd_political_power = %s\n'
           '\t\t\tadd_offsite_building = { type = %s level = 1 }\n'
           '\t\t}') % (pp, btype)
    dec = sub_assert(dec, old, new, 1, 'offsite ' + tag)

# 3b. 三个发展度变量决议: 政治点裸写, 变量保留 custom tt (发展度变量驱动系统)
devs = [
    ('FRA_fyp_invest', 'investment_willingness', '0.05'),
    ('FRA_fyp_savings', 'willingness_to_save',   '0.05'),
    ('FRA_fyp_tax',     'tax_from_company_rate', '-0.03'),
]
for did, var, val in devs:
    old = ('\t\tcomplete_effect = {\n'
           '\t\t\tcustom_effect_tooltip = %s_tt\n'
           '\t\t\thidden_effect = {\n'
           '\t\t\t\tadd_to_variable = { var = %s value = %s }\n'
           '\t\t\t\tadd_political_power = -10\n'
           '\t\t\t}\n'
           '\t\t}') % (did, var, val)
    new = ('\t\tcomplete_effect = {\n'
           '\t\t\tadd_political_power = -10\n'
           '\t\t\tcustom_effect_tooltip = %s_tt\n'
           '\t\t\thidden_effect = {\n'
           '\t\t\t\tadd_to_variable = { var = %s value = %s }\n'
           '\t\t\t}\n'
           '\t\t}') % (did, var, val)
    dec = sub_assert(dec, old, new, 1, 'dev ' + did)

# 3c. 六个地块建设决议: 删自定义地理描述tt, 建造裸写(原生显示), 国库变量保留 capital_cost tt
#    用块解析: 分离 complete_effect 内 hidden_effect 中的行
lines = dec.split('\n')
out = []
i = 0
fixed = 0
while i < len(lines):
    ln = lines[i]
    m = re.match(r'^\t(FRA_fyp_\w+) = \{$', ln)
    if not m or m.group(1) in ('FRA_fyp_build_arms','FRA_fyp_build_civil','FRA_fyp_build_dockyard',
                               'FRA_fyp_build_infra','FRA_fyp_invest','FRA_fyp_savings','FRA_fyp_tax'):
        out.append(ln); i += 1; continue
    did = m.group(1)
    # 找到该决议的 complete_effect 块
    j = i + 1
    while j < len(lines) and lines[j].strip() != 'complete_effect = {':
        out.append(lines[j]); j += 1
    if j >= len(lines):
        out.append(ln); i += 1; continue
    out.append(lines[j]); j += 1  # complete_effect = {
    # 读取块内所有行直到匹配的 '		}' (complete_effect 结束)
    body = []
    depth = 1
    while j < len(lines) and depth > 0:
        cur = lines[j]
        if cur.strip() == '}' and cur.startswith('\t\t') and not cur.startswith('\t\t\t'):
            depth -= 1
            if depth == 0:
                break
        # 统计花括号深度(粗粒度, 仅跟踪 hidden_effect/random_owned_state)
        body.append(cur); j += 1
    # 解析 body
    cap_tt = None
    pol_line = None
    var_line = None
    rnd_blocks = []   # list of list[str]
    k = 0
    while k < len(body):
        cur = body[k]
        st = cur.strip()
        if st.startswith('custom_effect_tooltip = FRA_capital_cost_'):
            cap_tt = st.split('= ', 1)[1]
        elif st.startswith('custom_effect_tooltip = '):
            pass  # 删除地块自定义描述 tt
        elif st.startswith('hidden_effect = {'):
            pass
        elif st.startswith('add_political_power'):
            pol_line = cur.replace('\t\t\t\t', '\t\t\t')
        elif st.startswith('add_to_variable'):
            var_line = cur.replace('\t\t\t\t', '\t\t\t')
        elif st.startswith('random_owned_state = {'):
            blk = [cur.replace('\t\t\t\t', '\t\t\t')]
            k += 1
            bd = 1
            while k < len(body) and bd > 0:
                c2 = body[k]
                blk.append(c2.replace('\t\t\t\t', '\t\t\t'))
                bd += c2.count('{') - c2.count('}')
                k += 1
            rnd_blocks.append(blk)
            continue
        k += 1
    assert cap_tt and pol_line and var_line and len(rnd_blocks) >= 1, 'parse fail ' + did
    # 重写: 政治点裸写 -> 建造块裸写 -> 国库tt+变量hidden
    out.append('\t\t\t' + pol_line.strip())
    for blk in rnd_blocks:
        out.extend(blk)
    out.append('\t\t\tcustom_effect_tooltip = %s' % cap_tt)
    out.append('\t\t\thidden_effect = {')
    out.append('\t\t\t\t' + var_line.strip())
    out.append('\t\t\t}')
    out.append('\t\t}')
    fixed += 1
    i = j + 1

assert fixed == 6, 'expect 6 fixed-site decisions, got %d' % fixed
dec = '\n'.join(out)

# ---------------- 4. 本地化 ----------------
loc = read(os.path.join(REPO, F_LOC))
# 4a. 177 focus 补 _desc: "" 紧跟 name 下方
focus_ids = re.findall(r'^\t\tid = (FRA_[A-Za-z0-9_]+)', focus, re.M)
focus_set = set(focus_ids)
ll = loc.split('\n')
out = []
desc_added = 0
for ln in ll:
    out.append(ln)
    mm = re.match(r'^ (FRA_[A-Za-z0-9_]+):0 ', ln)
    if mm and mm.group(1) in focus_set:
        out.append(' %s_desc: ""' % mm.group(1))
        desc_added += 1
assert desc_added == 177, 'focus desc added %d, expect 177' % desc_added
loc = '\n'.join(out)

# 4b. 13 决议 name+desc 插在 category 行后
dec_names = [
    ('FRA_fyp_build_arms', '建设军工厂'),
    ('FRA_fyp_build_civil', '建设民用工厂'),
    ('FRA_fyp_build_dockyard', '建设船坞'),
    ('FRA_fyp_build_infra', '建设基础设施'),
    ('FRA_fyp_invest', '动员民间投资'),
    ('FRA_fyp_savings', '倡导居民储蓄'),
    ('FRA_fyp_tax', '调整企业税率'),
    ('FRA_fyp_wallonia_integration', '瓦隆工业整合'),
    ('FRA_fyp_central_hills_industry', '中部丘陵工业建设'),
    ('FRA_fyp_marseille_expansion', '马赛扩建'),
    ('FRA_fyp_lorraine_steel', '洛林钢铁复兴'),
    ('FRA_fyp_lehavre_port', '勒阿弗尔港扩建'),
    ('FRA_fyp_paris_decentralization', '巴黎工业疏散'),
]
block = []
for did, name in dec_names:
    block.append(' %s: "%s"' % (did, name))
    block.append(' %s_desc: ""' % did)
anchor = ' FRA_second_five_year_plan_decision_category: "第二个五年计划"'
assert loc.count(anchor) == 1, 'category anchor not unique'
loc = loc.replace(anchor, anchor + '\n' + '\n'.join(block), 1)

# 4c. 删除 10 个无效 tt 键
del_tt = {x + '_tt' for x, _ in [
    ('FRA_fyp_build_arms',''),('FRA_fyp_build_civil',''),('FRA_fyp_build_dockyard',''),('FRA_fyp_build_infra',''),
    ('FRA_fyp_wallonia_integration',''),('FRA_fyp_central_hills_industry',''),('FRA_fyp_marseille_expansion',''),
    ('FRA_fyp_lorraine_steel',''),('FRA_fyp_lehavre_port',''),('FRA_fyp_paris_decentralization','')]}
ll = loc.split('\n')
out = []
removed = 0
for ln in ll:
    mm = re.match(r'^ ([A-Za-z0-9_]+)\s*:', ln)
    if mm and mm.group(1) in del_tt:
        removed += 1
        continue
    out.append(ln)
assert removed == 10, 'tt removed %d, expect 10' % removed
loc = '\n'.join(out)

# 4d. 同步 tax tt 数值 -1% -> -3%
loc = sub_assert(loc, '企业所得税率§G-1%§!', '企业所得税率§G-3%§!', 1, 'tax tt sync')

# ---------------- 5. 双写 ----------------
for root, writer in ((REPO, None), (ALHBS, None)):
    write_common(os.path.join(root, F_FOCUS), focus)
    write_common(os.path.join(root, F_IDEA), idea)
    write_common(os.path.join(root, F_DEC), dec)
    write_loc(os.path.join(root, F_LOC), loc)

print('R129 APPLY OK')
print('  focus 2.5% -> 0.02 x6 / 0.03 x6; dummy+spirit synced')
print('  tax rate -0.025 -> -0.03')
print('  offsite x4 / dev x3 / fixed-site x6 tooltip rebuilt')
print('  177 focus desc added; 13 decision name+desc added; 10 tt removed')
print('  files: focus=%d idea=%d dec=%d loc=%d' % (len(focus), len(idea), len(dec), len(loc)))
