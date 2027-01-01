# -*- coding: utf-8 -*-
"""R173 校验：加纳国家建设决议组、四国策 flag、本地化、编码与双写。"""
import os, re

REPO = r'C:/Users/edwar/Documents/GitHub/Across-Limbo'
GAME = r'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'
FILES = [
    ('common/national_focus/TNW_GHA_FocusTree.txt', False),
    ('common/decisions/TNW_GHA_decisions.txt', False),
    ('localisation/simp_chinese/TNW_GHA_l_simp_chinese.yml', True),
]
UNLOCK = [
    ('GHA_military_preparedness', 'GHA_nc_arms_factory_flag', 'GHA_nc_build_arms_factory', 'arms_factory'),
    ('GHA_cocoa_price_stabilisation_fund', 'GHA_nc_civil_factory_flag', 'GHA_nc_build_civil_factory', 'industrial_complex'),
    ('GHA_attract_shipping_return', 'GHA_nc_dockyard_flag', 'GHA_nc_build_dockyard', 'dockyard'),
    ('GHA_new_infrastructure_programme', 'GHA_nc_infrastructure_flag', 'GHA_nc_build_infrastructure', 'infrastructure'),
]
PASS = FAIL = 0
def chk(cond, msg):
    global PASS, FAIL
    if cond: PASS += 1
    else:
        FAIL += 1
        print('FAIL:', msg)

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
    ft, dec, loc = texts['common/national_focus/TNW_GHA_FocusTree.txt'], texts['common/decisions/TNW_GHA_decisions.txt'], texts['localisation/simp_chinese/TNW_GHA_l_simp_chinese.yml']
    keys = re.findall(r'^\s*([A-Za-z0-9_.]+):(?:\d+)?\s*"', loc, re.M)
    chk(len(keys) == len(set(keys)), tag + ' loc duplicate keys')
    kv = dict(re.findall(r'^\s*([A-Za-z0-9_.]+):(?:\d+)?\s*"((?:[^"\\]|\\.)*)"\s*$', loc, re.M))
    chk('GHA_national_construction_decision_category' in dec, tag + ' decision category')
    chk(kv.get('GHA_national_construction_decision_category') == '国家建设', tag + ' category loc')
    for fid, flag, did, btype in UNLOCK:
        i = ft.find('id = %s\n' % fid)
        j = ft.find('\n\t}', i)
        blk = ft[i:j]
        chk('set_country_flag = %s' % flag in blk, tag + ' flag on ' + fid)
        di = dec.find('%s = {' % did)
        dj = dec.find('\n\t}', di)
        dblk = dec[di:dj]
        chk('has_country_flag = %s' % flag in dblk, tag + ' decision gate ' + did)
        chk('add_building_construction = { type = %s level = 1 province =' % btype in dblk, tag + ' on-map building ' + did)
        chk('original_tag = GHA' in dblk, tag + ' tag gate ' + did)
        chk('ai_will_do = { base = 0 }' in dblk, tag + ' ai gate ' + did)
        chk(did in kv and did + '_desc' in kv, tag + ' loc ' + did)
    chk('custom_effect_tooltip' not in dec and not re.search(r'^\s*[A-Za-z0-9_]+_tt:', dec, re.M),
        tag + ' no _tt in decisions')

for rel, _ in FILES:
    chk(open(os.path.join(REPO, rel), 'rb').read() == open(os.path.join(GAME, rel), 'rb').read(),
        'dual-write parity ' + rel)
print('R173 VERIFY: %d PASS / %d FAIL' % (PASS, FAIL))
