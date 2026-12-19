# -*- coding: utf-8 -*-
import os
REPO="C:/Users/edwar/Documents/GitHub/Across-Limbo"
GAME="C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS"
files=["localisation/simp_chinese/state_names_l_simp_chinese.yml",
       "localisation/simp_chinese/victory_points_l_simp_chinese.yml"]
expect=[
 ("STATE_1331","伊丽莎白格勒"),("STATE_1331_2","伊丽莎白格勒"),
 ("VICTORY_POINTS_9299","伏尔加河畔斯塔夫罗波尔"),
 ("VICTORY_POINTS_3452","伊丽莎白格勒"),("VICTORY_POINTS_3452_2","伊丽莎白格勒"),
 ("VICTORY_POINTS_11102","巴赫穆特"),
 ("VICTORY_POINTS_3466_2","格里希诺"),("VICTORY_POINTS_3466_3","格里希诺"),
 ("VICTORY_POINTS_11501","乌斯季-梅德韦季察"),
]
p=f=0
def ck(cond,msg):
    global p,f
    if cond: p+=1
    else: f+=1; print("FAIL:",msg)

def parse(raw):
    d={}
    for line in raw.decode('utf-8-sig').split('\r\n'):
        import re
        m=re.match(r'\s*([A-Za-z0-9_]+)\s*:\s*"(.*)"',line)
        if m: d.setdefault(m.group(1),[]).append(m.group(2))
    return d

for rel in files:
    r=open(os.path.join(REPO,rel),'rb').read()
    g=open(os.path.join(GAME,rel),'rb').read()
    ck(r==g, f"{rel} 仓库/游戏目录字节不一致")
    ck(r.startswith(b'\xef\xbb\xbf'), f"{rel} 缺BOM")
    ck(not r.startswith(b'\xef\xbb\xbf\xef\xbb\xbf'), f"{rel} 双BOM")
    ck(r.count(b'\r\n')==r.count(b'\n'), f"{rel} 非纯CRLF")
    ck(b'\r\r\n' not in r, f"{rel} 双回车")
    d=parse(r)
    for k,v in expect:
        if k in d:
            ck(v in d[k], f"{rel} {k} 期望 {v}, 实为 {d[k]}")

# 残留 Soviet 名检查：这些旧值在全库本地化不应再作为地名出现
oldvals=["季诺维也夫斯克","基洛沃格勒"]
for rel in files:
    raw=open(os.path.join(REPO,rel),encoding='utf-8-sig').read()
    for ov in oldvals:
        ck(ov not in raw, f"{rel} 仍残留 {ov}")

# 顿巴斯3466组基础名/备用名统一格里希诺
raw=open(os.path.join(REPO,files[1]),encoding='utf-8-sig').read()
for k in ["VICTORY_POINTS_3466","VICTORY_POINTS_3466_2","VICTORY_POINTS_3466_3"]:
    import re
    m=re.search(r'\s*'+k+r':\s*"(.*)"',raw)
    ck(m and m.group(1)=="格里希诺", f"{k} 未统一为格里希诺")

print(f"PASS={p} FAIL={f}")
