# -*- coding: utf-8 -*-
import os, re
REPO="C:/Users/edwar/Documents/GitHub/Across-Limbo"
GAME="C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS"
p=f=0
def ck(c,m):
    global p,f
    if c: p+=1
    else: f+=1; print("FAIL:",m)

def s2b(s): return s.encode('utf-8')

# --- 改名6键 ---
rename=[
 ("localisation/simp_chinese/victory_points_l_simp_chinese.yml","VICTORY_POINTS_6315","博布里基"),
 ("localisation/simp_chinese/victory_points_l_simp_chinese.yml","VICTORY_POINTS_6474","尤佐夫卡"),
 ("localisation/simp_chinese/victory_points_l_simp_chinese.yml","VICTORY_POINTS_11437","叶卡捷琳诺斯拉夫"),
 ("localisation/simp_chinese/state_names_l_simp_chinese.yml","STATE_226","叶卡捷琳诺斯拉夫"),
 ("localisation/simp_chinese/state_names_l_simp_chinese.yml","STATE_227_2","尤佐夫卡"),
 ("localisation/simp_chinese/victory_points_l_simp_chinese.yml","VICTORY_POINTS_11474","布卡京"),
 ("localisation/simp_chinese/victory_points_l_simp_chinese.yml","VICTORY_POINTS_6597","奥利维奥波尔"),
]
# --- 删除2键 ---
delet=[
 ("localisation/simp_chinese/victory_points_l_simp_chinese.yml","VICTORY_POINTS_9245"),
 ("localisation/simp_chinese/victory_points_l_simp_chinese.yml","VICTORY_POINTS_12172"),
]
# --- 旧值应消失 ---
oldvals=["新莫斯科夫斯克","红斯洛博达"]

allfiles=set()
for rel,_,_ in rename: allfiles.add(rel)
for rel,_ in delet: allfiles.add(rel)
allfiles.update(["history/states/257-Tambov.txt","history/states/651-Bashkiriya.txt"])

for rel in allfiles:
    r=open(os.path.join(REPO,rel),'rb').read()
    g=open(os.path.join(GAME,rel),'rb').read()
    ck(r==g, f"{rel} 仓库/游戏目录字节不一致")
    isloc = rel.endswith('.yml')
    if isloc:
        ck(r.startswith(b'\xef\xbb\xbf'), f"{rel} 缺BOM")
        ck(not r.startswith(b'\xef\xbb\xbf\xef\xbb\xbf'), f"{rel} 双BOM")
    else:
        ck(not r.startswith(b'\xef\xbb\xbf'), f"{rel} state不应有BOM")
    ck(r.count(b'\r\n')==r.count(b'\n'), f"{rel} 非纯CRLF")
    ck(b'\r\r\n' not in r, f"{rel} 双回车")

for rel,key,val in rename:
    r=open(os.path.join(REPO,rel),'rb').read()
    ck(s2b(' %s: "%s"\r\n'%(key,val)) in r, f"{rel} {key} 未改为 {val}")
for rel,key in delet:
    r=open(os.path.join(REPO,rel),'rb').read()
    ck(re.search(rb'(?m)^ '+key.encode()+rb':',r) is None, f"{rel} {key} 本地化键仍存在")

# 旧值全局残留（这两个本地化文件里）
for rel in ["localisation/simp_chinese/victory_points_l_simp_chinese.yml","localisation/simp_chinese/state_names_l_simp_chinese.yml"]:
    txt=open(os.path.join(REPO,rel),encoding='utf-8-sig').read()
    for ov in oldvals:
        ck(ov not in txt, f"{rel} 仍残留旧名 {ov}")

# 胜利点块已删、省份列表保留
for rel,vpid in [("history/states/257-Tambov.txt",9245),("history/states/651-Bashkiriya.txt",12172)]:
    r=open(os.path.join(REPO,rel),'rb').read()
    ck(('victory_points = {\r\n\t\t\t%d 1\r\n\t\t}'%vpid).encode() not in r, f"{rel} VP {vpid} 块未删净")
    # 省份列表里仍含该ID（单独成词）
    ck(re.search(rb'\b'+str(vpid).encode()+rb'\b', r) is not None, f"{rel} 省份列表ID {vpid} 丢失")
    print("  ",rel,"剩余",r.count(b'\r\n'),"行, VP块数",r.count(b'victory_points = {'))

# 备用名 VP_11437_2 第聂伯 应保留
vp=open(os.path.join(REPO,"localisation/simp_chinese/victory_points_l_simp_chinese.yml"),'rb').read()
ck(b' VICTORY_POINTS_11437_2: "'+s2b('第聂伯')+b'"\r\n' in vp, "VP_11437_2 第聂伯 备用名被误删")

print(f"\nPASS={p} FAIL={f}")
