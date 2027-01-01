# -*- coding: utf-8 -*-
"""R175: 实装 AL浅沼稻次郎.drawio（30 焦点 / 37 前置 / 1 互斥），加 allow_branch 进线门控。"""
import os
import re
import xml.etree.ElementTree as ET

REPO = 'C:/Users/edwar/Documents/GitHub/Across-Limbo'
GAME = 'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'
DRAWIO = 'C:/Users/edwar/Downloads/AL浅沼稻次郎.drawio'

X_OFF = 14
Y_OFF = 23

NAME_ID = {
    '危难时刻': 'JAP_asanuma_hour_of_peril',
    '派出代表团': 'JAP_asanuma_dispatch_delegation',
    '临危受命': 'JAP_asanuma_appointed_in_crisis',
    '重组自卫队': 'JAP_asanuma_reorganize_self_defense_force',
    '延续日美友谊': 'JAP_asanuma_continue_japan_us_friendship',
    '东京-南京': 'JAP_asanuma_tokyo_nanjing',
    '革新统一运动': 'JAP_asanuma_innovative_unity_movement',
    '人民警察情报科': 'JAP_asanuma_peoples_police_intelligence',
    '劳组合同会议': 'JAP_asanuma_labor_union_joint_conference',
    '日本国家人民军': 'JAP_asanuma_japanese_peoples_army',
    '要塞化横滨': 'JAP_asanuma_fortify_yokohama',
    '修好共产国际': 'JAP_asanuma_reconcile_with_comintern',
    '签订日韩同盟': 'JAP_asanuma_sign_japan_korea_alliance',
    '流放福本': 'JAP_asanuma_exile_fukumoto',
    '弥合社共分歧': 'JAP_asanuma_bridge_socialist_communist_split',
    '审判西尾': 'JAP_asanuma_trial_of_nishio',
    '关西派主导': 'JAP_asanuma_kansai_faction_dominance',
    '改组民同': 'JAP_asanuma_reorganize_mindou',
    '民兵专业化': 'JAP_asanuma_professionalize_militia',
    '改革选举法案': 'JAP_asanuma_reform_electoral_law',
    '推广京都模式': 'JAP_asanuma_promote_kyoto_model',
    '特别统制经济': 'JAP_asanuma_special_control_economy',
    '获取国际支持': 'JAP_asanuma_securing_international_support',
    '拆分小选区': 'JAP_asanuma_subdivide_constituencies',
    '任命蜷川虎三': 'JAP_asanuma_appoint_ninagawa_torazo',
    '临时配给统制法案': 'JAP_asanuma_provisional_rationing_control_act',
    '设置产业指令': 'JAP_asanuma_issue_industrial_directives',
    '五五体制霸权': 'JAP_asanuma_1955_system_hegemony',
    '唯一的合法日本': 'JAP_asanuma_the_only_legitimate_japan',
    '幸存的革命': 'JAP_asanuma_the_surviving_revolution',
}

NAME_ICON = {
    '危难时刻': 'GFX_goal_generic_conspiracy',
    '派出代表团': 'GFX_goal_generic_globe',
    '临危受命': 'GFX_goal_generic_revolutionary_government',
    '重组自卫队': 'GFX_goal_generic_army_high_command',
    '延续日美友谊': 'GFX_goal_generic_government_deals',
    '东京-南京': 'GFX_goal_generic_foreign_investments',
    '革新统一运动': 'GFX_goal_generic_revolution',
    '人民警察情报科': 'GFX_goal_generic_investigation',
    '劳组合同会议': 'GFX_goal_generic_union_agreement',
    '日本国家人民军': 'GFX_goal_generic_paramilitary',
    '要塞化横滨': 'GFX_goal_generic_police_state',
    '修好共产国际': 'GFX_goal_generic_solidarity',
    '签订日韩同盟': 'GFX_goal_generic_government_deals',
    '流放福本': 'GFX_goal_generic_trial',
    '弥合社共分歧': 'GFX_goal_generic_solidarity',
    '审判西尾': 'GFX_goal_generic_trial',
    '关西派主导': 'GFX_goal_generic_labour_legislation',
    '改组民同': 'GFX_goal_generic_democratic_socialism',
    '民兵专业化': 'GFX_goal_generic_officer',
    '改革选举法案': 'GFX_goal_generic_labour_legislation',
    '推广京都模式': 'GFX_goal_generic_culture2',
    '特别统制经济': 'GFX_goal_generic_economic_control',
    '获取国际支持': 'GFX_goal_generic_globe',
    '拆分小选区': 'GFX_goal_generic_labour_legislation',
    '任命蜷川虎三': 'GFX_goal_generic_improve_industry',
    '临时配给统制法案': 'GFX_goal_generic_state_economy',
    '设置产业指令': 'GFX_goal_generic_economic_control',
    '五五体制霸权': 'GFX_goal_generic_workers_democracy',
    '唯一的合法日本': 'GFX_goal_generic_revolutionary_government',
    '幸存的革命': 'GFX_goal_generic_Workers_Paradise',
}

