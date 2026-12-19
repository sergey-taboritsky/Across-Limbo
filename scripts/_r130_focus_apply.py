# -*- coding: utf-8 -*-
"""R130 国策树重做：
A) 政治线15个纯框架国策补齐 completion_reward（承载 ALG 精神分层移除 + 发展度）
B) 君士坦丁10国策重做（决议激活/精神分层/多行remove/减纯国库发展度）
C) 修 FRA_align_overseas_conscription 双块 AND 死锁 -> 单块 OR
"""
import os, re

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AL = 'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'
REL = 'common/national_focus/TNW_FRA_FocusTree.txt'

def load(p):
    b = open(p, 'rb').read()
    return b.decode('utf-8-sig').replace('\r\n', '\n')

def save(p, s):
    data = s.replace('\r\n', '\n').replace('\n', '\r\n').encode('utf-8')
    open(p, 'wb').write(data)

path = os.path.join(REPO, REL)
txt = load(path)

# ---------- 定位 focus 块 ----------
def find_block(t, fid):
    m = re.search(r'^\tfocus = \{\n\t\tid = %s\n' % re.escape(fid), t, re.M)
    if not m:
        raise RuntimeError('not found: ' + fid)
    start = m.start()
    # m 已包含起始的 'focus = {' 中的 '{'，故 depth 从 1 开始，从 m.end() 之后扫描
    i = m.end()
    depth = 1
    while i < len(t):
        if t[i] == '{':
            depth += 1
        elif t[i] == '}':
            depth -= 1
            if depth == 0:
                return start, i + 1
        i += 1
    raise RuntimeError('unbalanced: ' + fid)

def replace_focus(t, fid, body):
    s, e = find_block(t, fid)
    return t[:s] + body + t[e:]

