# -*- coding: utf-8 -*-
"""R130 全量验证器。"""
import os, re, glob

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AL = 'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'

P = 0; F = 0
def ok(cond, msg):
    global P, F
    if cond: P += 1
    else: F += 1; print('FAIL:', msg)

def rd(p):
    return open(p, 'rb').read().decode('utf-8-sig').replace('\r\n', '\n')

focus = rd(os.path.join(REPO, 'common/national_focus/TNW_FRA_FocusTree.txt'))
ideas = rd(os.path.join(REPO, 'common/ideas/TNW_ALG_ideas.txt'))
decis = rd(os.path.join(REPO, 'common/decisions/FRA_economic_decisions.txt'))
cats = rd(os.path.join(REPO, 'common/decisions/categories/FRA_decision_categories.txt'))
loc = rd(os.path.join(REPO, 'localisation/simp_chinese/TNW_FRA_l_simp_chinese.yml'))
alghist = rd(os.path.join(REPO, 'history/countries/ALG - Algeria.txt'))

def focus_block(fid):
    m = re.search(r'^\tfocus = \{\n\t\tid = %s\n' % re.escape(fid), focus, re.M)
    if not m: return ''
    i = m.end(); d = 1
    while i < len(focus):
        if focus[i] == '{': d += 1
        elif focus[i] == '}':
            d -= 1
            if d == 0: return focus[m.start():i+1]
        i += 1
    return ''

# ===== 1. 政治线 15 国策全部有 reward+log =====
POL = ['FRA_migrant_overseas_workers_committee','FRA_reorganize_algiers_pcf_group',
'FRA_formalize_overseas_territory_office','FRA_partial_election_of_guides',
'FRA_expand_inland_municipal_councils','FRA_algerian_migrant_registration',
'FRA_expand_arab_national_guard','FRA_reorganize_algiers_legion',
'FRA_align_overseas_conscription','FRA_renegotiate_algiers_finances',
'FRA_empower_algerian_commissariat','FRA_curb_migrant_committee',
'FRA_algerian_all_peoples_committee','FRA_north_coast_food_self_sufficiency',
'FRA_religious_affairs_algiers_office']
for fid in POL:
    b = focus_block(fid)
    ok('completion_reward' in b, fid+' has reward')
    ok('log = ' in b, fid+' has log')
    ok('ALG = {' in b, fid+' touches ALG')

# ===== 2. 君士坦丁 10 国策 =====
CON = ['FRA_plan_de_constantine','FRA_southern_land_nationalization','FRA_atlas_north_waterworks',
'FRA_port_construction_urbanization','FRA_survey_sahara_resources','FRA_local_education_dual_track',
'FRA_split_major_communes','FRA_trans_sahara_project','FRA_industrialize_southern_farmers',
'FRA_develop_sahara_oil_gas']
for fid in CON:
    b = focus_block(fid)
    ok('completion_reward' in b and 'log = ' in b, fid+' reward+log')

# 决议激活：3 个国策 set flag + unlock category
for fid, flag in [('FRA_plan_de_constantine','FRA_constantine_phase1_flag'),
                  ('FRA_port_construction_urbanization','FRA_constantine_phase2_flag'),
                  ('FRA_split_major_communes','FRA_constantine_phase3_flag')]:
    b = focus_block(fid)
    ok('set_country_flag = '+flag in b, fid+' set '+flag)
    ok('unlock_decision_category_tooltip = FRA_constantine_alg_decision_category' in b, fid+' unlock category')

# ===== 3. 精神分层 idea 定义 =====
for idea in ['ALG_traces_of_forgotten_years_2','ALG_traces_of_forgotten_years_3',
'ALG_islamist_separatist_specter_2','ALG_islamist_separatist_specter_3',
'ALG_multiple_administration_2','ALG_multiple_administration_3',
'ALG_low_commune_coverage_2','ALG_low_commune_coverage_3']:
    ok(re.search(r'^\t\t%s = \{' % idea, ideas, re.M) is not None, 'idea '+idea+' defined')

