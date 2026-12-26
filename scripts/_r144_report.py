# -*- coding: utf-8 -*-
"""生成 R144 执行报告（含 73 党完整 ID 对照表）。"""
from pathlib import Path

ROOT = Path("C:/Users/edwar/Documents/GitHub/Across-Limbo")
SRC = Path("C:/Users/edwar/Desktop/三政党列表.txt")
lines = SRC.read_text(encoding="utf-8-sig").splitlines()
roster = {}
for ln in lines:
    cat, body = ln.split("：", 1)
    roster[cat] = [x.strip() for x in body.rstrip("，, ").split("，") if x.strip()]

i = 0
tables = []
for cat in ("执政党", "在野党", "观察员"):
    rows = ["| ID | TAG | 党名 | 本地化键 |", "|---:|---|---|---|"]
    for it in roster[cat]:
        i += 1
        rows.append(f"| {i} | {it[:3]} | {it[3:]} | `SWI_party_{i}` |")
    tables.append(f"### {cat}（{len(roster[cat])} 个，ID {i - len(roster[cat]) + 1}..{i}）\n\n" + "\n".join(rows))

report = f"""# R144 · 社会主义工人国际三栏政党名录全量重编（73 党）

> 来源：`C:/Users/edwar/Desktop/三政党列表.txt`（用户指定，按原顺序逐条录入，未增删改名）。
> 轮次性质：数据替换轮。仅改三栏名录的初始化数组、脚本本地化、党名本地化与两处上台挪位效果，**不动 R143 布局、不动 `dynamic_lists`、不动国策树、不动 `descriptor.mod`**；双写 `AL_HBS`，未 commit，仓库不留备份。
> 日期：2026-12-26

---

## 1. 编号与改动总览

| 项目 | 旧 | 新 |
|---|---|---|
| 执政党 | 5（ID 1–5） | **23（ID 1–23）** |
| 在野党 | 10（ID 6–15） | **28（ID 24–51）** |
| 观察员 | 4（ID 16–19） | **22（ID 52–73）** |
| 合计 | 19 | **73**，全部 TAG 已核对存在于 `common/country_tags/00_countries.txt` |
| 韩共上台 `TNW_SWI_KOR_communist_promote_effect` | 8 从在野→执政 | **43**（`KOR韩国共产党`）从在野→执政 |
| 日本社会党上台 `TNW_SWI_JAP_socialist_promote_effect` | 11 从在野→执政 | **27**（`JAP日本社会党`）从在野→执政 |

**同步文件（全部仓库与 `AL_HBS` 字节一致）**：
- `common/on_actions/TNW_on_startup_on_actions.txt`：`every_country` 内三数组无条件幂等重建（无 BOM + 纯 CRLF）
- `common/scripted_effects/TNW_SWI_scripted_effects.txt`：`TNW_SWI_init_effect` 全量数组、两处 promote 效果（无 BOM + 纯 CRLF）
- `common/scripted_localisation/TNW_SWI_scripted_localisation.txt`：`GetSWIPartyName` 73 个 `check_variable = {{ SWI_party_value = N }}` 分支 + 空兜底（无 BOM + 纯 CRLF）
- `localisation/simp_chinese/TNW_Socialist_Workers_International_l_simp_chinese.yml`：`SWI_party_1..73`，全部 `"[TAG.GetFlag] 党名"`（国旗与中文间 1 个半角空格，单 BOM + 纯 CRLF）
- `scripts/_r141_verify.py`：更新 `EXPECTED`、两处 promote ID、1..73 逐条断言 → **403 PASS / 0 FAIL**

**后续提案衔接提醒**：R143 报告中「观察员编码 16–19 移入在野」为旧编号，实装时改用新观察员编码 **52–73**；法共 = 1、工党 = 2 的执政门槛编号保持不变。

---

## 2. 完整 ID 对照表

""" + "\n\n".join(tables) + "\n"

p = ROOT / "dev_file/R144_社工国际三栏政党名录全量重编_执行报告.md"
p.write_bytes(report.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))
print("report written:", p, "parties:", i)
