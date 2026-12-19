#!/usr/bin/env python3
"""R133: 把 776 个 GFX_goal_unknown focus 语义匹配到 KR generic 图标。
英文关键词用词边界，中文关键词去掉泛词，保守匹配；宁可留给用户列清单也不乱配。
输出 dev_file/r133_mapping.tsv 与统计，不直接改国策文件。"""
import re, os, collections

ROOT = "C:/Users/edwar/Documents/GitHub/Across-Limbo"

# (icon 完整 stem, [英文 id 词/词组], [中文名关键词])
# 英文词自动加 \b 边界；含 _ 的词组按原样。中文为子串匹配，须语义明确。
RULES = [
 # ---- 海军具体 ----
 ("generic_shipyard", ["shipyard","dockyard","ship_repair"], ["船坞","造船","船厂"]),
 ("generic_naval_academy", ["naval_academy","naval_school"], ["海军学院"]),
 ("generic_naval_command", ["naval_staff","naval_command","navy_staff"], ["海军参谋","海军司令"]),
 ("generic_naval_submarine2", ["submarine"], ["潜艇"]),
 ("generic_naval_carrier2", ["carrier","carrier_aircraft"], ["航母","航空母舰"]),
 ("generic_naval_battleship2", ["battleship"], ["战列舰"]),
 ("generic_naval_cruiser2", ["cruiser"], ["巡洋舰"]),
 ("generic_naval_destroyer2", ["destroyer"], ["驱逐舰"]),
 ("generic_marines2", ["amphibious","marines"], ["两栖","海军陆战"]),
 ("generic_naval_base", ["naval_base","harbour","harbor","port_defense","port_militia"], ["海军基地","军港","港口","泊位"]),
 ("generic_naval_fleet_in_being", ["fleet_formation","fleet","ship_charter","naval_inventory","shipping_trust","convoy","escort","shipping"], ["舰队","船团","护航","航运","租船","船期"]),
 ("generic_coastal_navy", ["coastal_navy","coastal_command"], ["海岸","沿岸"]),
 ("generic_buy_ships", ["buy_ships"], ["购舰"]),
 ("generic_naval_industry", ["naval_industry","shipbuilding"], ["海军工业","造船工业"]),
 ("generic_female_naval_staff", ["female_naval"], ["海军女"]),
 ("generic_sea_of_japan", ["sea_of_japan"], ["日本海","太平洋"]),
 ("generic_mediterranean", ["mediterranean"], ["地中海"]),
 ("generic_north_sea", ["north_sea"], ["北海"]),
 ("generic_baltic_sea", ["baltic"], ["波罗的海"]),
 ("generic_black_sea", ["black_sea"], ["黑海"]),
 ("generic_english_channel", ["english_channel"], ["英吉利"]),
 ("generic_persian_gulf", ["persian_gulf"], ["波斯湾"]),
 ("generic_aegean_sea", ["aegean"], ["爱琴"]),
 ("generic_white_sea", ["white_sea"], ["白海"]),
 # ---- 空军具体 ----
 ("generic_air_defense2", ["air_defence","air_defense","anti_air","radar_and_aa","radar"], ["防空","雷达","高炮"]),
 ("generic_airports", ["airport","airfield","airbase"], ["机场"]),
 ("generic_air_fighter_new", ["fighter","intercept"], ["战斗机","截击"]),
 ("generic_air_bomber_new", ["bomber"], ["轰炸机"]),
 ("generic_air_jet_new", ["jet"], ["喷气"]),
 ("generic_helicopter", ["helicopter"], ["直升机"]),
 ("generic_female_pilots", ["female_pilot"], ["女飞行员"]),
 ("generic_air_command", ["air_command","air_force","air_wing","air_staff","air_inventory"], ["空军","航空联队","航空兵"]),
 # ---- 陆军具体 ----
 ("generic_army_high_command", ["high_command","command_staff","general_staff","joint_command","command_council","war_command","military_bureau"], ["统帅部","司令部","总参谋","统一指挥","军事局"]),
 ("generic_army_training", ["training","drill","exercise","tactical_doctrine"], ["训练","教范","军校","演习","操典"]),
 ("generic_mechanized_infantry", ["mechanized","mechanised","motor_bike","motorized"], ["机械化","摩托化"]),
 ("generic_army_tanks2", ["tank","armour","armored","armoured"], ["坦克","装甲"]),
 ("generic_military_equipment", ["munition","ordnance","military_equipment","equipment","arsenal","commando_equipment","workshop_spec"], ["军械","军备","装备","兵工"]),
 ("generic_artillery_factories", ["artillery","firepower","railway_gun"], ["火炮","炮兵","火力"]),
 ("generic_rocket_artillery", ["rocket"], ["火箭"]),
 ("generic_machine_guns", ["machine_gun"], ["机枪"]),
 ("generic_paramilitary", ["militia","self_defense","self_defence","paramilitary","guerrilla","national_guard","peoples_army","worker_militia"], ["民兵","自卫队","国民自卫军","游击队","自卫军","人民军"]),
 ("generic_anti_insurgency", ["anti_insurg","counter_insurg","insurgency"], ["叛乱","暴动"]),
 ("generic_army_mass_assault", ["offensive","assault","general_offensive","invasion","generalize"], ["进攻","反攻","出击","攻势"]),
 ("generic_army_grand_battleplan", ["battleplan","white_paper"], ["白皮书","作战计划"]),
 ("generic_army_cooperation", ["cooperation","coordination","liaison","joint_exercise","army_ties"], ["协同","联络","配合","联动","军事联系"]),
 ("generic_officer", ["officer","generals","recruit_generals","former_generals","whampoa"], ["军官","将领","士官","黄埔"]),
 ("generic_red_guard", ["red_guard","worker_defense","security_council","guardian"], ["保卫委员会","工人自卫","赤卫","拱卫"]),
 ("generic_drafted_army", ["drafted","conscription","recruitment"], ["征兵","扩军","兵役"]),
 ("generic_militarism", ["militaris","rearmament","armament","deterrence"], ["军国主义","再武装","威慑"]),
 ("generic_female_soldiers", ["female_soldier"], ["女兵"]),
 ("generic_army_soldier", ["army_soldier","infantry","regular_army","volunteer_battalion"], ["士兵","步兵","陆军整编","志愿营"]),
 ("generic_army_mobile_warfare", ["mobile_warfare","jungle_warfare","mountain_warfare","arctic_warfare","positional_warfare","field_repair","frontline_squads","battlefield"], ["机动战","丛林","山地战","北极","阵地战","野战","一线战斗队"]),
 ("generic_support_equipment", ["logistics","supply_corps","transport_corps","troop_supplies","military_deployment"], ["后勤","补给线","运输总队","军队生活物资","军事部署"]),
 ("generic_castle", ["fortress","garrison","defense_system","fortify","defence","defense","front_stabilised"], ["要塞","卫戍","防线","筑防","堡垒","防卫","守备","战线稳定"]),
 ("generic_army_command_power", ["capability","capability_settlement","military_structure"], ["军力结构","编制定型"]),
 # ---- 工业 / 资源 ----
 ("generic_coal_mining", ["coal","coke","hunter_depot","fuel_pool","fuel_reserve"], ["煤","焦炭","燃油"]),
 ("generic_electricity", ["electric","power_plant","grid"], ["电力","电网","电气化","发电"]),
 ("generic_pipeline", ["pipeline","oil","gas","petroleum","sahara_resource"], ["石油","油气","天然气","管道","资源勘探"]),
 ("generic_railroad", ["rail","railway"], ["铁路"]),
 ("generic_road_construction", ["road","highway"], ["公路","道路"]),
 ("generic_bridge", ["bridge","crossing"], ["桥梁","渡口"]),
 ("generic_canal", ["canal","waterwork","waterworks"], ["运河","水利"]),
 ("generic_heavy_industry", ["heavy_industry","industry_belt","industrial_belt","industrial_rise","industrialize","industrialization","industrialisation","steel","heavy"], ["重工业","工业带","工业化","工业崛起","钢铁"]),
 ("generic_light_industry", ["light_industry","consumer_goods"], ["轻工业","消费品"]),
 ("generic_improve_industry", ["improve_industry","industrial_efficiency","productivity","rationalize","industrial_revival","industry_link","industrial_reallocation","reallocation","manufacturing","industry_cost","benchmark"], ["工业改进","生产率","合理化","产业复兴","产业调整","产业重组","加工型经济","生产管理","成本对标"]),
 ("generic_automobile", ["automobile","motor_industry"], ["汽车"]),
 ("generic_mechanisation", ["mechanisation","mechanization"], ["机械化"]),
 ("generic_food_processing", ["food","wheat","grain","procurement","bread","cereals"], ["粮食","食品","征购","小麦","谷物","面包"]),
 ("generic_price_controls", ["price_control","price_release","rationing","ration_ledger"], ["物价","限价","配给制","配给证"]),
 ("generic_fishing", ["fish"], ["渔业"]),
 ("generic_forestry", ["forest","timber"], ["林业","森林"]),
 ("generic_public_transport", ["public_transport","transport"], ["公共交通","运输"]),
 ("generic_tourism", ["tourism"], ["旅游"]),
 ("generic_cinema", ["cinema","film_studio"], ["电影","影院"]),
 ("generic_recovery", ["rebuild","reconstruction","postwar","recovery","resumption","completed"], ["重建","恢复","战后","复建","完成"]),
 # ---- 农业 / 土地 ----
 ("generic_rice_field", ["rice","paddy","planting","cropland","cash_crop","fertilizer","seeds"], ["稻","水田","扩种","耕地","经济作物","化肥","良种"]),
 ("generic_farmer", ["farmer","peasant"], ["农民","农户"]),
 ("generic_land_reform", ["land_reform","land_national","land_register","land_development","land_distribution"], ["土地","耕地登记","国土","地产"]),
 ("generic_agriculture", ["agricultur","farming","farm","plantations"], ["农业","农场","农协","种植园"]),
 ("generic_farmer_and_worker", ["farmer_worker","worker_farmer","farmer_integration"], ["农劳","工农"]),
 # ---- 金融 / 贸易 ----
 ("generic_banking_legislation", ["bank","central_bank","currency","franc","monetary","finances","fiscal"], ["银行","法郎","货币","发钞","金融","财政"]),
 ("generic_debt_negotiations", ["debt","negotiation","moscow_talk","supply_talk","us_supply"], ["债务","谈判","融资","供货谈判"]),
 ("generic_financial_markets", ["financial","stock","market"], ["金融市场","证券市场","市场投资"]),
 ("generic_loans", ["loan","credit"], ["贷款","信贷"]),
 ("generic_foreign_investments", ["foreign_invest","american_investment","us_investment","american_economic_assistance","american_experts"], ["外资","美利坚投资","外国投资","美国经济援助","美国专家"]),
 ("generic_trade_interdiction", ["embargo","sanction","interdiction","blockade"], ["禁运","制裁","封锁"]),
 ("generic_positive_trade_relations_gold", ["trade","export","import","tariff","commerce","grain_exchange"], ["贸易","出口","进口","关税","商务","商路","农产品交换"]),
 ("generic_privatization", ["privat","asset_disposal","share_consolidation","antitrust","monopoly"], ["私有化","国有资产","股权","托拉斯","反垄断","垄断"]),
 ("generic_autarky", ["autarky","self_sufficien","economic_independence","self_reliance","import_substitution","economic_sovereignty"], ["自给自足","经济自主","自力更生","进口替代","经济主权"]),
 ("generic_austerity_measures", ["austerity","retrenchment"], ["紧缩"]),
 ("generic_cash_stimulus_plan", ["stimulus","cash_stimulus","welfare","pension"], ["刺激计划","社会福利","年金","养老金"]),
 ("generic_takeover_industries", ["takeover","nationalize","nationalisation","seizure","confiscation","package_confiscation"], ["国有化","收归公共","没收","接管","工场接管"]),
 ("generic_seize_money", ["seize_money","fund"], ["资金","基金"]),
 # ---- 镇压 / 情报 ----
 ("generic_police_state", ["police","security_act","public_order","public_safety","state_protection","violence_deterrence"], ["警察","治安","公共安全","保安","暴力防治"]),
 ("generic_political_purge", ["purge","anti_red","left_audit","party_discipline"], ["清查","肃清","反共","整肃","纪律"]),
 ("generic_oppression", ["oppression","suppress","crackdown","emergency_power","martial_law"], ["压迫","镇压","打压","紧急权力","戒严"]),
 ("generic_imprison_people", ["imprison","detention","expel","deport","exile"], ["监禁","拘押","驱逐","流放"]),
 ("generic_execution", ["execution"], ["处决","死刑"]),
 ("generic_media_controls", ["press","media","news","broadcast","propaganda","public_information","speech"], ["新闻","报刊","媒体","广播","宣传","言论","对外口径"]),
 ("generic_secret_documents", ["secret_document","forgery","deny_forgery","classified","copyright"], ["秘密文件","伪造","文件","著作权"]),
 ("generic_investigation", ["investigation","inquiry","audit","census","statistics","inspect","ledger","registration","statistical"], ["调查","审计","普查","统计","核查","台账","登记"]),
 ("generic_tackle_corruption", ["corruption","corrupt"], ["腐败","贪污","反腐"]),
 ("generic_espionage", ["espionage","intelligence","spy","secret_service"], ["间谍","情报","特务"]),
 ("generic_plotting", ["plot","conspiracy","coup","denounce"], ["密谋","阴谋","政变","斥责"]),
 ("generic_expel_people", ["expel_people","deport"], ["驱逐"]),
 # ---- 劳工 / 工会 ----
 ("generic_labour_legislation", ["labor_law","labour_law","labour_legislation","labor_regulation","work_hours","wage","eight_hour","labor_rights","labour_rights","labor_relation","equal_pay","working"], ["劳动法","劳工法","劳动权益","工时","工资","八小时","劳组","劳动"]),
 ("generic_crush_unions", ["union_dissolution","dissolve_union","crush_union","suppress_union"], ["工会解散","解散工会","打压工会"]),
 ("generic_union_agreement", ["union_agreement","union_register","union_statistics","union_mobilisation","union_franchise","union_international","calm_unions"], ["工会协议","工会登记","工会统计","工会动员","工会国际","安抚产别"]),
 ("generic_syndicalism", ["syndical"], ["工团","工联"]),
 ("generic_solidarity", ["solidarity","mutual_aid","fraternal"], ["团结","互助","兄弟"]),
 ("generic_female_rights", ["female","women","woman"], ["妇女","女权","女性"]),
 ("generic_workers_rights", ["workers_rights","worker_rights","labor_reliance"], ["工人权利","劳工权益","劳组依存"]),
 # ---- 政治机构 ----
 ("generic_elections", ["election","voting","ballot","poll","voter","referendum","partial_election"], ["选举","大选","投票","选民","公投","部分选举"]),
 ("generic_parliament", ["parliament","cabinet","constitution","constitutional","court_reform","high_court"], ["议会","内阁","宪制","宪法","制宪","法院"]),
 ("generic_council", ["council","committee","commission","commissariat","ministry","secretariat"], ["委员会","理事会","委员部","总局","人民委员","书记"]),
 ("generic_authoritarian_government", ["emergency_power","authoritarian","martial_law","suspend_constitution","street_mobilisation","barricades"], ["紧急权力","威权","戒严","中止宪法","街头动员"]),
 ("generic_democratic_socialism", ["democratic_socialism","social_democrat","socialist_party","socialist_international","bolshevism"], ["民主社会主义","社会民主党","社会党","社会主义国际","社工国际","布尔什维克"]),
 ("generic_market_socialism", ["market_socialism","market_economy","market_intervention","law_of_value"], ["市场社会主义","市场经济","市场干预","价值法则"]),
 ("generic_corporatism", ["corporat","guild"], ["社团","行会"]),
 ("generic_revolutionary_government", ["revolutionary_government","revolution","socialisation","socialization","commune","communal"], ["革命政府","革命","社会化","公社"]),
 ("generic_workers_democracy", ["workers_democracy","workers_council","worker_control","workers_manage","producer"], ["工人民主","工人委员会","工人管理","生产者"]),
 ("generic_stable_government", ["government","regime","administration"], ["政府","组阁","政权","行政"]),
 ("generic_puppet_monarch", ["monarch","puppet"], ["君主","傀儡"]),
 ("generic_freemasons", ["freemason"], ["共济会"]),
 ("generic_taoism", ["taoism"], ["道教"]),
 ("generic_hard_anticlericalism", ["hard_anticlericalism","atheist","anticlerical"], ["反教权","无神论"]),
 ("generic_church_socialist_cooporation", ["church_socialist","clerical","religious_affairs"], ["教会社会主义","宗教事务"]),
 ("generic_dissolve_parliament1", ["dissolve_parliament"], ["解散议会"]),
 ("generic_civilian_oversight", ["civilian_oversight"], ["文官","民用许可"]),
 # ---- 外交 / 国际 ----
 ("generic_spreading_the_revolution", ["spreading_the_revolution","export_revolution","world_revolution","revolutionary_center","radiation_center","encirclement"], ["输出革命","革命中心","革命辐射","世界革命","包围网"]),
 ("generic_join_faction", ["join_faction","join_sphere","accession","application","membership","sphere_coordination","alignment","alliance_renewal"], ["加入","申请","成员资格","入盟","选边","阵营","同盟续约"]),
 ("generic_isolation", ["isolation","non_alignment","no_alliance","neutrality","non_alliance"], ["孤立","不结盟","中立"]),
 ("generic_deals", ["deal","agreement","protocol","pact","understanding","accord"], ["协定","协议","谅解","公约"]),
 ("generic_globe", ["international","world","global","foreign","diplom","treaty","observer","consular","mission","congress","summit","regional_partners","moscow_distance"], ["国际","世界","外交","条约","观察员","领事","使团","代表大会","区域伙伴","划界"]),
 ("generic_bastion_of_democracy", ["bastion"], ["堡垒"]),
 ("generic_carrying_the_weight_of_the_world", ["weight_of_the_world","world_order"], ["大国责任","世界秩序"]),
 ("generic_attack_kmt", ["attack_kmt","kuomintang"], ["国民党"]),
 ("generic_attack_comfrance_red", ["comfrance","commune_france"], ["赤色法国"]),
 # ---- 其他 / 兜底 ----
 ("generic_crisis", ["crisis","powder_keg","iron_curtain","domino"], ["危机","紧张","铁幕","多米诺"]),
 ("generic_destruction_civil_war", ["civil_war"], ["内战"]),
 ("generic_build_housing", ["housing","urbanization","urban_plan","metropolitan","renovation","pigeonhole"], ["住房","住宅","城市化","都市","革新都市","鸽子笼"]),
 ("generic_culture2", ["culture","education","academy","research","science","lab","school","university","technology","theory","intellectual","expert"], ["文化","教育","科学院","研究","实验室","学校","大学","科技","理论","学者","专家"]),
 ("generic_army_cooperation", ["demobilisation","demobilization","disarmament","repatriation","veteran"], ["复员","遣散","裁军","退伍","残障军人"]),
 ("generic_investigation", ["inspection","registry","register","standards","norms"], ["月报","旬报","复核","公报","条例","标准"]),
 ("generic_speech", ["speech","address","communique","public_notice","public_explanation","vision"], ["演讲","公报","公告","释文","说明","愿景"]),
 ("generic_propaganda_film", ["morale","rally","mobilisation_campaign"], ["动员","士气","广播"]),
 ("generic_agriculture", ["grain_exchange"], ["农产品交换"]),
 # 五年计划 / 经济计划 / 总纲 类 -> 用政府经济文书图标
 ("generic_government_deals", ["five_year","planning","new_long_term","general_plan","fiscal_plan","economic_plan","outline"], ["五年计划","五年纲要","长期经济计划","计划总纲","经济计划","财政计划","纲要"]),
 # 核算 / 会计 / 指标 / 定额 类 -> 统计审计
 ("generic_investigation", ["accounting","metric","quota","quota_settlement","benchmark","cost_accounting"], ["核算","会计","指标","定额","成本","平衡表"]),
 # 复员 / 遣散 / 退役
 ("generic_army_cooperation", ["demobilisation_order","demobilisation","demobilization"], ["复员","遣散"]),
 # 边疆 / 边境 / 驻军
 ("generic_police_state", ["border","frontier","garrison_audit"], ["边疆","边境","驻军"]),
 # 移民 -> 用对外关系图标
 ("generic_globe", ["migration","migrant"], ["移民","流动人口"]),
 # 反帝 / 反殖民
 ("generic_crush_natpops", ["anti_imperialist","anticolonial","colonial_remnant"], ["反帝","反殖民","殖民地残余"]),
 # 停战 / 军备协定
 ("generic_deals", ["armistice","demilitarization"], ["停战","非军事化"]),
 # 情报合作
 ("generic_spy_connections", ["intelligence_cooperation","intelligence"], ["情报合作"]),
 # 技术 / 标准 / 科研协作
 ("generic_design_equipment_standards", ["technical_standards","design_equipment","research_pool"], ["技术标准","研究协作","科研"]),
 # 工会—工团国际
 ("generic_syndicalist_council", ["union_international","syndicalist_europe"], ["工团国际"]),
 # 学生交换 / 文化代表
 ("generic_culture2", ["student_exchange","cultural_delegation","education"], ["留学生","文化代表","教育"]),
]

