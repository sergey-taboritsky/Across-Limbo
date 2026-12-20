# -*- coding: utf-8 -*-
"""R129 desc 格式修正: 国策 desc 键加 :0 与国策名配对 (FRA_xxx:0 -> FRA_xxx_desc:0)"""
import os, re

REPO  = r'C:/Users/edwar/Documents/GitHub/Across-Limbo'
ALHBS = r'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'
REL   = 'localisation/simp_chinese/TNW_FRA_l_simp_chinese.yml'

def read(p):
    b = open(p, 'rb').read()
    return (b[3:] if b.startswith(b'\xef\xbb\xbf') else b).decode('utf-8').replace('\r\n', '\n')

def write(p, s):
    open(p, 'wb').write(b'\xef\xbb\xbf' + s.replace('\n', '\r\n').encode('utf-8'))

loc = read(os.path.join(REPO, REL))
lines = loc.split('\n')
out = []
i = 0
changed = 0
while i < len(lines):
    line = lines[i]
    out.append(line)
    mm = re.match(r'^ (FRA_[A-Za-z0-9_]+):0 ', line)
    if mm and i + 1 < len(lines):
        nxt = lines[i + 1]
        target = ' %s_desc: ""' % mm.group(1)
        if nxt == target:
            out.append(' %s_desc:0 ""' % mm.group(1))
            changed += 1
            i += 2
            continue
    i += 1

assert changed == 177, 'changed %d expect 177' % changed
loc = '\n'.join(out)
for root in (REPO, ALHBS):
    write(os.path.join(root, REL), loc)
print('R129 DESC FMT FIX OK: %d focus desc -> :0' % changed)
