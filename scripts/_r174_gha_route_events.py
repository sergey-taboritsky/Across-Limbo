# -*- coding: utf-8 -*-
"""[已废弃，勿重跑] R174 初版：自定义变量 + complete_focus（HOI4 无此指令，会卡死）。
R177 已按本地 KR 1.7.2 VIN 源码重做：原生 add_popularity、单事件 520 四选项 popularity 阈值、
complete_national_focus、available 锁旗标。以 scripts/_r177_kr_alignment.py 为准。"""
import os

REPO = r'C:/Users/edwar/Documents/GitHub/Across-Limbo'
GAME = r'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'

HIS = 'history/countries/GHA - Ghana.txt'
FT = 'common/national_focus/TNW_GHA_FocusTree.txt'
EV = 'events/TNW_GHA_events.txt'
LOC = 'localisation/simp_chinese/TNW_GHA_l_simp_chinese.yml'

ROUTES = [
    # (简称, 变量名, 进线国策, 决出事件ID)
    ('socialist', 'GHA_socialist_support_var', 'GHA_extraordinary_party_congress', 'GHA_event.520'),
    ('social_democrat', 'GHA_social_democrat_support_var', 'GHA_parliamentary_elections', 'GHA_event.521'),
    ('liberal', 'GHA_liberal_support_var', 'GHA_first_danquah_cabinet', 'GHA_event.522'),
    ('junta', 'GHA_junta_support_var', 'GHA_third_constitutionalist_campaign', 'GHA_event.523'),
]
VARS = [r[1] for r in ROUTES]
FOCUSES = [r[2] for r in ROUTES]

# 三条议题：每条四选项，分别给对应路线 +3，链式触发下一题
ISSUES = [
    {
        'id': 'GHA_event.516',
        'title': '共和国向谁负责',
        'desc': '纠察队完成国家化之后，阿克拉的临时政府第一次真正掌握了强制力。米尔斯在行政委员会上把一张空白的议程表推到桌心：谁来写共和国的第一份正式文件，谁就决定革命之后的权力归属。党代会筹备者要求在工厂与产区直选代表，议会派坚持按选区与政党名额分配，法理派主张先恢复宪政程序再谈权力，军方代表则只问一件事——港口与铁路的调度令究竟由谁签发。',
        'options': [
            ('把议程交给党代会，按工厂与产区直选代表', 'socialist'),
            ('召开议会选举，让各党在票箱前决出席位', 'social_democrat'),
            ('由法理委员会起草新宪，先定任期与权限', 'liberal'),
            ('宣布过渡军管，由防卫军统一签发调度令', 'junta'),
        ],
        'next': 'GHA_event.517',
        'next_days': 7,
    },
    {
        'id': 'GHA_event.517',
        'title': '可可结汇归谁管',
        'desc': '可可收入的账册摆上了会议桌。AWAM 的旧预付款、统购总局的结汇差额与病树补偿挤在同一页上，产区合作社、市场妇女与港口商行各执一词。每一种处置方式都在替某一条路线积累实打实的拥护者：把统购权交给工人监督委员会、把定价权写进三方委员会、把账目交还独立审计与商盟、或者把出口结汇直接划归防卫军军需署。',
        'options': [
            ('可可出口统购归工人监督委员会，账目公开到船运', 'socialist'),
            ('设三方定价委员会，由政府、农会与工会共管', 'social_democrat'),
            ('恢复独立审计与商盟互市，以稳定结汇为先', 'liberal'),
            ('出口结汇划归防卫军军需署，优先保障军需', 'junta'),
        ],
        'next': 'GHA_event.518',
        'next_days': 7,
    },
    {
        'id': 'GHA_event.518',
        'title': '纠察队与老兵的番号',
        'desc': '最后一道题落在枪与番号上。两万多名复员老兵与纠察队员等着新的编制和欠饷，港口与铁路的守卫却已不能继续分属各派。归国派要把纠察队编入党领导的护产队，议会派主张改编为国家宪兵并纳入预算，宪政派要求先解除一切党派武装，军方则提出把所有准军事单位统一并入人民防卫军序列。议程一落定，共和国的路线便不再有回旋余地。',
        'options': [
            ('纠察队编入党领导的护产队，老兵入近卫队', 'socialist'),
            ('改编为国家宪兵，欠饷由财政委员会统一清偿', 'social_democrat'),
            ('先解除党派武装，以法律主体重建治安', 'liberal'),
            ('全部准军事单位并入防卫军，实行单一指挥', 'junta'),
        ],
        'next': None,
        'next_days': 1,
    },
]

