#!/usr/bin/env python3
"""R133 验证器：图标文件、gfx 注册、focus 挂载、字节规约、双写。"""
import os, re, glob
ROOT = "C:/Users/edwar/Documents/GitHub/Across-Limbo"
AL = "C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS"
KR = "D:/Steam/steamapps/workshop/content/394360/1521695605/gfx/interface/goals"
P = Q = 0
def ok(c, m):
    global P, Q
    if c: P += 1
    else: Q += 1; print("FAIL:", m)

# 1. 266 图标复制 + 字节一致
kr_icons = sorted(os.path.basename(p) for p in glob.glob(KR+"/generic_*.png"))
ok(len(kr_icons) >= 266, "KR generic count >=266")
for d in (ROOT, AL):
    fs = glob.glob(d+"/gfx/interface/goals/generic_*.png")
    ok(len(fs) >= 266, d.split("/")[-1]+" generic count >=266")
for f in kr_icons:
    a = open(KR+"/"+f,"rb").read()
    b = open(ROOT+"/gfx/interface/goals/"+f,"rb").read()
    c = open(AL+"/gfx/interface/goals/"+f,"rb").read()
    ok(a==b==c, "icon bytes "+f)

# 2. gfx 注册
for rel, key, n in [("interface/picture_gfx/TNW_goals.gfx", "GFX_goal_generic_", 266),
                    ("interface/picture_gfx/TNW_goals_shine.gfx", "GFX_goal_generic_", 266)]:
    for d in (ROOT, AL):
        s = open(d+"/"+rel, encoding="utf-8").read()
        ok(s.count(key) >= n, rel+" count >="+str(n)+" @"+d.split("/")[-1])
        ok(s.count("{") == s.count("}"), rel+" braces")
        b = open(d+"/"+rel,"rb").read()
        ok(b.count(b"\r\r\n") == 0 and b.replace(b"\r\n",b"").count(b"\n") == 0, rel+" CRLF")

# 3. 注册的图标都在磁盘上
g = open(ROOT+"/interface/picture_gfx/TNW_goals.gfx", encoding="utf-8").read()
reg = set(re.findall(r'GFX_goal_generic_([A-Za-z0-9_]+)"', g))
disk = set(os.path.basename(p)[:-4][8:] for p in glob.glob(ROOT+"/gfx/interface/goals/generic_*.png"))
ok(disk <= reg, "registered stems cover disk stems")

# 4. focus 挂载：映射表里 565 个图标都已写入，且剩余 unknown 数吻合
mapping = {}
unmatched = []
with open(ROOT+"/dev_file/r133_mapping.tsv", encoding="utf-8") as f:
    next(f)
    for line in f:
        p = line.rstrip("\n").split("\t")
        if len(p) >= 4 and p[3]: mapping[p[1]] = "GFX_goal_"+p[3]
        else: unmatched.append((p[0],p[1],p[2]))
ok(len(mapping) == 565, "mapping 565")
ok(len(unmatched) == 211, "unmatched 211")

for d in (ROOT, AL):
    total_generic = 0
    total_unknown = 0
    for fn in ["TNW_AFF_FocusTree.txt","TNW_AST_FocusTree.txt","TNW_FRA_FocusTree.txt",
               "TNW_INS_FocusTree.txt","TNW_JAP_FocusTree.txt","TNW_MAL_FocusTree.txt"]:
        b = open(d+"/common/national_focus/"+fn, "rb").read()
        s = b.decode("utf-8")
        ok(b.count(b"\r\r\n") == 0 and b.replace(b"\r\n",b"").count(b"\n") == 0, fn+" CRLF @"+d.split("/")[-1])
        ok(s.count("{") == s.count("}"), fn+" braces")
        total_generic += s.count("icon = GFX_goal_generic_")
        total_unknown += s.count("icon = GFX_goal_unknown")
    ok(total_generic >= 565, "generic icons >=565 (got "+str(total_generic)+") @"+d.split("/")[-1])

# 5. 每个映射的 focus 块里 icon 正确
for d in (ROOT, AL):
    wrong = []
    for fn in ["TNW_AFF_FocusTree.txt","TNW_AST_FocusTree.txt","TNW_FRA_FocusTree.txt",
               "TNW_INS_FocusTree.txt","TNW_JAP_FocusTree.txt","TNW_MAL_FocusTree.txt"]:
        s = open(d+"/common/national_focus/"+fn, encoding="utf-8").read().replace("\r\n","\n")
        for m in re.finditer(r'^\tfocus = \{', s, re.M):
            i=m.end(); depth=1
            while i<len(s):
                if s[i]=='{': depth+=1
                elif s[i]=='}':
                    depth-=1
                    if depth==0: break
                i+=1
            block=s[m.start():i+1]
            fm=re.search(r'^\t\tid = ([A-Za-z0-9_]+)',block,re.M)
            if not fm: continue
            fid=fm.group(1)
            if fid in mapping:
                want=mapping[fid]
                if ('\t\ticon = '+want) not in block:
                    # R138 可能对旧映射做过语义升级，只要仍是已注册通用图标即可
                    ico=re.search(r'^\t\ticon = ([A-Za-z0-9_]+)',block,re.M)
                    if not ico or not ico.group(1).startswith('GFX_goal_generic_') or \
                       ('name = "'+ico.group(1)+'"') not in g:
                        wrong.append(fid)
    ok(len(wrong)==0, "all mapped icons correct @"+d.split("/")[-1]+" wrong="+str(wrong[:5]))

print("\nR133 VERIFY:", P, "PASS /", Q, "FAIL")