ICON_FILES = set(x.strip() for x in open(ROOT+"/dev_file/r133_icons.txt", encoding="utf-8"))
missing = set(r[0] for r in RULES) - ICON_FILES
if missing:
    print("!! 规则引用了不存在的图标:", sorted(missing))

def match(fid, name):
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
with open(ROOT+"/dev_file/r133_focus_to_map.tsv", encoding="utf-8") as f:
    next(f)
    for line in f:
        p = line.rstrip("\n").split("\t")
        if len(p) < 3: continue
        tag, fid, name = p[0], p[1], p[2]
        icon, kw = match(fid, name)
        rows.append((tag, fid, name, icon or "", kw or ""))

with open(ROOT+"/dev_file/r133_mapping.tsv","w",encoding="utf-8") as f:
    f.write("tag\tid\tname\ticon\tmatched_by\n")
    for r in rows: f.write("\t".join(r)+"\n")

matched = [r for r in rows if r[3]]
unmatched = [r for r in rows if not r[3]]
print("total", len(rows), "matched", len(matched), "unmatched", len(unmatched))
print("distinct icons used", len(set(r[3] for r in matched)))
print("\n=== 使用最多的图标 ===")
for icon, n in collections.Counter(r[3] for r in matched).most_common(20):
    print(f"  {n:3d}  {icon}")
print("\n=== 未匹配全清单 ===")
for r in unmatched:
    print(f"  {r[0]:4s} {r[1]:52s} {r[2]}")