# ---------- 新块定义 ----------
# 政治线（15）
POLITICAL = {
'FRA_migrant_overseas_workers_committee': '''\tfocus = {
\t\tid = FRA_migrant_overseas_workers_committee
\t\tcost = 2
\t\ticon = GFX_goal_unknown
\t\tcompletion_reward = {
\t\t\tlog = "[GetLogRoot]: Focus Completed FRA_migrant_overseas_workers_committee"
\t\t\tALG = {
\t\t\t\tcustom_effect_tooltip = TNW_dev_bur_prog_rise_tt
\t\t\t\tadd_to_variable = { var = TNW_Bureaucracy_value value = 6 }
\t\t\t\tclamp_variable = { var = TNW_Bureaucracy_value max = 100 min = 0 }
\t\t\t}
\t\t}
\t\tprerequisite = { focus = FRA_all_peoples_committee }
\t\tx = 31
\t\ty = 1
\t}''',
'FRA_reorganize_algiers_pcf_group': '''\tfocus = {
\t\tid = FRA_reorganize_algiers_pcf_group
\t\tcost = 2
\t\ticon = GFX_goal_unknown
\t\tcompletion_reward = {
\t\t\tlog = "[GetLogRoot]: Focus Completed FRA_reorganize_algiers_pcf_group"
\t\t\tALG = {
\t\t\t\tif = { limit = { has_idea = ALG_multiple_administration } swap_ideas = { remove_idea = ALG_multiple_administration add_idea = ALG_multiple_administration_2 } }
\t\t\t\tcustom_effect_tooltip = TNW_dev_bur_prog_rise_tt
\t\t\t\tadd_to_variable = { var = TNW_Bureaucracy_value value = 6 }
\t\t\t\tclamp_variable = { var = TNW_Bureaucracy_value max = 100 min = 0 }
\t\t\t}
\t\t}
\t\tprerequisite = { focus = FRA_migrant_overseas_workers_committee }
\t\tmutually_exclusive = { focus = FRA_formalize_overseas_territory_office }
\t\tx = 30
\t\ty = 2
\t}''',
'FRA_formalize_overseas_territory_office': '''\tfocus = {
\t\tid = FRA_formalize_overseas_territory_office
\t\tcost = 2
\t\ticon = GFX_goal_unknown
\t\tcompletion_reward = {
\t\t\tlog = "[GetLogRoot]: Focus Completed FRA_formalize_overseas_territory_office"
\t\t\tALG = {
\t\t\t\tif = { limit = { has_idea = ALG_multiple_administration } swap_ideas = { remove_idea = ALG_multiple_administration add_idea = ALG_multiple_administration_2 } }
\t\t\t\tcustom_effect_tooltip = TNW_dev_bur_prog_rise_tt
\t\t\t\tadd_to_variable = { var = TNW_Bureaucracy_value value = 6 }
\t\t\t\tclamp_variable = { var = TNW_Bureaucracy_value max = 100 min = 0 }
\t\t\t}
\t\t}
\t\tprerequisite = { focus = FRA_migrant_overseas_workers_committee }
\t\tmutually_exclusive = { focus = FRA_reorganize_algiers_pcf_group }
\t\tx = 32
\t\ty = 2
\t}''',
'FRA_partial_election_of_guides': '''\tfocus = {
\t\tid = FRA_partial_election_of_guides
\t\tcost = 2
\t\ticon = GFX_goal_unknown
\t\tcompletion_reward = {
\t\t\tlog = "[GetLogRoot]: Focus Completed FRA_partial_election_of_guides"
\t\t\tALG = {
\t\t\t\tif = { limit = { has_idea = ALG_traces_of_forgotten_years_2 } swap_ideas = { remove_idea = ALG_traces_of_forgotten_years_2 add_idea = ALG_traces_of_forgotten_years_3 } }
\t\t\t\tcustom_effect_tooltip = TNW_dev_edu_prog_rise_tt
\t\t\t\tadd_to_variable = { var = TNW_Literacy_value value = 6 }
\t\t\t\tclamp_variable = { var = TNW_Literacy_value max = 100 min = 0 }
\t\t\t}
\t\t}
\t\tprerequisite = { focus = FRA_reorganize_algiers_pcf_group }
\t\tx = 29
\t\ty = 3
\t}''',
'FRA_expand_inland_municipal_councils': '''\tfocus = {
\t\tid = FRA_expand_inland_municipal_councils
\t\tcost = 2
\t\ticon = GFX_goal_unknown
\t\tcompletion_reward = {
\t\t\tlog = "[GetLogRoot]: Focus Completed FRA_expand_inland_municipal_councils"
\t\t\tALG = {
\t\t\t\tif = { limit = { has_idea = ALG_low_commune_coverage } swap_ideas = { remove_idea = ALG_low_commune_coverage add_idea = ALG_low_commune_coverage_2 } }
\t\t\t\tcustom_effect_tooltip = TNW_dev_bur_prog_rise_tt
\t\t\t\tadd_to_variable = { var = TNW_Bureaucracy_value value = 6 }
\t\t\t\tclamp_variable = { var = TNW_Bureaucracy_value max = 100 min = 0 }
\t\t\t}
\t\t}
\t\tprerequisite = { focus = FRA_reorganize_algiers_pcf_group focus = FRA_formalize_overseas_territory_office }
\t\tx = 31
\t\ty = 3
\t}''',
'FRA_algerian_migrant_registration': '''\tfocus = {
\t\tid = FRA_algerian_migrant_registration
\t\tcost = 2
\t\ticon = GFX_goal_unknown
\t\tcompletion_reward = {
\t\t\tlog = "[GetLogRoot]: Focus Completed FRA_algerian_migrant_registration"
\t\t\tALG = {
\t\t\t\tcustom_effect_tooltip = TNW_dev_edu_prog_rise_tt
\t\t\t\tadd_to_variable = { var = TNW_Literacy_value value = 8 }
\t\t\t\tclamp_variable = { var = TNW_Literacy_value max = 100 min = 0 }
\t\t\t}
\t\t}
\t\tprerequisite = { focus = FRA_formalize_overseas_territory_office }
\t\tx = 33
\t\ty = 3
\t}''',
'FRA_expand_arab_national_guard': '''\tfocus = {
\t\tid = FRA_expand_arab_national_guard
\t\tcost = 2
\t\ticon = GFX_goal_unknown
\t\tcompletion_reward = {
\t\t\tlog = "[GetLogRoot]: Focus Completed FRA_expand_arab_national_guard"
\t\t\tALG = {
\t\t\t\tarmy_experience = 15
\t\t\t\tcustom_effect_tooltip = TNW_dev_bur_prog_rise_tt
\t\t\t\tadd_to_variable = { var = TNW_Bureaucracy_value value = 4 }
\t\t\t\tclamp_variable = { var = TNW_Bureaucracy_value max = 100 min = 0 }
\t\t\t}
\t\t}
\t\tprerequisite = { focus = FRA_partial_election_of_guides }
\t\tprerequisite = { focus = FRA_expand_inland_municipal_councils }
\t\tx = 30
\t\ty = 4
\t}''',
'FRA_reorganize_algiers_legion': '''\tfocus = {
\t\tid = FRA_reorganize_algiers_legion
\t\tcost = 2
\t\ticon = GFX_goal_unknown
\t\tcompletion_reward = {
\t\t\tlog = "[GetLogRoot]: Focus Completed FRA_reorganize_algiers_legion"
\t\t\tALG = {
\t\t\t\tarmy_experience = 15
\t\t\t\tcustom_effect_tooltip = TNW_dev_bur_prog_rise_tt
\t\t\t\tadd_to_variable = { var = TNW_Bureaucracy_value value = 4 }
\t\t\t\tclamp_variable = { var = TNW_Bureaucracy_value max = 100 min = 0 }
\t\t\t}
\t\t}
\t\tprerequisite = { focus = FRA_expand_inland_municipal_councils }
\t\tprerequisite = { focus = FRA_algerian_migrant_registration }
\t\tx = 32
\t\ty = 4
\t}''',
'FRA_align_overseas_conscription': '''\tfocus = {
\t\tid = FRA_align_overseas_conscription
\t\tcost = 2
\t\ticon = GFX_goal_unknown
\t\tcompletion_reward = {
\t\t\tlog = "[GetLogRoot]: Focus Completed FRA_align_overseas_conscription"
\t\t\tALG = {
\t\t\t\tif = { limit = { has_idea = ALG_islamist_separatist_specter_2 } swap_ideas = { remove_idea = ALG_islamist_separatist_specter_2 add_idea = ALG_islamist_separatist_specter_3 } }
\t\t\t\tarmy_experience = 10
\t\t\t\tcustom_effect_tooltip = TNW_dev_bur_prog_rise_tt
\t\t\t\tadd_to_variable = { var = TNW_Bureaucracy_value value = 6 }
\t\t\t\tclamp_variable = { var = TNW_Bureaucracy_value max = 100 min = 0 }
\t\t\t}
\t\t}
\t\tprerequisite = { focus = FRA_expand_arab_national_guard focus = FRA_reorganize_algiers_legion }
\t\tx = 31
\t\ty = 5
\t}''',
'FRA_renegotiate_algiers_finances': '''\tfocus = {
\t\tid = FRA_renegotiate_algiers_finances
\t\tcost = 2
\t\ticon = GFX_goal_unknown
\t\tcompletion_reward = {
\t\t\tlog = "[GetLogRoot]: Focus Completed FRA_renegotiate_algiers_finances"
\t\t\tcustom_effect_tooltip = FRA_capital_reserves_gain_tt
\t\t\tadd_to_variable = { var = capital_reserves value = 4 }
\t\t\tALG = {
\t\t\t\tcustom_effect_tooltip = ALG_constantine_var_tt
\t\t\t\tadd_to_variable = { var = ALG_extra_trade_to_overlord_var value = 0.05 }
\t\t\t\tcustom_effect_tooltip = TNW_dev_wel_prog_rise_tt
\t\t\t\tadd_to_variable = { var = TNW_Affluence_value value = 6 }
\t\t\t\tclamp_variable = { var = TNW_Affluence_value max = 100 min = 0 }
\t\t\t}
\t\t}
\t\tprerequisite = { focus = FRA_align_overseas_conscription }
\t\tx = 30
\t\ty = 6
\t}''',
'FRA_empower_algerian_commissariat': '''\tfocus = {
\t\tid = FRA_empower_algerian_commissariat
\t\tcost = 2
\t\ticon = GFX_goal_unknown
\t\tcompletion_reward = {
\t\t\tlog = "[GetLogRoot]: Focus Completed FRA_empower_algerian_commissariat"
\t\t\tALG = {
\t\t\t\tif = { limit = { has_idea = ALG_multiple_administration_2 } swap_ideas = { remove_idea = ALG_multiple_administration_2 add_idea = ALG_multiple_administration_3 } }
\t\t\t\tcustom_effect_tooltip = TNW_dev_bur_prog_rise_tt
\t\t\t\tadd_to_variable = { var = TNW_Bureaucracy_value value = 8 }
\t\t\t\tclamp_variable = { var = TNW_Bureaucracy_value max = 100 min = 0 }
\t\t\t}
\t\t}
\t\tprerequisite = { focus = FRA_align_overseas_conscription }
\t\tx = 32
\t\ty = 6
\t}''',
'FRA_curb_migrant_committee': '''\tfocus = {
\t\tid = FRA_curb_migrant_committee
\t\tcost = 2
\t\ticon = GFX_goal_unknown
\t\tcompletion_reward = {
\t\t\tlog = "[GetLogRoot]: Focus Completed FRA_curb_migrant_committee"
\t\t\tALG = {
\t\t\t\tremove_ideas = ALG_multiple_administration_3
\t\t\t\tcustom_effect_tooltip = TNW_dev_bur_prog_rise_tt
\t\t\t\tadd_to_variable = { var = TNW_Bureaucracy_value value = 6 }
\t\t\t\tclamp_variable = { var = TNW_Bureaucracy_value max = 100 min = 0 }
\t\t\t}
\t\t}
\t\tprerequisite = { focus = FRA_empower_algerian_commissariat }
\t\tx = 31
\t\ty = 7
\t}''',
'FRA_algerian_all_peoples_committee': '''\tfocus = {
\t\tid = FRA_algerian_all_peoples_committee
\t\tcost = 2
\t\ticon = GFX_goal_unknown
\t\tcompletion_reward = {
\t\t\tlog = "[GetLogRoot]: Focus Completed FRA_algerian_all_peoples_committee"
\t\t\tALG = {
\t\t\t\tif = { limit = { has_idea = ALG_low_commune_coverage_2 } swap_ideas = { remove_idea = ALG_low_commune_coverage_2 add_idea = ALG_low_commune_coverage_3 } }
\t\t\t\tcustom_effect_tooltip = TNW_dev_bur_prog_rise_tt
\t\t\t\tadd_to_variable = { var = TNW_Bureaucracy_value value = 8 }
\t\t\t\tclamp_variable = { var = TNW_Bureaucracy_value max = 100 min = 0 }
\t\t\t}
\t\t}
\t\tprerequisite = { focus = FRA_empower_algerian_commissariat }
\t\tx = 33
\t\ty = 7
\t}''',
'FRA_north_coast_food_self_sufficiency': '''\tfocus = {
\t\tid = FRA_north_coast_food_self_sufficiency
\t\tcost = 2
\t\ticon = GFX_goal_unknown
\t\tcompletion_reward = {
\t\t\tlog = "[GetLogRoot]: Focus Completed FRA_north_coast_food_self_sufficiency"
\t\t\tALG = {
\t\t\t\tcustom_effect_tooltip = TNW_dev_agr_prog_rise_tt
\t\t\t\tadd_to_variable = { var = TNW_Agriculture_value value = 8 }
\t\t\t\tclamp_variable = { var = TNW_Agriculture_value max = 100 min = 0 }
\t\t\t}
\t\t}
\t\tprerequisite = { focus = FRA_renegotiate_algiers_finances }
\t\tx = 30
\t\ty = 8
\t}''',
'FRA_religious_affairs_algiers_office': '''\tfocus = {
\t\tid = FRA_religious_affairs_algiers_office
\t\tcost = 2
\t\ticon = GFX_goal_unknown
\t\tcompletion_reward = {
\t\t\tlog = "[GetLogRoot]: Focus Completed FRA_religious_affairs_algiers_office"
\t\t\tcustom_effect_tooltip = TNW_dev_edu_prog_rise_tt
\t\t\tadd_to_variable = { var = TNW_Literacy_value value = 6 }
\t\t\tclamp_variable = { var = TNW_Literacy_value max = 100 min = 0 }
\t\t\tALG = {
\t\t\t\tremove_ideas = ALG_traces_of_forgotten_years_3
\t\t\t\tremove_ideas = ALG_islamist_separatist_specter_3
\t\t\t\tremove_ideas = ALG_low_commune_coverage_3
\t\t\t\tcustom_effect_tooltip = TNW_dev_edu_prog_rise_tt
\t\t\t\tadd_to_variable = { var = TNW_Literacy_value value = 8 }
\t\t\t\tclamp_variable = { var = TNW_Literacy_value max = 100 min = 0 }
\t\t\t}
\t\t}
\t\tprerequisite = { focus = FRA_curb_migrant_committee }
\t\tprerequisite = { focus = FRA_algerian_all_peoples_committee }
\t\tx = 32
\t\ty = 8
\t}''',
}

