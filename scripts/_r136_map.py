#!/usr/bin/env python3
"""R136: 为 PHI/MAL/TUR/EGY/SYR/IRQ 六国树生成通用图标映射。
复用 R133 的保守语义规则，输出 dev_file/r136_mapping.tsv。
"""
import ast, re
from pathlib import Path

ROOT = Path("C:/Users/edwar/Documents/GitHub/Across-Limbo")

src = (ROOT / "scripts/_r133_map.py").read_text(encoding="utf-8")
tree = ast.parse(src)
RULES = None
for node in tree.body:
    if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "RULES" for t in node.targets):
        RULES = ast.literal_eval(node.value)
        break
assert RULES

# 补充规则：这些中东/东南亚国家树里 R133 规则未覆盖的明确语义
EXTRA = [
    ("generic_puppet_monarch", ["monarch", "sultan", "royal", "crown", "kingdom"], ["苏丹","王室","王位","君主","王权"]),
    ("generic_parliament", ["assembly", "constituent", "legislature", "senate"], ["议会","立宪会议","制宪会议","参议院"]),
    ("generic_council", ["cabinet", "ministry", "bureau", "directorate", "commission"], ["内阁","部","局","署","委员会"]),
    ("generic_army_high_command", ["general_staff", "war_ministry", "high_command"], ["总参谋","陆军部","统帅部"]),
    ("generic_officer", ["officer_corps", "cadre", "young_officers"], ["军官团","干部","青年军官"]),
    ("generic_army_training", ["training_school", "military_school", "academy_training"], ["军校","军事训练","训练学校"]),
    ("generic_drafted_army", ["conscription", "mass_recruitment"], ["征兵","募兵","扩军"]),
    ("generic_democratic_socialism", ["social_democrat", "socialist_party"], ["社会党","社民党","社会主义党"]),
    ("generic_stable_government", ["cabinet_formation", "government_formation", "coalition"], ["组阁","联合政府","政府成立"]),
    ("generic_elections", ["plebiscite", "referendum"], ["公投","公民投票","全民投票"]),
    ("generic_crush_natpops", ["anticolonial", "anti_imperialist", "national_liberation"], ["反殖民","反帝","民族解放"]),
    ("generic_join_faction", ["alliance", "pact", "entente"], ["同盟","协约","公约"]),
    ("generic_globe", ["diplomatic", "foreign_office", "consular"], ["外交","领事","使馆"]),
    ("generic_foreign_investments", ["capital_inflow", "foreign_capital"], ["外资","外国资本"]),
    ("generic_debt_negotiations", ["debt", "credit_negotiation"], ["债务","信贷谈判"]),
    ("generic_banking_legislation", ["central_bank", "currency_reform"], ["中央银行","货币改革","币制"]),
    ("generic_land_reform", ["land_redistribution", "agrarian_reform", "feddan"], ["土地改革","土地重分配","费丹"]),
    ("generic_rice_field", ["rice", "paddy"], ["稻米","水稻","稻田"]),
    ("generic_agriculture", ["agriculture", "farming"], ["农业","农耕"]),
    ("generic_road_construction", ["road", "highway"], ["公路","道路"]),
    ("generic_railroad", ["railway", "railroad"], ["铁路"]),
    ("generic_pipeline", ["pipeline", "oilfield", "refinery"], ["管道","油田","炼油"]),
    ("generic_investigation", ["survey", "inquiry", "audit", "inspection"], ["调查","普查","审计","巡查"]),
    ("generic_media_controls", ["press", "newspaper", "broadcast"], ["报刊","新闻","广播"]),
    ("generic_culture2", ["education", "university", "school", "literacy"], ["教育","大学","学校","扫盲"]),
    ("generic_build_housing", ["housing", "settlement", "resettlement"], ["住房","住宅","移民定居","安置"]),
    ("generic_female_rights", ["women", "female"], ["妇女","女性","女权"]),
    ("generic_solidarity", ["solidarity", "mutual_aid"], ["团结","互助"]),
    ("generic_trade_interdiction", ["blockade", "sanction"], ["封锁","制裁"]),
    ("generic_crisis", ["crisis", "instability"], ["危机","动荡"]),
]
RULES = RULES + EXTRA