# 决出事件文案
DECIDE_TITLE = {
    'GHA_event.520': '特别党代会召开',
    'GHA_event.521': '议会选举如期举行',
    'GHA_event.522': '新宪与丹夸内阁成形',
    'GHA_event.523': '第三次护宪运动',
    'GHA_event.524': '过渡内阁的妥协',
}
DECIDE_DESC = {
    'GHA_event.520': '三道议题表决完毕，工厂与产区的代表票压倒了其他主张。行政委员会无权再拖延，特别党代会定于阿克拉召开，临时革命政权让位于党政一体的新秩序。',
    'GHA_event.521': '三道议题表决完毕，议会与各派协商的方案获得多数拥护。票箱取代了街垒，米尔斯的临时政府以选举结果取得正式授权，共和国转入宪政轨道。',
    'GHA_event.522': '三道议题表决完毕，法理与宪政派占据上风。新宪起草委员会与反对派联盟达成协议，丹夸受命组阁，临时革命政权按程序移交。',
    'GHA_event.523': '三道议题表决完毕，军队与行政技术层成为唯一能同时约束党派与街头的力量。第三次护宪运动宣布冻结党派对机关与码头的占领，共和国进入军政府管制。',
    'GHA_event.524': '三道议题的表决结果不相上下，没有任何一方取得压倒性多数。为避免机关与港口陷入瘫痪，各派同意由临时政府先按议会程序过渡，待局势稳定后再行决断。',
}
DECIDE_OPTION = {
    'GHA_event.520': '召集特别党代会，正式确立群众动员路线',
    'GHA_event.521': '举行议会选举，确立米尔斯宪政协和路线',
    'GHA_event.522': '组建第一届丹夸内阁，确立自由宪政路线',
    'GHA_event.523': '发动第三次护宪运动，确立军政府管制',
    'GHA_event.524': '维持过渡安排，先走议会选举程序',
}
VAR_BY_KEY = {r[0]: r[1] for r in ROUTES}
FOCUS_BY_EID = {r[3]: r[2] for r in ROUTES}
VAR_BY_EID = {r[3]: r[1] for r in ROUTES}


def esc(s):
    return s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')


def load(path):
    raw = open(path, 'rb').read()
    bom = raw.startswith(b'\xef\xbb\xbf')
    body = (raw[3:] if bom else raw).decode('utf-8').replace('\r\n', '\n')
    return body, bom


def save(path, body, bom):
    data = body.replace('\r\n', '\n').replace('\n', '\r\n').encode('utf-8')
    if bom:
        data = b'\xef\xbb\xbf' + data
    open(path, 'wb').write(data)


def build_events():
    out = ['add_namespace = GHA_event', '',
           '# R174: 加纳四线进线事件链（前置国策 GHA_nationalize_revolutionary_pickets 触发）',
           '# 三个议题按选项累积四条路线支持率，再由严格最高判定事件 complete_focus 自动进线',
           '']
    for iss in ISSUES:
        out += ['country_event = {',
                '\tid = %s' % iss['id'],
                '\ttitle = %s.t' % iss['id'],
                '\tdesc = %s.d' % iss['id'],
                '\tpicture = GFX_news_event_generic_panzer_attack',
                '\tis_triggered_only = yes',
                '\tfire_only_once = yes',
                '']
        for idx, (opt_text, key) in enumerate(iss['options']):
            suf = 'abcd'[idx]
            out += ['\toption = {',
                    '\t\tname = %s.%s' % (iss['id'], suf),
                    '\t\thidden_effect = {',
                    '\t\t\tadd_to_variable = { var = %s value = 3 }' % VAR_BY_KEY[key],
                    '\t\t}',
                    ]
            if iss['next']:
                out.append('\t\tcountry_event = { id = %s days = %d }' % (iss['next'], iss['next_days']))
            else:
                for eid in ('GHA_event.520', 'GHA_event.521', 'GHA_event.522', 'GHA_event.523', 'GHA_event.524'):
                    out.append('\t\tcountry_event = { id = %s days = %d }' % (eid, 1 if eid != 'GHA_event.524' else 2))
            out.append('\t}')
        out += ['}', '']

    # 四条严格最高的判定事件
    for _, var, focus, eid in ROUTES:
        out += ['country_event = {',
                '\tid = %s' % eid,
                '\ttitle = %s.t' % eid,
                '\tdesc = %s.d' % eid,
                '\tpicture = GFX_news_event_generic_panzer_attack',
                '\tis_triggered_only = no',
                '\tfire_only_once = yes',
                '\ttrigger = {',
                '\t\thas_completed_focus = GHA_nationalize_revolutionary_pickets',
                '\t\tcheck_variable = { var = %s value = 6 compare = greater_than_or_equals }' % var,
                ]
        for other in VARS:
            if other != var:
                out.append('\t\tcheck_variable = { var = %s value = %s compare = less_than }' % (other, var))
        out += ['\t}',
                '\tmean_time_to_happen = { days = 1 }',
                '\toption = {',
                '\t\tname = %s.a' % eid,
                '\t\tcomplete_focus = %s' % focus,
                '\t\tset_country_flag = GHA_route_decided_flag',
                '\t}',
                '}', '']

    # 并列兜底：仅当无严格最高路线决出时触发
    out += ['country_event = {',
            '\tid = GHA_event.524',
            '\ttitle = GHA_event.524.t',
            '\tdesc = GHA_event.524.d',
            '\tpicture = GFX_news_event_generic_panzer_attack',
            '\tis_triggered_only = no',
            '\tfire_only_once = yes',
            '\ttrigger = {',
            '\t\thas_completed_focus = GHA_nationalize_revolutionary_pickets',
            '\t\tNOT = { has_country_flag = GHA_route_decided_flag }',
            '\t}',
            '\tmean_time_to_happen = { days = 1 }',
            '\toption = {',
            '\t\tname = GHA_event.524.a',
            '\t\tcomplete_focus = GHA_parliamentary_elections',
            '\t\tset_country_flag = GHA_route_decided_flag',
            '\t}',
            '}']
    return '\n'.join(out) + '\n'


