# -*- coding: utf-8 -*-
"""R132：权力斗争决议解锁/本地化 + 重建国策树补全 + 重建 debuff 分层 + 莱茵事件触发。"""
import os, re

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def crlf(s):
    return s.replace('\n', '\r\n')

def read_text(path, bom=False):
    raw = open(os.path.join(REPO, path), 'rb').read()
    if bom:
        assert raw.startswith(b'\xef\xbb\xbf'), path + ' BOM missing'
        s = raw.decode('utf-8-sig')
    else:
        assert not raw.startswith(b'\xef\xbb\xbf'), path + ' must be no-BOM'
        s = raw.decode('utf-8')
    assert '\r\n' in s and s.replace('\r\n', '').count('\n') == 0, path + ' must be pure CRLF'
    return s

def write_text(path, s, bom=False):
    data = (b'\xef\xbb\xbf' if bom else b'') + s.encode('utf-8')
    open(os.path.join(REPO, path), 'wb').write(data)

def focus_span(s, fid):
    m = re.search(r'^\tfocus = \{\n\t\tid = %s\n' % re.escape(fid), s, re.M)
    assert m, 'focus not found: ' + fid
    i = m.end(); d = 1
    while i < len(s):
        if s[i] == '{': d += 1
        elif s[i] == '}':
            d -= 1
            if d == 0: break
        i += 1
    return m.start(), i + 1

def insert_reward(s, fid, lines):
    a, b = focus_span(s, fid)
    block = s[a:b]
    assert 'completion_reward' not in block, fid + ' already has reward'
    im = re.search(r'^\t\ticon = .*\n', block, re.M)
    assert im, fid + ' no icon'
    ins = '\t\tcompletion_reward = {\n' + ''.join('\t\t\t' + l + '\n' for l in lines) + '\t\t}\n'
    block = block[:im.end()] + ins + block[im.end():]
    return s[:a] + block + s[b:]

def replace_in_focus(s, fid, old, new):
    a, b = focus_span(s, fid)
    block = s[a:b]
    n = block.count(old)
    assert n == 1, '%s: %s count %d' % (fid, old, n)
    block = block.replace(old, new, 1)
    return s[:a] + block + s[b:]

# ---------------- focus ----------------
focus_path = 'common/national_focus/TNW_FRA_FocusTree.txt'
s = read_text(focus_path).replace('\r\n', '\n')

# A. 权力斗争互斥国策解锁组内决议（4 对 + 市政委员会特雷特侧加 rally）
power_unlock = {
    'FRA_socialist_international_tighten_membership_review': ('FRA_shift_third_international_effect = yes', '\t\t\tunlock_decision_tooltip = FRA_influence_third_international_decision\n'),
    'FRA_socialist_international_emphasize_institutional_reform': ('FRA_shift_third_international_effect = yes', '\t\t\tunlock_decision_tooltip = FRA_influence_third_international_decision\n'),
    'FRA_dual_army_strengthen_peoples_army_germany': ('FRA_shift_red_army_high_command_effect = yes', '\t\t\tunlock_decision_tooltip = FRA_influence_red_army_high_command_decision\n'),
    'FRA_dual_army_upgrade_national_guard_equipment': ('FRA_shift_red_army_high_command_effect = yes', '\t\t\tunlock_decision_tooltip = FRA_influence_red_army_high_command_decision\n'),
    'FRA_commune_system_merge_redundant_micro_communes': ('FRA_shift_commune_council_effect = yes', '\t\t\tunlock_decision_tooltip = FRA_influence_commune_council_decision\n'),
    'FRA_commune_system_split_oversized_communes': ('FRA_shift_commune_council_effect = yes', '\t\t\tunlock_decision_tooltip = FRA_influence_commune_council_decision\n'),
    'FRA_municipal_committee_curtail_autonomy': ('FRA_shift_party_central_effect = yes', '\t\t\tunlock_decision_tooltip = FRA_influence_party_central_decision\n\t\t\tunlock_decision_tooltip = FRA_influence_party_central_rally_decision\n'),
    'FRA_municipal_committee_strengthen_executive': ('FRA_shift_party_central_effect = yes', '\t\t\tunlock_decision_tooltip = FRA_influence_party_central_decision\n'),
}
for fid, (old, new) in power_unlock.items():
    s = replace_in_focus(s, fid, '\t\t\t' + old + '\n', new)

