# -*- coding: utf-8 -*-
"""
R129 decisions 修正: 数值 -0.025 -> -0.03 + 13 决议 tooltip 重建
修复 _r129_apply.py 中块解析漏掉决议 id 行的 bug。从备份读原始内容处理。
"""
import os, re

REPO  = r'C:/Users/edwar/Documents/GitHub/Across-Limbo'
ALHBS = r'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'
REL   = 'common/decisions/FRA_economic_decisions.txt'

def read(p):
    b = open(p, 'rb').read()
    if b.startswith(b'\xef\xbb\xbf'): b = b[3:]
    return b.decode('utf-8').replace('\r\n', '\n')

def write(p, s):
    open(p, 'wb').write(s.replace('\n', '\r\n').encode('utf-8'))

def sub_assert(s, old, new, n, label):
    c = s.count(old)
    assert c == n, '%s expect %d got %d' % (label, n, c)
    return s.replace(old, new)

# 从备份读原始内容
dec = read(os.path.join(REPO, '_backup_round129', 'FRA_economic_decisions.txt'))
assert dec.count('{') == dec.count('}'), 'backup brace unbalanced'

# 1. 税率数值
dec = sub_assert(dec, 'var = tax_from_company_rate value = -0.025',
                      'var = tax_from_company_rate value = -0.03', 1, 'tax rate')

# 2. 四个 offsite 决议: 裸写
offsite = [
    ('FRA_fyp_build_arms',    '-15', 'arms_factory'),
    ('FRA_fyp_build_civil',   '-15', 'industrial_complex'),
    ('FRA_fyp_build_dockyard','-15', 'dockyard'),
    ('FRA_fyp_build_infra',   '-10', 'infrastructure'),
]
for did, pp, btype in offsite:
    old = ('\t\tcomplete_effect = {\n'
           '\t\t\tcustom_effect_tooltip = %s_tt\n'
           '\t\t\thidden_effect = {\n'
           '\t\t\t\tadd_political_power = %s\n'
           '\t\t\t\tadd_offsite_building = { type = %s level = 1 }\n'
           '\t\t\t}\n'
           '\t\t}') % (did, pp, btype)
    new = ('\t\tcomplete_effect = {\n'
           '\t\t\tadd_political_power = %s\n'
           '\t\t\tadd_offsite_building = { type = %s level = 1 }\n'
           '\t\t}') % (pp, btype)
    dec = sub_assert(dec, old, new, 1, 'offsite ' + did)

# 3. 三个发展度决议: 政治点裸写, 变量保留 custom tt
devs = [
    ('FRA_fyp_invest', 'investment_willingness', '0.05'),
    ('FRA_fyp_savings', 'willingness_to_save',   '0.05'),
    ('FRA_fyp_tax',     'tax_from_company_rate', '-0.03'),
]
for did, var, val in devs:
    old = ('\t\tcomplete_effect = {\n'
           '\t\t\tcustom_effect_tooltip = %s_tt\n'
           '\t\t\thidden_effect = {\n'
           '\t\t\t\tadd_to_variable = { var = %s value = %s }\n'
           '\t\t\t\tadd_political_power = -10\n'
           '\t\t\t}\n'
           '\t\t}') % (did, var, val)
    new = ('\t\tcomplete_effect = {\n'
           '\t\t\tadd_political_power = -10\n'
           '\t\t\tcustom_effect_tooltip = %s_tt\n'
           '\t\t\thidden_effect = {\n'
           '\t\t\t\tadd_to_variable = { var = %s value = %s }\n'
           '\t\t\t}\n'
           '\t\t}') % (did, var, val)
    dec = sub_assert(dec, old, new, 1, 'dev ' + did)

