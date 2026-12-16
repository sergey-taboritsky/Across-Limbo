# -*- coding: utf-8 -*-
"""R111 争议批地名裁定：6键改沙俄名 + 2处胜利点删除。仓库+AL_HBS双写。"""
import os

REPO = "C:/Users/edwar/Documents/GitHub/Across-Limbo"
GAME = "C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS"

def fmt_check(b, path, bom):
    if bom:
        assert b.startswith(b'\xef\xbb\xbf'), path+' 缺BOM'
        assert not b.startswith(b'\xef\xbb\xbf\xef\xbb\xbf'), path+' 双BOM'
    else:
        assert not b.startswith(b'\xef\xbb\xbf'), path+' 不应有BOM'
    assert b.count(b'\r\n') == b.count(b'\n'), path+' 非纯CRLF'
    assert b'\r\r\n' not in b, path+' 双回车'

def rep(b, old, new, path, expect=1):
    n = b.count(old)
    assert n == expect, f"{path}: 命中 {n} 次，期望 {expect} :: {old[:60]!r}"
    return b.replace(old, new)

results = {}  # rel -> bytes

# ========== 一、6 键改沙俄名（本地化显示字符串，键不动） ==========
changes = [
    ("localisation/simp_chinese/victory_points_l_simp_chinese.yml", "VICTORY_POINTS_6315", "新莫斯科夫斯克", "博布里基", 1),
    ("localisation/simp_chinese/victory_points_l_simp_chinese.yml", "VICTORY_POINTS_6474", "顿涅茨克", "尤佐夫卡", 1),
    ("localisation/simp_chinese/victory_points_l_simp_chinese.yml", "VICTORY_POINTS_11437", "第聂伯罗彼得罗夫斯克", "叶卡捷琳诺斯拉夫", 1),
    ("localisation/simp_chinese/state_names_l_simp_chinese.yml", "STATE_226", "第聂伯罗彼得罗夫斯克", "叶卡捷琳诺斯拉夫", 1),
    ("localisation/simp_chinese/victory_points_l_simp_chinese.yml", "VICTORY_POINTS_11474", "红斯洛博达", "布卡京", 1),
    ("localisation/simp_chinese/victory_points_l_simp_chinese.yml", "VICTORY_POINTS_6597", "五一城", "奥利维奥波尔", 1),
]
for rel, key, old, new, expect in changes:
    if rel not in results:
        raw = open(os.path.join(REPO, rel), 'rb').read()
        fmt_check(raw, rel, True)
        results[rel] = raw
    ol = (' %s: "%s"\r\n' % (key, old)).encode('utf-8')
    nl = (' %s: "%s"\r\n' % (key, new)).encode('utf-8')
    results[rel] = rep(results[rel], ol, nl, rel, expect)
    print(f"RENAME OK {key}: {old} -> {new}")

for rel, raw in results.items():
    fmt_check(raw, rel, True)

# ========== 二、删除 VP_9245 / VP_12172 胜利点 ==========
# 2a) history/states 中的 victory_points 块（绝不碰省份列表里的同号 ID）
state_del = [
    ("history/states/257-Tambov.txt", 9245),
    ("history/states/651-Bashkiriya.txt", 12172),
]
state_results = {}
for rel, vpid in state_del:
    raw = open(os.path.join(REPO, rel), 'rb').read()
    fmt_check(raw, rel, False)
    blk = ('\t\tvictory_points = {\r\n\t\t\t%d 1\r\n\t\t}\r\n' % vpid).encode('utf-8')
    raw = rep(raw, blk, b'', rel, 1)
    # 省份列表里的 ID 必须保留
    assert (b' ' + str(vpid).encode() + b' ') in raw or (b' ' + str(vpid).encode() + b'\r\n') in raw, rel+' 省份列表ID丢失'
    fmt_check(raw, rel, False)
    state_results[rel] = raw
    print(f"STATE DEL OK {rel}: VP {vpid} 块已删，省份列表保留")

# 2b) 本地化键删除
rel = "localisation/simp_chinese/victory_points_l_simp_chinese.yml"
raw = results[rel]
for key, old in [("VICTORY_POINTS_9245", "五一城"), ("VICTORY_POINTS_12172", "十月镇")]:
    line = (' %s: "%s"\r\n' % (key, old)).encode('utf-8')
    raw = rep(raw, line, b'', rel, 1)
    print(f"LOC DEL OK {key}")
fmt_check(raw, rel, True)
results[rel] = raw

# ========== 三、双写 ==========
for rel, raw in {**results, **state_results}.items():
    for base in (REPO, GAME):
        dst = os.path.join(base, rel)
        open(dst, 'wb').write(raw)
    print("WRITE", rel, len(raw), "B")

print("ALL DONE")
