# -*- coding: utf-8 -*-
"""R172 校验：全模组 history 之外零 recruit_character；目标招募行归口 history；保留其他效果；双写与编码合规。"""
import os, re

REPO = r'C:/Users/edwar/Documents/GitHub/Across-Limbo'
GAME = r'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'
SKIP_DIRS = {'.git', 'dev_skill', 'scripts', 'dev_file', '_tnw_scratch'}

PASS = FAIL = 0
def chk(cond, msg):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print('FAIL:', msg)

# 1) 全模组扫描 history 之外的招募动作
offenders = []
for root, dirs, files in os.walk(REPO):
    dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
    for fn in files:
        p = os.path.join(root, fn)
        rel = os.path.relpath(p, REPO).replace('\\', '/')
        if rel.startswith('history/'):
            continue
        if not fn.endswith(('.txt', '.yml', '.info')):
            continue
        raw = open(p, 'rb').read()
        if raw.startswith(b'\xef\xbb\xbf'):
            raw = raw[3:]
        text = raw.decode('utf-8', errors='replace')
        for m in re.finditer(r'recruit_character\s*=', text):
            line = text[:m.start()].count('\n') + 1
            offenders.append('%s:%d' % (rel, line))
chk(not offenders, 'recruit_character outside history: ' + ', '.join(offenders))

# 2) 目标归口完整性与其他效果未动
TARGETS = [
    ('history/countries/JAP - Japan.txt', 'recruit_character = JAP_Kimoto_Denichi'),
    ('history/countries/JAP - Japan.txt', 'recruit_character = JAP_Ariyoshi_Koji'),
    ('history/countries/CHA - Chad.txt', 'recruit_character = CHA_Gabriel_Lisette'),
    ('history/countries/KNR - North Korea.txt', 'recruit_character = KOR_Ji_Cheong_Cheon'),
    ('common/national_focus/TNW_JAP_FocusTree.txt', 'add_unit_leader_role = { character = JAP_Jack_Shirai'),
    ('events/TNW_CHA_events.txt', 'set_country_leader = CHA_Gabriel_Lisette'),
    ('events/TNW_KNR_events.txt', 'set_country_leader = KOR_Ji_Cheong_Cheon'),
]
ALL_FILES = [
    'history/countries/JAP - Japan.txt',
    'history/countries/CHA - Chad.txt',
    'history/countries/KNR - North Korea.txt',
    'history/countries/KOR - Korea.txt',
    'common/national_focus/TNW_JAP_FocusTree.txt',
    'events/TNW_CHA_events.txt',
    'events/TNW_KNR_events.txt',
]
texts = {}
for root in (REPO, GAME):
    tag = 'REPO' if root == REPO else 'GAME'
    for rel in ALL_FILES:
        a = open(os.path.join(root, rel), 'rb').read()
        bom = a.startswith(b'\xef\xbb\xbf')
        body = a[3:] if bom else a
        chk(b'\r\n' in body and b'\n' not in body.replace(b'\r\n', b''), tag + ' CRLF ' + rel)
        chk(bom == rel.startswith('history/'), tag + ' BOM ' + rel)
        t = body.decode('utf-8')
        chk(t.count('{') == t.count('}'), tag + ' brace balance ' + rel)
        texts[(tag, rel)] = t
    for rel, line in TARGETS:
        chk(line in texts[(tag, rel)], tag + ' line ' + rel + ' :: ' + line)
    # JAP 开局领袖顺序未变
    first = re.search(r'^recruit_character\s*=\s*([A-Za-z0-9_]+)', texts[(tag, 'history/countries/JAP - Japan.txt')], re.M)
    chk(first and first.group(1) == 'CHI_Zhu_De', tag + ' JAP first recruit unchanged')
    # 角色卡存在
    ch = open(os.path.join(root, 'common', 'characters', 'TNW_JAP_characters.txt'), encoding='utf-8').read()
    for cid in ('JAP_Kimoto_Denichi', 'JAP_Ariyoshi_Koji'):
        chk(ch.count('%s = {' % cid) == 1, tag + ' card ' + cid)

for rel in ALL_FILES:
    chk(open(os.path.join(REPO, rel), 'rb').read() == open(os.path.join(GAME, rel), 'rb').read(),
        'dual-write parity ' + rel)

print('R172 VERIFY: %d PASS / %d FAIL' % (PASS, FAIL))