# B. 重建国策树 16 个 focus 补效果
R = {
'FRA_rebuild_western_europe': [
 'log = "[GetLogRoot]: Focus Completed FRA_rebuild_western_europe"',
 'add_idea = FRA_reconstruction_nearing_completion',
 'custom_effect_tooltip = TNW_dev_bur_prog_rise_tt',
 'add_to_variable = { var = TNW_Bureaucracy_value value = 8 }',
 'clamp_variable = { var = TNW_Bureaucracy_value max = 100 min = 0 }',
 'custom_effect_tooltip = TNW_dev_ind_prog_rise_tt',
 'add_to_variable = { var = TNW_Industrial_scale_value value = 8 }',
 'clamp_variable = { var = TNW_Industrial_scale_value max = 100 min = 0 }',
],
'FRA_dissolve_german_assets_board': [
 'log = "[GetLogRoot]: Focus Completed FRA_dissolve_german_assets_board"',
 'swap_ideas = { remove_idea = FRA_reconstruction_nearing_completion add_idea = FRA_reconstruction_nearing_completion_2 }',
 'custom_effect_tooltip = TNW_dev_bur_prog_rise_tt',
 'add_to_variable = { var = TNW_Bureaucracy_value value = 6 }',
 'clamp_variable = { var = TNW_Bureaucracy_value max = 100 min = 0 }',
 'custom_effect_tooltip = TNW_dev_ind_prog_rise_tt',
 'add_to_variable = { var = TNW_Industrial_scale_value value = 6 }',
 'clamp_variable = { var = TNW_Industrial_scale_value max = 100 min = 0 }',
 'add_political_power = 10',
],
'FRA_restore_rhine_shipping': [
 'log = "[GetLogRoot]: Focus Completed FRA_restore_rhine_shipping"',
 'add_offsite_building = { type = infrastructure level = 1 }',
 'custom_effect_tooltip = TNW_dev_ind_prog_rise_tt',
 'add_to_variable = { var = TNW_Industrial_scale_value value = 6 }',
 'clamp_variable = { var = TNW_Industrial_scale_value max = 100 min = 0 }',
 'custom_effect_tooltip = TNW_dev_wel_prog_rise_tt',
 'add_to_variable = { var = TNW_Affluence_value value = 6 }',
 'clamp_variable = { var = TNW_Affluence_value max = 100 min = 0 }',
],
'FRA_reorganize_frankfurt_coops': [
 'log = "[GetLogRoot]: Focus Completed FRA_reorganize_frankfurt_coops"',
 'custom_effect_tooltip = TNW_dev_bur_prog_rise_tt',
 'add_to_variable = { var = TNW_Bureaucracy_value value = 6 }',
 'clamp_variable = { var = TNW_Bureaucracy_value max = 100 min = 0 }',
 'custom_effect_tooltip = TNW_dev_wel_prog_rise_tt',
 'add_to_variable = { var = TNW_Affluence_value value = 6 }',
 'clamp_variable = { var = TNW_Affluence_value max = 100 min = 0 }',
 'add_political_power = 10',
],
'FRA_transfer_ruhr_trust': [
 'log = "[GetLogRoot]: Focus Completed FRA_transfer_ruhr_trust"',
 'trigger_event = FRA_UROE_event.1',
 'custom_effect_tooltip = TNW_dev_ind_prog_rise_tt',
 'add_to_variable = { var = TNW_Industrial_scale_value value = 8 }',
 'clamp_variable = { var = TNW_Industrial_scale_value max = 100 min = 0 }',
 'custom_effect_tooltip = FRA_capital_reserves_gain_tt',
 'add_to_variable = { var = capital_reserves value = 5 }',
],
'FRA_elect_rhineland_council': [
 'log = "[GetLogRoot]: Focus Completed FRA_elect_rhineland_council"',
 'trigger_event = FRA_UROE_event.2',
 'custom_effect_tooltip = TNW_dev_bur_prog_rise_tt',
 'add_to_variable = { var = TNW_Bureaucracy_value value = 6 }',
 'clamp_variable = { var = TNW_Bureaucracy_value max = 100 min = 0 }',
 'add_stability = 0.03',
],
'FRA_dissolve_rhineland_trust': [
 'log = "[GetLogRoot]: Focus Completed FRA_dissolve_rhineland_trust"',
 'swap_ideas = { remove_idea = FRA_reconstruction_nearing_completion_2 add_idea = FRA_reconstruction_nearing_completion_3 }',
 'trigger_event = FRA_UROE_event.1',
 'custom_effect_tooltip = TNW_dev_bur_prog_rise_tt',
 'add_to_variable = { var = TNW_Bureaucracy_value value = 8 }',
 'clamp_variable = { var = TNW_Bureaucracy_value max = 100 min = 0 }',
 'add_stability = 0.03',
 'add_political_power = 10',
],
'FRA_workers_housing_three_year': [
 'log = "[GetLogRoot]: Focus Completed FRA_workers_housing_three_year"',
 'add_offsite_building = { type = infrastructure level = 1 }',
 'custom_effect_tooltip = TNW_dev_wel_prog_rise_tt',
 'add_to_variable = { var = TNW_Affluence_value value = 8 }',
 'clamp_variable = { var = TNW_Affluence_value max = 100 min = 0 }',
 'add_stability = 0.03',
],
'FRA_european_grid_interconnect': [
 'log = "[GetLogRoot]: Focus Completed FRA_european_grid_interconnect"',
 'add_to_variable = { var = FRA_planned_prod_speed_var value = 0.03 }',
 'effect_tooltip = { swap_ideas = { remove_idea = FRA_planned_economy_dummy_0 add_idea = FRA_planned_economy_dummy_2 } }',
 'custom_effect_tooltip = TNW_dev_ind_prog_rise_tt',
 'add_to_variable = { var = TNW_Industrial_scale_value value = 8 }',
 'clamp_variable = { var = TNW_Industrial_scale_value max = 100 min = 0 }',
],
'FRA_european_rail_pact': [
 'log = "[GetLogRoot]: Focus Completed FRA_european_rail_pact"',
 'custom_effect_tooltip = TNW_dev_ind_prog_rise_tt',
 'add_to_variable = { var = TNW_Industrial_scale_value value = 8 }',
 'clamp_variable = { var = TNW_Industrial_scale_value max = 100 min = 0 }',
 'custom_effect_tooltip = TNW_dev_wel_prog_rise_tt',
 'add_to_variable = { var = TNW_Affluence_value value = 6 }',
 'clamp_variable = { var = TNW_Affluence_value max = 100 min = 0 }',
 'army_experience = 10',
],
'FRA_socialist_int_reconstruction': [
 'log = "[GetLogRoot]: Focus Completed FRA_socialist_int_reconstruction"',
 'custom_effect_tooltip = FRA_capital_reserves_gain_tt',
 'add_to_variable = { var = capital_reserves value = 5 }',
 'custom_effect_tooltip = TNW_dev_wel_prog_rise_tt',
 'add_to_variable = { var = TNW_Affluence_value value = 6 }',
 'clamp_variable = { var = TNW_Affluence_value max = 100 min = 0 }',
 'custom_effect_tooltip = TNW_dev_bur_prog_rise_tt',
 'add_to_variable = { var = TNW_Bureaucracy_value value = 6 }',
 'clamp_variable = { var = TNW_Bureaucracy_value max = 100 min = 0 }',
],
'FRA_food_mutual_aid_pact': [
 'log = "[GetLogRoot]: Focus Completed FRA_food_mutual_aid_pact"',
 'custom_effect_tooltip = TNW_dev_agr_prog_rise_tt',
 'add_to_variable = { var = TNW_Agriculture_value value = 8 }',
 'clamp_variable = { var = TNW_Agriculture_value max = 100 min = 0 }',
 'add_stability = 0.03',
 'custom_effect_tooltip = TNW_dev_wel_prog_rise_tt',
 'add_to_variable = { var = TNW_Affluence_value value = 4 }',
 'clamp_variable = { var = TNW_Affluence_value max = 100 min = 0 }',
],
'FRA_union_int_labor_allocation': [
 'log = "[GetLogRoot]: Focus Completed FRA_union_int_labor_allocation"',
 'custom_effect_tooltip = TNW_dev_bur_prog_rise_tt',
 'add_to_variable = { var = TNW_Bureaucracy_value value = 8 }',
 'clamp_variable = { var = TNW_Bureaucracy_value max = 100 min = 0 }',
 'custom_effect_tooltip = TNW_dev_ind_prog_rise_tt',
 'add_to_variable = { var = TNW_Industrial_scale_value value = 6 }',
 'clamp_variable = { var = TNW_Industrial_scale_value max = 100 min = 0 }',
 'add_political_power = 10',
],
'FRA_reconstruction_exposition': [
 'log = "[GetLogRoot]: Focus Completed FRA_reconstruction_exposition"',
 'add_offsite_building = { type = infrastructure level = 1 }',
 'custom_effect_tooltip = TNW_dev_wel_prog_rise_tt',
 'add_to_variable = { var = TNW_Affluence_value value = 8 }',
 'clamp_variable = { var = TNW_Affluence_value max = 100 min = 0 }',
 'add_stability = 0.03',
],
'FRA_request_american_investment': [
 'log = "[GetLogRoot]: Focus Completed FRA_request_american_investment"',
 'custom_effect_tooltip = FRA_capital_reserves_gain_tt',
 'add_to_variable = { var = capital_reserves value = 10 }',
 'custom_effect_tooltip = TNW_dev_ind_prog_rise_tt',
 'add_to_variable = { var = TNW_Industrial_scale_value value = 8 }',
 'clamp_variable = { var = TNW_Industrial_scale_value max = 100 min = 0 }',
],
'FRA_reactivate_phalanstery_bureau': [
 'log = "[GetLogRoot]: Focus Completed FRA_reactivate_phalanstery_bureau"',
 'remove_ideas = FRA_reconstruction_nearing_completion_3',
 'add_offsite_building = { type = industrial_complex level = 1 }',
 'custom_effect_tooltip = TNW_dev_bur_prog_rise_tt',
 'add_to_variable = { var = TNW_Bureaucracy_value value = 10 }',
 'clamp_variable = { var = TNW_Bureaucracy_value max = 100 min = 0 }',
 'custom_effect_tooltip = TNW_dev_ind_prog_rise_tt',
 'add_to_variable = { var = TNW_Industrial_scale_value value = 10 }',
 'clamp_variable = { var = TNW_Industrial_scale_value max = 100 min = 0 }',
 'add_stability = 0.05',
],
}
for fid, lines in R.items():
    s = insert_reward(s, fid, lines)

