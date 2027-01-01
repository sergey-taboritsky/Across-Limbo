# -*- coding: utf-8 -*-
"""R173: 加纳国家建设决议组（参考法国第二个五年计划建设决议组）。
四个不同国策各置一个 flag，分别解锁军工厂 / 民用工厂 / 船坞 / 基础设施建造决议。
仓库 + AL_HBS 双写；common 无 BOM CRLF，localisation 单 BOM CRLF。"""
import os

REPO = r'C:/Users/edwar/Documents/GitHub/Across-Limbo'
GAME = r'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'

FT = 'common/national_focus/TNW_GHA_FocusTree.txt'
DEC = 'common/decisions/TNW_GHA_decisions.txt'
LOC = 'localisation/simp_chinese/TNW_GHA_l_simp_chinese.yml'

# 国策 ID -> 解锁 flag（在 completion_reward 的 log 行之后插入）
UNLOCK = [
    ('GHA_military_preparedness', 'GHA_nc_arms_factory_flag'),
    ('GHA_cocoa_price_stabilisation_fund', 'GHA_nc_civil_factory_flag'),
    ('GHA_attract_shipping_return', 'GHA_nc_dockyard_flag'),
    ('GHA_new_infrastructure_programme', 'GHA_nc_infrastructure_flag'),
]

DECISION_BLOCK = """# R173: 国家建设决议组（参考法国 FRA_second_five_year_plan_decision_category）
# 四个不同国策各置一个 flag，分别解锁对应工厂建造决议；原生效果裸写，无 _tt
GHA_national_construction_decision_category = {
	GHA_nc_build_arms_factory = {
		icon = GFX_decision_generic_factory
		cost = 30
		days_re_enable = 90
		fire_only_once = no
		visible = { always = yes }
		available = {
			AND = {
				has_country_flag = GHA_nc_arms_factory_flag
				original_tag = GHA
			}
		}
		complete_effect = {
			add_political_power = -15
			add_offsite_building = { type = arms_factory level = 1 }
		}
		ai_will_do = { base = 0 }
	}
	GHA_nc_build_civil_factory = {
		icon = GFX_decision_generic_factory
		cost = 30
		days_re_enable = 90
		fire_only_once = no
		visible = { always = yes }
		available = {
			AND = {
				has_country_flag = GHA_nc_civil_factory_flag
				original_tag = GHA
			}
		}
		complete_effect = {
			add_political_power = -15
			add_offsite_building = { type = industrial_complex level = 1 }
		}
		ai_will_do = { base = 0 }
	}
	GHA_nc_build_dockyard = {
		icon = GFX_decision_generic_factory
		cost = 35
		days_re_enable = 90
		fire_only_once = no
		visible = { always = yes }
		available = {
			AND = {
				has_country_flag = GHA_nc_dockyard_flag
				original_tag = GHA
			}
		}
		complete_effect = {
			add_political_power = -15
			add_offsite_building = { type = dockyard level = 1 }
		}
		ai_will_do = { base = 0 }
	}
	GHA_nc_build_infrastructure = {
		icon = GFX_decision_generic_factory
		cost = 25
		days_re_enable = 90
		fire_only_once = no
		visible = { always = yes }
		available = {
			AND = {
				has_country_flag = GHA_nc_infrastructure_flag
				original_tag = GHA
			}
		}
		complete_effect = {
			add_political_power = -10
			add_offsite_building = { type = infrastructure level = 1 }
		}
		ai_will_do = { base = 0 }
	}
}
"""

LOC_LINES = [
    ' GHA_national_construction_decision_category: "国家建设"',
    ' GHA_nc_build_arms_factory: "扩建军工厂"',
    ' GHA_nc_build_arms_factory_desc: "在阿克拉与内陆安全区增设军工厂，为下沃尔特统一战争储备本国产能。"',
    ' GHA_nc_build_civil_factory: "兴建民用工厂"',
    ' GHA_nc_build_civil_factory_desc: "以可可结汇稳定基金作保，扩建加工与轻工业产能，吸收城市与退伍军人就业。"',
    ' GHA_nc_build_dockyard: "扩建船坞"',
    ' GHA_nc_build_dockyard_desc: "修复并扩充阿克拉港的修造与泊位能力，承接回归商船与军需海运。"',
    ' GHA_nc_build_infrastructure: "铺设基础设施"',
    ' GHA_nc_build_infrastructure_desc: "沿可可产区与港口干线铺设道路、仓储与供电，打通内陆与海岸的调运。"',
]


def load(path):
    raw = open(path, 'rb').read()
    bom = raw.startswith(b'\xef\xbb\xbf')
    body = (raw[3:] if bom else raw).decode('utf-8').replace('\r\n', '\n')
    return body, bom


def save(path, body, bom):
    data = body.replace('\r\n', '\n').replace('\n', '\r\n').encode('utf-8')
    if bom:
        data = b'\xef\xbb\xbf' + data
    open(path, 'wb').write(data)


def apply(root):
    # 1) 国策埋 flag
    p = os.path.join(root, FT)
    s, bom = load(p)
    for fid, flag in UNLOCK:
        i = s.find('id = %s\n' % fid)
        assert i != -1, fid
        j = s.find('\n\t}', i)
        assert j != -1, fid
        block = s[i:j]
        assert flag not in block, (fid, flag)
        anchor = '\t\t\tlog = "[GetLogRoot]: Focus Completed %s"\n' % fid
        assert anchor in block, fid
        block = block.replace(anchor, anchor + '\t\t\tset_country_flag = %s\n' % flag, 1)
        s = s[:i] + block + s[j:]
    save(p, s, bom)

    # 2) 决议组
    p = os.path.join(root, DEC)
    s, bom = load(p)
    assert 'GHA_national_construction_decision_category' not in s
    s = s.rstrip('\n') + '\n\n' + DECISION_BLOCK
    save(p, s, bom)

    # 3) 本地化
    p = os.path.join(root, LOC)
    s, bom = load(p)
    assert ' GHA_national_construction_decision_category:' not in s
    s = s.rstrip('\n') + '\n' + '\n'.join(LOC_LINES) + '\n'
    save(p, s, bom)
    print('applied:', root)


for root in (REPO, GAME):
    apply(root)
