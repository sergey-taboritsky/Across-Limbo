# -*- coding: utf-8 -*-
"""R132 验证器：权力斗争决议解锁/本地化 + 重建国策树 + 重建 debuff 分层 + 莱茵事件。"""
import os, re

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AL = 'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'

P = 0
F = 0

def ok(cond, msg):
    global P, F
    if cond:
        P += 1
    else:
        F += 1
        print('FAIL:', msg)

def rd(path, bom=False):
    raw = open(os.path.join(REPO, path), 'rb').read()
    return raw.decode('utf-8-sig' if bom else 'utf-8').replace('\r\n', '\n')

focus = rd('common/national_focus/TNW_FRA_FocusTree.txt')
ideas = rd('common/ideas/TNW_FRA_ideas.txt')
loc = rd('localisation/simp_chinese/TNW_FRA_l_simp_chinese.yml', True)
decis = rd('common/decisions/FRA_decision.txt')

def fblock(fid):
    m = re.search(r'^\tfocus = \{\n\t\tid = %s\n' % re.escape(fid), focus, re.M)
    if not m:
        return ''
    i = m.end(); d = 1
    while i < len(focus):
        if focus[i] == '{': d += 1
        elif focus[i] == '}':
            d -= 1
            if d == 0: return focus[m.start():i + 1]
        i += 1
    return ''

# 1. 权力斗争互斥国策解锁组内决议
power = {
 'FRA_socialist_international_tighten_membership_review': 'FRA_influence_third_international_decision',
 'FRA_socialist_international_emphasize_institutional_reform': 'FRA_influence_third_international_decision',
 'FRA_dual_army_strengthen_peoples_army_germany': 'FRA_influence_red_army_high_command_decision',
 'FRA_dual_army_upgrade_national_guard_equipment': 'FRA_influence_red_army_high_command_decision',
 'FRA_commune_system_merge_redundant_micro_communes': 'FRA_influence_commune_council_decision',
 'FRA_commune_system_split_oversized_communes': 'FRA_influence_commune_council_decision',
 'FRA_municipal_committee_curtail_autonomy': 'FRA_influence_party_central_decision',
 'FRA_municipal_committee_strengthen_executive': 'FRA_influence_party_central_decision',
}
for fid, did in power.items():
    ok(('unlock_decision_tooltip = ' + did) in fblock(fid), fid + ' unlock ' + did)
ok('unlock_decision_tooltip = FRA_influence_party_central_rally_decision' in fblock('FRA_municipal_committee_curtail_autonomy'), 'rally unlock on treint municipal')

# 2. 决议标准本地化 name+desc
dec_names = [
 'FRA_influence_party_central_decision','FRA_influence_commune_council_decision',
 'FRA_influence_department_conference_decision','FRA_influence_red_army_high_command_decision',
 'FRA_influence_third_international_decision','FRA_influence_party_central_rally_decision',
]
keys = set(re.findall(r'^ ([A-Za-z0-9_]+):', loc, re.M))
for did in dec_names:
    ok(did in keys, 'loc name ' + did)
    ok(did + '_desc' in keys, 'loc desc ' + did)
    ok(re.search(r'^\t%s = \{' % did, decis, re.M) is not None, 'decision ' + did)

# 3. 重建国策 16 条全部有 reward+log
REBUILD = [
 'FRA_rebuild_western_europe','FRA_dissolve_german_assets_board','FRA_restore_rhine_shipping',
 'FRA_reorganize_frankfurt_coops','FRA_transfer_ruhr_trust','FRA_elect_rhineland_council',
 'FRA_dissolve_rhineland_trust','FRA_workers_housing_three_year','FRA_european_grid_interconnect',
 'FRA_european_rail_pact','FRA_socialist_int_reconstruction','FRA_food_mutual_aid_pact',
 'FRA_union_int_labor_allocation','FRA_reconstruction_exposition','FRA_request_american_investment',
 'FRA_reactivate_phalanstery_bureau',
]
for fid in REBUILD:
    b = fblock(fid)
    ok('completion_reward' in b and 'log = ' in b, fid + ' reward+log')

# 4. 重建 debuff 三层
for idea in ['FRA_reconstruction_nearing_completion','FRA_reconstruction_nearing_completion_2','FRA_reconstruction_nearing_completion_3']:
    ok(re.search(r'^\t\t%s = \{' % idea, ideas, re.M) is not None, 'idea ' + idea)
