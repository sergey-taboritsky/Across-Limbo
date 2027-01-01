# -*- coding: utf-8 -*-
"""R175: 加纳国家建设决议改为地图固定地块工厂/建筑；四条路线各在两个国策中解锁独特建设决议。"""
import os
import re

REPO = 'C:/Users/edwar/Documents/GitHub/Across-Limbo'
GAME = 'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'

# 通用四个建设决议：原地图外工厂 -> 阿克拉州(274)固定地块
GENERIC = [
    ('GHA_nc_build_arms_factory', 'arms_factory', 274, 12742,
     '在阿克拉州（274）12742 地块立即建成一座军工厂，为下沃尔特统一战争储备本国产能。'),
    ('GHA_nc_build_civil_factory', 'industrial_complex', 274, 13788,
     '在阿克拉州（274）13788 地块立即建成一座民用工厂，承接可可加工与进口替代生产。'),
    ('GHA_nc_build_dockyard', 'dockyard', 274, 10862,
     '在阿克拉州（274）10862 地块立即建成一座船坞，扩充阿克拉港的修造与海运能力。'),
    ('GHA_nc_build_infrastructure', 'infrastructure', 274, 13789,
     '在阿克拉州（274）13789 地块立即建成一级基础设施，连通首都与内陆运输线。'),
]

# 四条路线各自的两个独特建设决议：(路线, 国策, flag, 决议ID, 建筑类型, 州, 地块, 名称, 描述)
ROUTE_UNIQUE = [
    ('社会主义·党代会', 'GHA_president_nkrumah', 'GHA_nc_soc_kumasi_flag',
     'GHA_nc_soc_kumasi_arms', 'arms_factory', 946, 13792, '库马西军械厂',
     '在阿散蒂州（946）13792 地块立即建成一座军工厂，以库马西为内陆武装与军工中心。'),
    ('社会主义·党代会', 'GHA_cocoa_export_state_monopoly', 'GHA_nc_soc_cocoa_flag',
     'GHA_nc_soc_accra_cocoa_works', 'industrial_complex', 274, 13791, '阿克拉可可国营加工厂',
     '在阿克拉州（274）13791 地块立即建成一座民用工厂，落实可可出口国家垄断后的统购统销加工。'),
    ('社民·米尔斯', 'GHA_presidential_power_vested', 'GHA_nc_sdm_accra_flag',
     'GHA_nc_sdm_accra_civil_works', 'industrial_complex', 274, 12742, '阿克拉民用工业园区',
     '在阿克拉州（274）12742 地块立即建成一座民用工厂，扩大就业与民生消费品供给。'),
    ('社民·米尔斯', 'GHA_universal_primary_education', 'GHA_nc_sdm_volta_flag',
     'GHA_nc_sdm_volta_infrastructure', 'infrastructure', 1192, 12785, '沃尔特河岸交通网',
     '在沃尔特州（1192）12785 地块立即建成一级基础设施，连通河东沿岸学校与集市。'),
    ('自由主义·丹夸', 'GHA_first_danquah_cabinet', 'GHA_nc_lib_port_flag',
     'GHA_nc_lib_accra_port_yard', 'dockyard', 274, 10862, '阿克拉商船船坞',
     '在阿克拉州（274）10862 地块立即建成一座船坞，恢复商盟自营船队的停靠与修造。'),
    ('自由主义·丹夸', 'GHA_rebuild_merchant_exchange', 'GHA_nc_lib_trade_flag',
     'GHA_nc_lib_lome_trade_hub', 'industrial_complex', 786, 1951, '洛美转口贸易站',
     '在多哥州（786）1951 地块立即建成一座民用工厂，承接洛美港的转口贸易与包装业。'),
    ('专制主义·军政府', 'GHA_caretaker_cabinet', 'GHA_nc_junta_accra_flag',
     'GHA_nc_junta_accra_garrison', 'bunker', 274, 13789, '阿克拉警备阵地',
     '在阿克拉州（274）13789 地块立即建成一座碉堡，巩固看守内阁对首都的控制。'),
    ('专制主义·军政府', 'GHA_dispel_politician_port_occupation', 'GHA_nc_junta_togo_flag',
     'GHA_nc_junta_togo_fort', 'bunker', 786, 13803, '多哥边境筑垒',
     '在多哥州（786）13803 地块立即建成一座碉堡，封锁东境派系武装的渗入通道。'),
]


def read_text(path, loc=False):
    raw = open(path, 'rb').read()
    if loc:
        assert raw.startswith(b'\xef\xbb\xbf'), path
        return raw[3:].decode('utf-8').replace('\r\n', '\n')
    assert not raw.startswith(b'\xef\xbb\xbf'), path
    return raw.decode('utf-8').replace('\r\n', '\n')


def write_text(path, text, loc=False):
    data = text.replace('\r\n', '\n').replace('\n', '\r\n').encode('utf-8')
    if loc:
        data = b'\xef\xbb\xbf' + data
    open(path, 'wb').write(data)


