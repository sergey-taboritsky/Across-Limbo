# -*- coding: utf-8 -*-
"""R130 新增君士坦丁计划·阿尔及利亚建设决议组。
由君士坦丁三阶段 flag 激活，决议效果作用于 ALG：
- 给 ALG 建工厂/港口/基建（random_owned_state + add_building_construction，不带 province）
- 提升 ALG 动态修正变量（变量驱动，custom_effect_tooltip）
不造 offsite，全部用 state 作用域正确写法。
"""
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AL = 'C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS'
REL = 'common/decisions/FRA_economic_decisions.txt'

def load(p):
    return open(p, 'rb').read().decode('utf-8-sig').replace('\r\n', '\n')

def save(p, s):
    open(p, 'wb').write(s.replace('\r\n', '\n').replace('\n', '\r\n').encode('utf-8'))

path = os.path.join(REPO, REL)
txt = load(path)

# 幂等：若已存在则先移除旧注入段
MARK = '# R130: 君士坦丁计划·阿尔及利亚建设决议组'
if MARK in txt:
    txt = txt[:txt.index(MARK)].rstrip('\n') + '\n'

NEW = r'''# R130: 君士坦丁计划·阿尔及利亚建设决议组
# 由君士坦丁计划国策三阶段 flag 激活；效果作用于 ALG（附庸），州级建筑不带 province
FRA_constantine_alg_decision_category = {
	FRA_constantine_alg_arms = {
		icon = GFX_decision_generic_factory
		cost = 30
		days_re_enable = 90
		fire_only_once = no
		visible = { always = yes }
		available = {
			AND = {
				original_tag = FRA
				OR = {
					has_country_flag = FRA_constantine_phase1_flag
					has_country_flag = FRA_constantine_phase2_flag
					has_country_flag = FRA_constantine_phase3_flag
				}
			}
		}
		complete_effect = {
			add_political_power = -15
			ALG = {
				random_owned_state = {
					limit = { state = 460 }
					add_extra_state_shared_building_slots = 1
					add_building_construction = { type = arms_factory level = 1 instant_build = yes }
				}
			}
		}
		ai_will_do = { base = 0 }
	}
	FRA_constantine_alg_civil = {
		icon = GFX_decision_generic_factory
		cost = 30
		days_re_enable = 90
		fire_only_once = no
		visible = { always = yes }
		available = {
			AND = {
				original_tag = FRA
				OR = {
					has_country_flag = FRA_constantine_phase1_flag
					has_country_flag = FRA_constantine_phase2_flag
					has_country_flag = FRA_constantine_phase3_flag
				}
			}
		}
		complete_effect = {
			add_political_power = -15
			ALG = {
				random_owned_state = {
					limit = { state = 459 }
					add_extra_state_shared_building_slots = 1
					add_building_construction = { type = industrial_complex level = 1 instant_build = yes }
				}
			}
		}
		ai_will_do = { base = 0 }
	}
	FRA_constantine_alg_dockyard = {
		icon = GFX_decision_generic_factory
		cost = 35
		days_re_enable = 90
		fire_only_once = no
		visible = { always = yes }
		available = {
			AND = {
				original_tag = FRA
				OR = {
					has_country_flag = FRA_constantine_phase1_flag
					has_country_flag = FRA_constantine_phase2_flag
					has_country_flag = FRA_constantine_phase3_flag
				}
			}
		}
		complete_effect = {
			add_political_power = -15
			ALG = {
				random_owned_state = {
					limit = { state = 1213 }
					add_extra_state_shared_building_slots = 1
					add_building_construction = { type = dockyard level = 1 instant_build = yes }
				}
			}
		}
		ai_will_do = { base = 0 }
	}
	FRA_constantine_alg_infra = {
		icon = GFX_decision_generic_factory
		cost = 25
		days_re_enable = 90
		fire_only_once = no
		visible = { always = yes }
		available = {
			AND = {
				original_tag = FRA
				OR = {
					has_country_flag = FRA_constantine_phase1_flag
					has_country_flag = FRA_constantine_phase2_flag
					has_country_flag = FRA_constantine_phase3_flag
				}
			}
		}
		complete_effect = {
			add_political_power = -10
			ALG = {
				random_owned_state = {
					limit = { state = 842 }
					add_extra_state_shared_building_slots = 1
					add_building_construction = { type = infrastructure level = 1 instant_build = yes }
				}
			}
		}
		ai_will_do = { base = 0 }
	}
	FRA_constantine_alg_cic = {
		icon = GFX_decision_generic_factory
		cost = 20
		days_re_enable = 60
		fire_only_once = no
		visible = { always = yes }
		available = {
			AND = {
				original_tag = FRA
				has_country_flag = FRA_constantine_phase3_flag
			}
		}
		complete_effect = {
			add_political_power = -10
			ALG = {
				custom_effect_tooltip = ALG_constantine_cic_tt
				hidden_effect = {
					add_to_variable = { var = ALG_cic_to_overlord_var value = 0.05 }
				}
			}
		}
		ai_will_do = { base = 0 }
	}
	FRA_constantine_alg_autonomy = {
		icon = GFX_decision_generic_factory
		cost = 20
		days_re_enable = 60
		fire_only_once = no
		visible = { always = yes }
		available = {
			AND = {
				original_tag = FRA
				has_country_flag = FRA_constantine_phase3_flag
			}
		}
		complete_effect = {
			add_political_power = -10
			ALG = {
				custom_effect_tooltip = ALG_constantine_autonomy_tt
				hidden_effect = {
					add_to_variable = { var = ALG_autonomy_gain_global_var value = -0.05 }
				}
			}
		}
		ai_will_do = { base = 0 }
	}
}
'''

txt = txt.rstrip('\n') + '\n\n' + NEW
save(path, txt)
save(os.path.join(AL, REL), txt)
print('DECISIONS APPLY OK: 6 ALG decisions')
