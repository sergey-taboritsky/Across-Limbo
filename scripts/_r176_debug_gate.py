# -*- coding: utf-8 -*-
"""R176: 浅沼线常规永久锁住，进线改为 debug 事件触发。

- 删除常规入口决议 JAP_asanuma_entry_category / JAP_asanuma_convene_unity_congress
- JAP_event.416 保留为 is_triggered_only = yes 的纯 debug 事件，无任何常规触发源
- 两个根焦点 allow_branch = { has_country_flag = JAP_asanuma_route_flag } 保持不变
- 清理悬空本地化键，同步更新 R175 装填脚本与校验脚本
"""
import os
import re
import shutil

REPO = 'C:/Users/edwar/Documents/GitHub/Across-Limbo'
GAME = 'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'
ROOTS = ('JAP_asanuma_hour_of_peril', 'JAP_asanuma_dispatch_delegation')
ENTRY_FLAG = 'JAP_asanuma_route_flag'


def read_text(path, loc=False):
    raw = open(path, 'rb').read()
    if loc:
        assert raw.startswith(b'\xef\xbb\xbf'), path
        return raw[3:].decode('utf-8')
    assert not raw.startswith(b'\xef\xbb\xbf'), path
    return raw.decode('utf-8')


def write_text(path, text, loc=False):
    data = text.replace('\r\n', '\n').replace('\n', '\r\n').encode('utf-8')
    if loc:
        data = b'\xef\xbb\xbf' + data
    open(path, 'wb').write(data)


def apply(root):
    # 1) 删除常规入口决议整块
    p_dec = os.path.join(root, 'common', 'decisions', 'JAP_decision.txt')
    d = read_text(p_dec).replace('\r\n', '\n')
    marker = '\n# ===== R175: 浅沼稻次郎革新统一进线入口'
    assert d.count(marker) == 1, 'entry decision marker'
    i = d.find(marker)
    assert 'JAP_asanuma_entry_category = {' in d[i:]
    assert 'JAP_asanuma_convene_unity_congress' in d[i:]
    d = d[:i].rstrip('\n') + '\n'
    assert 'JAP_asanuma_entry_category' not in d
    assert 'JAP_asanuma_convene_unity_congress' not in d
    assert 'JAP_event.416' not in d
    write_text(p_dec, d)

    # 2) 事件改成 debug 专用：无常规触发源、无 AI 加权，仅控制台 event JAP_event.416 触发
    p_ev = os.path.join(root, 'events', 'TNW_JAP_events.txt')
    e = read_text(p_ev).replace('\r\n', '\n')
    old_head = ('# ===== R175: 革新统一进线事件（浅沼游说远东委员会 / 对应 game_rules 的 FAIL 与 OCCUPY 两档）=====\n'
                'country_event = {\n'
                '\tid = JAP_event.416\n')
    assert e.count(old_head) == 1, 'event head'
    new_head = ('# ===== R175/R176: 浅沼进线 debug 事件（常规永久锁住；仅控制台 event JAP_event.416 触发；'
                '待河上丈太郎路线完工后再接正式接口）=====\n'
                'country_event = {\n'
                '\tid = JAP_event.416\n')
    e = e.replace(old_head, new_head, 1)
    m = re.search(r'\n\toption = \{\n\t\tname = JAP_event\.416\.a\n(.*?)\n\t\}\n\toption = \{\n\t\tname = JAP_event\.416\.b\n', e, re.S)
    assert m, 'option a block'
    old_a = m.group(1)
    assert 'ai_chance = {' in old_a
    new_a = ('\t\tset_country_flag = %s\n'
             '\t\tadd_stability = 0.05\n'
             '\t\tadd_political_power = 50' % ENTRY_FLAG)
    e = e[:m.start(1)] + new_a + e[m.end(1):]
    assert 'ai_chance' not in e[e.find('id = JAP_event.416'):]
    assert 'has_game_rule' not in e[e.find('id = JAP_event.416'):]
    write_text(p_ev, e)

    # 3) 焦点树注释同步（allow_branch 门控不动）
    p_ft = os.path.join(root, 'common', 'national_focus', 'TNW_JAP_FocusTree.txt')
    s = read_text(p_ft).replace('\r\n', '\n')
    old_c = ('\t# 开头两个根焦点由 allow_branch 隐藏，进线事件 JAP_event.416 设置 %s 后才显示整条分支' % ENTRY_FLAG)
    assert s.count(old_c) == 1
    new_c = ('\t# 常规永久锁住：开头两个根焦点由 allow_branch 隐藏，仅 debug 事件 JAP_event.416 '
             '设置 %s 后才显示整条分支；待河上丈太郎路线完工后接正式接口' % ENTRY_FLAG)
    s = s.replace(old_c, new_c, 1)
    for fid in ROOTS:
        i = s.find('id = %s\n' % fid)
        assert i != -1
        j = s.find('\n\t}', i)
        blk = s[i:j]
        assert 'allow_branch = {' in blk and ('has_country_flag = %s' % ENTRY_FLAG) in blk
    write_text(p_ft, s)

    # 4) 本地化清理悬空入口决议键
    p_loc = os.path.join(root, 'localisation', 'simp_chinese', 'TNW_JAP_l_simp_chinese.yml')
    loc = read_text(p_loc, loc=True).replace('\r\n', '\n')
    for key in ('JAP_asanuma_convene_unity_congress', 'JAP_asanuma_convene_unity_congress_desc'):
        line = ' %s: "' % key
        assert loc.count(line) == 1, key
        k = loc.find(line)
        j = loc.find('\n', k)
        loc = loc[:k] + loc[j + 1:]
    old_lc = '# R175: 浅沼进线入口'
    assert loc.count(old_lc) == 1
    loc = loc.replace(old_lc, '# R175/R176: 浅沼 debug 进线事件', 1)
    write_text(p_loc, loc, loc=True)
    print('applied:', root)


