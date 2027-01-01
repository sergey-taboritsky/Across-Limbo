# -*- coding: utf-8 -*-
"""R177: 按本地 KR 1.7.2 (D:/steam/steamapps/workshop/content/394360/1521695605)
VIN 越南进线源码逐项对齐加纳四线进线。

KR 源码依据：
- common/national_focus/VIN focus (Vietnam).txt: VIN_National_Assembly.select_effect
  触发 indochina_events.20；completion_reward 触发 indochina_events.6，并 set_country_flag = VIN_national_assembly。
- 各路线进线国策 VIN_*_Revolution 的 available 用 has_country_flag = VIN_national_assembly
  锁住（custom_override_tooltip 提供提示）。
- events/VIN events (Vietnam).txt: indochina_events.20 选项通过 add_popularity 累积党派支持率；
  indochina_events.6 四个选项各自 trigger 检查意识形态 popularity 阈值（> 0.3），
  选项内 set_politics = { ruling_party = ... } + complete_national_focus = VIN_*_Revolution
  + 链式触发内阁事件。

对齐改动：
1. 四个自定义支持率变量 -> 原生 add_popularity（socialism / Social_democracy / Liberalism / Authoritarianism）。
2. 520-524 四条严格最高判定事件 -> KR indochina_events.6 式单事件 520（四选项 trigger 阈值 + complete_national_focus）。
3. 修复致命语法错误 complete_focus -> complete_national_focus（HOI4 无 complete_focus 指令）。
4. 进线国策 available -> has_country_flag = GHA_route_decided_flag（KR 式旗标锁）。
"""
import os
import re

REPO = 'C:/Users/edwar/Documents/GitHub/Across-Limbo'
GAME = 'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'

ROUTES = [
    ('socialist', 'socialism', 'GHA_extraordinary_party_congress', None),
    ('social_democrat', 'Social_democracy', 'GHA_parliamentary_elections', 'GHA_event.525'),
    ('liberal', 'Liberalism', 'GHA_parliamentary_elections', 'GHA_event.526'),
    ('junta', 'Authoritarianism', 'GHA_third_constitutionalist_campaign', None),
]
OLD_VARS = ['GHA_socialist_support_var', 'GHA_social_democrat_support_var',
            'GHA_liberal_support_var', 'GHA_junta_support_var']
FLAG = 'GHA_route_decided_flag'


def read(path, loc=False):
    raw = open(path, 'rb').read()
    if loc:
        assert raw.startswith(b'\xef\xbb\xbf'), path
        return raw[3:].decode('utf-8').replace('\r\n', '\n')
    assert not raw.startswith(b'\xef\xbb\xbf'), path
    return raw.decode('utf-8').replace('\r\n', '\n')


def write(path, text, loc=False):
    data = text.replace('\r\n', '\n').replace('\n', '\r\n').encode('utf-8')
    if loc:
        data = b'\xef\xbb\xbf' + data
    open(path, 'wb').write(data)


def focus_block(text, fid):
    i = text.find('id = %s\n' % fid)
    assert i != -1, fid
    j = text.find('\n\t}', i)
    return i, j + 3


def replace_available(blk, cond):
    i = blk.find('\t\tavailable = {')
    assert i != -1, blk[:200]
    j = blk.find('\n\t\t}', i)
    assert j != -1
    return blk[:i] + '\t\tavailable = {\n\t\t\t%s\n\t\t}' % cond + blk[j + len('\n\t\t}'):]


def event_block(text, eid):
    i = text.find('\tcountry_event = {\n\tid = %s\n' % eid)
    if i == -1:
        i = text.find('id = %s\n' % eid)
        i = text.rfind('country_event = {', 0, i)
    assert i != -1, eid
    j = text.find('\n}', i)
    return i, j + 2