# 阶梯 idea 全为 name=父精神（共享显示名）
for child, parent in [('ALG_traces_of_forgotten_years_2','ALG_traces_of_forgotten_years'),
('ALG_traces_of_forgotten_years_3','ALG_traces_of_forgotten_years'),
('ALG_islamist_separatist_specter_2','ALG_islamist_separatist_specter'),
('ALG_islamist_separatist_specter_3','ALG_islamist_separatist_specter'),
('ALG_multiple_administration_2','ALG_multiple_administration'),
('ALG_multiple_administration_3','ALG_multiple_administration'),
('ALG_low_commune_coverage_2','ALG_low_commune_coverage'),
('ALG_low_commune_coverage_3','ALG_low_commune_coverage')]:
    m = re.search(r'^\t\t%s = \{.*?^\t\t\}' % child, ideas, re.M | re.S)
    ok(m and ('name = '+parent) in m.group(0), child+' shares name '+parent)

# 阶梯数值全整数百分点（无 0.025/0.075/0.125 等）
odd = re.findall(r'0\.(?:025|075|125|175|225|275|325|375|425|475|525|575|625|675|725|775|825|875|925|975)\b', ideas)
ok(len(odd) == 0, 'no odd 2.5%% values in ALG ideas: %s' % odd[:6])

# ===== 4. 精神分层分配正确 =====
# 君士坦丁只 swap traces/islamist 一层（1->2），不再整块 remove
loc_edu = focus_block('FRA_local_education_dual_track')
ok('swap_ideas = { remove_idea = ALG_traces_of_forgotten_years add_idea = ALG_traces_of_forgotten_years_2 }' in loc_edu, 'traces swap 1->2 in local_edu')
ok('swap_ideas = { remove_idea = ALG_islamist_separatist_specter add_idea = ALG_islamist_separatist_specter_2 }' in loc_edu, 'islamist swap 1->2 in local_edu')
ok('remove_ideas' not in loc_edu, 'local_edu no direct remove')
split = focus_block('FRA_split_major_communes')
ok('ALG_low_commune_coverage' not in split and 'ALG_multiple_administration' not in split, 'split no longer removes low_commune/multiple_admin')

# 政治线承接剩余层
ok('ALG_traces_of_forgotten_years_2' in focus_block('FRA_partial_election_of_guides'), 'traces 2->3 in political')
ok('remove_ideas = ALG_traces_of_forgotten_years_3' in focus_block('FRA_religious_affairs_algiers_office'), 'traces 3 remove in political')
ok('ALG_islamist_separatist_specter_2' in focus_block('FRA_align_overseas_conscription'), 'islamist 2->3 in political')
ok('remove_ideas = ALG_islamist_separatist_specter_3' in focus_block('FRA_religious_affairs_algiers_office'), 'islamist 3 remove in political')
ok('ALG_multiple_administration_2' in focus_block('FRA_reorganize_algiers_pcf_group'), 'multiple 1->2 in reorganize branch')
ok('ALG_multiple_administration_2' in focus_block('FRA_formalize_overseas_territory_office'), 'multiple 1->2 in formalize branch')
ok('ALG_multiple_administration_3' in focus_block('FRA_empower_algerian_commissariat'), 'multiple 2->3 in empower')
ok('remove_ideas = ALG_multiple_administration_3' in focus_block('FRA_curb_migrant_committee'), 'multiple 3 remove in curb')
ok('ALG_low_commune_coverage_2' in focus_block('FRA_expand_inland_municipal_councils'), 'low_commune 1->2 in expand inland')
ok('ALG_low_commune_coverage_3' in focus_block('FRA_algerian_all_peoples_committee'), 'low_commune 2->3 in all_peoples')
ok('remove_ideas = ALG_low_commune_coverage_3' in focus_block('FRA_religious_affairs_algiers_office'), 'low_commune 3 remove in religious')

# ===== 5. remove 多行写法（无 remove_ideas = { A B }） =====
for fid in ['FRA_religious_affairs_algiers_office','FRA_develop_sahara_oil_gas']:
    b = focus_block(fid)
    ok('remove_ideas = {' not in b, fid+' no brace remove')
    ok(len(re.findall(r'remove_ideas = ALG_', b)) >= 2, fid+' multi-line remove')

