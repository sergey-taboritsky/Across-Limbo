# -*- coding: utf-8 -*-
"""R131：乡村贫困/工业化起步扩到 4 层，北部海岸粮食自给消一层。"""
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def crlf(s):
    return s.replace('\n', '\r\n')

def apply(path, pairs):
    p = os.path.join(REPO, path)
    raw = open(p, 'rb').read()
    assert not raw.startswith(b'\xef\xbb\xbf'), path + ' must be no-BOM'
    s = raw.decode('utf-8')
    assert '\r\n' in s and s.replace('\r\n', '').count('\n') == 0, path + ' must be pure CRLF'
    for old, new, label in pairs:
        old, new = crlf(old), crlf(new)
        n = s.count(old)
        assert n == 1, '%s: expected 1 occurrence, got %d' % (label, n)
        s = s.replace(old, new, 1)
    open(p, 'wb').write(s.encode('utf-8'))
    print('applied', path, len(pairs), 'replacements')

ideas = [
    (
        '\t\t# 乡村贫困：第3级（debuff接近消除）\n'
        '\t\tALG_rural_poverty_3 = {\n'
        '\t\t\tname = ALG_rural_poverty\n'
        '\t\t\tremoval_cost = -1\n'
        '\t\t\tmodifier = {\n'
        '\t\t\t\tconsumer_goods_factor = 0.02\n'
        '\t\t\t\tmonthly_population = -0.01\n'
        '\t\t\t\tsupply_factor = -0.01\n'
        '\t\t\t\tproduction_factory_efficiency_gain_factor = -0.01\n'
        '\t\t\t\tcommunism_acceptance = -0.02\n'
        '\t\t\t\tresistance_growth = 0.01\n'
        '\t\t\t}\n'
        '\t\t}\n',
        '\t\t# 乡村贫困：第3级（残余debuff）\n'
        '\t\tALG_rural_poverty_3 = {\n'
        '\t\t\tname = ALG_rural_poverty\n'
        '\t\t\tremoval_cost = -1\n'
        '\t\t\tmodifier = {\n'
        '\t\t\t\tconsumer_goods_factor = 0.03\n'
        '\t\t\t\tmonthly_population = -0.02\n'
        '\t\t\t\tsupply_factor = -0.02\n'
        '\t\t\t\tproduction_factory_efficiency_gain_factor = -0.02\n'
        '\t\t\t\tcommunism_acceptance = -0.03\n'
        '\t\t\t\tresistance_growth = 0.02\n'
        '\t\t\t}\n'
        '\t\t}\n'
        '\t\t# 乡村贫困：第4级（微量残余，等最终国策彻底移除）\n'
        '\t\tALG_rural_poverty_4 = {\n'
        '\t\t\tname = ALG_rural_poverty\n'
        '\t\t\tremoval_cost = -1\n'
        '\t\t\tmodifier = {\n'
        '\t\t\t\tconsumer_goods_factor = 0.01\n'
        '\t\t\t\tmonthly_population = -0.01\n'
        '\t\t\t\tsupply_factor = -0.01\n'
        '\t\t\t\tproduction_factory_efficiency_gain_factor = -0.01\n'
        '\t\t\t\tcommunism_acceptance = -0.01\n'
        '\t\t\t\tresistance_growth = 0.01\n'
        '\t\t\t}\n'
        '\t\t}\n',
        'rural_poverty_3 + _4',
    ),
    (
        '\t\t# 工业化起步：第3级（debuff接近消除）\n'
        '\t\tALG_industrialization_beginnings_3 = {\n'
        '\t\t\tname = ALG_industrialization_beginnings\n'
        '\t\t\tremoval_cost = -1\n'
        '\t\t\tmodifier = {\n'
        '\t\t\t\tproduction_speed_buildings_factor = -0.03\n'
        '\t\t\t\tindustrial_capacity_factory = -0.02\n'
        '\t\t\t\tproduction_factory_max_efficiency_factor = -0.02\n'
        '\t\t\t\trepair_speed_factor = -0.02\n'
        '\t\t\t\tconsumer_goods_factor = 0.01\n'
        '\t\t\t\tproduction_factory_efficiency_gain_factor = -0.01\n'
        '\t\t\t}\n'
        '\t\t}\n',
        '\t\t# 工业化起步：第3级（残余debuff）\n'
        '\t\tALG_industrialization_beginnings_3 = {\n'
        '\t\t\tname = ALG_industrialization_beginnings\n'
        '\t\t\tremoval_cost = -1\n'
        '\t\t\tmodifier = {\n'
        '\t\t\t\tproduction_speed_buildings_factor = -0.04\n'
        '\t\t\t\tindustrial_capacity_factory = -0.03\n'
        '\t\t\t\tproduction_factory_max_efficiency_factor = -0.03\n'
        '\t\t\t\trepair_speed_factor = -0.03\n'
        '\t\t\t\tconsumer_goods_factor = 0.02\n'
        '\t\t\t\tproduction_factory_efficiency_gain_factor = -0.02\n'
        '\t\t\t}\n'
        '\t\t}\n'
        '\t\t# 工业化起步：第4级（微量残余，等最终国策彻底移除）\n'
        '\t\tALG_industrialization_beginnings_4 = {\n'
        '\t\t\tname = ALG_industrialization_beginnings\n'
        '\t\t\tremoval_cost = -1\n'
        '\t\t\tmodifier = {\n'
        '\t\t\t\tproduction_speed_buildings_factor = -0.02\n'
        '\t\t\t\tindustrial_capacity_factory = -0.01\n'
        '\t\t\t\tproduction_factory_max_efficiency_factor = -0.01\n'
        '\t\t\t\trepair_speed_factor = -0.01\n'
        '\t\t\t\tconsumer_goods_factor = 0.01\n'
        '\t\t\t\tproduction_factory_efficiency_gain_factor = -0.01\n'
        '\t\t\t}\n'
        '\t\t}\n',
        'industrialization_beginnings_3 + _4',
    ),
]