for child in ['FRA_reconstruction_nearing_completion_2','FRA_reconstruction_nearing_completion_3']:
    m = re.search(r'^\t\t%s = \{.*?^\t\t\}' % child, ideas, re.M | re.S)
    ok(m and 'name = FRA_reconstruction_nearing_completion' in m.group(0), child + ' shares parent name')
ok('FRA_reconstruction_nearing_completion: "重建进程：接近结束"' in loc, 'loc idea name')

ok('add_idea = FRA_reconstruction_nearing_completion' in fblock('FRA_rebuild_western_europe'), 'root adds level1')
ok('swap_ideas = { remove_idea = FRA_reconstruction_nearing_completion add_idea = FRA_reconstruction_nearing_completion_2 }' in fblock('FRA_dissolve_german_assets_board'), 'assets board 1->2')
ok('swap_ideas = { remove_idea = FRA_reconstruction_nearing_completion_2 add_idea = FRA_reconstruction_nearing_completion_3 }' in fblock('FRA_dissolve_rhineland_trust'), 'dissolve trust 2->3')
ok('remove_ideas = FRA_reconstruction_nearing_completion_3' in fblock('FRA_reactivate_phalanstery_bureau'), 'reactivate removes level3')

# 5. 触发条件改为无精神任意层，trigger tooltip 只看最后一层
gate_foci = ['FRA_restart_damocles','FRA_european_unification','FRA_all_peoples_committee','FRA_brazil_tour']
for fid in gate_foci:
    b = fblock(fid)
    ok('custom_trigger_tooltip = {' in b and 'FRA_reconstruction_final_layer_cleared_tt' in b, fid + ' trigger tooltip')
    ok(b.count('NOT = { has_idea = FRA_reconstruction_nearing_completion }') == 1, fid + ' base NOT')
    ok(b.count('NOT = { has_idea = FRA_reconstruction_nearing_completion_2 }') == 1, fid + ' layer2 NOT')
    ok(b.count('NOT = { has_idea = FRA_reconstruction_nearing_completion_3 }') == 2, fid + ' layer3 NOT incl tooltip')
ok('FRA_reconstruction_final_layer_cleared_tt' in keys, 'loc trigger tooltip')
ok('has_completed_focus = FRA_reactivate_phalanstery_bureau' not in focus, 'no old has_completed_focus')
ok('prerequisite = { focus = FRA_reactivate_phalanstery_bureau }' not in focus, 'no old prerequisite')

# 6. 莱茵三国策触发已有事件
for fid, ev in [('FRA_transfer_ruhr_trust','FRA_UROE_event.1'),
                ('FRA_elect_rhineland_council','FRA_UROE_event.2'),
                ('FRA_dissolve_rhineland_trust','FRA_UROE_event.1')]:
    ok(('trigger_event = ' + ev) in fblock(fid), fid + ' triggers ' + ev)
events = rd('events/TNW_FRA_events.txt')
ok('id = FRA_UROE_event.1' in events and 'id = FRA_UROE_event.2' in events, 'events exist')

# 7. 结构、双写、字节
ok(len(re.findall(r'^\t\tid = FRA_', focus, re.M)) == 177, 'focus count 177')
for f, bom in [('common/national_focus/TNW_FRA_FocusTree.txt', False),
               ('common/ideas/TNW_FRA_ideas.txt', False),
               ('localisation/simp_chinese/TNW_FRA_l_simp_chinese.yml', True)]:
    a = open(os.path.join(REPO, f), 'rb').read()
    b = open(os.path.join(AL, f), 'rb').read()
    ok(a == b, 'dual-write ' + f)
    ok(a.startswith(b'\xef\xbb\xbf') == bom, f + ' BOM correct')
    body = a[3:] if bom else a
    ok(body.count(b'\r\r\n') == 0, f + ' no CRCRLF')
    ok(body.replace(b'\r\n', b'').count(b'\n') == 0, f + ' pure CRLF')
    s = body.decode('utf-8').replace('\r\n', '\n')
    ok(s.count('{') == s.count('}'), f + ' braces balanced')

print('\n=== R132 VERIFY: %d PASS / %d FAIL ===' % (P, F))