# 逐 focus 人工核定：R133 规则未覆盖或语义过弱的项目。
OVERRIDE_GROUPS = {
    "generic_revolutionary_government": ["PHI_Second_Republic", "PHI_Insurrection_Thesis", "MAL_Declare_Republic", "EGY_New_Era_Egypt", "EGY_New_Egypt", "SYR_republic_proclamation"],
    "generic_parliament": ["PHI_Constitutional_Revision", "TUR_Party_Constitution", "EGY_No_Retroactivity_Immunity", "IRQ_Constitutional_Facade", "IRQ_Party_Legislation"],
    "generic_trial": ["PHI_Collaborator_Trials", "MAL_Prosecute_Huaqiao_Assoc", "MAL_War_Crimes_Trials", "IRQ_Peoples_Tribunal"],
    "generic_deals": ["PHI_Collaborator_Amnesty", "MAL_Compromise_KMT_Congress", "MAL_Business_Compromise", "SYR_general_amnesty", "SYR_attasi_coalition", "SYR_druze_mountain_pact", "EGY_Suez_Ultimatum", "IRQ_Settle_Old_Treaties"],
    "generic_union_agreement": ["PHI_Democratic_Alliance", "PHI_CLO_Unity", "MAL_PanMalaya_Federation", "IRQ_Union_Tolerance"],
    "generic_culture2": ["PHI_Mass_Literacy", "MAL_Chinese_Official_Language", "MAL_Chinese_Secondary_System", "TUR_Kazan_Legacy", "IRQ_Schools_Expansion"],
    "generic_recovery": ["PHI_Manila_Reborn"],
    "generic_agriculture2": ["PHI_Sugar_And_Hemp"],
    "generic_land_reform": ["PHI_Rice_Share_Act", "MAL_Malay_Reserve_Reform"],
    "generic_officer": ["PHI_US_Military_Mission", "MAL_He_Military_Mission", "TUR_Foreign_Instructor_Corps"],
    "generic_army_training": ["PHI_Military_Academy", "EGY_Army_Professional", "EGY_Military_Academy"],
    "generic_coastal_navy": ["PHI_Offshore_Patrol"],
    "generic_globe": ["PHI_US_Special_Relations", "PHI_Malaya_Goodwill", "MAL_Dual_Nationality", "MAL_New_Citizenship_Act", "MAL_Repatriate_Mechanics", "MAL_Invite_ZhuangHuiquan", "MAL_Fu_Daqing_Europe", "MAL_Party_Ties", "MAL_Philippines_Transit", "MAL_Reach_Australia", "MAL_Contact_Nusa_Tenggara", "MAL_Recontact_Sulawesi", "MAL_Support_Minahasa_Federalists", "MAL_Support_Gowa_Royalists", "MAL_Use_Australian_Labor_ColdWar", "MAL_Rekindle_White_Australia", "SYR_secret_israel_channel", "SYR_levant_unified", "EGY_Moscow_Overture", "IRQ_Seek_New_Patron", "IRQ_Moscow_Station", "TUR_The_Returnees"],
    "generic_council": ["PHI_Party_Congress", "PHI_Barrio_Government", "MAL_Local_Autonomy_Principle", "TUR_Socialist_Defense_Council", "TUR_Committee_Participation", "TUR_Production_Conferences"],
    "generic_solidarity": ["PHI_Profit_Sharing", "TUR_Cooperative_Mode", "TUR_Handicraft_Cooperatives", "TUR_Cooperative_Markets", "TUR_Cooperative_Economy_Final", "EGY_Cooperatives", "IRQ_Left_Unity"],
    "generic_elections": ["PHI_Arms_Registration", "MAL_Second_Language_Referendum", "MAL_Penang_Vote", "TUR_Congress_Vote"],
    "generic_paramilitary": ["PHI_Huk_Vanguard", "EGY_Integrate_Brotherhood_Special", "EGY_Fedayeen"],
    "generic_party_bottle": ["PHI_PKP_Reorganization", "TUR_Route_Eastern", "TUR_Route_Central", "TUR_Route_Populist", "TUR_Route_Snowmoon", "EGY_Zaghloul_Camp", "EGY_Naguib_Camp", "EGY_Nasser_Camp", "SYR_national_party_elders", "SYR_peoples_party_leaders", "IRQ_ASU_Founding"],
    "generic_farmer": ["PHI_Taruc_Premier"],
    "generic_police_state": ["MAL_Handle_Veerasenan", "MAL_Society_Forces_Public_Security", "MAL_Sweep_Gangs", "MAL_Contain_Indian_Infiltration", "MAL_Monitor_Singapore_Indian", "MAL_Tighten_Strait_Rights", "SYR_damascus_security"],
    "generic_anti_insurgency": ["MAL_Guard_Malay_Separatism", "MAL_Separatism_End", "IRQ_Barzan_Campaign"],
    "generic_imprison_people": ["MAL_Arrest_Mackay", "IRQ_Denaturalization_Law"],
    "generic_loans": ["MAL_Blood_Debt_Compensation", "MAL_Military_Scrip_Liquidation", "MAL_Scrip_Victim_Compensation"],
    "generic_banking_legislation": ["MAL_Colonial_Sin_Taxes", "TUR_Tax_Unification", "SYR_barazi_finance", "EGY_Deficit_Management"],
    "generic_debt_negotiations": ["MAL_Overseas_Remittance", "MAL_Underwrite_Nanjing_Bonds"],
    "generic_civilian_oversight": ["MAL_Patriotic_Sanitation", "MAL_Donation_Ethics"],
    "generic_democratic_socialism": ["MAL_Recognize_MinLao", "EGY_Arab_Socialism"],
    "generic_media_controls": ["MAL_Nanyang_Daily_Competition", "EGY_Weaponize_Political_Scandals"],
    "generic_heavy_industry": ["MAL_Rubber_Tin_Boom", "MAL_Pioneer_Industries", "EGY_Econ_State_Steel"],
    "generic_naval_base": ["MAL_Malacca_Chokepoint", "MAL_Free_Port_Status", "MAL_Free_Port_Legislation", "MAL_Receive_German_Bases"],
    "generic_dissolve_parliament1": ["MAL_Deny_Peoples_Assembly", "EGY_Dissolve_Old_Parties"],
    "generic_oppression": ["MAL_Calm_Strike_Wave", "MAL_Prioritize_Suppress_Indian_Labor", "MAL_Strike_Malay_Left", "MAL_Strike_Malay_Right"],
    "generic_crisis": ["MAL_Bitter_Failure", "MAL_Cope_Calcutta", "MAL_Pan_Indonesia_Shock"],
    "generic_espionage": ["MAL_Reorganize_German_Intel", "MAL_Investigate_CPC_MCP_Comms", "MAL_Further_Sweep_Collaborationism"],
    "generic_foreign_investments": ["MAL_Share_Nanjing_Aid", "TUR_American_Industrial_Mission", "EGY_Econ_Open_Door"],
    "generic_army_soldier": ["MAL_136_Volunteer_Corps", "MAL_Model_Division", "MAL_Reorganize_Volunteers_Ethnic", "MAL_Volunteer_Integration", "MAL_Merge_Chinese_Units", "MAL_One_Nation_One_Army", "EGY_Rebuild_the_Army", "IRQ_Army_Modernization", "IRQ_Republican_Army"],
    "generic_castle": ["MAL_City_Defense_Plan", "MAL_Militarize_Malacca", "MAL_Militarize_Penang_Harbor", "TUR_Straits_Defense_Plans", "EGY_Shield_of_Republic", "EGY_Sinai_Defense", "EGY_Shield_of_Nile", "SYR_damascus_defense_line", "SYR_golan_watchtowers"],
    "generic_army_high_command": ["MAL_NRA_Returns", "SYR_army_control"],
    "generic_join_faction": ["MAL_Follow_Nanjing", "EGY_Integrate_Wafd"],
    "generic_army_mass_assault": ["MAL_Indo_Star_Confrontation_Front", "MAL_Next_Confrontation_Phase", "MAL_Counter_Confrontation_Tactics", "EGY_Breach_Army_Walls", "EGY_Recover_Suez", "IRQ_Palestine_Expedition", "SYR_reclaim_aleppo", "SYR_reclaim_beirut", "SYR_reclaim_amman"],
    "generic_political_purge": ["MAL_Weaken_Malay_Indian_Congress", "MAL_Sever_MIC_PMFTU_Ties", "MAL_Disassemble_Indian_Nationalism", "MAL_Disassemble_Indo_Indonesian_Union", "TUR_Party_Audit", "TUR_Snowmoon_Dominance", "EGY_Refuse_Haydar", "IRQ_Arif_Purge", "SYR_hashemite_purge"],
    "generic_naval_fleet_in_being": ["MAL_Supplement_Naval_Vessels", "MAL_Purchase_Retired_US_Warships", "MAL_Philippine_Naval_Exercise", "MAL_Beginning_Of_Centennial_Navy"],
    "generic_air_command": ["MAL_Purchase_US_Aircraft", "MAL_Recruit_Civilian_Pilots"],
    "generic_marines2": ["MAL_Prioritize_Overseas_Intervention_Force"],
    "generic_stable_government": ["MAL_Unify_Nation", "TUR_State_Apparatus", "EGY_Route_Naguib", "IRQ_Old_Elites_Return"],
    "generic_secret_documents": ["TUR_Paris_Letters"],
    "generic_rice_field": ["TUR_Spring_Sowing"],
    "generic_socialist_army": ["TUR_Red_Army_Reorganization", "EGY_Vanguard_State"],
    "generic_military_equipment": ["TUR_Standardized_Arsenal", "TUR_Rifle_Works_Expansion", "TUR_Ammunition_Combines", "EGY_Lift_Gun_Restrictions", "IRQ_Arms_Brokers"],
    "generic_mechanized_infantry": ["TUR_Military_Truck_Plant"],
    "generic_airports": ["TUR_Aircraft_Repair_Base"],
    "generic_government_deals": ["TUR_Economic_Roadmap", "TUR_Central_Planning", "TUR_Unified_Procurement", "IRQ_Planned_Economy_Start"],
    "generic_market_socialism": ["TUR_State_Market", "TUR_Command_Economy_Final"],
    "generic_investigation": ["TUR_Workers_Audit_Councils"],
    "generic_takeover_industries": ["TUR_State_Ownership", "EGY_Regulate_National_Capital"],
    "generic_cash_stimulus_plan": ["TUR_Keynesian_Mode", "TUR_Public_Works_Campaign", "TUR_Demand_Stimulus_Program", "TUR_Keynesian_Economy_Final", "EGY_Social_Reform_Agenda"],
    "generic_puppet_monarch": ["EGY_Wafd_Palace_Alliance"],
    "generic_speech": ["MAL_Criticize_Ponnudurai", "EGY_PMs_Promises"],
    "generic_build_housing": ["EGY_Rural_Social_Centers", "EGY_Renew_Life_Infrastructure", "SYR_refugee_resettlement"],
    "generic_improve_industry": ["EGY_Muatale_Development_Projects"],
    "generic_price_controls": ["EGY_Cotton_Floor_Price"],
    "generic_positive_trade_relations_gold": ["EGY_Cotton_Export"],
    "generic_privatization": ["EGY_Private_Industry"],
    "generic_financial_markets": ["EGY_Open_Stock_Exchange"],
    "generic_naval_command": ["EGY_Naval_Modernization"],
    "generic_canal": ["EGY_Aswan_Dam", "IRQ_Diyala_Dams"],
    "generic_pipeline": ["SYR_pipeline_renewal", "SYR_pipeline_tolls", "IRQ_Kirkuk_Pipeline"],
    "generic_authoritarian_government": ["SYR_zaim_personal_rule", "IRQ_Nuri_Strongman", "IRQ_Party_State"],
    "generic_agriculture": ["IRQ_Fertile_Crescent", "MAL_Plantation_Labor"],
    "generic_militarism": ["IRQ_Army_First"],
    "generic_democratic_socialism": ["MAL_Recognize_MinLao", "EGY_Arab_Socialism", "MAL_Nurture_New_Left"],
    "generic_trade_interdiction": ["MAL_Strangle_Penang_Industry"],
    "generic_join_faction": ["MAL_Follow_Nanjing", "EGY_Integrate_Wafd", "MAL_PH_VN_Partners"],
    "generic_police_state": ["MAL_Handle_Veerasenan", "MAL_Society_Forces_Public_Security", "MAL_Sweep_Gangs", "MAL_Contain_Indian_Infiltration", "MAL_Monitor_Singapore_Indian", "MAL_Tighten_Strait_Rights", "SYR_damascus_security", "MAL_Secure_KL_Control"],
    "generic_army_soldier": ["MAL_136_Volunteer_Corps", "MAL_Model_Division", "MAL_Reorganize_Volunteers_Ethnic", "MAL_Volunteer_Integration", "MAL_Merge_Chinese_Units", "MAL_One_Nation_One_Army", "EGY_Rebuild_the_Army", "IRQ_Army_Modernization", "IRQ_Republican_Army", "MAL_NRA_Southern_Extension"],
    "generic_officer": ["PHI_US_Military_Mission", "MAL_He_Military_Mission", "TUR_Foreign_Instructor_Corps", "MAL_Recruit_Flying_Tigers_Instructors"],
    "generic_air_command": ["MAL_Purchase_US_Aircraft", "MAL_Recruit_Civilian_Pilots", "MAL_Command_Peninsula_Airspace"],
    "generic_workers_democracy": ["IRQ_Peoples_Democracy"],
}
OVERRIDES = {}
for icon, ids in OVERRIDE_GROUPS.items():
    for fid in ids:
        assert fid not in OVERRIDES, f"duplicate override: {fid}"
        OVERRIDES[fid] = icon

