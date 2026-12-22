#!/usr/bin/env python3
"""R138: 用新注册批通用图标回填 GFX_goal_unknown，并升级已有图标。

- 回填表：210 个空图标国策，逐项指定 stem。
- 升级表：已有通用图标但存在更贴切新图标的国策，逐项指定 stem。
- 只改 focus 块内的 icon 行，保留原缩进；仓库与 AL_HBS 双写，字节规约不变。
"""
import re
from pathlib import Path

ROOT = Path("C:/Users/edwar/Documents/GitHub/Across-Limbo")
AL = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")
NF = Path("common/national_focus")

FILL = {
    # AFF 49
    "AFF_war_outbreak": "big_news", "AFF_war_eastern_front": "offensive_army",
    "AFF_war_home_front": "civil_service", "AFF_war_economy": "economic_control",
    "AFF_war_foreign": "entente_arms_trade", "AFF_war_brisbane_port": "nested_fortifications",
    "AFF_war_indian_ocean_route": "bluewater_navy", "AFF_war_refugee_relief": "refugee_management",
    "AFF_war_manifest_rule": "civil_service", "AFF_war_relief_inspection": "agricultural_aid",
    "AFF_war_rail_timetable": "railroad_to_the_sea", "AFF_war_supply_ledger": "planning_bonus",
    "AFF_war_insurance_local": "capitalist_system", "AFF_war_home_order": "enlist_the_police",
    "AFF_war_warden_network": "secret_police", "AFF_war_quota_board": "state_economy",
    "AFF_war_freight_settlement": "production", "AFF_war_economy_stable": "economic_control",
    "AFF_war_front_supply_table": "planning_bonus", "AFF_war_appeal_archive": "civil_service",
    "AFF_war_production_review": "production", "AFF_war_manifest_archive": "civil_service",
    "AFF_war_front_settlement": "moving_forward", "AFF_war_home_settlement": "civil_service",
    "AFF_war_economy_settlement": "economic_control", "AFF_war_foreign_settlement": "entente_arms_trade",
    "AFF_lib_repeal_controls": "capitalist_system", "AFF_country_farm_subsidy": "agricultural_aid",
    "AFF_country_state_rights": "federalist_conference", "AFF_dlp_arbitration": "constitutional_guarantees",
    "AFF_rad_rally_rules": "secret_police", "AFF_country_freight_rate": "railroad_to_the_sea",
    "AFF_dlp_school_report": "civil_service", "AFF_country_tariff_court": "constitutional_guarantees",
    "AFF_dlp_welfare_levy": "state_economy", "AFF_shared_liberal_legacy": "capitalist_system",
    "AFF_country_cabinet_programme": "government_centralised_icon", "AFF_dlp_cabinet_programme": "government_icon",
    "AFF_shared_party_machine": "conspiracy", "AFF_econ_repeal_controls": "capitalist_system",
    "AFF_mil_elite_doctrine": "bluewater_navy", "AFF_mil_ballot_country": "army_guy",
    "AFF_mil_ballot_dlp": "army_guy_2", "AFF_mil_ballot_radical": "offensive_army",
    "AFF_mil_special_selection": "army_guy_2", "AFF_econ_guild_charter": "syndicalist_workers",
    "AFF_dip_moscow_committee": "red_star", "AFF_econ_defence_contracts": "munitions_factories",
    "AFF_postwar_cold_war_alignment": "burning_globe",
    # AST 28
    "AST_war_cabinet_war_aims": "national_mobilization", "AST_war_indian_ocean_route": "bluewater_navy",
    "AST_war_eastern_front": "offensive_army", "AST_war_rear_stability": "enlist_the_police",
    "AST_war_all_fronts_settled": "moving_forward", "AST_pol_alp_moderates": "government_icon",
    "AST_pol_alp_radicals": "revolution", "AST_pol_cpa_status": "socialist_constitution",
    "AST_pol_new_zealand_settlement": "new_treaty", "AST_pol_civil_rights": "constitutional_guarantees",
    "AST_pol_administration_settled": "government_icon", "AST_pol_republic_institutions": "government_centralised_icon",
    "AST_econ_war_economy_audit": "economic_control", "AST_econ_industrial_levy": "factory_complex",
    "AST_econ_skills_program": "production", "AST_econ_workshop_federations": "syndicalist_workers",
    "AST_econ_distribution_network": "state_economy", "AST_econ_price_tribunal": "constitutional_guarantees",
    "AST_econ_full_employment": "Workers_Paradise", "AST_mil_defence_review": "military_research",
    "AST_mil_model_division": "army_guy", "AST_mil_signals_corps": "radio",
    "AST_mil_indian_ocean_patrol": "bluewater_navy", "AST_mil_capability_review": "military_research",
    "AST_mil_procurement_settlement": "munitions_factories", "AST_dip_phalanstere_inquiry": "conspiracy",
    "AST_dip_economic_council_seat": "economic_control", "AST_dip_labour_charter": "Socialist_Law",
    # FRA 51
    "FRA_dissolve_rhineland_trust": "treaty_fails", "FRA_restart_damocles": "nuclear",
    "FRA_recruit_kaiser_wilhelm_fellows": "military_academy", "FRA_solve_fissile_material": "chemical_industry",
    "FRA_isotope_separation_pilot": "double_research", "FRA_invest_centrifuge": "factory_complex",
    "FRA_invest_gas_diffusion": "chemical_industry", "FRA_invest_heavy_water": "production",
    "FRA_first_plutonium_reactor": "nuclear", "FRA_conventional_detonation_tests": "nuclear",
    "FRA_criticality_experiments": "double_research", "FRA_device_one_test": "nuclear",
    "FRA_nuclear_protection_civil_defense": "skull_fortification", "FRA_nuclear_ships_aircraft": "bluewater_navy",
    "FRA_thermonuclear_experiments": "nuclear", "FRA_reorganize_algiers_pcf_group": "red_star",
    "FRA_formalize_overseas_territory_office": "government_icon", "FRA_plan_de_constantine": "develop_provinces",
    "FRA_trans_sahara_project": "develop_provinces", "FRA_merge_coops_procurement": "agricultural_aid",
    "FRA_european_unification": "new_treaty", "FRA_three_post_combine": "government_centralised_icon",
    "FRA_cut_managerial_perks": "state_economy", "FRA_workshop_plan_meeting": "production",
    "FRA_contracts_replace_levies": "economic_control", "FRA_factor_efficiency_assessment": "production",
    "FRA_industry_federation": "syndicalist_industry", "FRA_economic_arbitration_court": "constitutional_guarantees",
    "FRA_asian_frontline": "offensive_army", "FRA_support_balkan_allies": "balkan_fist",
    "FRA_final_calcutta_attempt": "offensive_army", "FRA_suppress_svoboda_in_asia_africa_latin_america": "secret_police",
    "FRA_oppose_new_reactionary_nationalism_in_sea": "national_populism", "FRA_weak_overpowering_strong_gamble": "checkmate",
    "FRA_intervene_in_burma_cambodia": "revolution_arms", "FRA_handle_uruguayan_split": "uruguayan_cooperation",
    "FRA_accept_americas_exiles": "refugee_management", "FRA_cut_andean_strategy": "develop_provinces",
    "FRA_southeast_asia_arbitration_action": "constitutional_guarantees", "FRA_konya_strategy": "offensive_army",
    "FRA_canberra_strategy": "offensive_army", "FRA_dakar_strategy": "bluewater_navy",
    "FRA_rio_strategy": "bluewater_navy", "FRA_monitor_syria_iraq_changes": "secret_agents",
    "FRA_brazil_tour": "big_news", "FRA_visit_amazon_collectivization_pilot": "agrarian_reform",
    "FRA_end_of_transition_era": "moving_forward", "FRA_council_president_treint": "government_centralised_icon",
    "FRA_integrate_bureaucracy_new_leadership": "civil_service", "FRA_stabilize_anglo_american_alliance": "new_treaty",
    "FRA_fill_domestic_vacuum_during_tour": "government_icon",
    # INS 28
    "INS_Continue_Kasimo_Plan": "planning_bonus", "INS_Support_Djuanda": "government_icon",
    "INS_Normalize_Planning_Bureau": "state_economy", "INS_Squeeze_Alien_Capital": "economic_control",
    "INS_Sumitro_Plan": "planning_bonus", "INS_Manage_New_Enterprises": "production",
    "INS_Siliwangi_Model_Division": "army_guy", "INS_Reorganize_Military_Districts": "the_military_civilian_administration",
    "INS_Self_Funded_Army": "bag_of_money", "INS_Guardian_Political_Action": "secret_agents",
    "INS_Constitutional_Challenge": "constitutional_guarantees", "INS_Sartono_Endorsement": "government_icon",
    "INS_Prioritize_Masyumi": "islamic_government", "INS_Petition_Founding_Father": "big_news",
    "INS_Purge_Federalists": "purge_opposition", "INS_Deploy_Siliwangi": "army_guy",
    "INS_Dispatch_Sudirman": "offensive_army", "INS_Amnesty_Peripheral_Fighters": "integrate_the_militia",
    "INS_End_Darul_Islam": "revolution_arms", "INS_Fathers_Deathbed": "graveyard",
    "INS_Sjahrir_Guardian": "government_icon", "INS_Internal_Council_Vote": "government_icon",
    "INS_Great_Indonesia_Territory": "burning_globe", "INS_Urgency_of_Unity": "national_mobilization",
    "INS_Interpret_Sumpah_Palapa": "constitutional_guarantees", "INS_Dust_Settles": "moving_forward",
    "INS_Propaganda_Master": "radio", "INS_Peoples_Bannerman": "red_star",
    # JAP 54
    "JAP_Life_Sustaining_First": "healthcare", "JAP_Prepare_Imminently": "nested_fortifications",
    "JAP_leaned_production": "production", "JAP_econ_path_left": "economic_control",
    "JAP_econ_path_centre": "state_economy", "JAP_econ_path_right": "capitalist_system",
    "JAP_japan_america_econ_integration": "economic_control", "JAP_reconstruction_success": "construction",
    "JAP_combined_manufacturing": "factory_complex", "JAP_japanese_deleonism": "syndicalism",
    "JAP_make_every_worker_equal": "workers_rights", "JAP_report_on_Shibukawa_incident": "big_news",
    "JAP_council_president_left": "government_icon", "JAP_council_president_right": "government_centralised_icon",
    "JAP_cite_oppression_abolishment_code": "constitutional_guarantees", "JAP_resist_pseudo_empire": "offensive_army",
    "JAP_worker_soldier_separation": "the_military_civilian_administration", "JAP_american_military_direction": "army_guy",
    "JAP_chinese_military_direction": "army_guy_2", "JAP_soldier_comradeship": "red_star_dove",
    "JAP_posthumous_analysis_of_Nigata_battle": "military_academy", "JAP_defense_initiative_whitebook": "military_research",
    "JAP_slanted_reform_direction": "economic_control", "JAP_naval_polls_high": "bluewater_navy",
    "JAP_Uno_debate_28_days": "conspiracy", "JAP_Uno_koza_school_return": "military_academy",
    "JAP_Uno_mathematical_marxist_economics": "double_research", "JAP_Uno_civil_society_school": "civil_service",
    "JAP_Uno_planned_economy": "state_economy", "JAP_Uno_full_employment_priority": "Workers_Paradise",
    "JAP_Uno_economic_cybernetics": "electronics", "JAP_Uno_leontief_input_output": "production",
    "JAP_Uno_morishima_growth_model": "double_research", "JAP_Uno_reframe_three_stages_of_history": "revolution",
    "JAP_Uno_rural_collectivization_act": "agrarian_reform", "JAP_Uno_reinvest_industrial_dividends": "factory_complex",
    "JAP_Uno_long_term_resistance_line": "moving_forward", "JAP_Uno_paperless_office_trend": "electronics",
    "JAP_Uno_national_economic_computing_center": "electronics", "JAP_Uno_rural_enterprise_support_act": "agricultural_aid",
    "JAP_Uno_low_income_farm_subsidy_act": "agricultural_aid", "JAP_Uno_apply_kantorovich_linear_programming": "double_research",
    "JAP_Uno_cooperative_law": "syndicalist_workers", "JAP_Uno_promote_kyoto_model": "production",
    "JAP_Uno_kansai_economic_proposal": "economic_control", "JAP_Uno_kanto_industrial_proposal": "factory_complex",
    "JAP_Uno_econometric_model_development": "double_research", "JAP_Uno_dream_of_automated_socialism": "Workers_Paradise",
    "JAP_Uno_reconstruct_individual_ownership": "agrarian_reform", "JAP_Uno_guesdism_in_economic_guidance": "state_economy",
    "JAP_Uno_negawa_doctrine": "revolution", "JAP_Uno_build_local_cooperative_network": "syndicalist_workers",
    "JAP_Uno_toward_greater_endeavors": "moving_forward", "JAP_Uno_okishio_theorem": "double_research",
}