NAME_DESC = {
    '危难时刻': '工团主义实验破产，河上丈太郎勾结北日本当局引军入东京，远东委员会借机筹划全面军管。南日本革命政权到了最危急的关头。',
    '派出代表团': '为阻止远东委员会推行直接军事统治，浅沼稻次郎与向坂逸郎等人决意派出代表团赴占领当局展开密集游说。',
    '临危受命': '浅沼稻次郎以组建稳定工人政府为承诺换取军管方案撤回，在党内各派推举下接掌全国组织委员会。',
    '重组自卫队': '将派系林立的劳动自卫队整编为服从全国组织委员会统一指挥的武装力量。',
    '延续日美友谊': '维持与工联美国及远东委员会美国集团的工作关系，为新生政府争取喘息空间。',
    '东京-南京': '与驻日国民革命军及南京方面建立直接联络，稳住大阪交火前线并换取承认。',
    '革新统一运动': '发起革新统一运动，整合社会党、社会民主党与共产党等无产阶级政党为统一社会党。',
    '人民警察情报科': '在各地方警备机构内设立统一情报科，肃清渗透与破坏网络。',
    '劳组合同会议': '召集劳组各派召开合同会议，把工会系统纳入统一社会党的组织框架。',
    '日本国家人民军': '以劳动自卫队为骨干正式组建日本国家人民军，接受中美军事托管下的统一编制。',
    '要塞化横滨': '强化横滨港与东京湾沿岸防御工事，确保首都圈与外援通道安全。',
    '修好共产国际': '与法国主导的工人国际恢复关系，争取革命政权在国际共运中的合法席位。',
    '签订日韩同盟': '与大韩民国缔结同盟条约，稳定朝鲜海峡方向的战略后方。',
    '流放福本': '将拒绝统一路线的福本和夫及其派系核心逐出决策机构。',
    '弥合社共分歧': '由浅沼与向坂出面斡旋，弥合社会党与共产党在统一纲领上的长期分歧。',
    '审判西尾': '就人民电力丑闻与镇压罢工的责任对西尾末广展开政治清算。',
    '关西派主导': '依托关西労组与大阪工人网络确立统一社会党内的关西主导权。',
    '改组民同': '以统一社会党为核心改组民主人民阵线，整合中间派与无党籍民主人士。',
    '民兵专业化': '把工人纠察与民兵改编为受训的正规预备役，统一装备与指挥体系。',
    '改革选举法案': '修订选举法，扩大劳动者与妇女的选举权并按新行政区划重划议席。',
    '推广京都模式': '将京都地区劳资协商与社区自治经验推广至全国主要工业城市。',
    '特别统制经济': '在1955体制下实行特别统制经济，国家对关键物资与投资实行指令性调配。',
    '获取国际支持': '争取工人国际、中国与美国的联合承认与经济援助，缓解战后废墟压力。',
    '拆分小选区': '拆分原有大选区为小选区，削弱地方派阀对候选人提名的垄断。',
    '任命蜷川虎三': '起用蜷川虎三主持经济统制与财政重整，确立革新统一体制的技术官僚支柱。',
    '临时配给统制法案': '颁布临时配给统制法案，以票证与统一定价稳定粮食与基本消费品供应。',
    '设置产业指令': '向重工业与出口企业下达年度产业指令，协调军工与民用产能。',
    '五五体制霸权': '在革新统一后的首次全国选举中确立统一社会党的长期执政优势。',
    '唯一的合法日本': '宣告南日本统一社会党政府为代表日本人民的唯一合法政权，拒绝北日本与占领当局的架空安排。',
    '幸存的革命': '在军管威胁、党内分裂与战后废墟中保全了革命火种，左翼民族主义的新日本自此站稳脚跟。',
}

