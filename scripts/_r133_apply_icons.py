#!/usr/bin/env python3
"""R133: 按 r133_mapping.tsv 把 focus 的 icon = GFX_goal_unknown 换成 GFX_goal_generic_*。
逐 focus 块定位，块内只替换 icon 行。幂等：已是 generic 的跳过。纯 CRLF 无 BOM。"""
import os, re

ROOT = "C:/Users/edwar/Documents/GitHub/Across-Limbo"
AL = "C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS"
NF = "common/national_focus"

# 读映射
mapping = {}
with open(ROOT+"/dev_file/r133_mapping.tsv", encoding="utf-8") as f:
    next(f)
    for line in f:
        p = line.rstrip("\n").split("\t")
        if len(p) >= 4 and p[3]:
            mapping[p[1]] = "GFX_goal_" + p[3]

files = ["TNW_AFF_FocusTree.txt","TNW_AST_FocusTree.txt","TNW_FRA_FocusTree.txt",
         "TNW_INS_FocusTree.txt","TNW_JAP_FocusTree.txt","TNW_MAL_FocusTree.txt"]

def find_block(s, m):
    i = m.end(); d = 1
    while i < len(s):
        if s[i] == '{': d += 1
        elif s[i] == '}':
            d -= 1
            if d == 0: return i
        i += 1
    raise RuntimeError("unbalanced")

total_replaced = 0
total_skipped = 0
for fn in files:
    path = ROOT+"/"+NF+"/"+fn
    s = open(path, encoding="utf-8").read().replace("\r\n", "\n")
    out = []
    pos = 0
    replaced = 0
    for m in re.finditer(r'^\tfocus = \{', s, re.M):
        end = find_block(s, m)
        block = s[m.start():end+1]
        fidm = re.search(r'^\t\tid = ([A-Za-z0-9_]+)', block, re.M)
        if not fidm:
            continue
        fid = fidm.group(1)
        target = mapping.get(fid)
        if target and '\t\ticon = GFX_goal_unknown' in block:
            newblock = block.replace('\t\ticon = GFX_goal_unknown', '\t\ticon = ' + target, 1)
            replaced += 1
            out.append(s[pos:m.start()])
            out.append(newblock)
            pos = end + 1
        # 否则保持原样（不 append，等下一个块或结尾统一处理）
    out.append(s[pos:])
    news = "".join(out)
    if replaced:
        data = news.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")
        open(path, "wb").write(data)
        open(AL+"/"+NF+"/"+fn, "wb").write(data)
        print(f"{fn}: replaced {replaced}")
        total_replaced += replaced
    else:
        print(f"{fn}: no change")

print("TOTAL replaced", total_replaced, "mapped but not applied", len(mapping)-total_replaced)

# 校验
for fn in files:
    b = open(ROOT+"/"+NF+"/"+fn, "rb").read()
    s = b.decode("utf-8")
    print(fn, "bom", b.startswith(b"\xef\xbb\xbf"), "crcrlf", b.count(b"\r\r\n"),
          "strayLF", b.replace(b"\r\n", b"").count(b"\n"),
          "braces", s.count("{"), s.count("}"),
          "unknown_left", s.count("icon = GFX_goal_unknown"),
          "generic_icon", s.count("icon = GFX_goal_generic_"))
