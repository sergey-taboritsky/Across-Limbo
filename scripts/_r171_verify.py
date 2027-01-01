# -*- coding: utf-8 -*-
"""R171 校验：三条事件、七篇传记、两张补卡、美式军事指导接线、编码与双写。"""
import os, re

REPO = r'C:/Users/edwar/Documents/GitHub/Across-Limbo'
GAME = r'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'
DOC_EVENT = os.path.join(REPO, 'dev_file', '_r171_event_texts.txt')
DOC_MIL = os.path.join(REPO, 'dev_file', '_r171_military_arch.txt')

ev_lines = open(DOC_EVENT, encoding='utf-8').read().split('\n')
mil_lines = open(DOC_MIL, encoding='utf-8').read().split('\n')

def span(lines, start, end):
    i = next(k for k, v in enumerate(lines) if v.startswith(start))
    j = next(k for k, v in enumerate(lines) if end in v and k >= i)
    return [v.strip() for v in lines[i:j + 1] if v.strip()]

PASS = FAIL = 0
def chk(cond, msg):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print('FAIL:', msg)

EVENTS = [
    ('JAP_event.413', '阪神教育事件',
     '\n\n'.join(span(ev_lines, '自远东委员会与教养委员会颁布', '目前产别关西労组已经向社会党中央提交抗议')),
     ['撤回查封令并保障朝鲜语民族教育', '阶级高于民族，维持统一学制']),
    ('JAP_event.414', '下关暴乱',
     '\n\n'.join(span(ev_lines, '随着朝鲜半岛在39线正式分裂', '并在连夜搜查中强行控制了双方近两百名涉案人员')),
     ['这是反击反动渗透的正当行动', '这是一场外国发起的暴乱']),
    ('JAP_event.415', '海烈号事件',
     '\n\n'.join(span(ev_lines, '昨日夜，川崎市扇町日本钢管大岛工场码头', '这这批走私货物将挽救大批病患的生命')),
     ['但这么多的货物是从哪来的？']),
]

BIOS = [
    ('JAP_Hirasawa_Eiichi_desc', '\n'.join(span(mil_lines, '1925年出生于新潟县小千谷', '协助组建其情报部门。'))),
    ('JAP_Iizumi_Zenichi_desc', '\n'.join(span(mil_lines, '1911年出生于爱知县新城市', '工兵指挥工作。'))),
    ('JAP_Kuzen_Shokichi_desc', '\n'.join(span(mil_lines, '1932年非常时期社会党军事局', '输送紧缺弹药。'))),
    ('JAP_Kashima_Sojiro_desc', '\n'.join(span(mil_lines, '1904年6月13日出生于东京', '始终未曾平息。'))),
    ('JAP_Kimoto_Denichi_desc', '\n'.join(span(mil_lines, '1906年3月出生于夏威夷瓦胡岛', '建立联络。'))),
    ('JAP_Uchiyama_Mitsuo_desc', '\n'.join(span(mil_lines, '1921年9月23日出生于石川县', '北方海岸线的防务'))),
    ('JAP_Miyauchi_Kenkichi_desc', '\n'.join(span(mil_lines, '1901年10月28日出生于山口县', '海军政委工作。'))),
]

FILES = [
    ('events/TNW_JAP_events.txt', False),
    ('common/characters/TNW_JAP_characters.txt', False),
    ('common/national_focus/TNW_JAP_FocusTree.txt', False),
    ('history/countries/JAP - Japan.txt', True),
    ('localisation/simp_chinese/TNW_JAP_l_simp_chinese.yml', True),
]

for root in (REPO, GAME):
    tag = 'REPO' if root == REPO else 'GAME'
    texts = {}
    for rel, loc in FILES:
        p = os.path.join(root, rel)
        raw = open(p, 'rb').read()
        chk(raw.startswith(b'\xef\xbb\xbf') == loc, tag + ' BOM ' + rel)
        body = raw[3:] if loc else raw
        chk(b'\r\n' in body and b'\n' not in body.replace(b'\r\n', b''), tag + ' CRLF ' + rel)
        texts[rel] = body.decode('utf-8-sig').replace('\r\n', '\n')

    ev = texts['events/TNW_JAP_events.txt']
    ch = texts['common/characters/TNW_JAP_characters.txt']
    ft = texts['common/national_focus/TNW_JAP_FocusTree.txt']
    loc = texts['localisation/simp_chinese/TNW_JAP_l_simp_chinese.yml']

    kv = dict(re.findall(r'^\s*([A-Za-z0-9_.]+):(?:\d+)?\s*"((?:[^"\\]|\\.)*)"\s*$', loc, re.M))
    keys = re.findall(r'^\s*([A-Za-z0-9_.]+):(?:\d+)?\s*"', loc, re.M)
    chk(len(keys) == len(set(keys)), tag + ' localisation duplicate keys')

    for eid, title, desc, opts in EVENTS:
        chk(ev.count('id = %s' % eid) == 1, tag + ' event def ' + eid)
        blk = ev[ev.find('id = %s' % eid):]
        blk = blk[:blk.find('\n}\n') + 3]
        chk('is_triggered_only = no' in blk and 'fire_only_once = yes' in blk, tag + ' trigger flags ' + eid)
        chk(kv.get(eid + '.t') == title, tag + ' title ' + eid)
        chk(kv.get(eid + '.d') == desc.replace('\n', '\\n'), tag + ' desc verbatim ' + eid)
        for idx, opt in enumerate(opts):
            suf = 'ab'[idx] if eid != 'JAP_event.415' else 'a'
            chk(kv.get('%s.%s' % (eid, suf)) == opt, tag + ' option %s.%s' % (eid, suf))
            chk('name = %s.%s' % (eid, suf) in blk, tag + ' option ref %s.%s' % (eid, suf))

    for key, text in BIOS:
        chk(kv.get(key) == text.replace('\n', '\\n'), tag + ' bio verbatim ' + key)

    chk(kv.get('JAP_Kimoto_Denichi') == '木元伝一', tag + ' name 木元伝一')
    chk(kv.get('JAP_Ariyoshi_Koji') == '有吉浩二', tag + ' name 有吉浩二')
    for cid in re.findall(r'^\s*desc = ([A-Za-z0-9_]+_desc)\s*$', ch, re.M):
        chk(cid in kv, tag + ' dangling desc ' + cid)
    for cid in ['JAP_Kimoto_Denichi', 'JAP_Ariyoshi_Koji']:
        chk(ch.count('%s = {' % cid) == 1, tag + ' character card ' + cid)
    his = texts['history/countries/JAP - Japan.txt']
    chk('recruit_character = JAP_Kimoto_Denichi' in his, tag + ' history recruit 木元伝一')
    chk('recruit_character = JAP_Ariyoshi_Koji' in his, tag + ' history recruit 有吉浩二')
    chk('recruit_character' not in ft, tag + ' no recruit_character in focus tree')
    for rel, _ in FILES:
        t = texts[rel]
        chk(t.count('{') == t.count('}'), tag + ' brace balance ' + rel)

for rel, _ in FILES:
    a = open(os.path.join(REPO, rel), 'rb').read()
    b = open(os.path.join(GAME, rel), 'rb').read()
    chk(a == b, 'dual-write parity ' + rel)

print('R171 VERIFY: %d PASS / %d FAIL' % (PASS, FAIL))