# 全部使用 JAP 树已注册图标
NAME_EFFECT = {
    '危难时刻': [
        'add_political_power = 75',
        'add_stability = 0.05',
        'set_country_flag = JAP_asanuma_crisis_flag',
    ],
    '派出代表团': [
        'add_political_power = 75',
        'add_stability = 0.03',
        'set_country_flag = JAP_asanuma_delegation_flag',
    ],
    '临危受命': [
        'add_political_power = 80',
        'add_stability = 0.05',
        'set_country_flag = JAP_asanuma_leadership_flag',
    ],
    '重组自卫队': [
        'add_equipment_to_stockpile = { type = infantry_equipment amount = 120 }',
        'army_experience = 10',
        'add_war_support = 0.03',
    ],
    '延续日美友谊': [
        'add_political_power = 60',
        'add_equipment_to_stockpile = { type = infantry_equipment amount = 100 }',
    ],
    '东京-南京': [
        'add_political_power = 60',
        'add_stability = 0.03',
    ],
    '革新统一运动': [
        'add_political_power = 90',
        'add_stability = 0.08',
        'set_country_flag = JAP_asanuma_unity_movement_flag',
    ],
    '人民警察情报科': [
        'add_political_power = 50',
        'add_stability = 0.05',
        'set_country_flag = JAP_asanuma_police_intelligence_flag',
    ],
    '劳组合同会议': [
        'add_political_power = 70',
        'add_stability = 0.04',
    ],
    '日本国家人民军': [
        'add_equipment_to_stockpile = { type = infantry_equipment amount = 200 }',
        'army_experience = 15',
        'add_unit_leader_role = { character = JAP_Konno_Yojuro role = general skill = 3 attack_skill = 3 defense_skill = 2 planning_skill = 3 logistics_skill = 2 }',
    ],
    '要塞化横滨': [
        'add_equipment_to_stockpile = { type = artillery_equipment amount = 40 }',
        'add_war_support = 0.03',
        'add_unit_leader_role = { character = JAP_Masuyama_Taisuke role = general skill = 3 attack_skill = 2 defense_skill = 3 planning_skill = 2 logistics_skill = 2 }',
    ],
    '修好共产国际': [
        'add_political_power = 60',
        'add_equipment_to_stockpile = { type = infantry_equipment amount = 80 }',
    ],
    '签订日韩同盟': [
        'add_political_power = 50',
        'add_stability = 0.03',
    ],
    '流放福本': [
        'add_political_power = 60',
        'add_stability = 0.05',
        'set_country_flag = JAP_asanuma_fukumoto_exiled_flag',
    ],
    '弥合社共分歧': [
        'add_political_power = 70',
        'add_stability = 0.06',
    ],
    '审判西尾': [
        'add_political_power = 60',
        'add_stability = 0.05',
    ],
    '关西派主导': [
        'add_political_power = 70',
        'add_stability = 0.04',
        'set_country_flag = JAP_asanuma_kansai_dominant_flag',
    ],
    '改组民同': [
        'add_political_power = 70',
        'add_stability = 0.04',
        'set_country_flag = JAP_asanuma_mindou_reorganized_flag',
    ],
    '民兵专业化': [
        'army_experience = 20',
        'add_equipment_to_stockpile = { type = infantry_equipment amount = 100 }',
        'add_unit_leader_role = { character = JAP_Hosoya_Matsuta role = general skill = 3 attack_skill = 3 defense_skill = 2 planning_skill = 2 logistics_skill = 2 }',
    ],
    '改革选举法案': [
        'add_political_power = 80',
        'add_stability = 0.05',
    ],
    '推广京都模式': [
        'add_political_power = 60',
        'add_stability = 0.04',
    ],
    '特别统制经济': [
        'add_political_power = 60',
        'add_stability = 0.04',
    ],
    '获取国际支持': [
        'add_political_power = 80',
        'add_equipment_to_stockpile = { type = infantry_equipment amount = 120 }',
    ],
    '拆分小选区': [
        'add_political_power = 70',
        'add_stability = 0.04',
    ],
    '任命蜷川虎三': [
        'add_political_power = 75',
        'add_stability = 0.05',
    ],
    '临时配给统制法案': [
        'add_stability = 0.06',
        'add_political_power = 60',
    ],
    '设置产业指令': [
        'add_political_power = 60',
        'add_equipment_to_stockpile = { type = support_equipment amount = 60 }',
    ],
    '五五体制霸权': [
        'add_political_power = 100',
        'add_stability = 0.10',
        'set_country_flag = JAP_asanuma_1955_hegemony_flag',
    ],
    '唯一的合法日本': [
        'add_political_power = 80',
        'add_war_support = 0.05',
        'set_country_flag = JAP_asanuma_only_legitimate_japan_flag',
    ],
    '幸存的革命': [
        'add_political_power = 120',
        'add_stability = 0.10',
        'set_country_flag = JAP_asanuma_revolution_survived_flag',
    ],
}

