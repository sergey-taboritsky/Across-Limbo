# -*- coding: utf-8 -*-
"""R171: 装填《事件文本(1) (3).docx》三条未装事件、《社会主义日本军事架构.docx》七篇未装人物传记，
并补齐美式军事指导两名缺卡角色。仓库 + AL_HBS 双写，common 无 BOM CRLF，localisation 单 BOM CRLF。"""
import os, re

REPO = r'C:/Users/edwar/Documents/GitHub/Across-Limbo'
GAME = r'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'
DOC_EVENT = os.path.join(REPO, 'dev_file', '_r171_event_texts.txt')
DOC_MIL = os.path.join(REPO, 'dev_file', '_r171_military_arch.txt')

ev_lines = open(DOC_EVENT, encoding='utf-8').read().split('\n')
mil_lines = open(DOC_MIL, encoding='utf-8').read().split('\n')


def span(lines, start, end):
    """取从 start 所在行到 end 所在行（含）之间的非空段落。"""
    i = next(k for k, v in enumerate(lines) if v.startswith(start))
    j = next(k for k, v in enumerate(lines) if end in v and k >= i)
    return [v.strip() for v in lines[i:j + 1] if v.strip()]


def esc(s):
    return s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')


def yml_key(key, val):
    return ' %s: "%s"' % (key, esc(val))


# ---------- 三条事件：文案逐字取自 docx ----------
EVENTS = [
    {
        'id': 'JAP_event.413',
        'title': '阪神教育事件',
        'desc': '\n\n'.join(span(ev_lines, '自远东委员会与教养委员会颁布', '目前产别关西労组已经向社会党中央提交抗议')),
        'options': [
            ('a', '撤回查封令并保障朝鲜语民族教育'),
            ('b', '阶级高于民族，维持统一学制'),
        ],
        'trigger': 'tag = JAP\n\t\tdate = 1948.4.26\n\t\thas_completed_focus = JAP_Socialist_Education_Law',
        'comment': 'R171：《事件文本(1) (3).docx》阪神教育事件（1948年4月下旬）',
    },
    {
        'id': 'JAP_event.414',
        'title': '下关暴乱',
        'desc': '\n\n'.join(span(ev_lines, '随着朝鲜半岛在39线正式分裂', '并在连夜搜查中强行控制了双方近两百名涉案人员')),
        'options': [
            ('a', '这是反击反动渗透的正当行动'),
            ('b', '这是一场外国发起的暴乱'),
        ],
        'trigger': 'tag = JAP\n\t\tdate = 1948.9.20',
        'comment': 'R171：《事件文本(1) (3).docx》下关暴乱（半岛39线分裂后）',
    },
    {
        'id': 'JAP_event.415',
        'title': '海烈号事件',
        'desc': '\n\n'.join(span(ev_lines, '昨日夜，川崎市扇町日本钢管大岛工场码头', '这这批走私货物将挽救大批病患的生命')),
        'options': [
            ('a', '但这么多的货物是从哪来的？'),
        ],
        'trigger': 'tag = JAP\n\t\tdate = 1949.1.1',
        'comment': 'R171：《事件文本(1) (3).docx》海烈号事件（北海道KS走私链）',
    },
]

event_blocks = []
event_loc_lines = []
for e in EVENTS:
    eid = e['id']
    opts = '\n'.join(
        '\toption = {\n\t\tname = %s.%s\n\t}' % (eid, suf)
        for suf, _ in e['options']
    )
    event_blocks.append(
        '# %s\n'
        'country_event = {\n'
        '\tid = %s\n'
        '\ttitle = %s.t\n'
        '\tdesc = %s.d\n'
        '\tpicture = GFX_event_JAP_taiwannanbowan\n'
        '\tis_triggered_only = no\n'
        '\tfire_only_once = yes\n'
        '\ttrigger = {\n'
        '\t\t%s\n'
        '\t}\n'
        '%s\n'
        '}\n' % (e['comment'], eid, eid, eid, e['trigger'], opts)
    )
    event_loc_lines.append('# %s' % e['comment'])
    event_loc_lines.append(yml_key(eid + '.t', e['title']))
    event_loc_lines.append(yml_key(eid + '.d', e['desc']))
    for suf, text in e['options']:
        event_loc_lines.append(yml_key('%s.%s' % (eid, suf), text))

