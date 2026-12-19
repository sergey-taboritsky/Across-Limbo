# -*- coding: utf-8 -*-
"""R131 验证器：乡村贫困/工业化起步 4 层阶梯与北部海岸消一层。"""
import os, re

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AL = 'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'

P = 0
F = 0

def ok(cond, msg):
    global P, F
    if cond:
        P += 1
    else:
        F += 1
        print('FAIL:', msg)

def rd(path):
    return open(path, 'rb').read().decode('utf-8-sig').replace('\r\n', '\n')

focus = rd(os.path.join(REPO, 'common/national_focus/TNW_FRA_FocusTree.txt'))
ideas = rd(os.path.join(REPO, 'common/ideas/TNW_ALG_ideas.txt'))

def fblock(fid):
    m = re.search(r'^\tfocus = \{\n\t\tid = %s\n' % re.escape(fid), focus, re.M)
    if not m:
        return ''
    i = m.end()
    d = 1
    while i < len(focus):
        if focus[i] == '{':
            d += 1
        elif focus[i] == '}':
            d -= 1
            if d == 0:
                return focus[m.start():i + 1]
        i += 1
    return ''

def swap(b, remove, add):
    return ('if = { limit = { has_idea = %s } swap_ideas = { remove_idea = %s add_idea = %s } }'
            % (remove, remove, add)) in b

# 1. 新 idea
for idea, parent in [('ALG_rural_poverty_4', 'ALG_rural_poverty'),
                     ('ALG_industrialization_beginnings_4', 'ALG_industrialization_beginnings')]:
    ok(re.search(r'^\t\t%s = \{' % idea, ideas, re.M) is not None, 'idea ' + idea)
    m = re.search(r'^\t\t%s = \{.*?^\t\t\}' % idea, ideas, re.M | re.S)
    ok(m and ('name = ' + parent) in m.group(0), idea + ' shares name ' + parent)

odd = re.findall(r'0\.(?:025|075|125|175|225|275|325|375|425|475|525|575|625|675|725|775|825|875|925|975)\b', ideas)
ok(len(odd) == 0, 'no odd 2.5%% values in ALG ideas: %s' % odd[:6])

# 2. 乡村贫困 4 层分配
nc = fblock('FRA_north_coast_food_self_sufficiency')
ok(swap(nc, 'ALG_rural_poverty', 'ALG_rural_poverty_2'), 'north_coast rural 1->2')

southern = fblock('FRA_southern_land_nationalization')
ok(swap(southern, 'ALG_rural_poverty', 'ALG_rural_poverty_2'), 'southern rural 1->2')
ok(swap(southern, 'ALG_rural_poverty_2', 'ALG_rural_poverty_3'), 'southern rural 2->3')

atlas = fblock('FRA_atlas_north_waterworks')
ok(swap(atlas, 'ALG_rural_poverty_2', 'ALG_rural_poverty_3'), 'atlas rural 2->3')
ok(swap(atlas, 'ALG_rural_poverty_3', 'ALG_rural_poverty_4'), 'atlas rural 3->4')

ind_farm = fblock('FRA_industrialize_southern_farmers')
ok(swap(ind_farm, 'ALG_rural_poverty_3', 'ALG_rural_poverty_4'), 'industrialize_farmers rural 3->4')
ok(swap(ind_farm, 'ALG_industrialization_beginnings_3', 'ALG_industrialization_beginnings_4'), 'industrialize_farmers industrial 3->4')

# 3. 工业化起步 4 层分配
plan = fblock('FRA_plan_de_constantine')
ok(swap(plan, 'ALG_industrialization_beginnings', 'ALG_industrialization_beginnings_2'), 'plan industrial 1->2')
trans = fblock('FRA_trans_sahara_project')
ok(swap(trans, 'ALG_industrialization_beginnings_2', 'ALG_industrialization_beginnings_3'), 'trans_sahara industrial 2->3')

# 4. 最终彻底移除：四行独立 remove，大括号禁用
oil = fblock('FRA_develop_sahara_oil_gas')
for idea in ['ALG_industrialization_beginnings_3', 'ALG_industrialization_beginnings_4',
             'ALG_rural_poverty_3', 'ALG_rural_poverty_4']:
    ok(('remove_ideas = ' + idea) in oil, 'oil remove ' + idea)
ok('remove_ideas = {' not in oil, 'oil no brace remove')
ok(len(re.findall(r'remove_ideas = ALG_', oil)) == 4, 'oil 4 independent remove lines')

# 5. 结构与字节
ok(len(re.findall(r'^\t\tid = FRA_', focus, re.M)) == 177, 'focus count 177')
for f in ['common/national_focus/TNW_FRA_FocusTree.txt', 'common/ideas/TNW_ALG_ideas.txt']:
    s = rd(os.path.join(REPO, f))
    nc = '\n'.join(l for l in s.split('\n') if not l.strip().startswith('#'))
    ok(nc.count('{') == nc.count('}'), f + ' braces balanced')
    a = open(os.path.join(REPO, f), 'rb').read()
    b = open(os.path.join(AL, f), 'rb').read()
    ok(a == b, 'dual-write ' + f)
    ok(not a.startswith(b'\xef\xbb\xbf'), f + ' no BOM')
    ok(a.count(b'\r\r\n') == 0, f + ' no CRCRLF')
    ok(a.replace(b'\r\n', b'').count(b'\n') == 0, f + ' pure CRLF')

print('\n=== R131 VERIFY: %d PASS / %d FAIL ===' % (P, F))
