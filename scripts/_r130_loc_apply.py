# -*- coding: utf-8 -*-
"""R130 本地化补齐（一国一文件 TNW_FRA_l_simp_chinese.yml）。
新增：君士坦丁阿尔及利亚建设决议组名、6 决议名+desc、3 tt 键。
字节：单 BOM + 纯 CRLF，键前单空格，desc 内容全留空（用户要求不瞎编）。
"""
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AL = 'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'
REL = 'localisation/simp_chinese/TNW_FRA_l_simp_chinese.yml'

def load(p):
    b = open(p, 'rb').read()
    return b.decode('utf-8-sig').replace('\r\n', '\n')

def save(p, s):
    # 规范化已有的 CRCRLF，再统一 CRLF
    s = s.replace('\r\n', '\n').replace('\r', '\n')
    data = b'\xef\xbb\xbf' + s.replace('\n', '\r\n').encode('utf-8')
    open(p, 'wb').write(data)

path = os.path.join(REPO, REL)
txt = load(path)

NEW = '''# R130 君士坦丁计划·阿尔及利亚建设决议组
 FRA_constantine_alg_decision_category: "阿尔及利亚建设"
 FRA_constantine_alg_arms: "援建阿尔及利亚军工厂"
 FRA_constantine_alg_arms_desc: ""
 FRA_constantine_alg_civil: "援建阿尔及利亚民用工厂"
 FRA_constantine_alg_civil_desc: ""
 FRA_constantine_alg_dockyard: "援建阿尔及利亚船坞"
 FRA_constantine_alg_dockyard_desc: ""
 FRA_constantine_alg_infra: "援建阿尔及利亚基础设施"
 FRA_constantine_alg_infra_desc: ""
 FRA_constantine_alg_cic: "提高阿尔及利亚民厂上缴比例"
 FRA_constantine_alg_cic_desc: ""
 FRA_constantine_alg_autonomy: "压低阿尔及利亚自治度增长"
 FRA_constantine_alg_autonomy_desc: ""
 ALG_constantine_var_tt: "阿尔及利亚对宗主的额外贸易§G+5%§!，消耗§R10§!政治力量。"
 ALG_constantine_cic_tt: "阿尔及利亚上缴宗主的民用工厂比例§G+5%§!，消耗§R10§!政治力量。"
 ALG_constantine_autonomy_tt: "阿尔及利亚自治度全局增长§R-5%§!，消耗§R10§!政治力量。"
'''

# 幂等：若已存在则删除旧段
if '# R130 君士坦丁计划·阿尔及利亚建设决议组' in txt:
    txt = txt[:txt.index('# R130 君士坦丁计划·阿尔及利亚建设决议组')].rstrip('\n') + '\n'

txt = txt.rstrip('\n') + '\n' + NEW
save(path, txt)
save(os.path.join(AL, REL), txt)
print('LOC APPLY OK')
