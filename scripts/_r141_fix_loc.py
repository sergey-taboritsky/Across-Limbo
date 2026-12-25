# -*- coding: utf-8 -*-
"""R141 修正：把社会主义工人国际本地化从瑞士 TNW_SWI_l_simp_chinese.yml 迁出到独立机制文件。"""
import subprocess
from pathlib import Path

ROOT = Path(r"C:/Users/edwar/Documents/GitHub/Across-Limbo")
SWI_LOC = ROOT / "localisation/simp_chinese/TNW_SWI_l_simp_chinese.yml"
NEW_LOC = ROOT / "localisation/simp_chinese/TNW_Socialist_Workers_International_l_simp_chinese.yml"
APPLY = ROOT / "scripts/_r141_apply.py"
VERIFY = ROOT / "scripts/_r141_verify.py"
REPORT = ROOT / "dev_file/R141_社会主义工人国际三栏名录_执行报告.md"

# 1. 取出当前文件中的社工国际段落（以 SWI_members_decision_category 起、SWI_party_19 止）
cur = SWI_LOC.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
lines = cur.split("\n")
i0 = next(i for i, l in enumerate(lines) if l.startswith(" SWI_members_decision_category:"))
i1 = next(i for i, l in enumerate(lines) if l.startswith(" SWI_party_19:"))
swi_lines = ["l_simp_chinese:", "# 社会主义工人国际 · 三栏名录"] + lines[i0:i1 + 1]
assert len(swi_lines) == 30, len(swi_lines)

# 2. 瑞士文件按 HEAD 字节级复位
orig = subprocess.check_output(
    ["git", "show", "HEAD:localisation/simp_chinese/TNW_SWI_l_simp_chinese.yml"],
    cwd=ROOT,
)
assert orig.startswith(b"\xef\xbb\xbf")
# git 仓库内以 LF 存储（core.autocrlf=true），工作区按规约还原为单 BOM + 纯 CRLF
orig = orig.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
SWI_LOC.write_bytes(orig)

# 3. 写入独立机制文件：单 BOM + 纯 CRLF
payload = b"\xef\xbb\xbf" + ("\r\n".join(swi_lines) + "\r\n").encode("utf-8")
assert b"\n" not in payload.replace(b"\r\n", b"")
NEW_LOC.write_bytes(payload)
print("restored", SWI_LOC, len(orig), "bytes")
print("written ", NEW_LOC, len(payload), "bytes")

# 4. 同步 R141 脚本与报告中的路径引用
for p in (APPLY, VERIFY):
    s = p.read_text(encoding="utf-8").replace(
        "localisation/simp_chinese/TNW_SWI_l_simp_chinese.yml",
        "localisation/simp_chinese/TNW_Socialist_Workers_International_l_simp_chinese.yml",
    )
    p.write_text(s, encoding="utf-8")
    print("updated", p.name)

s = REPORT.read_text(encoding="utf-8")
s = s.replace(
    "| 新增 | `localisation/simp_chinese/TNW_SWI_l_simp_chinese.yml` | 单 BOM + CRLF，首行 `l_simp_chinese:` |",
    "| 新增 | `localisation/simp_chinese/TNW_Socialist_Workers_International_l_simp_chinese.yml` | 单 BOM + CRLF，首行 `l_simp_chinese:`；独立机制文件，不占用瑞士 `SWI` 的 `TNW_SWI_l_simp_chinese.yml` |",
)
s = s.replace(
    "在 `TNW_SWI_init_effect`、`TNW_SWI_scripted_localisation.txt`、`TNW_SWI_l_simp_chinese.yml` 三处同步补齐。",
    "在 `TNW_SWI_init_effect`、`TNW_SWI_scripted_localisation.txt`、`TNW_Socialist_Workers_International_l_simp_chinese.yml` 三处同步补齐。",
)
s += (
    "\n\n## R141 修正记录（本地化归属）\n\n"
    "- 初版误将社会主义工人国际 28 条本地化写入瑞士专属文件 "
    "`localisation/simp_chinese/TNW_SWI_l_simp_chinese.yml`，且覆盖了瑞士原有两条人物键。\n"
    "- 现已将全部社工国际键迁至独立机制文件 "
    "`localisation/simp_chinese/TNW_Socialist_Workers_International_l_simp_chinese.yml`"
    "（单 BOM + 纯 CRLF，首行 `l_simp_chinese:`，键前单空格缩进），键名与代码引用不变。\n"
    "- `localisation/simp_chinese/TNW_SWI_l_simp_chinese.yml` 已按 git HEAD 字节级复位，仅含瑞士 15 条键，git 零改动。\n"
)
REPORT.write_text(s, encoding="utf-8")
print("updated", REPORT.name)