# C. 完成条件改为"没有重建 debuff 任意层"，tooltip 只看最后一层
gate = (
    '\t\tavailable = {\n'
    '\t\t\tcustom_trigger_tooltip = {\n'
    '\t\t\t\ttooltip = FRA_reconstruction_final_layer_cleared_tt\n'
    '\t\t\t\tNOT = { has_idea = FRA_reconstruction_nearing_completion_3 }\n'
    '\t\t\t}\n'
    '\t\t\tNOT = { has_idea = FRA_reconstruction_nearing_completion }\n'
    '\t\t\tNOT = { has_idea = FRA_reconstruction_nearing_completion_2 }\n'
    '\t\t\tNOT = { has_idea = FRA_reconstruction_nearing_completion_3 }\n'
    '\t\t}\n'
)
old_avail = '\t\tavailable = {\n\t\t\thas_completed_focus = FRA_reactivate_phalanstery_bureau\n\t\t}\n'
assert s.count(old_avail) == 2, 'available gate count'
s = s.replace(old_avail, gate)
old_pre = '\t\tprerequisite = { focus = FRA_reactivate_phalanstery_bureau }\n'
assert s.count(old_pre) == 2, 'reactivate prerequisite count'
s = s.replace(old_pre, gate)

write_text(focus_path, crlf(s), False)