focus = [
    (
        '\t\t\t\tif = { limit = { has_idea = ALG_rural_poverty } swap_ideas = { remove_idea = ALG_rural_poverty add_idea = ALG_rural_poverty_2 } }\n'
        '\t\t\t\tcustom_effect_tooltip = TNW_dev_agr_prog_rise_tt\n'
        '\t\t\t\tadd_to_variable = { var = TNW_Agriculture_value value = 8 }\n'
        '\t\t\t\tclamp_variable = { var = TNW_Agriculture_value max = 100 min = 0 }\n'
        '\t\t\t}\n'
        '\t\t}\n'
        '\t\tprerequisite = { focus = FRA_plan_de_constantine }\n',
        '\t\t\t\tif = { limit = { has_idea = ALG_rural_poverty } swap_ideas = { remove_idea = ALG_rural_poverty add_idea = ALG_rural_poverty_2 } }\n'
        '\t\t\t\tif = { limit = { has_idea = ALG_rural_poverty_2 } swap_ideas = { remove_idea = ALG_rural_poverty_2 add_idea = ALG_rural_poverty_3 } }\n'
        '\t\t\t\tcustom_effect_tooltip = TNW_dev_agr_prog_rise_tt\n'
        '\t\t\t\tadd_to_variable = { var = TNW_Agriculture_value value = 8 }\n'
        '\t\t\t\tclamp_variable = { var = TNW_Agriculture_value max = 100 min = 0 }\n'
        '\t\t\t}\n'
        '\t\t}\n'
        '\t\tprerequisite = { focus = FRA_plan_de_constantine }\n',
        'southern_land_nationalization rural 1->2 + 2->3',
    ),
    (
        '\t\t\t\tif = { limit = { has_idea = ALG_rural_poverty_2 } swap_ideas = { remove_idea = ALG_rural_poverty_2 add_idea = ALG_rural_poverty_3 } }\n'
        '\t\t\t\tcustom_effect_tooltip = TNW_dev_agr_prog_rise_tt\n'
        '\t\t\t\tadd_to_variable = { var = TNW_Agriculture_value value = 6 }\n'
        '\t\t\t\tclamp_variable = { var = TNW_Agriculture_value max = 100 min = 0 }\n'
        '\t\t\t}\n'
        '\t\t}\n'
        '\t\tprerequisite = { focus = FRA_plan_de_constantine }\n',
        '\t\t\t\tif = { limit = { has_idea = ALG_rural_poverty_2 } swap_ideas = { remove_idea = ALG_rural_poverty_2 add_idea = ALG_rural_poverty_3 } }\n'
        '\t\t\t\tif = { limit = { has_idea = ALG_rural_poverty_3 } swap_ideas = { remove_idea = ALG_rural_poverty_3 add_idea = ALG_rural_poverty_4 } }\n'
        '\t\t\t\tcustom_effect_tooltip = TNW_dev_agr_prog_rise_tt\n'
        '\t\t\t\tadd_to_variable = { var = TNW_Agriculture_value value = 6 }\n'
        '\t\t\t\tclamp_variable = { var = TNW_Agriculture_value max = 100 min = 0 }\n'
        '\t\t\t}\n'
        '\t\t}\n'
        '\t\tprerequisite = { focus = FRA_plan_de_constantine }\n',
        'atlas_north_waterworks rural 2->3 + 3->4',
    ),
    (
        '\t\t\tALG = {\n'
        '\t\t\t\tcustom_effect_tooltip = TNW_dev_agr_prog_rise_tt\n'
        '\t\t\t\tadd_to_variable = { var = TNW_Agriculture_value value = 8 }\n'
        '\t\t\t\tclamp_variable = { var = TNW_Agriculture_value max = 100 min = 0 }\n'
        '\t\t\t}\n'
        '\t\t}\n'
        '\t\tprerequisite = { focus = FRA_renegotiate_algiers_finances }\n',
        '\t\t\tALG = {\n'
        '\t\t\t\tif = { limit = { has_idea = ALG_rural_poverty } swap_ideas = { remove_idea = ALG_rural_poverty add_idea = ALG_rural_poverty_2 } }\n'
        '\t\t\t\tcustom_effect_tooltip = TNW_dev_agr_prog_rise_tt\n'
        '\t\t\t\tadd_to_variable = { var = TNW_Agriculture_value value = 8 }\n'
        '\t\t\t\tclamp_variable = { var = TNW_Agriculture_value max = 100 min = 0 }\n'
        '\t\t\t}\n'
        '\t\t}\n'
        '\t\tprerequisite = { focus = FRA_renegotiate_algiers_finances }\n',
        'north_coast_food_self_sufficiency rural 1->2',
    ),
    (
        '\t\t\t\tif = { limit = { has_idea = ALG_rural_poverty_2 } swap_ideas = { remove_idea = ALG_rural_poverty_2 add_idea = ALG_rural_poverty_3 } }\n'
        '\t\t\t\tcustom_effect_tooltip = TNW_dev_agr_prog_rise_tt\n'
        '\t\t\t\tadd_to_variable = { var = TNW_Agriculture_value value = 8 }\n'
        '\t\t\t\tclamp_variable = { var = TNW_Agriculture_value max = 100 min = 0 }\n'
        '\t\t\t}\n'
        '\t\t}\n'
        '\t\tprerequisite = { focus = FRA_local_education_dual_track }\n',
        '\t\t\t\tif = { limit = { has_idea = ALG_rural_poverty_3 } swap_ideas = { remove_idea = ALG_rural_poverty_3 add_idea = ALG_rural_poverty_4 } }\n'
        '\t\t\t\tif = { limit = { has_idea = ALG_industrialization_beginnings_3 } swap_ideas = { remove_idea = ALG_industrialization_beginnings_3 add_idea = ALG_industrialization_beginnings_4 } }\n'
        '\t\t\t\tcustom_effect_tooltip = TNW_dev_agr_prog_rise_tt\n'
        '\t\t\t\tadd_to_variable = { var = TNW_Agriculture_value value = 8 }\n'
        '\t\t\t\tclamp_variable = { var = TNW_Agriculture_value max = 100 min = 0 }\n'
        '\t\t\t}\n'
        '\t\t}\n'
        '\t\tprerequisite = { focus = FRA_local_education_dual_track }\n',
        'industrialize_southern_farmers rural 3->4 + industrial 3->4',
    ),
    (
        '\t\t\t\tremove_ideas = ALG_industrialization_beginnings_3\n'
        '\t\t\t\tremove_ideas = ALG_rural_poverty_3\n',
        '\t\t\t\tremove_ideas = ALG_industrialization_beginnings_3\n'
        '\t\t\t\tremove_ideas = ALG_industrialization_beginnings_4\n'
        '\t\t\t\tremove_ideas = ALG_rural_poverty_3\n'
        '\t\t\t\tremove_ideas = ALG_rural_poverty_4\n',
        'develop_sahara_oil_gas remove both ladders',
    ),
]

apply('common/ideas/TNW_ALG_ideas.txt', ideas)
apply('common/national_focus/TNW_FRA_FocusTree.txt', focus)