# 君士坦丁（10）
CONSTANTINE = {
'FRA_plan_de_constantine': '''\tfocus = {
\t\tid = FRA_plan_de_constantine
\t\tcost = 3
\t\ticon = GFX_goal_unknown
\t\tavailable = {
\t\t\tcustom_trigger_tooltip = { tooltip = FRA_capital_check_5_tt check_variable = { var = capital_reserves value = 5 compare = greater_than_or_equals } }
\t\t}
\t\tcompletion_reward = {
\t\t\tlog = "[GetLogRoot]: Focus Completed FRA_plan_de_constantine"
\t\t\tcustom_effect_tooltip = FRA_capital_cost_5_tt
\t\t\tadd_to_variable = { var = capital_reserves value = -5 }
\t\t\tset_country_flag = FRA_constantine_phase1_flag
\t\t\tunlock_decision_category_tooltip = FRA_constantine_alg_decision_category
\t\t\tALG = {
\t\t\t\tif = { limit = { has_idea = ALG_industrialization_beginnings } swap_ideas = { remove_idea = ALG_industrialization_beginnings add_idea = ALG_industrialization_beginnings_2 } }
\t\t\t\tcustom_effect_tooltip = TNW_dev_ind_prog_rise_tt
\t\t\t\tadd_to_variable = { var = TNW_Industrial_scale_value value = 8 }
\t\t\t\tclamp_variable = { var = TNW_Industrial_scale_value max = 100 min = 0 }
\t\t\t}
\t\t}
\t\tprerequisite = { focus = FRA_renegotiate_algiers_finances }
\t\tprerequisite = { focus = FRA_material_supply_balance }
\t\tx = 27
\t\ty = 7
\t}''',
'FRA_southern_land_nationalization': '''\tfocus = {
\t\tid = FRA_southern_land_nationalization
\t\tcost = 2
\t\ticon = GFX_goal_unknown
\t\tavailable = {
\t\t\tcustom_trigger_tooltip = { tooltip = FRA_capital_check_3_tt check_variable = { var = capital_reserves value = 3 compare = greater_than_or_equals } }
\t\t}
\t\tcompletion_reward = {
\t\t\tlog = "[GetLogRoot]: Focus Completed FRA_southern_land_nationalization"
\t\t\tcustom_effect_tooltip = FRA_capital_cost_3_tt
\t\t\tadd_to_variable = { var = capital_reserves value = -3 }
\t\t\tALG = {
\t\t\t\tif = { limit = { has_idea = ALG_rural_poverty } swap_ideas = { remove_idea = ALG_rural_poverty add_idea = ALG_rural_poverty_2 } }
\t\t\t\tcustom_effect_tooltip = TNW_dev_agr_prog_rise_tt
\t\t\t\tadd_to_variable = { var = TNW_Agriculture_value value = 8 }
\t\t\t\tclamp_variable = { var = TNW_Agriculture_value max = 100 min = 0 }
\t\t\t}
\t\t}
\t\tprerequisite = { focus = FRA_plan_de_constantine }
\t\tx = 26
\t\ty = 8
\t}''',
'FRA_atlas_north_waterworks': '''\tfocus = {
\t\tid = FRA_atlas_north_waterworks
\t\tcost = 2
\t\ticon = GFX_goal_unknown
\t\tavailable = {
\t\t\tcustom_trigger_tooltip = { tooltip = FRA_capital_check_4_tt check_variable = { var = capital_reserves value = 4 compare = greater_than_or_equals } }
\t\t}
\t\tcompletion_reward = {
\t\t\tlog = "[GetLogRoot]: Focus Completed FRA_atlas_north_waterworks"
\t\t\tcustom_effect_tooltip = FRA_capital_cost_4_tt
\t\t\tadd_to_variable = { var = capital_reserves value = -4 }
\t\t\tALG = {
\t\t\t\tif = { limit = { has_idea = ALG_rural_poverty_2 } swap_ideas = { remove_idea = ALG_rural_poverty_2 add_idea = ALG_rural_poverty_3 } }
\t\t\t\tcustom_effect_tooltip = TNW_dev_agr_prog_rise_tt
\t\t\t\tadd_to_variable = { var = TNW_Agriculture_value value = 6 }
\t\t\t\tclamp_variable = { var = TNW_Agriculture_value max = 100 min = 0 }
\t\t\t}
\t\t}
\t\tprerequisite = { focus = FRA_plan_de_constantine }
\t\tx = 28
\t\ty = 8
\t}''',
'FRA_port_construction_urbanization': '''\tfocus = {
\t\tid = FRA_port_construction_urbanization
\t\tcost = 2
\t\ticon = GFX_goal_unknown
\t\tcompletion_reward = {
\t\t\tlog = "[GetLogRoot]: Focus Completed FRA_port_construction_urbanization"
\t\t\tcustom_effect_tooltip = FRA_capital_reserves_gain_tt
\t\t\tadd_to_variable = { var = capital_reserves value = 6 }
\t\t\tset_country_flag = FRA_constantine_phase2_flag
\t\t\tunlock_decision_category_tooltip = FRA_constantine_alg_decision_category
\t\t\tALG = {
\t\t\t\tcustom_effect_tooltip = TNW_dev_ind_prog_rise_tt
\t\t\t\tadd_to_variable = { var = TNW_Industrial_scale_value value = 8 }
\t\t\t\tclamp_variable = { var = TNW_Industrial_scale_value max = 100 min = 0 }
\t\t\t}
\t\t}
\t\tprerequisite = { focus = FRA_southern_land_nationalization }
\t\tprerequisite = { focus = FRA_atlas_north_waterworks }
\t\tx = 27
\t\ty = 9
\t}''',
'FRA_survey_sahara_resources': '''\tfocus = {
\t\tid = FRA_survey_sahara_resources
\t\tcost = 2
\t\ticon = GFX_goal_unknown
\t\tcompletion_reward = {
\t\t\tlog = "[GetLogRoot]: Focus Completed FRA_survey_sahara_resources"
\t\t\tcustom_effect_tooltip = FRA_capital_reserves_gain_tt
\t\t\tadd_to_variable = { var = capital_reserves value = 3 }
\t\t\tALG = {
\t\t\t\tcustom_effect_tooltip = TNW_dev_ind_prog_rise_tt
\t\t\t\tadd_to_variable = { var = TNW_Industrial_scale_value value = 6 }
\t\t\t\tclamp_variable = { var = TNW_Industrial_scale_value max = 100 min = 0 }
\t\t\t}
\t\t}
\t\tprerequisite = { focus = FRA_port_construction_urbanization }
\t\tx = 25
\t\ty = 10
\t}''',
'FRA_local_education_dual_track': '''\tfocus = {
\t\tid = FRA_local_education_dual_track
\t\tcost = 2
\t\ticon = GFX_goal_unknown
\t\tcompletion_reward = {
\t\t\tlog = "[GetLogRoot]: Focus Completed FRA_local_education_dual_track"
\t\t\tcustom_effect_tooltip = TNW_dev_edu_prog_rise_tt
\t\t\tadd_to_variable = { var = TNW_Literacy_value value = 6 }
\t\t\tclamp_variable = { var = TNW_Literacy_value max = 100 min = 0 }
\t\t\tALG = {
\t\t\t\tif = { limit = { has_idea = ALG_traces_of_forgotten_years } swap_ideas = { remove_idea = ALG_traces_of_forgotten_years add_idea = ALG_traces_of_forgotten_years_2 } }
\t\t\t\tif = { limit = { has_idea = ALG_islamist_separatist_specter } swap_ideas = { remove_idea = ALG_islamist_separatist_specter add_idea = ALG_islamist_separatist_specter_2 } }
\t\t\t\tcustom_effect_tooltip = TNW_dev_edu_prog_rise_tt
\t\t\t\tadd_to_variable = { var = TNW_Literacy_value value = 8 }
\t\t\t\tclamp_variable = { var = TNW_Literacy_value max = 100 min = 0 }
\t\t\t}
\t\t}
\t\tprerequisite = { focus = FRA_port_construction_urbanization }
\t\tx = 29
\t\ty = 10
\t}''',
'FRA_split_major_communes': '''\tfocus = {
\t\tid = FRA_split_major_communes
\t\tcost = 2
\t\ticon = GFX_goal_unknown
\t\tcompletion_reward = {
\t\t\tlog = "[GetLogRoot]: Focus Completed FRA_split_major_communes"
\t\t\tcustom_effect_tooltip = TNW_dev_bur_prog_rise_tt
\t\t\tadd_to_variable = { var = TNW_Bureaucracy_value value = 6 }
\t\t\tclamp_variable = { var = TNW_Bureaucracy_value max = 100 min = 0 }
\t\t\tset_country_flag = FRA_constantine_phase3_flag
\t\t\tunlock_decision_category_tooltip = FRA_constantine_alg_decision_category
\t\t\tALG = {
\t\t\t\tcustom_effect_tooltip = TNW_dev_bur_prog_rise_tt
\t\t\t\tadd_to_variable = { var = TNW_Bureaucracy_value value = 8 }
\t\t\t\tclamp_variable = { var = TNW_Bureaucracy_value max = 100 min = 0 }
\t\t\t}
\t\t}
\t\tprerequisite = { focus = FRA_port_construction_urbanization }
\t\tx = 27
\t\ty = 10
\t}''',
'FRA_trans_sahara_project': '''\tfocus = {
\t\tid = FRA_trans_sahara_project
\t\tcost = 2
\t\ticon = GFX_goal_unknown
\t\tavailable = {
\t\t\tcustom_trigger_tooltip = { tooltip = FRA_capital_check_5_tt check_variable = { var = capital_reserves value = 5 compare = greater_than_or_equals } }
\t\t}
\t\tcompletion_reward = {
\t\t\tlog = "[GetLogRoot]: Focus Completed FRA_trans_sahara_project"
\t\t\tcustom_effect_tooltip = FRA_capital_cost_5_tt
\t\t\tadd_to_variable = { var = capital_reserves value = -5 }
\t\t\tALG = {
\t\t\t\tif = { limit = { has_idea = ALG_industrialization_beginnings_2 } swap_ideas = { remove_idea = ALG_industrialization_beginnings_2 add_idea = ALG_industrialization_beginnings_3 } }
\t\t\t\tcustom_effect_tooltip = TNW_dev_ind_prog_rise_tt
\t\t\t\tadd_to_variable = { var = TNW_Industrial_scale_value value = 6 }
\t\t\t\tclamp_variable = { var = TNW_Industrial_scale_value max = 100 min = 0 }
\t\t\t}
\t\t}
\t\tprerequisite = { focus = FRA_survey_sahara_resources }
\t\tprerequisite = { focus = FRA_split_major_communes }
\t\tx = 26
\t\ty = 11
\t}''',
'FRA_industrialize_southern_farmers': '''\tfocus = {
\t\tid = FRA_industrialize_southern_farmers
\t\tcost = 2
\t\ticon = GFX_goal_unknown
\t\tcompletion_reward = {
\t\t\tlog = "[GetLogRoot]: Focus Completed FRA_industrialize_southern_farmers"
\t\t\tcustom_effect_tooltip = FRA_capital_reserves_gain_tt
\t\t\tadd_to_variable = { var = capital_reserves value = 5 }
\t\t\tALG = {
\t\t\t\tif = { limit = { has_idea = ALG_rural_poverty_2 } swap_ideas = { remove_idea = ALG_rural_poverty_2 add_idea = ALG_rural_poverty_3 } }
\t\t\t\tcustom_effect_tooltip = TNW_dev_agr_prog_rise_tt
\t\t\t\tadd_to_variable = { var = TNW_Agriculture_value value = 8 }
\t\t\t\tclamp_variable = { var = TNW_Agriculture_value max = 100 min = 0 }
\t\t\t}
\t\t}
\t\tprerequisite = { focus = FRA_local_education_dual_track }
\t\tprerequisite = { focus = FRA_split_major_communes }
\t\tx = 28
\t\ty = 11
\t}''',
'FRA_develop_sahara_oil_gas': '''\tfocus = {
\t\tid = FRA_develop_sahara_oil_gas
\t\tcost = 3
\t\ticon = GFX_goal_unknown
\t\tcompletion_reward = {
\t\t\tlog = "[GetLogRoot]: Focus Completed FRA_develop_sahara_oil_gas"
\t\t\tcustom_effect_tooltip = FRA_capital_reserves_gain_tt
\t\t\tadd_to_variable = { var = capital_reserves value = 10 }
\t\t\tALG = {
\t\t\t\tremove_ideas = ALG_industrialization_beginnings_3
\t\t\t\tremove_ideas = ALG_rural_poverty_3
\t\t\t\tcustom_effect_tooltip = TNW_dev_ind_prog_rise_tt
\t\t\t\tadd_to_variable = { var = TNW_Industrial_scale_value value = 8 }
\t\t\t\tclamp_variable = { var = TNW_Industrial_scale_value max = 100 min = 0 }
\t\t\t}
\t\t}
\t\tprerequisite = { focus = FRA_trans_sahara_project }
\t\tprerequisite = { focus = FRA_industrialize_southern_farmers }
\t\tx = 27
\t\ty = 12
\t}''',
}

for fid, body in POLITICAL.items():
    txt = replace_focus(txt, fid, body)
for fid, body in CONSTANTINE.items():
    txt = replace_focus(txt, fid, body)

save(path, txt)
save(os.path.join(AL, REL), txt)
print('FOCUS APPLY OK: %d political + %d constantine' % (len(POLITICAL), len(CONSTANTINE)))