# 5) 同步 R175 装填脚本（保持可复现口径一致）
p_gen = os.path.join(REPO, 'scripts', '_r175_asanuma.py')
g = read_text(p_gen).replace('\r\n', '\n')
g = g.replace(
    "\tlines.append('\\t# 开头两个根焦点由 allow_branch 隐藏，进线事件 JAP_event.416 设置 %s 后才显示整条分支' % ENTRY_FLAG)",
    "\tlines.append('\\t# 常规永久锁住：开头两个根焦点由 allow_branch 隐藏，仅 debug 事件 JAP_event.416 设置 %s 后才显示整条分支；待河上丈太郎路线完工后接正式接口' % ENTRY_FLAG)",
    1,
)
i = g.find('    # 2) decision: 进线入口\n')
j = g.find('    # 3) entry event\n', i)
if i != -1 and j != -1:
    g = g[:i] + '    # 2) 常规入口决议已移除（R176：浅沼线仅 debug 事件触发，常规永久锁住）\n\n' + g[j:]
    g = g.replace(
        "    e += '# ===== R175: 革新统一进线事件（浅沼游说远东委员会 / 对应 game_rules 的 FAIL 与 OCCUPY 两档）=====\\n'",
        "    e += '# ===== R175/R176: 浅沼进线 debug 事件（常规永久锁住；仅控制台 event JAP_event.416 触发；待河上丈太郎路线完工后再接正式接口）=====\\n'",
        1,
    )
    old_ai = ("""    e += '\\t\\tai_chance = {\\n'
    e += '\\t\\t\\tfactor = 1\\n'
    e += '\\t\\t\\tmodifier = {\\n'
    e += '\\t\\t\\t\\tfactor = 100\\n'
    e += '\\t\\t\\t\\thas_game_rule = { rule = JAP_socialist_future_path option = JAP_SOCIALIST_FUTURE_PATH_FAIL }\\n'
    e += '\\t\\t\\t}\\n'
    e += '\\t\\t\\tmodifier = {\\n'
    e += '\\t\\t\\t\\tfactor = 0\\n'
    e += '\\t\\t\\t\\thas_game_rule = { rule = JAP_socialist_future_path option = JAP_SOCIALIST_FUTURE_PATH_OCCUPY }\\n'
    e += '\\t\\t\\t}\\n'
    e += '\\t\\t}\\n'
""")
    assert g.count(old_ai) == 1, 'gen ai_chance'
    g = g.replace(old_ai, '', 1)
    for line in (
        "    ll.append('# R175: 浅沼进线入口')\n",
        "    ll.append(' JAP_asanuma_convene_unity_congress: \"浅沼稻次郎游说远东委员会\"')\n",
        "    ll.append(' JAP_asanuma_convene_unity_congress_desc: \"在工团主义实验破产与宇野论战开启之后，由浅沼稻次郎出面向远东委员会争取撤回军管方案，决定革新统一或永久性托管的政治前途。\"')\n",
    ):
        assert g.count(line) == 1, line
    g = g.replace("    ll.append('# R175: 浅沼进线入口')\n", "    ll.append('# R175/R176: 浅沼 debug 进线事件')\n", 1)
    g = g.replace("    ll.append(' JAP_asanuma_convene_unity_congress: \"浅沼稻次郎游说远东委员会\"')\n", '', 1)
    g = g.replace("    ll.append(' JAP_asanuma_convene_unity_congress_desc: \"在工团主义实验破产与宇野论战开启之后，由浅沼稻次郎出面向远东委员会争取撤回军管方案，决定革新统一或永久性托管的政治前途。\"')\n", '', 1)
    write_text(p_gen, g)