# ===== 6. align 死锁修复：单块 OR =====
align = focus_block('FRA_align_overseas_conscription')
pre = re.findall(r'prerequisite = \{([^}]*)\}', align)
ok(len(pre) == 1, 'align single prerequisite block')
ok('FRA_expand_arab_national_guard' in pre[0] and 'FRA_reorganize_algiers_legion' in pre[0], 'align OR of two mutex predecessors')

# ===== 7. 决议组 =====
ok('FRA_constantine_alg_decision_category = {' in decis, 'decision category defined')
for d in ['FRA_constantine_alg_arms','FRA_constantine_alg_civil','FRA_constantine_alg_dockyard',
          'FRA_constantine_alg_infra','FRA_constantine_alg_cic','FRA_constantine_alg_autonomy']:
    ok(re.search(r'^\t%s = \{' % d, decis, re.M) is not None, 'decision '+d)
    ok(d+':' in loc, 'loc '+d)
    ok(d+'_desc:' in loc, 'loc '+d+'_desc')
# 建设决议作用于 ALG 且不带 province
build = re.findall(r'FRA_constantine_alg_(?:arms|civil|dockyard|infra) = \{.*?^\t\}', decis, re.M | re.S)
for b in build:
    ok('ALG = {' in b, 'build decision ALG scope')
    ok('add_building_construction' in b, 'build decision has construction')
    ok('province =' not in b, 'build decision no province')
# 变量决议
ok('ALG_cic_to_overlord_var' in decis, 'cic var decision')
ok('ALG_autonomy_gain_global_var' in decis, 'autonomy var decision')

# ===== 8. 决议类别注册 =====
ok('FRA_constantine_alg_decision_category = {' in cats, 'category registered')
ok('FRA_constantine_phase1_flag' in cats, 'category visible flag')

# ===== 9. 本地化键齐全（focus name/desc） =====
loc_keys = set(re.findall(r'^ ([A-Za-z0-9_]+):', loc, re.M))
for fid in POL + CON:
    ok(fid in loc_keys, 'loc name '+fid)
    ok(fid+'_desc' in loc_keys, 'loc desc '+fid+'_desc')
for k in ['FRA_constantine_alg_decision_category','ALG_constantine_var_tt','ALG_constantine_cic_tt','ALG_constantine_autonomy_tt']:
    ok(k in loc_keys, 'loc key '+k)

# ===== 10. 字节规约 + 双写 =====
def bytes_ok(f, bom):
    rb = open(os.path.join(REPO, f), 'rb').read()
    ab = open(os.path.join(AL, f), 'rb').read()
    ok(rb == ab, 'dual-write '+f)
    if bom:
        ok(rb.startswith(b'\xef\xbb\xbf'), f+' BOM')
        ok(rb[3:].count(b'\r\r\n') == 0, f+' no CRCRLF')
    else:
        ok(not rb.startswith(b'\xef\xbb\xbf'), f+' no BOM')
    body = rb[3:] if bom else rb
    ok(body.replace(b'\r\n', b'').count(b'\n') == 0, f+' pure CRLF')

for f in ['common/national_focus/TNW_FRA_FocusTree.txt','common/ideas/TNW_ALG_ideas.txt',
          'common/decisions/FRA_economic_decisions.txt','common/decisions/categories/FRA_decision_categories.txt']:
    bytes_ok(f, False)
bytes_ok('localisation/simp_chinese/TNW_FRA_l_simp_chinese.yml', True)

# 括号平衡
for f in ['common/national_focus/TNW_FRA_FocusTree.txt','common/ideas/TNW_ALG_ideas.txt',
          'common/decisions/FRA_economic_decisions.txt','common/decisions/categories/FRA_decision_categories.txt']:
    s = rd(os.path.join(REPO, f))
    nc = '\n'.join(l for l in s.split('\n') if not l.strip().startswith('#'))
    ok(nc.count('{') == nc.count('}'), f+' braces balanced %d/%d' % (nc.count('{'), nc.count('}')))

# focus 数不变
ok(len(re.findall(r'^\t\tid = FRA_', focus, re.M)) == 177, 'focus count 177')

print('\n=== R130 VERIFY: %d PASS / %d FAIL ===' % (P, F))
