#!/usr/bin/env python3
"""R138: 重算 R134 待生成图标清单（回填后实际状态）。"""
from pathlib import Path
from collections import Counter

ROOT = Path("C:/Users/edwar/Documents/GitHub/Across-Limbo")
inv = {}
for line in (ROOT / "dev_file/r138_focus_inventory.tsv").read_text(encoding="utf-8").splitlines()[1:]:
    tag, fid, name, desc, icon = line.split("\t")
    inv[fid] = (tag, name, icon)
fill = []
for line in (ROOT / "dev_file/r138_fill_map.tsv").read_text(encoding="utf-8").splitlines()[1:]:
    fid, stem, sprite = line.split("\t")
    fill.append((fid, stem, sprite))
up = []
for line in (ROOT / "dev_file/r138_upgrade_map.tsv").read_text(encoding="utf-8").splitlines()[1:]:
    fid, old, new = line.split("\t")
    up.append((fid, old, new))

out = []
w = out.append
w("# R134 待生成图标清单（R138 重算版）")
w("")
w("> 本文件取代 R133 轮生成的 211 项旧清单。R138 把 KR 中「前三个字母不是国家 TAG」的 513 张图标全部注册为通用图标，"
  "并对全部国策树重新做语义匹配：**原 210 个 `GFX_goal_unknown` 已全部回填，65 个已有图标被更贴切的新图标替换**。"
  "因此当前 **待生成图标 = 0 个**，本次不需要再生成新的国策图标。")
w("")
w("## 1. 总览")
w("")
w("| 项目 | 数量 |")
w("|---|---:|")
w("| 本批新注册 KR 通用图标（goal + shine） | 513 |")
w("| 全模组国策总数 | 1497 |")
w("| R133 轮遗留空图标（旧清单口径） | 211 |")
w("| 本轮实际检出并回填的空图标 | 210 |")
w("| 回填后剩余 `GFX_goal_unknown` | 0 |")
w("| 已有图标的语义升级 | 65 |")
w("| 当前待生成图标 | **0** |")
w("")
w("旧清单写 211、本轮实际检出 210，差额 1 项为旧清单按「未适配」口径计入、但国策文件里并非 `GFX_goal_unknown` 的项；"
  "本轮以国策文件实际字节为准，全 17 棵树已核实 0 空图标。")
w("")
w("## 2. 空图标回填明细（210 项）")
w("")
by_tag = Counter(inv[f][0] for f, _, _ in fill)
w("| TAG | 回填数 |")
w("|---|---:|")
for t, n in sorted(by_tag.items()):
    w(f"| {t} | {n} |")
w(f"| **合计** | **{len(fill)}** |")
w("")
for t in sorted(by_tag):
    w(f"### {t}")
    w("")
    w("| focus id | 中文名 | 挂载图标 |")
    w("|---|---|---|")
    for fid, stem, sprite in fill:
        if inv[fid][0] != t:
            continue
        name = inv[fid][1] or "—"
        w(f"| {fid} | {name} | {sprite} |")
    w("")
w("## 3. 已有图标升级明细（65 项）")
w("")
w("| focus id | 中文名 | 原图标 | 新图标 |")
w("|---|---|---|---|")
for fid, old, new in up:
    w(f"| {fid} | {inv[fid][1] or '—'} | {old} | {new} |")
w("")
w("## 4. 仍然使用自定义/国别图标的国策（非待生成）")
w("")
w("这些国策本来就有专用图标，未列入待生成：ALP 30、GRE 8、JOR 30、LEB 35、WRG 59、MAL 1、JAP 3（用户点名保留的"
  "「国际远东问题委员会」「宪法制定委员会」「产别全国大会」）。合计 166 个。")
w("")
w("## 5. 可复现文件")
w("")
w("- `dev_file/r138_generic_icons.tsv`：513 项 stem → sprite 名映射")
w("- `dev_file/r138_fill_map.tsv`：210 项回填映射")
w("- `dev_file/r138_upgrade_map.tsv`：65 项升级映射")
w("- `dev_file/r138_focus_inventory.tsv`：1497 项国策图标快照")
w("- `scripts/_r138_register_generic.py` / `_r138_apply_icons.py` / `_r138_verify.py`")

text = "\n".join(out) + "\n"
(ROOT / "dev_file/R134_待生成图标清单.md").write_bytes(text.replace("\n", "\r\n").encode("utf-8"))
print("rewritten", len(out), "lines")
