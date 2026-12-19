# -*- coding: utf-8 -*-
"""R129 验证器"""
import os, re

REPO  = r'C:/Users/edwar/Documents/GitHub/Across-Limbo'
ALHBS = r'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'
FILES = [
    'common/national_focus/TNW_FRA_FocusTree.txt',
    'common/ideas/TNW_FRA_ideas.txt',
    'common/decisions/FRA_economic_decisions.txt',
    'localisation/simp_chinese/TNW_FRA_l_simp_chinese.yml',
]

P = F = 0
def ok(cond, msg):
    global P, F
    if cond: P += 1
    else: F += 1; print('  FAIL:', msg)

def raw(p): return open(p, 'rb').read()
def dec(p):
    b = raw(p)
    return b[3:] if b.startswith(b'\xef\xbb\xbf') else b

# 双写一致 + 字节规约
for rel in FILES:
    rb, ab = raw(os.path.join(REPO, rel)), raw(os.path.join(ALHBS, rel))
    ok(rb == ab, '双写不一致 ' + rel)
    text = dec(os.path.join(REPO, rel)).decode('utf-8')
    ok('\r\n' in text and '\n' not in text.replace('\r\n', ''), 'CRLF ' + rel)
    if rel.startswith('localisation/'):
        ok(rb.startswith(b'\xef\xbb\xbf') and not rb[3:].startswith(b'\xef\xbb\xbf'), '单BOM ' + rel)
        ok(all(re.match(r'^ |^#|^$|^l_simp_chinese:', l) for l in text.split('\r\n') if l), '键前空格 ' + rel)
    else:
        ok(not rb.startswith(b'\xef\xbb\xbf'), '无BOM ' + rel)

focus = dec(os.path.join(REPO, FILES[0])).decode('utf-8')
idea  = dec(os.path.join(REPO, FILES[1])).decode('utf-8')
deci  = dec(os.path.join(REPO, FILES[2])).decode('utf-8')
loc   = dec(os.path.join(REPO, FILES[3])).decode('utf-8')

# 1. 数值整数化
ok('0.025' not in focus, 'focus 无 0.025')
ok('0.025' not in idea, 'idea 无 0.025')
ok('-0.025' not in deci, 'decisions 无 -0.025')
ok(focus.count('var = FRA_planned_eff_gain_var value = 0.02') == 5, 'eff_gain 0.02 x5')
ok(focus.count('var = FRA_planned_consumer_goods_var value = 0.02') == 1, 'consumer 0.02')
ok(focus.count('var = FRA_planned_research_var value = 0.03') == 2, 'research 0.03 x2')
ok(focus.count('var = FRA_planned_ind_cap_var value = 0.03') == 3, 'ind_cap 0.03 x3')
# R132 在 FRA_european_grid_interconnect 又加 1 次计划经济建造速度 +3%（整数，dummy 同步）
ok(focus.count('var = FRA_planned_prod_speed_var value = 0.03') == 2, 'prod_speed 0.03 x2')
# dummy 同步: ind_cap->0.03, prod_speed->0.03, research->0.03, consumer->0.02, eff_gain->0.02
# R132 新增重建 debuff 第3层也含 consumer_goods_factor = 0.02（整数残余），快照 1 -> 2
for key, val in [('industrial_capacity_factory = 0.03',1),('production_speed_buildings_factor = 0.03',1),
                 ('research_speed_factor = 0.03',1),('consumer_goods_factor = 0.02',2),
                 ('production_factory_efficiency_gain_factor = 0.02',1),('communist_drift = 0.03',1)]:
    ok(idea.count(key) == val, 'idea ' + key)
ok('tax_from_company_rate value = -0.03' in deci, '税率 -0.03')

# 2. tooltip 清理
ok('custom_effect_tooltip = FRA_fyp_build_' not in deci, 'offsite 无自定义tt')
for did in ['wallonia_integration','central_hills_industry','marseille_expansion','lorraine_steel','lehavre_port','paris_decentralization']:
    ok(('custom_effect_tooltip = FRA_fyp_%s_tt' % did) not in deci, 'fixed 无自定义tt ' + did)
