# -*- coding: utf-8 -*-
"""R174/R177 校验：加纳四线按本地 KR 1.7.2 VIN 进线机制对齐。
原生 add_popularity 累积 -> 520 四选项 popularity 阈值解锁 ->
complete_national_focus 自动完成 available 锁定的进线国策。"""
import os, re, itertools

REPO = r'C:/Users/edwar/Documents/GitHub/Across-Limbo'
GAME = r'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'
FILES = [
    ('history/countries/GHA - Ghana.txt', True),
    ('common/national_focus/TNW_GHA_FocusTree.txt', False),
    ('common/decisions/TNW_GHA_decisions.txt', False),
    ('events/TNW_GHA_events.txt', False),
    ('localisation/simp_chinese/TNW_GHA_l_simp_chinese.yml', True),
]
ROUTES = [
    ('socialist', 'socialism', 22, 'GHA_extraordinary_party_congress', None),
    ('social_democrat', 'Social_democracy', 30, 'GHA_parliamentary_elections', 'GHA_event.525'),
    ('liberal', 'Liberalism', 12, 'GHA_parliamentary_elections', 'GHA_event.526'),
    ('junta', 'Authoritarianism', 1, 'GHA_third_constitutionalist_campaign', None),
]
OLD_VARS = ['GHA_socialist_support_var', 'GHA_social_democrat_support_var',
            'GHA_liberal_support_var', 'GHA_junta_support_var']
FLAG = 'GHA_route_decided_flag'
AVAIL = 'available = {\n\t\t\thas_country_flag = %s\n\t\t}' % FLAG

PASS = FAIL = 0
def chk(cond, msg):
    global PASS, FAIL
    if cond: PASS += 1
    else:
        FAIL += 1
        print('FAIL:', msg)


def block(text, header, close='\n\t}'):
    i = text.find(header)
    assert i != -1, header
    j = text.find(close, i)
    return text[i:j + len(close)]


