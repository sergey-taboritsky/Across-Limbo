# -*- coding: utf-8 -*-
"""R174-fix: 按用户口径修正中间两条路线结构（幂等）。
社民（米尔斯）与自由主义（丹夸）各有 2 个 available 锁的前置国策，共享「落实议会选举」：
  社民：GHA_parliamentary_elections → GHA_presidential_power_vested
  自由主义：GHA_parliamentary_elections → GHA_first_danquah_cabinet
事件先 complete_focus 共享节点，再经 525/526 完成第二层节点。"""
import os

REPO = r'C:/Users/edwar/Documents/GitHub/Across-Limbo'
GAME = r'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'
FT = 'common/national_focus/TNW_GHA_FocusTree.txt'
EV = 'events/TNW_GHA_events.txt'
LOC = 'localisation/simp_chinese/TNW_GHA_l_simp_chinese.yml'

AVAIL_SD = '\t\tavailable = {\n\t\t\tcheck_variable = { var = GHA_social_democrat_support_var value = 3 compare = greater_than_or_equals }\n\t\t}\n'
AVAIL_LB = '\t\tavailable = {\n\t\t\tcheck_variable = { var = GHA_liberal_support_var value = 3 compare = greater_than_or_equals }\n\t\t}\n'
AVAIL_SHARED = ('\t\tavailable = {\n'
                '\t\t\tOR = {\n'
                '\t\t\t\tcheck_variable = { var = GHA_social_democrat_support_var value = 3 compare = greater_than_or_equals }\n'
                '\t\t\t\tcheck_variable = { var = GHA_liberal_support_var value = 3 compare = greater_than_or_equals }\n'
                '\t\t\t}\n'
                '\t\t}\n')

EXTRA_EVENTS = """
# R174-fix: 议会选举之后的第二层 available 锁国策由事件自动完成
country_event = {
	id = GHA_event.525
	title = GHA_event.525.t
	desc = GHA_event.525.desc
	picture = GFX_news_event_generic_panzer_attack
	is_triggered_only = yes
	fire_only_once = yes
	option = {
		name = GHA_event.525.a
		complete_focus = GHA_presidential_power_vested
	}
}

country_event = {
	id = GHA_event.526
	title = GHA_event.526.t
	desc = GHA_event.526.desc
	picture = GFX_news_event_generic_panzer_attack
	is_triggered_only = yes
	fire_only_once = yes
	option = {
		name = GHA_event.526.a
		complete_focus = GHA_first_danquah_cabinet
	}
}
"""

EXTRA_LOC = [
    ' GHA_event.525.t: "实权归于总统"',
    ' GHA_event.525.desc: "议会选举结果确认了米尔斯与宪政协和派的多数地位。临时革命政权按程序移交，总统职权正式落定，共和国进入米尔斯主导的宪政轨道。"',
    ' GHA_event.525.a: "由米尔斯正式执掌总统职权"',
    ' GHA_event.526.t: "第一届丹夸内阁"',
    ' GHA_event.526.desc: "议会选举结果确认了丹夸与反对派联盟的优势。法理派完成新宪起草并组阁，临时革命政权依程序交棒，共和国转入自由宪政轨道。"',
    ' GHA_event.526.a: "由丹夸组建第一届内阁"',
]


def load(path):
    raw = open(path, 'rb').read()
    bom = raw.startswith(b'\xef\xbb\xbf')
    body = (raw[3:] if bom else raw).decode('utf-8').replace('\r\n', '\n')
    return body, bom


def save(path, body, bom):
    data = body.replace('\r\n', '\n').replace('\n', '\r\n').encode('utf-8')
    if bom:
        data = b'\xef\xbb\xbf' + data
    open(path, 'wb').write(data)


def focus_block(s, fid):
    i = s.find('id = %s\n' % fid)
    j = s.find('\n\t}', i)
    return i, j, s[i:j]


def apply(root):
    # 1) 国策树修正门控（幂等）
    p = os.path.join(root, FT)
    s, bom = load(p)
    _, _, par = focus_block(s, 'GHA_parliamentary_elections')
    if AVAIL_SHARED not in par:
        old_danquah_avail = AVAIL_LB
        assert s.count(old_danquah_avail) == 1
        s = s.replace(old_danquah_avail, '', 1)

        i, j, blk = focus_block(s, 'GHA_parliamentary_elections')
        assert AVAIL_SD in blk
        blk = blk.replace(AVAIL_SD, AVAIL_SHARED, 1)
        blk = blk.replace('\t\tmutually_exclusive = { focus = GHA_first_danquah_cabinet }\n', '', 1)
        s = s[:i] + blk + s[j:]

        for fid in ('GHA_extraordinary_party_congress', 'GHA_third_constitutionalist_campaign'):
            i, j, blk = focus_block(s, fid)
            assert '\t\tmutually_exclusive = { focus = GHA_first_danquah_cabinet }\n' in blk
            blk = blk.replace('\t\tmutually_exclusive = { focus = GHA_first_danquah_cabinet }\n', '', 1)
            s = s[:i] + blk + s[j:]

        i, j, blk = focus_block(s, 'GHA_presidential_power_vested')
        assert 'available = {' not in blk
        marker = '\t\tprerequisite = { focus = GHA_parliamentary_elections }\n'
        assert blk.count(marker) == 1
        blk = blk.replace(marker, AVAIL_SD + marker, 1)
        s = s[:i] + blk + s[j:]

        i, j, blk = focus_block(s, 'GHA_first_danquah_cabinet')
        assert 'available = {' not in blk
        marker = '\t\tprerequisite = { focus = GHA_nationalize_revolutionary_pickets }\n'
        assert blk.count(marker) == 1
        blk = blk.replace(marker, AVAIL_LB + '\t\tprerequisite = { focus = GHA_parliamentary_elections }\n', 1)
        for other in ('GHA_extraordinary_party_congress', 'GHA_parliamentary_elections', 'GHA_third_constitutionalist_campaign'):
            blk = blk.replace('\t\tmutually_exclusive = { focus = %s }\n' % other, '', 1)
        s = s[:i] + blk + s[j:]
        save(p, s, bom)

    # 2) 事件链修正（幂等）
    p = os.path.join(root, EV)
    s, bom = load(p)
    for eid, follow in [('GHA_event.521', 'GHA_event.525'), ('GHA_event.522', 'GHA_event.526'), ('GHA_event.524', 'GHA_event.525')]:
        i = s.find('id = %s\n' % eid)
        j = s.find('\n}', i)
        blk = s[i:j]
        add = '\t\tcountry_event = { id = %s days = 1 }\n' % follow
        if add in blk:
            continue
        anchor = '\t\tcomplete_focus = GHA_parliamentary_elections\n'
        if anchor not in blk:
            assert eid == 'GHA_event.522'
            assert '\t\tcomplete_focus = GHA_first_danquah_cabinet\n' in blk
            blk = blk.replace('\t\tcomplete_focus = GHA_first_danquah_cabinet\n', anchor, 1)
        blk = blk.replace(anchor, anchor + add, 1)
        s = s[:i] + blk + s[j:]
    if 'id = GHA_event.525\n' not in s:
        s = s.rstrip('\n') + '\n' + EXTRA_EVENTS
    save(p, s, bom)

    # 3) 本地化（幂等）
    p = os.path.join(root, LOC)
    s, bom = load(p)
    if ' GHA_event.525.t:' not in s:
        s = s.rstrip('\n') + '\n' + '\n'.join(EXTRA_LOC) + '\n'
        save(p, s, bom)
    print('fixed:', root)


for root in (REPO, GAME):
    apply(root)