# 伊朗（PER）逐项核定
PER_OVERRIDES = {
    "PER_Stability_and_Order": "generic_stable_government",
    "PER_Party_of_the_State": "generic_party_bottle",
    "PER_Tehran_Modernises": "generic_improve_industry",
    "PER_Gendarme_of_the_South": "generic_police_state",
    "PER_Northern_Garrisons": "generic_castle",
    "PER_Tabriz_Question": "generic_crisis",
    "PER_Kurdish_Highlands": "generic_anti_insurgency",
    "PER_The_Acting_President": "generic_stable_government",
    "PER_Teymourtash_Legacy": "generic_culture2",
    "PER_Barracks_Meeting": "generic_council",
    "PER_Radical_Spring": "generic_revolutionary_government",
    "PER_Association_Gentlemen": "generic_council",
    "PER_Tudeh_Wave": "generic_democratic_socialism",
    "PER_Route_Progress": "generic_improve_industry",
    "PER_Route_Gendarme": "generic_police_state",
    "PER_Route_Constitution": "generic_parliament",
    "PER_Route_Republic": "generic_revolutionary_government",
    "PER_Regulate_the_Bazaar": "generic_price_controls",
    "PER_Fever_of_Progress": "generic_improve_industry",
    "PER_Order_of_Iron": "generic_authoritarian_government",
    "PER_Market_of_Empires": "generic_positive_trade_relations_gold",
    "PER_Textiles_of_the_Caspian": "generic_light_industry",
    "PER_Republic_Endures": "generic_stable_government",
    "PER_Restoration_Council": "generic_council",
    "PER_Invite_Hamid_Mirza": "generic_puppet_monarch",
    "PER_Restored_Crown": "generic_puppet_monarch",
    "PER_Moscow_Partnership": "generic_globe",
    "PER_Independent_Course": "generic_isolation",
    "PER_Schools_of_the_Nation": "generic_culture2",
    "PER_Wells_of_Khuzestan": "generic_pipeline",
    "PER_Irrigation_of_the_Plains": "generic_canal",
    "PER_Navy_of_the_Gulf": "generic_naval_base",
    "PER_The_New_Iran": "generic_revolutionary_government",
}
for fid, icon in PER_OVERRIDES.items():
    assert fid not in OVERRIDES, f"duplicate override: {fid}"
    OVERRIDES[fid] = icon