# ---------------- ideas ----------------
idea_path = 'common/ideas/TNW_ALG_ideas.txt' if False else 'common/ideas/TNW_FRA_ideas.txt'
t = read_text(idea_path).replace('\r\n', '\n')
assert t.count('\n\t}\n}') == 1, 'FRA ideas tail'
new_ideas = (
    '\n'
    '\t\t# R132 重建进程：接近结束（三层 debuff，逐层削弱，最终国策彻底移除）\n'
    '\t\tFRA_reconstruction_nearing_completion = {\n'
    '\t\t\tallowed = { always = yes }\n'
    '\t\t\tremoval_cost = -1\n'
    '\t\t\tmodifier = {\n'
    '\t\t\t\tconsumer_goods_factor = 0.06\n'
    '\t\t\t\tproduction_speed_buildings_factor = -0.06\n'
    '\t\t\t\tindustrial_capacity_factory = -0.05\n'
    '\t\t\t\trepair_speed_factor = -0.05\n'
    '\t\t\t\tsupply_factor = -0.05\n'
    '\t\t\t\tpolitical_power_factor = -0.04\n'
    '\t\t\t\tstability_factor = -0.03\n'
    '\t\t\t}\n'
    '\t\t}\n'
    '\t\tFRA_reconstruction_nearing_completion_2 = {\n'
    '\t\t\tname = FRA_reconstruction_nearing_completion\n'
    '\t\t\tremoval_cost = -1\n'
    '\t\t\tmodifier = {\n'
    '\t\t\t\tconsumer_goods_factor = 0.04\n'
    '\t\t\t\tproduction_speed_buildings_factor = -0.04\n'
    '\t\t\t\tindustrial_capacity_factory = -0.03\n'
    '\t\t\t\trepair_speed_factor = -0.03\n'
    '\t\t\t\tsupply_factor = -0.03\n'
    '\t\t\t\tpolitical_power_factor = -0.03\n'
    '\t\t\t\tstability_factor = -0.02\n'
    '\t\t\t}\n'
    '\t\t}\n'
    '\t\tFRA_reconstruction_nearing_completion_3 = {\n'
    '\t\t\tname = FRA_reconstruction_nearing_completion\n'
    '\t\t\tremoval_cost = -1\n'
    '\t\t\tmodifier = {\n'
    '\t\t\t\tconsumer_goods_factor = 0.02\n'
    '\t\t\t\tproduction_speed_buildings_factor = -0.02\n'
    '\t\t\t\tindustrial_capacity_factory = -0.02\n'
    '\t\t\t\trepair_speed_factor = -0.02\n'
    '\t\t\t\tsupply_factor = -0.02\n'
    '\t\t\t\tpolitical_power_factor = -0.02\n'
    '\t\t\t\tstability_factor = -0.01\n'
    '\t\t\t}\n'
    '\t\t}\n'
)
t = t.replace('\n\t}\n}', new_ideas + '\n\t}\n}', 1)
write_text(idea_path, crlf(t), False)

# ---------------- localisation ----------------
loc_path = 'localisation/simp_chinese/TNW_FRA_l_simp_chinese.yml'
u = read_text(loc_path, True).replace('\r\n', '\n')
dec_names = [
 'FRA_influence_party_central_decision',
 'FRA_influence_commune_council_decision',
 'FRA_influence_department_conference_decision',
 'FRA_influence_red_army_high_command_decision',
 'FRA_influence_third_international_decision',
 'FRA_influence_party_central_rally_decision',
]
for did in dec_names:
    m = re.search(r'^ %s: "[^"]*"\n' % re.escape(did), u, re.M)
    assert m, 'loc name missing ' + did
    insert = ' %s_desc: ""\n' % did
    u = u[:m.end()] + insert + u[m.end():]
extra = (
    ' FRA_reconstruction_nearing_completion: "重建进程：接近结束"\n'
    ' FRA_reconstruction_nearing_completion_desc: ""\n'
    ' FRA_reconstruction_final_layer_cleared_tt: "§G重建进程：接近结束§!的最后一层已被消除。"\n'
)
u = u.rstrip('\n') + '\n' + extra
write_text(loc_path, crlf(u), True)

print('R132 applied: focus/ideas/localisation')
