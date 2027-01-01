# -*- coding: utf-8 -*-
"""R175 校验：浅沼路线 30 焦点、坐标、连线、allow_branch 门控、进线事件、编码与双写。"""
import os
import re
import xml.etree.ElementTree as ET

REPO = 'C:/Users/edwar/Documents/GitHub/Across-Limbo'
GAME = 'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'
DRAWIO = 'C:/Users/edwar/Downloads/AL浅沼稻次郎.drawio'
X_OFF, Y_OFF = 14, 23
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


def read_text(path, loc=False):
    raw = open(path, 'rb').read()
    if loc:
        chk(raw.startswith(b'\xef\xbb\xbf'), os.path.basename(path) + ' BOM')
        return raw[3:].decode('utf-8').replace('\r\n', '\n')
    chk(not raw.startswith(b'\xef\xbb\xbf'), os.path.basename(path) + ' no BOM')
    chk(raw.count(b'\n') == raw.count(b'\r\n'), os.path.basename(path) + ' CRLF')
    return raw.decode('utf-8').replace('\r\n', '\n')


def parse_drawio():
    root = ET.parse(DRAWIO).getroot()
    verts, edges = {}, []
    for c in root.findall('.//mxCell'):
        if c.get('vertex') == '1':
            g = c.find('mxGeometry')
            verts[c.get('value', '')] = (int(round(float(g.get('x', 0) or 0))) // 120 + X_OFF,
                                         int(round(float(g.get('y', 0) or 0))) // 100 + Y_OFF)
        elif c.get('edge') == '1':
            edges.append((c.get('source'), c.get('target'), 'mutex' if 'flexArrow' in c.get('style', '') else 'prereq'))
    return verts, edges


src = open(os.path.join(REPO, 'scripts', '_r175_asanuma.py'), encoding='utf-8').read()
head = src.split('ROOT_ZH =')[0]
ns = {}
exec(head, ns)
NAME_ID = ns['NAME_ID']
verts, edges = parse_drawio()
V = {c.get('id'): c.get('value', '') for c in ET.parse(DRAWIO).getroot().findall('.//mxCell') if c.get('vertex') == '1'}

pre = {}
mutex = set()
for s, t, kind in edges:
    a, b = V[s], V[t]
    if kind == 'prereq':
        pre.setdefault(b, []).append(NAME_ID[a])
    else:
        mutex.add((NAME_ID[a], NAME_ID[b]))

for tag, root in (('REPO', REPO), ('GAME', GAME)):
    ft = read_text(os.path.join(root, 'common', 'national_focus', 'TNW_JAP_FocusTree.txt'))
    dec = read_text(os.path.join(root, 'common', 'decisions', 'JAP_decision.txt'))
    ev = read_text(os.path.join(root, 'events', 'TNW_JAP_events.txt'))
    loc = read_text(os.path.join(root, 'localisation', 'simp_chinese', 'TNW_JAP_l_simp_chinese.yml'), loc=True)
    kv = dict(re.findall(r'^\s*([A-Za-z0-9_.]+):\s*"((?:[^"\\]|\\.)*)"', loc, re.M))

    blocks = {}
    for m in re.finditer(r'\tfocus = \{\n(.*?)\n\t\}', ft, re.S):
        b = m.group(1)
        mid = re.search(r'^\t\tid = ([A-Za-z0-9_]+)', b, re.M)
        if mid:
            blocks[mid.group(1)] = b
    as_f = {k: v for k, v in blocks.items() if k.startswith('JAP_asanuma_')}
    chk(len(as_f) == 30, tag + ' 30 focuses, got %d' % len(as_f))
    chk(set(as_f) == set(NAME_ID.values()), tag + ' focus ID set')

    for name, (gx, gy) in verts.items():
        fid = NAME_ID[name]
        b = as_f.get(fid, '')
        x = re.search(r'^\t\tx = (-?\d+)', b, re.M)
        y = re.search(r'^\t\ty = (-?\d+)', b, re.M)
        chk(x and int(x.group(1)) == gx, tag + ' x of ' + fid)
        chk(y and int(y.group(1)) == gy, tag + ' y of ' + fid)
        chk(kv.get(fid) == name, tag + ' loc name ' + fid)
        chk(bool(kv.get(fid + '_desc')), tag + ' loc desc ' + fid)
        chk('custom_effect_tooltip' not in b and '_tt' not in b, tag + ' no _tt ' + fid)
        chk('recruit_character' not in b, tag + ' no recruit_character ' + fid)
        want_pre = sorted(pre.get(name, []))
        got_pre = sorted(re.findall(r'^\t\t\tfocus = (JAP_asanuma_[A-Za-z0-9_]+)', b, re.M))
        got_pre = [g for g in got_pre if 'focus = ' + g in b]
        # 只取 prerequisite 块中的 focus
        pblocks = re.findall(r'^\t\tprerequisite = \{\n(.*?)\n\t\t\}', b, re.M | re.S)
        got_pre = sorted(re.findall(r'focus = (JAP_asanuma_[A-Za-z0-9_]+)', '\n'.join(pblocks)))
        chk(got_pre == want_pre, tag + ' prereq ' + fid + ' got %s want %s' % (got_pre, want_pre))
        exblocks = re.findall(r'^\t\tmutually_exclusive = \{\n(.*?)\n\t\t\}', b, re.M | re.S)
        got_ex = sorted(re.findall(r'focus = (JAP_asanuma_[A-Za-z0-9_]+)', '\n'.join(exblocks)))
        want_ex = ['JAP_asanuma_kansai_faction_dominance'] if fid == 'JAP_asanuma_reorganize_mindou' else (['JAP_asanuma_reorganize_mindou'] if fid == 'JAP_asanuma_kansai_faction_dominance' else [])
        chk(got_ex == want_ex, tag + ' mutex ' + fid)

    for fid in ('JAP_asanuma_hour_of_peril', 'JAP_asanuma_dispatch_delegation'):
        ab = re.search(r'^\t\tallow_branch = \{\n(.*?)\n\t\t\}', as_f[fid], re.M | re.S)
        chk(ab and ('has_country_flag = %s' % ENTRY_FLAG) in ab.group(1), tag + ' allow_branch on ' + fid)
    others = [k for k, b in as_f.items() if 'allow_branch' in b and k not in ('JAP_asanuma_hour_of_peril', 'JAP_asanuma_dispatch_delegation')]
    chk(not others, tag + ' allow_branch only on two roots')

    chk('JAP_asanuma_entry_category' not in dec, tag + ' no regular entry category')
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

    chk(ft.count('{') == ft.count('}'), tag + ' focus tree brace balance')
    chk(dec.count('{') == dec.count('}'), tag + ' decision brace balance')
    chk(ev.count('{') == ev.count('}'), tag + ' event brace balance')

for rel in ('common/national_focus/TNW_JAP_FocusTree.txt', 'common/decisions/JAP_decision.txt',
            'events/TNW_JAP_events.txt', 'localisation/simp_chinese/TNW_JAP_l_simp_chinese.yml',
            'scripts/_r175_asanuma.py'):
    a = open(os.path.join(REPO, rel), 'rb').read()
    b = open(os.path.join(GAME, rel), 'rb').read()
    chk(a == b, 'dual write ' + rel)

print('R175 VERIFY: %d PASS / %d FAIL' % (PASS, FAIL))
assert FAIL == 0