def match(fid, name):
    if fid in OVERRIDES:
        return OVERRIDES[fid], "manual_override"
    s = fid.lower()
    for icon, en_kws, cn_kws in RULES:
        for k in en_kws:
            kw = k if "_" in k else r"\b" + re.escape(k) + r"\b"
            if re.search(kw, s):
                return icon, k
        for k in cn_kws:
            if k in name:
                return icon, k
    return None, None

rows = []
with (ROOT / "dev_file/r136_focus_to_map.tsv").open(encoding="utf-8") as f:
    next(f)
    for line in f:
        p = line.rstrip("\n").split("\t")
        if len(p) < 4: continue
        tag, fid, name = p[0], p[1], p[2]
        icon, kw = match(fid, name)
        rows.append((tag, fid, name, icon or "", kw or ""))

with (ROOT / "dev_file/r136_mapping.tsv").open("w", encoding="utf-8", newline="") as f:
    f.write("tag\tid\tname\ticon\tmatched_by\n")
    for r in rows:
        f.write("\t".join(r) + "\n")

matched = [r for r in rows if r[3]]
print("total", len(rows), "matched", len(matched), "unmatched", len(rows)-len(matched))
for r in rows:
    if not r[3]:
        print("UNMATCHED", r[0], r[1], r[2])
