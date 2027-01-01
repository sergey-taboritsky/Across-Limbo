# -*- coding: utf-8 -*-
ev = open('dev_file/_r171_event_texts.txt', encoding='utf-8').read().split('\n')
mil = open('dev_file/_r171_military_arch.txt', encoding='utf-8').read().split('\n')

def span(lines, s, e):
    i = next(k for k, v in enumerate(lines) if v.startswith(s))
    j = next(k for k, v in enumerate(lines) if e in v and k >= i)
    return [v.strip() for v in lines[i:j + 1] if v.strip()]

for pair in [
    ('自远东委员会与教养委员会颁布', '目前产别关西労组已经向社会党中央提交抗议'),
    ('随着朝鲜半岛在39线正式分裂', '并在连夜搜查中强行控制了双方近两百名涉案人员'),
    ('昨日夜，川崎市扇町日本钢管大岛工场码头', '这这批走私货物将挽救大批病患的生命'),
]:
    p = span(ev, *pair)
    print('EVENT', len(p), p[0][:30], '...', p[-1][-30:])

for pair in [
    ('1925年出生于新潟县小千谷', '协助组建其情报部门。'),
    ('1911年出生于爱知县新城市', '工兵指挥工作。'),
    ('1932年非常时期社会党军事局', '输送紧缺弹药。'),
    ('1904年6月13日出生于东京', '始终未曾平息。'),
    ('1906年3月出生于夏威夷瓦胡岛', '建立联络。'),
    ('1921年9月23日出生于石川县', '北方海岸线的防务'),
    ('1901年10月28日出生于山口县', '海军政委工作。'),
]:
    p = span(mil, *pair)
    print('BIO', len(p), p[0][:30], '...', p[-1][-30:])