def esc(s):
    return s.replace('\\', '\\\\').replace('"', '\\"')


def building_block(btype, state, province):
    return ('\t\t\trandom_owned_state = {\n'
            '\t\t\t\tlimit = { state = %d }\n'
            '\t\t\t\tadd_extra_state_shared_building_slots = 1\n'
            '\t\t\t\tadd_building_construction = { type = %s level = 1 province = %d instant_build = yes }\n'
            '\t\t\t}' % (state, btype, province))


def apply_repo(root):
    # 1) decisions
    p_dec = os.path.join(root, 'common', 'decisions', 'TNW_GHA_decisions.txt')
    d = read_text(p_dec)
    for did, btype, state, province, desc in GENERIC:
        old = '\t\t\tadd_offsite_building = { type = %s level = 1 }' % btype
        i = d.find('%s = {' % did)
        j = d.find('\n\t}', i)
        assert i != -1 and j != -1, did
        blk = d[i:j]
        assert blk.count(old) == 1, (did, old)
        blk = blk.replace(old, building_block(btype, state, province), 1)
        assert '\t\tdays_re_enable = 90\n\t\tfire_only_once = no\n' in blk, did
        blk = blk.replace('\t\tdays_re_enable = 90\n\t\tfire_only_once = no\n',
                          '\t\tdays_re_enable = 9999\n\t\tfire_only_once = yes\n', 1)
        d = d[:i] + blk + d[j:]
    assert 'GHA_nc_soc_kumasi_arms' not in d
    marker = '\n}\n'
    # 在 GHA_national_construction_decision_category 的结尾大括号前插入
    ci = d.find('GHA_national_construction_decision_category = {')
    assert ci != -1
    end = d.find('\n}', ci)
    assert end != -1
    add = []
    for route, fid, flag, did, btype, state, province, name, desc in ROUTE_UNIQUE:
        add.append('\t# %s：%s 解锁' % (route, fid))
        add.append('\t%s = {' % did)
        add.append('\t\ticon = GFX_decision_generic_factory')
        add.append('\t\tcost = 30')
        add.append('\t\tdays_re_enable = 9999')
        add.append('\t\tfire_only_once = yes')
        add.append('\t\tvisible = { has_country_flag = %s }' % flag)
        add.append('\t\tavailable = {')
        add.append('\t\t\tAND = {')
        add.append('\t\t\t\thas_country_flag = %s' % flag)
        add.append('\t\t\t\toriginal_tag = GHA')
        if state != 274:
            add.append('\t\t\t\towns = %d' % state)
        add.append('\t\t\t}')
        add.append('\t\t}')
        add.append('\t\tcomplete_effect = {')
        add.append('\t\t\tadd_political_power = -15')
        add.append(building_block(btype, state, province))
        add.append('\t\t}')
        add.append('\t\tai_will_do = { base = 0 }')
        add.append('\t}')
    d = d[:end] + '\n' + '\n'.join(add) + d[end:]
    write_text(p_dec, d)

    # 2) focus tree: 在路线国策完成奖励中设置独特建设 flag
    p_ft = os.path.join(root, 'common', 'national_focus', 'TNW_GHA_FocusTree.txt')
    f = read_text(p_ft)
    used = set()
    for route, fid, flag, did, btype, state, province, name, desc in ROUTE_UNIQUE:
        if fid in used:
            continue
        used.add(fid)
        i = f.find('id = %s\n' % fid)
        assert i != -1, fid
        j = f.find('\n\t}', i)
        assert j != -1, fid
        blk = f[i:j]
        assert ('set_country_flag = %s' % flag) not in blk, fid
        logline = '\t\t\tlog = "[GetLogRoot]: Focus Completed %s"' % fid
        assert blk.count(logline) == 1, fid
        blk = blk.replace(logline, logline + '\n\t\t\tset_country_flag = %s' % flag, 1)
        f = f[:i] + blk + f[j:]
    write_text(p_ft, f)

    # 3) localisation
    p_loc = os.path.join(root, 'localisation', 'simp_chinese', 'TNW_GHA_l_simp_chinese.yml')
    loc = read_text(p_loc, loc=True)
    for did, btype, state, province, desc in GENERIC:
        pat = r'^ %s_desc: ".*"$' % re.escape(did)
        assert re.search(pat, loc, re.M), did
        loc = re.sub(pat, ' %s_desc: "%s"' % (did, esc(desc)), loc, count=1, flags=re.M)
    lines = ['', '# R175: 加纳四条路线独特地块建设决议']
    for route, fid, flag, did, btype, state, province, name, desc in ROUTE_UNIQUE:
        assert (' %s:' % did) not in loc, did
        lines.append(' %s: "%s"' % (did, esc(name)))
        lines.append(' %s_desc: "%s"' % (did, esc(desc)))
    loc = loc.rstrip('\n') + '\n' + '\n'.join(lines) + '\n'
    write_text(p_loc, loc, loc=True)
    print('applied:', root)


for r in (REPO, GAME):
    apply_repo(r)
