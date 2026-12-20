# -*- coding: utf-8 -*-
"""R130 全仓互斥汇合前置修复：把 AND 块改成单块 OR。"""
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def fix(path, pairs):
    p = os.path.join(REPO, path)
    raw = open(p, 'rb').read()
    assert not raw.startswith(b'\xef\xbb\xbf'), path + ' must be no-BOM'
    s = raw.decode('utf-8')
    assert '\r\n' in s and s.replace('\r\n', '').count('\n') == 0, path + ' must be pure CRLF'
    for old, new, label in pairs:
        old = old.replace('\n', '\r\n')
        new = new.replace('\n', '\r\n')
        n = s.count(old)
        assert n == 1, '%s: expected 1 occurrence, got %d' % (label, n)
        s = s.replace(old, new, 1)
    open(p, 'wb').write(s.encode('utf-8'))
    print('fixed', path, len(pairs), 'blocks')

fra = [
    (
        '\t\tprerequisite = { focus = FRA_maintain_german_demilitarization_consensus }\n'
        '\t\tprerequisite = { focus = FRA_accelerate_red_germany_rearmament }\n',
        '\t\tprerequisite = {\n'
        '\t\t\tfocus = FRA_maintain_german_demilitarization_consensus\n'
        '\t\t\tfocus = FRA_accelerate_red_germany_rearmament\n'
        '\t\t}\n',
        'FRA_support_balkan_allies',
    ),
    (
        '\t\tprerequisite = { focus = FRA_sanction_plata_alliance }\n'
        '\t\tprerequisite = { focus = FRA_oppose_new_reactionary_nationalism_in_sea }\n',
        '\t\tprerequisite = {\n'
        '\t\t\tfocus = FRA_sanction_plata_alliance\n'
        '\t\t\tfocus = FRA_oppose_new_reactionary_nationalism_in_sea\n'
        '\t\t}\n',
        'FRA_weak_overpowering_strong_gamble',
    ),
    (
        '\t\tprerequisite = { focus = FRA_support_mafiao_archipelago_encirclement }\n'
        '\t\tprerequisite = { focus = FRA_intervene_in_burma_cambodia }\n',
        '\t\tprerequisite = {\n'
        '\t\t\tfocus = FRA_support_mafiao_archipelago_encirclement\n'
        '\t\t\tfocus = FRA_intervene_in_burma_cambodia\n'
        '\t\t}\n',
        'FRA_domino_effect',
    ),
    (
        '\t\tprerequisite = { focus = FRA_southeast_asia_arbitration_action }\n'
        '\t\tprerequisite = { focus = FRA_expand_pan_european_garrisons }\n',
        '\t\tprerequisite = {\n'
        '\t\t\tfocus = FRA_southeast_asia_arbitration_action\n'
        '\t\t\tfocus = FRA_expand_pan_european_garrisons\n'
        '\t\t}\n',
        'FRA_build_regional_revolutionary_radiation_center',
    ),
]

mal = [
    (
        '\t\tprerequisite = {\n'
        '\t\t\tfocus = MAL_Deny_Peoples_Assembly\n'
        '\t\t}\n'
        '\t\tprerequisite = {\n'
        '\t\t\tfocus = MAL_Arrest_Mackay\n'
        '\t\t}\n'
        '\t\tprerequisite = {\n'
        '\t\t\tfocus = MAL_Martial_Law_Volunteers\n'
        '\t\t}\n'
        '\t\tprerequisite = {\n'
        '\t\t\tfocus = MAL_Free_Port_Legislation\n'
        '\t\t}\n'
        '\t\tprerequisite = {\n'
        '\t\t\tfocus = MAL_Pingzhang_KMT_Merger\n'
        '\t\t}\n',
        '\t\tprerequisite = {\n'
        '\t\t\tfocus = MAL_Deny_Peoples_Assembly\n'
        '\t\t\tfocus = MAL_Arrest_Mackay\n'
        '\t\t\tfocus = MAL_Martial_Law_Volunteers\n'
        '\t\t\tfocus = MAL_Free_Port_Legislation\n'
        '\t\t\tfocus = MAL_Pingzhang_KMT_Merger\n'
        '\t\t}\n',
        'MAL_Penang_Vote',
    ),
    (
        '\t\tprerequisite = {\n'
        '\t\t\tfocus = MAL_Suppress_Unity_Separatism\n'
        '\t\t}\n'
        '\t\tprerequisite = {\n'
        '\t\t\tfocus = MAL_Sever_MIC_PMFTU_Ties\n'
        '\t\t}\n'
        '\t\tprerequisite = {\n'
        '\t\t\tfocus = MAL_Mobilize_CPC_South_Bureau\n'
        '\t\t}\n',
        '\t\tprerequisite = {\n'
        '\t\t\tfocus = MAL_Suppress_Unity_Separatism\n'
        '\t\t\tfocus = MAL_Sever_MIC_PMFTU_Ties\n'
        '\t\t\tfocus = MAL_Mobilize_CPC_South_Bureau\n'
        '\t\t}\n',
        'MAL_Disassemble_Indo_Indonesian_Union',
    ),
]

fix('common/national_focus/TNW_FRA_FocusTree.txt', fra)
fix('common/national_focus/TNW_MAL_FocusTree.txt', mal)