UPGRADE = {
    "FRA_nuclear_material_survey": "nuclear", "FRA_civil_nuclear_theory": "nuclear",
    "FRA_int_nuclear_control": "nuclear", "AFF_war_refugee_register": "refugee_management",
    "SYR_refugee_resettlement": "refugee_management",
    "AFF_lib_court_review": "constitutional_guarantees", "AFF_country_constitutional_draft": "constitutional_guarantees",
    "AFF_dlp_constitutional_draft": "constitutional_guarantees", "AFF_postwar_constitution": "constitutional_guarantees",
    "AST_pol_constitutional_convention": "constitutional_guarantees", "AST_pol_high_court_reform": "constitutional_guarantees",
    "AST_pol_constitution_draft": "constitutional_guarantees", "AST_pol_constitution_ratified": "constitutional_guarantees",
    "AST_econ_economic_constitution": "constitutional_guarantees", "EGY_Constitutional_Question": "constitutional_guarantees",
    "EGY_Abolish_Constitution": "constitutional_guarantees", "IRQ_Constitutional_Facade": "constitutional_guarantees",
    "JAP_Peoples_Republic_Constitution": "socialist_constitution", "PER_Route_Constitution": "constitutional_guarantees",
    "PER_Crown_and_Constitution": "constitutional_guarantees", "PHI_Constitutional_Revision": "constitutional_guarantees",
    "SYR_constituent_assembly": "constitutional_guarantees", "TUR_Party_Constitution": "constitutional_guarantees",
    "AFF_lib_cabinet": "government_icon", "AFF_country_cabinet": "government_icon",
    "AFF_dlp_cabinet": "government_icon", "AFF_rad_cabinet": "government_icon",
    "AST_war_emergency_cabinet": "government_icon", "AST_pol_caretaker_cabinet": "government_icon",
    "AST_pol_cabinet_formation": "government_icon", "EGY_Talent_Cabinet_Plan": "government_icon",
    "IRQ_Liberal_Cabinet": "government_icon", "FRA_gradually_replace_cabinet_ministers": "government_icon",
    "SYR_civil_cabinet": "government_icon",
    "FRA_reactivate_phalanstery_bureau": "civil_service", "MAL_Statistics_Bureau": "civil_service",
    "AFF_war_munition_workshop": "munitions_factories", "AST_war_munitions_works": "munitions_factories",
    "TUR_Ammunition_Combines": "munitions_factories", "EGY_Helwan_Arsenal": "national_arsenal",
    "MAL_Restore_German_East_Asia_Arsenal": "national_arsenal", "TUR_Standardized_Arsenal": "national_arsenal",
    "EGY_Military_Academy": "military_academy", "INS_Improve_Magelang_Academy": "military_academy",
    "IRQ_Officer_Academy": "military_academy", "PHI_Military_Academy": "military_academy",
    "TUR_Officer_Academy_Reform": "military_academy",
    "AST_war_war_production_board": "production", "TUR_Production_Conferences": "production",
    "JAP_Production_Management_Model": "production", "JAP_Uno_reform_production_management": "production",
    "AST_dip_treaty_ratification": "new_treaty", "EGY_Defense_Treaty": "new_treaty",
    "TUR_Field_Radio_Network": "radio", "SYR_secret_israel_channel": "secret_agents",
    "MAL_Secret_Society_Security": "secret_police", "JAP_Uno_occupational_safety_and_health_act": "healthcare",
    "AFF_war_air_raid_drill": "anti_air", "AST_mil_air_defence": "anti_air",
    "MAL_Homeland_Air_Defense_Conference": "anti_air", "AFF_mil_air_wing": "air_armada",
    "AST_mil_air_wing": "air_armada", "EGY_Air_Corps": "new_airforce",
    "IRQ_Agri_Mechanization": "agriculture2", "FRA_industrialize_southern_farmers": "agriculture2",
}