for root in (REPO, GAME):
    tag = 'REPO' if root == REPO else 'GAME'
    texts = {}
    for rel, bom_exp in FILES:
        raw = open(os.path.join(root, rel), 'rb').read()
        chk(raw.startswith(b'\xef\xbb\xbf') == bom_exp, tag + ' BOM ' + rel)
        body = raw[3:] if bom_exp else raw
        chk(b'\r\n' in body and b'\n' not in body.replace(b'\r\n', b''), tag + ' CRLF ' + rel)
        t = body.decode('utf-8').replace('\r\n', '\n')
        chk(t.count('{') == t.count('}'), tag + ' brace balance ' + rel)
        texts[rel] = t
    his = texts['history/countries/GHA - Ghana.txt']
    ft = texts['common/national_focus/TNW_GHA_FocusTree.txt']
    ev = texts['events/TNW_GHA_events.txt']
    loc = texts['localisation/simp_chinese/TNW_GHA_l_simp_chinese.yml']

    keys = re.findall(r'^\s*([A-Za-z0-9_.]+):(?:\d+)?\s*"', loc, re.M)
    chk(len(keys) == len(set(keys)), tag + ' loc duplicate keys')
    kv = dict(re.findall(r'^\s*([A-Za-z0-9_.]+):(?:\d+)?\s*"((?:[^"\\]|\\.)*)"\s*$', loc, re.M))
    chk(not re.search(r'^\s*[A-Za-z0-9_.]+_tt:', loc, re.M), tag + ' no _tt keys')
    chk('country_event = { id = GHA_event.516 days = 1 }' in block(ft, 'id = GHA_nationalize_revolutionary_pickets\n'),
        tag + ' focus triggers 516')

    # 五个进线国策：KR 式旗标 available 锁
    for fid in ('GHA_extraordinary_party_congress', 'GHA_parliamentary_elections',
                'GHA_third_constitutionalist_campaign', 'GHA_presidential_power_vested',
                'GHA_first_danquah_cabinet'):
        blk = block(ft, 'id = %s\n' % fid)
        chk(AVAIL in blk, tag + ' available ' + fid)
    for v in OLD_VARS:
        chk(v not in his and v not in ft and v not in ev, tag + ' no legacy var ' + v)

    # 三道议题：原生 add_popularity 累积
    for eid, next_eid in [('GHA_event.516', 'GHA_event.517'), ('GHA_event.517', 'GHA_event.518'), ('GHA_event.518', None)]:
        blk = block(ev, 'id = %s\n' % eid, '\n}')
        chk(blk.count('\toption = {') == 4, tag + ' 4 options ' + eid)
        for idx, (_, ideology, _, _, _) in enumerate(ROUTES):
            suf = 'abcd'[idx]
            chk('name = %s.%s' % (eid, suf) in blk, tag + ' option key ' + eid + suf)
            chk('add_popularity = { ideology = %s popularity = 0.1 }' % ideology in blk,
                tag + ' popularity ' + ideology)
            chk(kv.get('%s.%s' % (eid, suf)), tag + ' option loc ' + eid + suf)
        chk(kv.get(eid + '.t') and kv.get(eid + '.desc'), tag + ' issue loc ' + eid)
        if next_eid:
            chk(blk.count('country_event = { id = %s days = 7 }' % next_eid) == 4, tag + ' chain ' + eid)
        else:
            chk(blk.count('country_event = { id = GHA_event.520 days = 1 }') == 4,
                tag + ' dispatch 520')

    # KR indochina_events.6 式单事件 520
    b520 = block(ev, 'id = GHA_event.520\n', '\n}')
    chk(b520.count('\toption = {') == 4, tag + ' 520 four options')
    for idx, (_, ideology, _, focus, follow) in enumerate(ROUTES):
        suf = 'abcd'[idx]
        chk('name = GHA_event.520.%s' % suf in b520, tag + ' 520 option ' + suf)
        gate = 'Social_democracy >= 0.3' if ideology == 'Social_democracy' else '%s > 0.3' % ideology
        chk(gate in b520, tag + ' 520 gate ' + ideology)
        chk('complete_national_focus = %s' % focus in b520, tag + ' 520 complete ' + focus)
        chk('set_politics = { ruling_party = %s }' % ideology in b520, tag + ' 520 set_politics ' + ideology)
        chk('set_country_flag = %s' % FLAG in b520, tag + ' 520 flag')
        chk(kv.get('GHA_event.520.%s' % suf), tag + ' 520 loc ' + suf)
        if follow:
            chk('country_event = { id = %s days = 1 }' % follow in b520, tag + ' 520 follow ' + follow)
    for eid in ('GHA_event.521', 'GHA_event.522', 'GHA_event.523', 'GHA_event.524'):
        chk('id = %s' % eid not in ev, tag + ' removed legacy ' + eid)
        chk(not kv.get(eid + '.t'), tag + ' removed legacy loc ' + eid)

    for eid, focus in (('GHA_event.525', 'GHA_presidential_power_vested'),
                       ('GHA_event.526', 'GHA_first_danquah_cabinet')):
        blk = block(ev, 'id = %s\n' % eid, '\n}')
        chk('complete_national_focus = %s' % focus in blk, tag + ' complete_national_focus ' + eid)
        chk(kv.get(eid + '.t') and kv.get(eid + '.desc') and kv.get(eid + '.a'), tag + ' loc ' + eid)
    chk('complete_focus =' not in ev, tag + ' no invalid complete_focus')

    # 64 种选项组合模拟：原生 popularity 累积后至少一个选项 trigger 通过
    for combo in itertools.product(range(4), repeat=3):
        pop = [ROUTES[i][2] / 100.0 for i in range(4)]
        for pick in combo:
            pop[pick] += 0.1
        ok = [pop[i] >= 0.3 if ROUTES[i][1] == 'Social_democracy' else pop[i] > 0.3 for i in range(4)]
        chk(any(ok), tag + ' simulate ' + str(combo))
    chk(not re.search(r'_tt', ev), tag + ' no _tt in events')

for rel, _ in FILES:
    chk(open(os.path.join(REPO, rel), 'rb').read() == open(os.path.join(GAME, rel), 'rb').read(),
        'dual-write parity ' + rel)
print('R174/R177 VERIFY: %d PASS / %d FAIL' % (PASS, FAIL))
assert FAIL == 0
