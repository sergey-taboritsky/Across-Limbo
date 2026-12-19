# -*- coding: utf-8 -*-
"""R130 全量互斥前置死锁扫描（精确版）。
规则(dev_skill §12)：多个 prerequisite 块 = AND；单块内多个 focus = OR。
真死锁 = 某 focus 的两个 prerequisite 块(AND)之间不可能同时满足，
即：块1 的 focus 与块2 的 focus 属于互斥分支（完成路径不相交）。

算法要点：
- must_ancestors(F)：完成 F 必须完成的所有节点集合。
  对单块多 focus(OR)：取各候选 must_ancestors 的【交集】（只有所有路径共有的才必需）。
  对多块(AND)：取各块贡献的【并集】。
- X 与 Y 互斥 ⇔ X.must ∪ {X} 与 Y.must ∪ {Y} 中存在一对【直接 mutually_exclusive 声明】的节点。
  注意：只认直接声明，不递归传递，避免把 OR 汇合点误判为互斥。
"""
import re, glob, os
from functools import lru_cache

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def rd(p):
    return open(p, 'rb').read().decode('utf-8-sig')

def parse_tree(path):
    txt = rd(path)
    foci = {}
    pattern = re.compile(r'^(\t+)focus = \{', re.M)
    for m in pattern.finditer(txt):
        start = m.start()
        depth = 0
        i = m.end() - 1
        while i < len(txt):
            if txt[i] == '{':
                depth += 1
            elif txt[i] == '}':
                depth -= 1
                if depth == 0:
                    break
            i += 1
        block = txt[start:i+1]
        idm = re.search(r'^\t+id = ([A-Za-z0-9_]+)', block, re.M)
        if not idm:
            continue
        fid = idm.group(1)
        pre_blocks = []
        for pm in re.finditer(r'^\t+prerequisite = \{([^}]*)\}', block, re.M | re.S):
            fs = re.findall(r'focus = ([A-Za-z0-9_]+)', pm.group(1))
            if fs:
                pre_blocks.append(set(fs))
        me = set()
        for mm in re.finditer(r'^\t+mutually_exclusive = \{([^}]*)\}', block, re.M | re.S):
            me |= set(re.findall(r'focus = ([A-Za-z0-9_]+)', mm.group(1)))
        foci[fid] = {'pre': pre_blocks, 'me': me}
    return foci

all_foci = {}
tree_of = {}
for path in sorted(glob.glob(os.path.join(REPO, 'common/national_focus/*.txt'))):
    foci = parse_tree(path)
    for fid, info in foci.items():
        all_foci[fid] = info
        tree_of[fid] = os.path.basename(path)

# 直接互斥对（双向）
direct_me = set()
for fid, info in all_foci.items():
    for other in info['me']:
        direct_me.add(tuple(sorted((fid, other))))

# must_ancestors：完成 F 必须完成的所有节点
def must(fid, stack=None):
    if stack is None:
        stack = set()
    if fid in stack:
        return set()
    stack = stack | {fid}
    info = all_foci.get(fid)
    if not info or not info['pre']:
        return set()
    block_contrib = []
    for blk in info['pre']:
        each = [must(p, stack) | {p} for p in blk]
        if len(each) == 1:
            block_contrib.append(each[0])
        else:
            # OR 块：取交集
            inter = set(each[0])
            for e in each[1:]:
                inter &= e
            block_contrib.append(inter)
    out = set()
    for c in block_contrib:
        out |= c
    return out

must_cache = {f: must(f) for f in all_foci}

def mutex(a, b):
    if a == b:
        return False
    if tuple(sorted((a, b))) in direct_me:
        return True
    aa = must_cache.get(a, set()) | {a}
    bb = must_cache.get(b, set()) | {b}
    for x in aa:
        for y in bb:
            if tuple(sorted((x, y))) in direct_me:
                return True
    return False

# 扫描死锁
fails = []
for fid, info in all_foci.items():
    blks = info['pre']
    if len(blks) < 2:
        continue
    for i in range(len(blks)):
        for j in range(i+1, len(blks)):
            # 只有当块1全部候选与块2全部候选两两互斥时才死锁(AND块间不可兼得)
            all_mutex = True
            pair = None
            for a in blks[i]:
                for b in blks[j]:
                    if not mutex(a, b):
                        all_mutex = False
                        break
                    pair = (a, b)
                if not all_mutex:
                    break
            if all_mutex:
                fails.append((fid, tree_of[fid], sorted(blks[i]), sorted(blks[j]), pair))

print('=== 全仓 focus 总数:', len(all_foci), '===')
print('=== 显式互斥对:', len(direct_me), '===')
print('=== 真死锁（AND 块间不可兼得）:', len(fails), '===')
for fid, tree, bi, bj, pair in fails:
    print(' [%s] %s' % (tree, fid))
    print('    块1=%s 块2=%s 互斥对=%s' % (bi, bj, pair))

print()
print('=== FRA_align_overseas_conscription 详情 ===')
info = all_foci.get('FRA_align_overseas_conscription')
if info:
    print('  pre blocks:', [sorted(b) for b in info['pre']])
    ga = 'FRA_expand_arab_national_guard'
    gb = 'FRA_reorganize_algiers_legion'
    print('  must(%s) =' % ga, sorted(must_cache.get(ga, set())))
    print('  must(%s) =' % gb, sorted(must_cache.get(gb, set())))
    print('  mutex?', mutex(ga, gb))