# 6) 同步 R175 校验脚本
p_ver = os.path.join(REPO, 'scripts', '_r175_verify.py')
v = read_text(p_ver).replace('\r\n', '\n')
old_chk = """    chk('JAP_asanuma_entry_category = {' in dec, tag + ' entry decision category')
    chk('has_completed_focus = JAP_Uno_debate_28_days' in dec, tag + ' entry decision gate')
    chk('has_country_flag = JAP_experiment_failure_flag' in dec, tag + ' failure gate')
    chk('has_game_rule = { rule = JAP_socialist_future_path option = JAP_SOCIALIST_FUTURE_PATH_FAIL }' in dec, tag + ' game rule gate')
    chk('id = JAP_event.416' in ev, tag + ' entry event')
    chk('set_country_flag = %s' % ENTRY_FLAG in ev, tag + ' entry event sets flag')
    chk('set_country_flag = JAP_asanuma_trusteeship_flag' in ev, tag + ' occupy branch')
    for k in ('JAP_asanuma_convene_unity_congress', 'JAP_asanuma_convene_unity_congress_desc',
              'JAP_event.416.t', 'JAP_event.416.d', 'JAP_event.416.a', 'JAP_event.416.b'):
        chk(bool(kv.get(k)), tag + ' loc ' + k)
"""
if old_chk in v:
    new_chk = """    chk('JAP_asanuma_entry_category' not in dec, tag + ' no regular entry category')
    chk('JAP_asanuma_convene_unity_congress' not in dec, tag + ' no regular entry decision')
    chk('JAP_event.416' not in dec, tag + ' no regular trigger for debug event')
    chk('id = JAP_event.416' in ev, tag + ' debug entry event')
    chk('is_triggered_only = yes' in ev[ev.find('id = JAP_event.416'):], tag + ' debug entry event triggered-only')
    chk('ai_chance' not in ev[ev.find('id = JAP_event.416'):], tag + ' debug event no ai chance')
    chk('set_country_flag = %s' % ENTRY_FLAG in ev, tag + ' entry event sets flag')
    chk('set_country_flag = JAP_asanuma_trusteeship_flag' in ev, tag + ' occupy branch')
    for k in ('JAP_event.416.t', 'JAP_event.416.d', 'JAP_event.416.a', 'JAP_event.416.b'):
        chk(bool(kv.get(k)), tag + ' loc ' + k)
    for k in ('JAP_asanuma_convene_unity_congress', 'JAP_asanuma_convene_unity_congress_desc'):
        chk(not kv.get(k), tag + ' no stale loc ' + k)
"""
    v = v.replace(old_chk, new_chk, 1)
    write_text(p_ver, v)

for r in (REPO, GAME):
    apply(r)
    if r == REPO:
        continue
    for rel in ('scripts/_r175_asanuma.py', 'scripts/_r175_verify.py', 'scripts/_r176_debug_gate.py'):
        shutil.copyfile(os.path.join(REPO, rel), os.path.join(r, rel))
