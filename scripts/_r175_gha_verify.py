# -*- coding: utf-8 -*-
"""R175 加纳校验：全部建设决议改为地图固定地块，四条路线各两个独特决议由国策 flag 解锁。"""
import os
import re

REPO = 'C:/Users/edwar/Documents/GitHub/Across-Limbo'
GAME = 'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'
src = open(os.path.join(REPO, 'scripts', '_r175_gha_onmap.py'), encoding='utf-8').read()
ns = {}
exec(src.split('def read_text')[0], ns)
GENERIC = ns['GENERIC']
ROUTE_UNIQUE = ns['ROUTE_UNIQUE']

PASS = FAIL = 0


def chk(cond, msg):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print('FAIL:', msg)


def read_text(path, loc=False):
    raw = open(path, 'rb').read()
    chk(raw.startswith(b'\xef\xbb\xbf') == loc, os.path.basename(path) + ' BOM')
    body = raw[3:] if loc else raw
    chk(body.count(b'\n') == body.count(b'\r\n'), os.path.basename(path) + ' CRLF')
    return body.decode('utf-8').replace('\r\n', '\n')


for tag, root in (('REPO', REPO), ('GAME', GAME)):
    ft = read_text(os.path.join(root, 'common', 'national_focus', 'TNW_GHA_FocusTree.txt'))
    dec = read_text(os.path.join(root, 'common', 'decisions', 'TNW_GHA_decisions.txt'))
    loc = read_text(os.path.join(root, 'localisation', 'simp_chinese', 'TNW_GHA_l_simp_chinese.yml'), loc=True)
    keys = re.findall(r'^\s*([A-Za-z0-9_.]+):(?:\d+)?\s*"', loc, re.M)
    chk(len(keys) == len(set(keys)), tag + ' loc no duplicate keys')
    kv = dict(re.findall(r'^\s*([A-Za-z0-9_.]+):(?:\d+)?\s*"((?:[^"\\]|\\.)*)"\s*$', loc, re.M))
    chk(ft.count('{') == ft.count('}'), tag + ' focus brace balance')
    chk(dec.count('{') == dec.count('}'), tag + ' decisions brace balance')
    chk('add_offsite_building' not in dec.split('GHA_national_construction_decision_category = {')[1], tag + ' no offsite building in construction category')
    chk('custom_effect_tooltip' not in dec, tag + ' no custom_effect_tooltip')

    for did, btype, state, province, desc in GENERIC:
        i = dec.find('\t%s = {' % did)
        j = dec.find('\n\t}', i)
        blk = dec[i:j]
        chk('random_owned_state = {' in blk, tag + ' on-map wrapper ' + did)
        chk('limit = { state = %d }' % state in blk, tag + ' state ' + did)
        chk('add_extra_state_shared_building_slots = 1' in blk, tag + ' slot ' + did)
        chk('add_building_construction = { type = %s level = 1 province = %d instant_build = yes }' % (btype, province) in blk, tag + ' building ' + did)
        chk('fire_only_once = yes' in blk, tag + ' once ' + did)
        chk(kv.get(did + '_desc') == desc, tag + ' desc ' + did)

    for route, fid, flag, did, btype, state, province, name, desc in ROUTE_UNIQUE:
        i = dec.find('\t%s = {' % did)
        j = dec.find('\n\t}', i)
        blk = dec[i:j]
        chk('visible = { has_country_flag = %s }' % flag in blk, tag + ' visible ' + did)
        chk('has_country_flag = %s' % flag in blk, tag + ' available ' + did)
        if state != 274:
            chk('owns = %d' % state in blk, tag + ' state ownership gate ' + did)
        chk('limit = { state = %d }' % state in blk and 'province = %d instant_build = yes' % province in blk, tag + ' province ' + did)
        chk('type = %s' % btype in blk, tag + ' type ' + did)
        fi = ft.find('id = %s\n' % fid)
        fj = ft.find('\n\t}', fi)
        chk('set_country_flag = %s' % flag in ft[fi:fj], tag + ' flag on focus ' + fid)
        chk(kv.get(did) == name and kv.get(did + '_desc') == desc, tag + ' loc ' + did)

for rel in ('common/national_focus/TNW_GHA_FocusTree.txt',
            'common/decisions/TNW_GHA_decisions.txt',
            'localisation/simp_chinese/TNW_GHA_l_simp_chinese.yml',
            'scripts/_r175_gha_onmap.py'):
    a = open(os.path.join(REPO, rel), 'rb').read()
    b = open(os.path.join(GAME, rel), 'rb').read()
    chk(a == b, 'dual write ' + rel)

print('R175 GHA VERIFY: %d PASS / %d FAIL' % (PASS, FAIL))
assert FAIL == 0