ROOT_ZH = {'危难时刻', '派出代表团'}
ENTRY_FLAG = 'JAP_asanuma_route_flag'


def read_text(path, loc=False):
    raw = open(path, 'rb').read()
    if loc:
        assert raw.startswith(b'\xef\xbb\xbf'), path
        return raw[3:].decode('utf-8').replace('\r\n', '\n')
    assert not raw.startswith(b'\xef\xbb\xbf'), path
    return raw.decode('utf-8').replace('\r\n', '\n')


def write_text(path, text, loc=False):
    data = text.replace('\r\n', '\n').replace('\n', '\r\n').encode('utf-8')
    if loc:
        data = b'\xef\xbb\xbf' + data
    open(path, 'wb').write(data)


def esc(s):
    return s.replace('\\', '\\\\').replace('"', '\\"')


def parse_drawio():
    root = ET.parse(DRAWIO).getroot()
    verts = {}
    edges = []
    for c in root.findall('.//mxCell'):
        if c.get('vertex') == '1':
            g = c.find('mxGeometry')
            x = int(round(float(g.get('x', 0) or 0)))
            y = int(round(float(g.get('y', 0) or 0)))
            verts[c.get('id')] = (c.get('value', ''), x // 120, y // 100)
        elif c.get('edge') == '1':
            kind = 'mutex' if 'flexArrow' in c.get('style', '') else 'prereq'
            edges.append((c.get('source'), c.get('target'), kind))
    return verts, edges


def apply_repo(root):
    verts, edges = parse_drawio()
    assert len(verts) == 30, len(verts)
    assert len(edges) == 38, len(edges)
    assert set(v[0] for v in verts.values()) == set(NAME_ID), 'name mismatch'
    assert set(NAME_ICON) == set(NAME_ID) and set(NAME_DESC) == set(NAME_ID) and set(NAME_EFFECT) == set(NAME_ID)

    pre = {}
    mutex = {}
    for src, dst, kind in edges:
        a, b = verts[src][0], verts[dst][0]
        if kind == 'prereq':
            pre.setdefault(b, []).append(a)
        else:
            mutex.setdefault(a, []).append(b)
            mutex.setdefault(b, []).append(a)
    assert len(mutex) == 2 and set(mutex) == {'关西派主导', '改组民同'}

    # 1) focus tree
    p_ft = os.path.join(root, 'common', 'national_focus', 'TNW_JAP_FocusTree.txt')
    s = read_text(p_ft)
    assert 'JAP_asanuma_hour_of_peril' not in s
    existing_icons = set(re.findall(r'icon = ([A-Za-z0-9_]+)', s))
    assert set(NAME_ICON.values()) <= existing_icons, set(NAME_ICON.values()) - existing_icons
    assert s.rstrip().endswith('}')
    lines = []
    lines.append('')
    lines.append('\t# ================= R175: 浅沼稻次郎革新统一路线（AL浅沼稻次郎.drawio / x=drawio/120+14, y=drawio/100+23）=================')
    lines.append('\t# 开头两个根焦点由 allow_branch 隐藏，进线事件 JAP_event.416 设置 %s 后才显示整条分支' % ENTRY_FLAG)
    for zh, dx, dy in sorted(verts.values(), key=lambda v: (v[2], v[1], v[0])):
        name = zh
        fid = NAME_ID[zh]
        cost = '5.00' if zh in ROOT_ZH else '4.00'
        lines.append('\tfocus = {')
        lines.append('\t\tid = %s' % fid)
        lines.append('\t\ticon = %s' % NAME_ICON[zh])
        lines.append('\t\tcost = %s' % cost)
        lines.append('\t\tx = %d' % (dx + X_OFF))
        lines.append('\t\ty = %d' % (dy + Y_OFF))
        if zh in ROOT_ZH:
            lines.append('\t\tallow_branch = {')
            lines.append('\t\t\thas_country_flag = %s' % ENTRY_FLAG)
            lines.append('\t\t}')
        for p in pre.get(zh, []):
            lines.append('\t\tprerequisite = {')
            lines.append('\t\t\tfocus = %s' % NAME_ID[p])
            lines.append('\t\t}')
        for m in mutex.get(zh, []):
            lines.append('\t\tmutually_exclusive = {')
            lines.append('\t\t\tfocus = %s' % NAME_ID[m])
            lines.append('\t\t}')
        lines.append('\t\tcompletion_reward = {')
        lines.append('\t\t\tlog = "[GetLogRoot]: Focus Completed %s"' % fid)
        for eff in NAME_EFFECT[zh]:
            lines.append('\t\t\t' + eff)
        lines.append('\t\t}')
        lines.append('\t}')
    s = s.rstrip('\n')
    assert s.endswith('}')
    s = s[:-1] + '\n'.join(lines) + '\n}\n'
    write_text(p_ft, s)

    # 2) 常规入口决议已移除（R176：浅沼线仅 debug 事件触发，常规永久锁住）

    # 3) entry event
    p_ev = os.path.join(root, 'events', 'TNW_JAP_events.txt')
    e = read_text(p_ev)
    assert 'id = JAP_event.416' not in e
    e = e.rstrip('\n') + '\n\n# ===== R175: 革新统一进线事件（浅沼游说远东委员会 / 对应 game_rules 的 FAIL 与 OCCUPY 两档）=====\n'
    e += 'country_event = {\n'
    e += '\tid = JAP_event.416\n'
    e += '\ttitle = JAP_event.416.t\n'
    e += '\tdesc = JAP_event.416.d\n'
    e += '\tpicture = GFX_event_JAP_taiwannanbowan\n'
    e += '\tis_triggered_only = yes\n'
    e += '\toption = {\n'
    e += '\t\tname = JAP_event.416.a\n'
    e += '\t\tset_country_flag = %s\n' % ENTRY_FLAG
    e += '\t\tadd_stability = 0.05\n'
    e += '\t\tadd_political_power = 50\n'
    e += '\t}\n'
    e += '\toption = {\n'
    e += '\t\tname = JAP_event.416.b\n'
    e += '\t\tset_country_flag = JAP_asanuma_trusteeship_flag\n'
    e += '\t}\n'
    e += '}\n'
    write_text(p_ev, e)

    # 4) localisation
    p_loc = os.path.join(root, 'localisation', 'simp_chinese', 'TNW_JAP_l_simp_chinese.yml')
    loc = read_text(p_loc, loc=True)
    assert 'JAP_asanuma_hour_of_peril:' not in loc
    ll = []
    ll.append('')
    ll.append('# R175: 浅沼稻次郎革新统一路线')
    for name, dx, dy in sorted(verts.values(), key=lambda v: (v[2], v[1], v[0])):
        fid = NAME_ID[name]
        ll.append(' %s: "%s"' % (fid, esc(name)))
        ll.append(' %s_desc: "%s"' % (fid, esc(NAME_DESC[name])))
    ll.append('# R175/R176: 浅沼 debug 进线事件')
    ll.append(' JAP_event.416.t: "危难时刻的游说"')
    ll.append(' JAP_event.416.d: "在为了罢工权的战争之后，西尾末广的经济改革彻底破产，人民电力丑闻与河上丈太郎勾结北日本当局的消息相继曝光，驻日国民革命军与旧日帝军队在大阪一线激烈交火。远东委员会认定南日本革命政权已无力自行解决日本问题，准备宣布对日本实施更直接的军事统治。\\n\\n为阻止占领当局推行军管方案，浅沼稻次郎联合向坂逸郎等人发起密集游说，承诺组建稳定的工人政府，并推动社会党、社会民主党与共产党整合为统一社会党。然而，这一妥协能否换来远东委员会的让步，仍悬于一线。"')
    ll.append(' JAP_event.416.a: "接受浅沼承诺，撤回军管方案，启动革新统一"')
    ll.append(' JAP_event.416.b: "否决游说，实施永久性军事托管"')
    loc = loc.rstrip('\n') + '\n' + '\n'.join(ll) + '\n'
    write_text(p_loc, loc, loc=True)
    print('applied:', root)


for r in (REPO, GAME):
    apply_repo(r)
