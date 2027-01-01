# -*- coding: utf-8 -*-
"""R176 校验：浅沼线常规永久锁住、debug 事件触发、allow_branch 保持、双写与编码。"""
import os
import re

REPO = 'C:/Users/edwar/Documents/GitHub/Across-Limbo'
GAME = 'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'
ENTRY_FLAG = 'JAP_asanuma_route_flag'
PASS = 0
FAIL = 0


def chk(cond, msg):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print('FAIL:', msg)


def raw(path):
    return open(path, 'rb').read()


def read(path):
    return raw(path).decode('utf-8-sig').replace('\r\n', '\n')


for tag, root in (('REPO', REPO), ('GAME', GAME)):
    dec = read(os.path.join(root, 'common/decisions/JAP_decision.txt'))
    ev = read(os.path.join(root, 'events/TNW_JAP_events.txt'))
    ft = read(os.path.join(root, 'common/national_focus/TNW_JAP_FocusTree.txt'))
    loc = open(os.path.join(root, 'localisation/simp_chinese/TNW_JAP_l_simp_chinese.yml'), 'rb').read()

    chk('JAP_asanuma_entry_category' not in dec, tag + ' no entry category')
    chk('JAP_asanuma_convene_unity_congress' not in dec, tag + ' no entry decision')
    chk('JAP_event.416' not in dec, tag + ' no decision trigger of 416')
    chk('JAP_experiment_failure_flag' not in dec[dec.find('JAP_Uno_support_uno_decision'):],
        tag + ' no failure gate tied to asanuma')

    e416 = ev[ev.find('id = JAP_event.416'):]
    chk('id = JAP_event.416' in e416, tag + ' debug event exists')
    chk('is_triggered_only = yes' in e416, tag + ' debug event triggered-only')
    chk('ai_chance' not in e416, tag + ' debug event no ai chance')
    chk('has_game_rule' not in e416, tag + ' debug event no game rule gate')
    chk('event JAP_event.416' in ev[ev.find('# ===== R175/R176: 浅沼进线 debug 事件'):], tag + ' debug event comment')
    chk('set_country_flag = %s' % ENTRY_FLAG in e416, tag + ' debug event sets entry flag')
    chk('set_country_flag = JAP_asanuma_trusteeship_flag' in e416, tag + ' debug event sets trusteeship flag')
    chk('JAP_event.416.t:' in loc.decode('utf-8-sig') and 'JAP_event.416.a:' in loc.decode('utf-8-sig'),
        tag + ' debug event loc intact')

    ltxt = loc.decode('utf-8-sig')
    chk('JAP_asanuma_convene_unity_congress:' not in ltxt, tag + ' no stale loc key')
    chk('JAP_asanuma_convene_unity_congress_desc:' not in ltxt, tag + ' no stale loc desc key')

    blocks = {}
    for m in re.finditer(r'\tfocus = \{\n(.*?)\n\t\}', ft, re.S):
        mid = re.search(r'^\t\tid = ([A-Za-z0-9_]+)', m.group(1), re.M)
        if mid:
            blocks[mid.group(1)] = m.group(1)
    as_f = {k: v for k, v in blocks.items() if k.startswith('JAP_asanuma_')}
    chk(len(as_f) == 30, tag + ' 30 asanuma focuses, got %d' % len(as_f))
    roots = ('JAP_asanuma_hour_of_peril', 'JAP_asanuma_dispatch_delegation')
    for fid in roots:
        ab = re.search(r'allow_branch = \{\n(.*?)\n\t\t\}', as_f[fid], re.S)
        chk(ab and 'has_country_flag = %s' % ENTRY_FLAG in ab.group(1), tag + ' allow_branch on ' + fid)
    chk(not [k for k, v in as_f.items() if 'allow_branch' in v and k not in roots],
        tag + ' allow_branch only on two roots')
    chk('常规永久锁住' in ft[ft.find('id = JAP_asanuma_hour_of_peril') - 300:ft.find('id = JAP_asanuma_hour_of_peril')],
        tag + ' tree comment updated')

    # 全模组扫描常规触发源与旗标设置点
    hits = []
    for base, _, files in os.walk(root):
        rel = os.path.relpath(base, root)
        if rel.startswith('.git') or rel.startswith('dev_file') or rel.startswith('scripts'):
            continue
        for fn in files:
            if not fn.endswith(('.txt', '.yml', '.info')):
                continue
            p = os.path.join(base, fn)
            t = read(p)
            if not p.endswith('TNW_JAP_events.txt') and re.search(r'(country_event|news_event)\s*=\s*\{\s*id\s*=\s*JAP_event\.416', t):
                hits.append('TRIGGER:' + rel + '/' + fn)
            if 'set_country_flag = %s' % ENTRY_FLAG in t and not p.endswith('TNW_JAP_events.txt'):
                hits.append('FLAG:' + rel + '/' + fn)
    chk(not hits, tag + ' no regular trigger or flag source: ' + repr(hits))

for rel in ('common/decisions/JAP_decision.txt', 'events/TNW_JAP_events.txt',
            'common/national_focus/TNW_JAP_FocusTree.txt',
            'localisation/simp_chinese/TNW_JAP_l_simp_chinese.yml',
            'scripts/_r175_asanuma.py', 'scripts/_r175_verify.py', 'scripts/_r176_debug_gate.py'):
    chk(raw(os.path.join(REPO, rel)) == raw(os.path.join(GAME, rel)), 'parity ' + rel)

print('R176 VERIFY: %d PASS / %d FAIL' % (PASS, FAIL))
assert FAIL == 0