def find_block(s, m):
    i, d = m.end(), 1
    while i < len(s):
        if s[i] == "{":
            d += 1
        elif s[i] == "}":
            d -= 1
            if d == 0:
                return i
        i += 1
    raise ValueError("unbalanced")


# stem -> sprite name
name_by_stem = {}
for line in (ROOT / "dev_file/r138_generic_icons.tsv").read_text(encoding="utf-8").splitlines()[1:]:
    stem, name, _ = line.split("\t")
    name_by_stem[stem] = name
assert len(name_by_stem) == 513

# current icon index
inventory = {}
for line in (ROOT / "dev_file/r138_focus_inventory.tsv").read_text(encoding="utf-8").splitlines()[1:]:
    tag, fid, _, _, icon = line.split("\t")
    inventory[fid] = (tag, icon)

assert len(FILL) == 210, f"fill = {len(FILL)}"
assert len(set(FILL) & set(UPGRADE)) == 0, "fill/upgrade overlap"
for fid, stem in list(FILL.items()) + list(UPGRADE.items()):
    assert fid in inventory, f"unknown focus id {fid}"
    assert stem in name_by_stem, f"unknown stem {stem}"
for fid in FILL:
    assert inventory[fid][1] == "GFX_goal_unknown", f"not unknown: {fid}"
