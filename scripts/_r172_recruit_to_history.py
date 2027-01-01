# -*- coding: utf-8 -*-
"""R172: 全模组排查并归口招募动作。把 history 文件之外的 recruit_character 全部挪到 history/countries/。
只搬招募动作本身，不动 set_country_leader / add_unit_leader_role 等其他效果。
仓库 + AL_HBS 双写，保留各文件原有 BOM 与 CRLF。"""
import os

REPO = r'C:/Users/edwar/Documents/GitHub/Across-Limbo'
GAME = r'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'

# 删除项：(相对路径, 需移除的精确行)
REMOVE = [
    ('common/national_focus/TNW_JAP_FocusTree.txt',
     '\t\t\trecruit_character = JAP_Kimoto_Denichi\n\t\t\trecruit_character = JAP_Ariyoshi_Koji\n'),
    ('events/TNW_CHA_events.txt',
     '\t\trecruit_character = CHA_Gabriel_Lisette\n'),
    ('events/TNW_KNR_events.txt',
     '\t\t\tKNR = { recruit_character = KOR_Ji_Cheong_Cheon }\n'),
]

# 新增项：(相对路径, 锚点行, 需在锚点后插入的行)
INSERT = [
    ('history/countries/JAP - Japan.txt',
     'recruit_character = JAP_Shiino_Etsuro\n',
     'recruit_character = JAP_Kimoto_Denichi\nrecruit_character = JAP_Ariyoshi_Koji\n'),
    ('history/countries/KNR - North Korea.txt',
     'recruit_character = KNR_Baek_Sun_Yup\n',
     'recruit_character = KOR_Ji_Cheong_Cheon\n'),
]

# history 中必须已存在的招募行（无需新增）
ASSERT_EXISTS = [
    ('history/countries/CHA - Chad.txt', 'recruit_character = CHA_Gabriel_Lisette\n'),
    ('history/countries/CHA - Chad.txt', 'recruit_character = CHA_Pierre_Messmer\n'),
    ('history/countries/KOR - Korea.txt', 'recruit_character = KOR_Ji_Cheong_Cheon\n'),
]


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


def apply(root):
    for rel, line in REMOVE:
        p = os.path.join(root, rel)
        body, bom = load(p)
        if line in body:
            assert body.count(line) == 1, (rel, line)
            body = body.replace(line, '', 1)
            save(p, body, bom)
    for rel, anchor, addition in INSERT:
        p = os.path.join(root, rel)
        body, bom = load(p)
        if addition.strip() in body:
            continue
        assert body.count(anchor) == 1, (rel, anchor)
        body = body.replace(anchor, anchor + addition, 1)
        save(p, body, bom)
    for rel, line in ASSERT_EXISTS:
        body, _ = load(os.path.join(root, rel))
        assert line in body, (rel, line)
    print('applied:', root)


for root in (REPO, GAME):
    apply(root)
