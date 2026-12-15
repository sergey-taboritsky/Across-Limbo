# -*- coding: utf-8 -*-
"""R109 俄罗斯/前苏联地名去苏化补漏：只改显示字符串，键不变，单BOM+CRLF，仓库+游戏目录双写。"""
import os, shutil

REPO = "C:/Users/edwar/Documents/GitHub/Across-Limbo"
GAME = "C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS"

# (相对路径, 键, 旧值, 新值, 期望命中次数)
CHANGES = [
    ("localisation/simp_chinese/state_names_l_simp_chinese.yml", "STATE_1331", "季诺维也夫斯克", "伊丽莎白格勒", 1),
    ("localisation/simp_chinese/state_names_l_simp_chinese.yml", "STATE_1331_2", "基洛沃格勒", "伊丽莎白格勒", 1),
    ("localisation/simp_chinese/victory_points_l_simp_chinese.yml", "VICTORY_POINTS_9299", "陶里亚蒂", "伏尔加河畔斯塔夫罗波尔", 1),
    ("localisation/simp_chinese/victory_points_l_simp_chinese.yml", "VICTORY_POINTS_3452", "季诺维也夫斯克", "伊丽莎白格勒", 1),
    ("localisation/simp_chinese/victory_points_l_simp_chinese.yml", "VICTORY_POINTS_3452_2", "基洛沃格勒", "伊丽莎白格勒", 1),
    ("localisation/simp_chinese/victory_points_l_simp_chinese.yml", "VICTORY_POINTS_11102", "阿尔乔莫夫斯克", "巴赫穆特", 1),
    ("localisation/simp_chinese/victory_points_l_simp_chinese.yml", "VICTORY_POINTS_3466_2", "波斯特舍沃", "格里希诺", 1),
    ("localisation/simp_chinese/victory_points_l_simp_chinese.yml", "VICTORY_POINTS_3466_3", "红军城", "格里希诺", 1),
    ("localisation/simp_chinese/victory_points_l_simp_chinese.yml", "VICTORY_POINTS_11501", "绥拉菲摩维奇", "乌斯季-梅德韦季察", 1),
]

def fmt_check(b, path):
    bom = b.startswith(b'\xef\xbb\xbf')
    crlf = b.count(b'\r\n')
    lf = b.count(b'\n')
    assert bom, f"{path}: 缺BOM"
    assert crlf == lf, f"{path}: 非纯CRLF crlf={crlf} lf={lf}"
    assert b.count(b'\r\r\n') == 0, f"{path}: 双回车"
    return bom, crlf

def apply_to(data, key, old, new):
    old_line = (" %s: \"%s\"" % (key, old)).encode('utf-8')
    new_line = (" %s: \"%s\"" % (key, new)).encode('utf-8')
    n = data.count(old_line)
    return data.replace(old_line, new_line), n

# 按文件分组处理
files = {}
for rel, key, old, new, expect in CHANGES:
    files.setdefault(rel, []).append((key, old, new, expect))

results = {}
for rel, changes in files.items():
    src = os.path.join(REPO, rel)
    raw = open(src, 'rb').read()
    fmt_check(raw, src)
    for key, old, new, expect in changes:
        raw, n = apply_to(raw, key, old, new)
        assert n == expect, f"{rel} {key}: 命中 {n} 次，期望 {expect}"
        print(f"OK  {key}: {old} -> {new}  (x{n})")
    fmt_check(raw, src)
    results[rel] = raw

# 双写
for rel, raw in results.items():
    for base in (REPO, GAME):
        dst = os.path.join(base, rel)
        open(dst, 'wb').write(raw)
        print(f"WRITE {dst}  bytes={len(raw)}")

print("APPLY DONE")