for fid in UPGRADE:
    assert inventory[fid][1].startswith("GFX_goal_generic_"), f"not generic: {fid}"

targets = {}
for fid, stem in FILL.items():
    targets[fid] = name_by_stem[stem]
for fid, stem in UPGRADE.items():
    targets[fid] = name_by_stem[stem]

changed = 0
for tag in sorted({inventory[f][0] for f in targets}):
    rel = NF / f"TNW_{tag}_FocusTree.txt"
    raw = (ROOT / rel).read_bytes()
    bom = raw.startswith(b"\xef\xbb\xbf")
    s = raw.decode("utf-8-sig").replace("\r\n", "\n")
    n = 0
    edits = []
    for m in re.finditer(r"^\s*focus\s*=\s*\{", s, re.M):
        e = find_block(s, m)
        b = s[m.start():e + 1]
        idm = re.search(r"^\s*id\s*=\s*([A-Za-z0-9_]+)", b, re.M)
        if not idm or idm.group(1) not in targets:
            continue
        fid = idm.group(1)
        icm = re.search(r"^(\s*)icon\s*=\s*([A-Za-z0-9_-]+)", b, re.M)
        assert icm, f"no icon line: {fid}"
        assert icm.group(2) == inventory[fid][1], f"icon mismatch {fid}: {icm.group(2)} vs {inventory[fid][1]}"
        newb = b[:icm.start()] + f"{icm.group(1)}icon = {targets[fid]}" + b[icm.end():]
        edits.append((m.start(), e + 1, newb))
        n += 1
        changed += 1
    for start, end, newb in reversed(edits):
        s = s[:start] + newb + s[end:]
    data = (("\ufeff" if bom else "") + s.replace("\n", "\r\n")).encode("utf-8")
    (ROOT / rel).write_bytes(data)
    (AL / rel).write_bytes(data)
    print(tag, "changed", n)

assert changed == len(targets), f"changed {changed} != {len(targets)}"

# TSV outputs
def dump(path, header, rows):
    text = "\n".join([header] + [f"{a}\t{b}\t{c}" for a, b, c in rows]) + "\n"
    (ROOT / path).write_bytes(text.replace("\n", "\r\n").encode("utf-8"))

dump("dev_file/r138_fill_map.tsv", "focus_id\tstem\tsprite_name",
     [(f, s, name_by_stem[s]) for f, s in FILL.items()])
dump("dev_file/r138_upgrade_map.tsv", "focus_id\told_icon\tnew_icon",
     [(f, inventory[f][1], name_by_stem[s]) for f, s in UPGRADE.items()])
print("total changed", changed, "fill", len(FILL), "upgrade", len(UPGRADE))