ok(deci.count('custom_effect_tooltip = FRA_capital_cost_') == 6, '国库tt x6')
ok(deci.count('custom_effect_tooltip = FRA_fyp_invest_tt') == 1, 'invest dev tt')
ok(deci.count('custom_effect_tooltip = FRA_fyp_savings_tt') == 1, 'savings dev tt')
ok(deci.count('custom_effect_tooltip = FRA_fyp_tax_tt') == 1, 'tax dev tt')
# R130 在 FRA_economic_decisions.txt 新增 2 个 ALG 变量决议（cic/autonomy），各带 1 个 hidden_effect
ok(deci.count('hidden_effect = {') == 11, 'hidden_effect x11 (3 dev + 6 fixed + 2 R130 ALG vars)')
ok(deci.count('add_offsite_building') == 4 and 'hidden_effect' not in deci.split('FRA_fyp_build_arms')[1].split('ai_will_do')[0], 'offsite 裸写')
# R130 同文件新增 6 个 ALG 建设/变量决议，括号快照 143 -> 206
ok(deci.count('{') == deci.count('}') == 206, '决议括号平衡')
ids = re.findall(r'^\t(FRA_fyp_\w+) = \{', deci, re.M)
ok(len(ids) == 13, '13 决议 id 完整')

# 3. 本地化
focus_ids = re.findall(r'^\t\tid = (FRA_[A-Za-z0-9_]+)', focus, re.M)
ok(len(focus_ids) == 177, '177 focus')
for fid in focus_ids:
    ok((' %s_desc:0 ""' % fid) in loc or (' %s_desc: ""' % fid) in loc, 'focus desc ' + fid)
# 每条 desc 紧跟 name
loclines = loc.split('\n')
name2desc = {}
for idx, line in enumerate(loclines):
    mm = re.match(r'^ (FRA_[A-Za-z0-9_]+):0 ', line)
    if mm and mm.group(1) in focus_ids:
        nxt = loclines[idx+1] if idx+1 < len(loclines) else ''
        ok(nxt.strip() == ('%s_desc:0 ""' % mm.group(1)), 'desc 紧邻 ' + mm.group(1))
# 决议 name+desc
dec_ids = ['FRA_fyp_build_arms','FRA_fyp_build_civil','FRA_fyp_build_dockyard','FRA_fyp_build_infra',
           'FRA_fyp_invest','FRA_fyp_savings','FRA_fyp_tax','FRA_fyp_wallonia_integration',
           'FRA_fyp_central_hills_industry','FRA_fyp_marseille_expansion','FRA_fyp_lorraine_steel',
           'FRA_fyp_lehavre_port','FRA_fyp_paris_decentralization']
for did in dec_ids:
    ok(any(re.match(r'^ %s: ' % did, l) for l in loclines), '决议 name ' + did)
    ok((' %s_desc: ""' % did) in loc, '决议 desc ' + did)
# 删除的 10 个 tt 不在本地化
for did in ['build_arms','build_civil','build_dockyard','build_infra','wallonia_integration',
            'central_hills_industry','marseille_expansion','lorraine_steel','lehavre_port','paris_decentralization']:
    ok(not any(re.match(r'^ FRA_fyp_%s_tt:' % did, l) for l in loclines), 'tt 已删 ' + did)
# 保留的 tt 存在
for key in ['FRA_fyp_invest_tt','FRA_fyp_savings_tt','FRA_fyp_tax_tt','FRA_capital_cost_5_tt','FRA_capital_check_4_tt']:
    ok(any(re.match(r'^ %s:' % key, l) for l in loclines), 'tt 保留 ' + key)
ok('企业所得税率§G-3%§!' in loc, 'tax tt -3%')
ok('投资意愿§G+5%§!' in loc, 'invest tt +5% (与 value=0.05 一致)')
ok('储蓄意愿§G+5%§!' in loc, 'savings tt +5% (与 value=0.05 一致)')
ok('投资意愿§G+2%§!' not in loc and '储蓄意愿§G+2%§!' not in loc, '无陈旧 +2% tt')
ok(b'\r\r' not in raw(os.path.join(REPO, FILES[3])), '本地化无双重CR')
# 根键
ok(loclines[0].strip() == 'l_simp_chinese:', '根键')

print('\nR129 VERIFY: %d PASS / %d FAIL' % (P, F))
if F: raise SystemExit(1)