# 4. 六个 fixed-site 决议: 用逐决议精确替换(从原始内容构造 old)
fixed_specs = [
    ('FRA_fyp_wallonia_integration', '5', [
        'random_owned_state = {\n\t\t\t\t\tlimit = { state = 1204 }\n\t\t\t\t\tadd_extra_state_shared_building_slots = 1\n\t\t\t\t\tadd_building_construction = { type = industrial_complex level = 1 province = 6537 instant_build = yes }\n\t\t\t\t}',
        'random_owned_state = {\n\t\t\t\t\tlimit = { state = 34 }\n\t\t\t\t\tadd_extra_state_shared_building_slots = 1\n\t\t\t\t\tadd_building_construction = { type = arms_factory level = 1 province = 3516 instant_build = yes }\n\t\t\t\t}',
    ]),
    ('FRA_fyp_central_hills_industry', '4', [
        'random_owned_state = {\n\t\t\t\t\tlimit = { state = 26 }\n\t\t\t\t\tadd_extra_state_shared_building_slots = 1\n\t\t\t\t\tadd_building_construction = { type = industrial_complex level = 1 province = 590 instant_build = yes }\n\t\t\t\t}',
        'random_owned_state = {\n\t\t\t\t\tlimit = { state = 25 }\n\t\t\t\t\tadd_extra_state_shared_building_slots = 1\n\t\t\t\t\tadd_building_construction = { type = arms_factory level = 1 province = 620 instant_build = yes }\n\t\t\t\t}',
    ]),
    ('FRA_fyp_marseille_expansion', '5', [
        'random_owned_state = {\n\t\t\t\t\tlimit = { state = 1030 }\n\t\t\t\t\tadd_extra_state_shared_building_slots = 1\n\t\t\t\t\tadd_building_construction = { type = dockyard level = 1 province = 11834 instant_build = yes }\n\t\t\t\t}',
        'random_owned_state = {\n\t\t\t\t\tlimit = { state = 1030 }\n\t\t\t\t\tadd_extra_state_shared_building_slots = 1\n\t\t\t\t\tadd_building_construction = { type = infrastructure level = 1 province = 11849 instant_build = yes }\n\t\t\t\t}',
    ]),
    ('FRA_fyp_lorraine_steel', '4', [
        'random_owned_state = {\n\t\t\t\t\tlimit = { state = 763 }\n\t\t\t\t\tadd_extra_state_shared_building_slots = 1\n\t\t\t\t\tadd_building_construction = { type = arms_factory level = 1 province = 6545 instant_build = yes }\n\t\t\t\t}',
    ]),
    ('FRA_fyp_lehavre_port', '4', [
        'random_owned_state = {\n\t\t\t\t\tlimit = { state = 1026 }\n\t\t\t\t\tadd_extra_state_shared_building_slots = 1\n\t\t\t\t\tadd_building_construction = { type = dockyard level = 1 province = 485 instant_build = yes }\n\t\t\t\t}',
    ]),
    ('FRA_fyp_paris_decentralization', '5', [
        'random_owned_state = {\n\t\t\t\t\tlimit = { state = 1027 }\n\t\t\t\t\tadd_extra_state_shared_building_slots = 1\n\t\t\t\t\tadd_building_construction = { type = industrial_complex level = 1 province = 6949 instant_build = yes }\n\t\t\t\t}',
        'random_owned_state = {\n\t\t\t\t\tlimit = { state = 16 }\n\t\t\t\t\tadd_extra_state_shared_building_slots = 1\n\t\t\t\t\tadd_building_construction = { type = industrial_complex level = 1 province = 9523 instant_build = yes }\n\t\t\t\t}',
    ]),
]

for did, cost, blocks in fixed_specs:
    rnd_inner = '\n'.join('\t\t\t\t' + b for b in blocks)
    old = ('\t\tcomplete_effect = {\n'
           '\t\t\tcustom_effect_tooltip = %s_tt\n'
           '\t\t\tcustom_effect_tooltip = FRA_capital_cost_%s_tt\n'
           '\t\t\thidden_effect = {\n'
           '\t\t\t\tadd_political_power = -10\n'
           '\t\t\t\tadd_to_variable = { var = capital_reserves value = -%s }\n'
           '%s\n'
           '\t\t\t}\n'
           '\t\t}') % (did, cost, cost, rnd_inner)
    new = ('\t\tcomplete_effect = {\n'
           '\t\t\tadd_political_power = -10\n'
           '%s\n'
           '\t\t\tcustom_effect_tooltip = FRA_capital_cost_%s_tt\n'
           '\t\t\thidden_effect = {\n'
           '\t\t\t\tadd_to_variable = { var = capital_reserves value = -%s }\n'
           '\t\t\t}\n'
           '\t\t}') % (rnd_inner.replace('\t\t\t\t', '\t\t\t'), cost, cost)
    dec = sub_assert(dec, old, new, 1, 'fixed ' + did)

# 5. 校验
assert dec.count('{') == dec.count('}'), 'brace unbalanced %d vs %d' % (dec.count('{'), dec.count('}'))
ids = re.findall(r'^\t(FRA_fyp_\w+) = \{', dec, re.M)
assert len(ids) == 13, 'decision ids %d: %s' % (len(ids), ids)
assert 'FRA_fyp_build_arms_tt' not in dec and 'FRA_fyp_wallonia_integration_tt' not in dec, 'stale tt'
assert 'FRA_capital_cost_5_tt' in dec and 'FRA_fyp_invest_tt' in dec, 'legit tt missing'

for root in (REPO, ALHBS):
    write(os.path.join(root, REL), dec)

print('R129 DECISIONS FIX OK')
print('  brace %d/%d, 13 ids' % (dec.count('{'), dec.count('}')))
print('  offsite x4 / dev x3 / fixed x6 rebuilt')