def apply(root):
    # 1) history: 删除四个自定义支持率变量初始化
    p_his = os.path.join(root, 'history', 'countries', 'GHA - Ghana.txt')
    h = read(p_his, loc=True)
    for v in OLD_VARS:
        line = 'set_variable = { %s = 0 }\n' % v
        assert h.count(line) == 1, v
        h = h.replace(line, '', 1)
    write(p_his, h, loc=True)

    # 2) 国策树：五个进线国策 available 改为 KR 式旗标锁
    p_ft = os.path.join(root, 'common', 'national_focus', 'TNW_GHA_FocusTree.txt')
    ft = read(p_ft)
    for fid in ('GHA_extraordinary_party_congress', 'GHA_parliamentary_elections',
                'GHA_third_constitutionalist_campaign', 'GHA_presidential_power_vested',
                'GHA_first_danquah_cabinet'):
        i, j = focus_block(ft, fid)
        blk = replace_available(ft[i:j], 'has_country_flag = %s' % FLAG)
        ft = ft[:i] + blk + ft[j:]
    write(p_ft, ft)

    # 3) 事件：516-518 改为原生 add_popularity；518 仅触发 520；520-524 合并为 KR 式单事件 520；525/526 修指令
    p_ev = os.path.join(root, 'events', 'TNW_GHA_events.txt')
    ev = read(p_ev)
    for eid, nxt in (('GHA_event.516', 'GHA_event.517'),
                     ('GHA_event.517', 'GHA_event.518'),
                     ('GHA_event.518', None)):
        i, j = event_block(ev, eid)
        blk = ev[i:j]
        for idx, (_, ideology, _, _) in enumerate(ROUTES):
            suf = 'abcd'[idx]
            old = ('\t\tname = %s.%s\n'
                   '\t\thidden_effect = {\n'
                   '\t\t\tadd_to_variable = { var = %s value = 3 }\n'
                   '\t\t}\n') % (eid, suf, OLD_VARS[idx])
            assert blk.count(old) == 1, (eid, suf)
            blk = blk.replace(old, '\t\tname = %s.%s\n\t\tadd_popularity = { ideology = %s popularity = 0.1 }\n'
                              % (eid, suf, ideology), 1)
        if nxt:
            assert blk.count('country_event = { id = %s days = 7 }' % nxt) == 4
        else:
            old = ('\t\tcountry_event = { id = GHA_event.520 days = 1 }\n'
                   '\t\tcountry_event = { id = GHA_event.521 days = 1 }\n'
                   '\t\tcountry_event = { id = GHA_event.522 days = 1 }\n'
                   '\t\tcountry_event = { id = GHA_event.523 days = 1 }\n'
                   '\t\tcountry_event = { id = GHA_event.524 days = 2 }\n')
            assert blk.count(old) == 4
            blk = blk.replace(old, '\t\tcountry_event = { id = GHA_event.520 days = 1 }\n')
        ev = ev[:i] + blk + ev[j:]

    # 用 KR indochina_events.6 式单事件替换 520-524
    i520, _ = event_block(ev, 'GHA_event.520')
    i525, _ = event_block(ev, 'GHA_event.525')
    new520 = ['# R177: 按本地 KR VIN indochina_events.6 口径——原生 popularity 阈值解锁选项，事件内 complete_national_focus 自动进线']
    new520.append('country_event = {')
    new520.append('\tid = GHA_event.520')
    new520.append('\ttitle = GHA_event.520.t')
    new520.append('\tdesc = GHA_event.520.desc')
    new520.append('\tpicture = GFX_news_event_generic_panzer_attack')
    new520.append('\tis_triggered_only = yes')
    new520.append('\tfire_only_once = yes')
    new520.append('')
    for idx, (_, ideology, focus, follow) in enumerate(ROUTES):
        suf = 'abcd'[idx]
        # 社民开局 30% 用 >= 0.3 兜底保证永不死局；其余严格 > 0.3（KR 口径）
        gate = ('Social_democracy >= 0.3' if ideology == 'Social_democracy'
                else '%s > 0.3' % ideology)
        new520.append('\toption = {')
        new520.append('\t\tname = GHA_event.520.%s' % suf)
        new520.append('\t\ttrigger = {')
        new520.append('\t\t\t%s' % gate)
        new520.append('\t\t}')
        new520.append('\t\tset_country_flag = %s' % FLAG)
        new520.append('\t\tset_politics = { ruling_party = %s }' % ideology)
        new520.append('\t\tadd_popularity = { ideology = %s popularity = 0.05 }' % ideology)
        new520.append('\t\tcomplete_national_focus = %s' % focus)
        if follow:
            new520.append('\t\tcountry_event = { id = %s days = 1 }' % follow)
        new520.append('\t\tai_chance = {')
        new520.append('\t\t\tbase = 30')
        new520.append('\t\t\tmodifier = {')
        new520.append('\t\t\t\tfactor = 3')
        new520.append('\t\t\t\t%s > 0.4' % ideology)
        new520.append('\t\t\t}')
        new520.append('\t\t}')
        new520.append('\t}')
    new520.append('}')
    new520.append('')
    ev = ev[:i520] + '\n'.join(new520) + '\n' + ev[i525:]

    for eid, focus in (('GHA_event.525', 'GHA_presidential_power_vested'),
                       ('GHA_event.526', 'GHA_first_danquah_cabinet')):
        i, j = event_block(ev, eid)
        blk = ev[i:j]
        assert blk.count('complete_focus = %s' % focus) == 1
        blk = blk.replace('complete_focus = %s' % focus, 'complete_national_focus = %s' % focus, 1)
        ev = ev[:i] + blk + ev[j:]
    assert 'complete_focus =' not in ev
    assert 'add_to_variable = { var = GHA_' + OLD_VARS[0] not in ev
    write(p_ev, ev)

    # 4) 本地化：删除 521-524 键，520 改中性标题与四选项
    p_loc = os.path.join(root, 'localisation', 'simp_chinese', 'TNW_GHA_l_simp_chinese.yml')
    loc = read(p_loc, loc=True)
    for eid in ('GHA_event.521', 'GHA_event.522', 'GHA_event.523', 'GHA_event.524'):
        for suf in ('.t', '.desc', '.a'):
            line = ' %s%s: "' % (eid, suf)
            assert loc.count(line) == 1, line
            k = loc.find(line)
            j = loc.find('\n', k)
            loc = loc[:k] + loc[j + 1:]
    def set_loc(key, val):
        nonlocal loc
        pat = r'^ %s: ".*"$' % re.escape(key)
        assert re.search(pat, loc, re.M), key
        loc = re.sub(pat, ' %s: "%s"' % (key, val), loc, count=1, flags=re.M)
    set_loc('GHA_event.520.t', '共和国的路线表决')
    set_loc('GHA_event.520.desc', '三道议题表决完毕，各派在行政委员会、产区与港口的支持率已见分晓。议会、党代会与军方都拿到了各自的政治筹码，共和国必须由取得多数拥护的一方接管，路线不再有回旋余地。')
    set_loc('GHA_event.520.a', '阶级高于民族，召开特别党代会，正式确立群众动员路线')
    insert_after = ' GHA_event.520.a: "阶级高于民族，召开特别党代会，正式确立群众动员路线"'
    assert loc.count(insert_after) == 1
    loc = loc.replace(insert_after, insert_after + '\n'
        ' GHA_event.520.b: "票箱取代街垒，举行议会选举，确立米尔斯宪政协和路线"\n'
        ' GHA_event.520.c: "恢复宪政程序，组建第一届丹夸内阁，确立自由宪政路线"\n'
        ' GHA_event.520.d: "冻结党派占领，发动第三次护宪运动，确立军政府管制"', 1)
    write(p_loc, loc, loc=True)
    print('applied:', root)


for r in (REPO, GAME):
    apply(r)