# ---------- 七篇人物传记：逐字取自 docx ----------
BIOS = [
    ('JAP_Hirasawa_Eiichi', '平泽荣一', '1925年出生于新潟县小千谷', '协助组建其情报部门。'),
    ('JAP_Iizumi_Zenichi', '今泉善一', '1911年出生于爱知县新城市', '工兵指挥工作。'),
    ('JAP_Kuzen_Shokichi', '久喜胜一', '1932年非常时期社会党军事局', '输送紧缺弹药。'),
    ('JAP_Kashima_Sojiro', '鹿岛宗二郎', '1904年6月13日出生于东京', '始终未曾平息。'),
    ('JAP_Kimoto_Denichi', '木元伝一', '1906年3月出生于夏威夷瓦胡岛', '建立联络。'),
    ('JAP_Uchiyama_Mitsuo', '内山光雄', '1921年9月23日出生于石川县', '北方海岸线的防务'),
    ('JAP_Miyauchi_Kenkichi', '宫内谦吉', '1901年10月28日出生于山口县', '海军政委工作。'),
]

bio_loc_lines = ['# R171：《社会主义日本军事架构.docx》补装七篇人物传记']
for cid, cname, s, e in BIOS:
    bio_loc_lines.append(yml_key(cid + '_desc', '\n'.join(span(mil_lines, s, e))))
bio_loc_lines.append('# R171：《社会主义日本军事架构.docx》美式军事指导缺卡人物')
bio_loc_lines.append(yml_key('JAP_Kimoto_Denichi', '木元伝一'))
bio_loc_lines.append(yml_key('JAP_Ariyoshi_Koji', '有吉浩二'))


def read_text(path, loc=False):
    raw = open(path, 'rb').read()
    if loc:
        assert raw.startswith(b'\xef\xbb\xbf'), path
        return raw[3:].decode('utf-8').replace('\r\n', '\n')
    assert not raw.startswith(b'\xef\xbb\xbf'), path
    return raw.decode('utf-8').replace('\r\n', '\n')


def write_text(path, text, loc=False):
    text = text.replace('\r\n', '\n').replace('\n', '\r\n')
    data = text.encode('utf-8')
    if loc:
        data = b'\xef\xbb\xbf' + data
    open(path, 'wb').write(data)