def build_loc():
    lines = ['', '# R174: 加纳四线进线事件链本地化']
    for iss in ISSUES:
        lines.append(' %s.t: "%s"' % (iss['id'], iss['title']))
        lines.append(' %s.desc: "%s"' % (iss['id'], iss['desc']))
        for idx, (opt_text, _) in enumerate(iss['options']):
            lines.append(' %s.%s: "%s"' % (iss['id'], 'abcd'[idx], opt_text))
    for eid in ('GHA_event.520', 'GHA_event.521', 'GHA_event.522', 'GHA_event.523', 'GHA_event.524'):
        lines.append(' %s.t: "%s"' % (eid, DECIDE_TITLE[eid]))
        lines.append(' %s.desc: "%s"' % (eid, DECIDE_DESC[eid]))
        lines.append(' %s.a: "%s"' % (eid, DECIDE_OPTION[eid]))
    return '\n'.join(lines) + '\n'


def apply(root):
    # 1) history 初始化四条支持率变量
    p = os.path.join(root, HIS)
    s, bom = load(p)
    anchor = 'set_variable = { GHA_pdf_readiness_var = 0 }\n'
    assert s.count(anchor) == 1
    assert 'GHA_socialist_support_var' not in s
    extra = ''.join('set_variable = { %s = 0 }\n' % v for v in VARS)
    s = s.replace(anchor, anchor + extra, 1)
    save(p, s, bom)

    # 2) 国策树：共同前置触发事件、四进线 available 锁、相互互斥、丹夸提升为平行进线
    p = os.path.join(root, FT)
    s, bom = load(p)
    i = s.find('id = GHA_nationalize_revolutionary_pickets\n')
    j = s.find('\n\t}', i)
    blk = s[i:j]
    anchor = '\t\t\tlog = "[GetLogRoot]: Focus Completed GHA_nationalize_revolutionary_pickets"\n'
    assert anchor in blk
    blk = blk.replace(anchor, anchor + '\t\t\tcountry_event = { id = GHA_event.516 days = 1 }\n', 1)
    s = s[:i] + blk + s[j:]

    for key, var, fid, _ in ROUTES:
        i = s.find('id = %s\n' % fid)
        assert i != -1, fid
        j = s.find('\n\t}', i)
        blk = s[i:j]
        assert 'available = {' not in blk, fid
        avail = '\t\tavailable = {\n\t\t\tcheck_variable = { var = %s value = 3 compare = greater_than_or_equals }\n\t\t}\n' % var
        marker = '\t\tprerequisite = { focus = GHA_nationalize_revolutionary_pickets }\n'
        if fid == 'GHA_first_danquah_cabinet':
            old = '\t\tprerequisite = { focus = GHA_parliamentary_elections }\n'
            assert blk.count(old) == 1
            blk = blk.replace(old, marker, 1)
        assert blk.count(marker) == 1, fid
        blk = blk.replace(marker, avail + marker, 1)
        # 补齐四条进线之间的互斥
        for other in FOCUSES:
            if other == fid:
                continue
            line = '\t\tmutually_exclusive = { focus = %s }\n' % other
            if line not in blk:
                # 插在 prerequisite 行之前（互斥与前置相邻）
                blk = blk.replace(marker, line + marker, 1)
        s = s[:i] + blk + s[j:]
    save(p, s, bom)

    # 3) 事件文件
    p = os.path.join(root, EV)
    assert not os.path.exists(p)
    save(p, build_events(), False)

    # 4) 本地化
    p = os.path.join(root, LOC)
    s, bom = load(p)
    assert ' GHA_event.516.t:' not in s
    s = s.rstrip('\n') + '\n' + build_loc()
    save(p, s, bom)
    print('applied:', root)


for root in (REPO, GAME):
    apply(root)

# 最终结构以 _r174_fix.py 为准：中间两条路线各有 2 个 available 锁前置国策，
# 共享 GHA_parliamentary_elections，事件 521/522/524 再经 525/526 完成第二层。