def apply_repo(root):
    # 1) events
    p_ev = os.path.join(root, 'events', 'TNW_JAP_events.txt')
    s = read_text(p_ev)
    assert 'JAP_event.413' not in s
    s = s.rstrip('\n') + '\n\n' + '\n'.join(event_blocks)
    write_text(p_ev, s)

    # 2) characters
    p_ch = os.path.join(root, 'common', 'characters', 'TNW_JAP_characters.txt')
    s = read_text(p_ch)
    for cid, cname, _, _ in BIOS:
        if cid == 'JAP_Kimoto_Denichi':
            continue
        pat = r'(\t%s = \{\n\t\tname = %s\n)' % (cid, cid)
        m = re.search(pat, s)
        assert m and ('desc = %s_desc' % cid) not in s, cid
        s = s[:m.end()] + '\t\tdesc = %s_desc\n' % cid + s[m.end():]
    # 新增两张美式军事指导角色卡（原文档中无卡）
    assert 'JAP_Kimoto_Denichi' not in s and 'JAP_Ariyoshi_Koji' not in s
    assert s.rstrip().endswith('}')
    s = s.rstrip()
    assert s.endswith('}')
    s = s[:-1].rstrip('\n') + '\n'
    s += '\t#木元伝一（美式军事指导，补卡）\n'
    s += '\tJAP_Kimoto_Denichi = {\n\t\tname = JAP_Kimoto_Denichi\n\t\tdesc = JAP_Kimoto_Denichi_desc\n\t}\n'
    s += '\t#有吉浩二（美式军事指导，补卡）\n'
    s += '\tJAP_Ariyoshi_Koji = {\n\t\tname = JAP_Ariyoshi_Koji\n\t}\n'
    s += '}\n'
    write_text(p_ch, s)

    # 3) history: 两名补卡角色在历史文件招募（招募动作只放 history，国策不放）
    p_his = os.path.join(root, 'history', 'countries', 'JAP - Japan.txt')
    raw = open(p_his, 'rb').read()
    bom = raw.startswith(b'\xef\xbb\xbf')
    s = raw[3:].decode('utf-8') if bom else raw.decode('utf-8')
    s = s.replace('\r\n', '\n')
    anchor = 'recruit_character = JAP_Shiino_Etsuro\n'
    assert s.count(anchor) == 1
    assert 'JAP_Kimoto_Denichi' not in s
    s = s.replace(anchor, anchor + 'recruit_character = JAP_Kimoto_Denichi\nrecruit_character = JAP_Ariyoshi_Koji\n', 1)
    data = s.replace('\n', '\r\n').encode('utf-8')
    if bom:
        data = b'\xef\xbb\xbf' + data
    open(p_his, 'wb').write(data)

    # 4) localisation
    p_loc = os.path.join(root, 'localisation', 'simp_chinese', 'TNW_JAP_l_simp_chinese.yml')
    s = read_text(p_loc, loc=True)
    assert 'JAP_event.413.t' not in s and 'JAP_Hirasawa_Eiichi_desc' not in s
    anchor = ' JAP_Miyauchi_Kenkichi: '
    assert s.count(anchor) == 1
    i = s.find('\n', s.find(anchor))
    s = s[:i + 1] + '\n'.join(bio_loc_lines) + '\n' + s[i + 1:]
    s = s.rstrip('\n') + '\n\n' + '\n'.join(event_loc_lines) + '\n'
    write_text(p_loc, s, loc=True)


def revert_repo(root):
    """幂等回滚 R171 改动，便于脚本重跑。"""
    p_ev = os.path.join(root, 'events', 'TNW_JAP_events.txt')
    s = read_text(p_ev)
    i = s.find('# R171：')
    if i != -1:
        s = s[:i].rstrip('\n') + '\n'
        write_text(p_ev, s)

    p_ch = os.path.join(root, 'common', 'characters', 'TNW_JAP_characters.txt')
    s = read_text(p_ch)
    for cid, _, _, _ in BIOS:
        s = s.replace('\t\tdesc = %s_desc\n' % cid, '')
    i = s.find('\t#木元伝一（美式军事指导，补卡）')
    if i != -1:
        j = s.find('}\n', i)
        s = s[:i].rstrip('\n') + '\n}\n'
    write_text(p_ch, s)

    p_his = os.path.join(root, 'history', 'countries', 'JAP - Japan.txt')
    raw = open(p_his, 'rb').read()
    bom = raw.startswith(b'\xef\xbb\xbf')
    s = (raw[3:] if bom else raw).decode('utf-8').replace('\r\n', '\n')
    s = s.replace('recruit_character = JAP_Kimoto_Denichi\nrecruit_character = JAP_Ariyoshi_Koji\n', '')
    data = s.replace('\n', '\r\n').encode('utf-8')
    if bom:
        data = b'\xef\xbb\xbf' + data
    open(p_his, 'wb').write(data)

    p_loc = os.path.join(root, 'localisation', 'simp_chinese', 'TNW_JAP_l_simp_chinese.yml')
    s = read_text(p_loc, loc=True)
    i = s.find('# R171：《社会主义日本军事架构')
    if i != -1:
        end_key = ' JAP_Ariyoshi_Koji: "有吉浩二"\n'
        k = s.find(end_key, i)
        assert k != -1
        s = s[:i] + s[k + len(end_key):]
    i = s.find('# R171：《事件文本(1) (3).docx》阪神教育事件')
    if i != -1:
        s = s[:i].rstrip('\n') + '\n'
    write_text(p_loc, s, loc=True)


for root in (REPO, GAME):
    revert_repo(root)
    apply_repo(root)
    print('applied:', root)
