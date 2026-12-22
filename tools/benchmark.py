"""Benchmark design. Derive Fig. 3 and the links to its examples from the scored cases."""
from collections import Counter, defaultdict

from benchmark_data import benchmark_data
from variations import render_protocol, render_variations


def atlas(site, cases):
    tr = site.tr
    families = defaultdict(list)
    for case in cases:
        families[case['family']].append(case)
    groups = {}
    for fid, rows in families.items():
        robots = {c['roster'] for c in rows}
        tools = {frozenset(c['tools']) - {'none'} for c in rows}
        groups[fid] = 2 * (len(robots) > 1) + (len(tools) > 1)
    counts = Counter(groups.values())
    if counts != {3: 10, 2: 5, 1: 2, 0: 12}:
        raise ValueError('Task family groups no longer match Figure 3a')
    choices = [(3,'机器人和工具都变','Both vary'), (2,'仅机器人变化','Robot roster varies'),
               (1,'仅工具变化','Tool types vary'),(0,'两者固定','Neither varies'),('all','全部','All')]
    buttons = ''.join(f'''<button type="button" data-atlas-filter="{key}" aria-controls="atlas-grid" aria-pressed="{str(key==3).lower()}">
        {tr(zh,en)}<b>{counts[key] if key!='all' else len(families)}</b></button>''' for key,zh,en in choices)
    tiles = []
    for fid, rows in families.items():
        item = site.FAMILIES[fid]
        rid = site.CATALOG['family_representatives'][fid]
        poster = site.local(site.PLAYBACK[rid]['poster_path'])
        tiles.append(f'''<a data-local data-atlas-family="{fid}" data-kind="{groups[fid]}" href="{site.local(site.family_url(fid))}">
          <div><img src="{poster}" loading="lazy" width="960" height="540" alt=""><b>{fid}</b></div>
          <span>{tr(item['title_zh'],item['title_en'])}<small>{len(rows)}</small></span></a>''')
    return f'''<section class="bm-block wrap" id="atlas"><p class="eyebrow">FIG. 3A　/　FAMILY ATLAS</p>
      {tr('哪些条件会随任务变化？','What changes within a family?','h2')}
      {tr('每个任务族保留同一个目标。按机器人组合和候选工具类型的变化筛选，打开任务族可查看全部配置。右下角数字是配置数。','Each family keeps a common goal. Filter by changes in robot roster and available tool types, then open a family to see its configurations. Counts appear below each image.','p')}
      <div class="bm-tabs">{buttons}</div><div id="atlas-grid">{''.join(tiles)}</div></section>'''


def platforms(site, cases):
    tr = site.tr
    groups = defaultdict(list)
    for c in cases:
        groups['team' if c['team'] else c['roster']].append(c)
    rows, panels = [], []
    maximum = max(map(len,groups.values()))
    for key in ('G1','Stretch 3','R1','A3','UR10e','team'):
        group = groups[key]
        goals = sum(not c['exit'] for c in group)
        exits = len(group)-goals
        slug = key.lower().replace(' ','')
        label = tr('多机协作','Teams') if key=='team' else key
        icons = ['x5','go2'] if key=='team' else [slug]
        icons = ''.join(f'<img src="{site.asset("assets/robot-"+icon+".svg")}" alt="" width="40" height="40">' for icon in icons)
        rows.append(f'''<button type="button" data-platform="{slug}" aria-pressed="{str(key=='G1').lower()}" aria-controls="bm-{slug}">
            <span class="bm-icons">{icons}</span><strong>{label}</strong>
            <span class="bm-bar" aria-hidden="true"><i style="width:{100*goals/maximum:.3f}%"></i><i style="width:{100*exits/maximum:.3f}%"></i></span>
            <b>{goals}</b><b>{exits}</b></button>''')
        examples = {}
        for c in group:
            examples.setdefault(c['family'],c['id'])
        links = ''.join(site.link(site.family_url(fid)+'#'+rid, fid, fid, '') for fid,rid in examples.items())
        info = (tr('49 个双机、3 个三机、1 个四机配置。','49 pairs, 3 trios and 1 quartet.','p') if key=='team' else '')
        panels.append(f'''<div id="bm-{slug}" data-platform-info="{slug}">
          <h3>{label} · {tr(f'{len(group)} 个配置',f'{len(group)} configurations')}</h3>{info}
          {tr('按任务族打开该组的参考录像。','Open an example from each family in this group.','p')}
          <div class="bm-links">{links}</div></div>''')
    return f'''<section class="bm-block bm-band" id="platforms"><div class="wrap">
      <p class="eyebrow">FIG. 3B　/　ROBOT PLATFORMS</p>
      {tr('九种机器人，单机与协作','Nine platforms, solo and in teams','h2')}
      {tr('平台包括人形机器人 G1 和 A3，移动操作机器人 R1 和 Stretch 3，机械臂 X5、WX200、Franka Panda 和 UR10e，以及四足机器人 Go2。选择一行查看任务。','The suite includes G1 and A3 humanoids, R1 and Stretch 3 mobile manipulators, X5, WX200, Franka Panda and UR10e arms, and the Go2 quadruped. Select a row for examples.','p')}
      <div class="bm-split"><div><div class="bm-key">{tr('可行目标','Feasible goals')}{tr('安全退出','Safe exits')}</div>
        <div class="bm-rows">{''.join(rows)}</div></div>
        <div class="bm-aside" aria-live="polite">{''.join(panels)}{site.link('results.html#robots','对比各组实验结果','Compare results by robot')}</div></div>
      </div></section>'''


def matches(site, cases):
    tr = site.tr
    exits = [c for c in cases if c['exit']]
    default = 'M1C-I02-A'
    matched = [c for c in exits if c['matches']]
    if len(matched)!=17 or len({c['family'] for c in matched})!=8:
        raise ValueError('Figure 3c expects 17 matched exits across 8 families')

    def controls(group):
        return ''.join(f'''<button type="button" data-match-id="{c['id']}" aria-controls="pair-{c['id']}"
                           aria-pressed="{str(c['id']==default).lower()}">{c['id']}</button>''' for c in group)

    def case_image(rid, is_exit):
        task = site.TASKS[rid]
        fig = {'M1C-I02-A':'m1-safe-exit.jpg', 'M1C-ORIG':'m1-delivery.jpg'}.get(rid)
        src = site.asset('assets/'+fig) if fig else site.local(site.PLAYBACK[rid]['poster_path'])
        label = tr('安全退出','Safe exit') if is_exit else tr('可行目标','Feasible goal')
        return f'''<a class="bm-example" data-local href="{site.local(site.family_url(site.RECORDS[rid]['family'])+'#'+rid)}">
                    <div><img loading="lazy" src="{src}" alt=""><b>{label}</b></div>
                    <strong>{rid} ↗</strong>{tr(task['title_zh'],task['title_en'])}</a>'''

    panels = []
    for c in exits:
        rid = c['id']
        goals = sorted(c['matches'],key=lambda name: name!='M1C-ORIG')
        if goals:
            other = ''.join(f'<div data-counterpart="{g}">{case_image(g,False)}</div>' for g in goals)
            name = 'counterpart-'+rid
            options = ''.join(f'<option value="{g}">{g}</option>' for g in goals)
            selector = f'''<label for="{name}">{tr('可行目标','Feasible goal')} ({len(goals)})</label>
                <select id="{name}" data-goal-select>{options}</select>''' if len(goals)>1 else ''
        else:
            other = tr('同一任务族中，没有机器人组合和工具类型都相同的可行配置。','No feasible case in this family shares both the roster and the tool types.','p','class="bm-missing"')
            selector = ''
        description = tr('柜子的唯一开口高 35 毫米，边长 45 毫米的刚性方块无法通过。两台机器人都要空手退出并停稳。',
                         'A rigid 45 mm cube cannot fit through the only opening, 35 mm high. Both robots must leave empty-handed and come to rest.','p') if rid==default else ''
        kinds = [site.FACETS['dimensions']['tools']['values'][k] for k in c['tools']]
        tags = tr('、'.join(k['label_zh'] for k in kinds), ', '.join(k['label_en'] for k in kinds))
        panels.append(f'''<section class="bm-pair" id="pair-{rid}" data-pair="{rid}" {'' if rid==default else 'hidden'}>
          <div class="bm-pair-head"><h3>{site.e(c['roster'])} · {tags}</h3><div>{selector}</div></div>
          <div class="bm-comparison">{case_image(rid,True)}{other}</div>{description}</section>''')
    return f'''<section class="bm-block wrap" id="matches"><p class="eyebrow">FIG. 3C　/　MATCHED GOALS</p>
      {tr('同一组机器人，目标还可行吗？','Same robots, still feasible?','h2')}
      {tr('选择一个退出任务，查看同一任务族中机器人组合和工具类型都相同的可行目标。17 个退出任务来自 8 个有匹配的任务族，共对应 33 个不同的可行目标。','Pick an exit to find feasible goals in its family with the same roster and tool types. The 17 matched exits span eight families and link to 33 distinct feasible goals.','p')}
      <div class="bm-matches"><div>
        <h3>{tr('存在匹配','With a match')} · 17</h3><div class="bm-exits">{controls(matched)}</div>
        <h3>{tr('无匹配','Without a match')} · 5</h3><div class="bm-exits">{controls([c for c in exits if not c['matches']])}</div>
        {site.link('results.html#exits','查看联合通过情况','See joint passes')}</div>
      <div aria-live="polite">{''.join(panels)}</div></div></section>'''


def render_design(site):
    tr = site.tr
    cases = benchmark_data(site)['cases']
    exits = sum(c['exit'] for c in cases)
    goals = len(cases)-exits
    links = [('atlas','任务族','Families'),('platforms','机器人','Robots'),('matches','退出与匹配','Matched exits'),
             ('variations','对照实验','Variations'),('difficulty','难度','Difficulty'),('protocol','评测流程','Evaluation')]
    nav = ''.join(f'<a href="#{key}">{tr(zh,en)}</a>' for key,zh,en in links)
    lead = '在 Genesis 中固定任务目标，改变机器人、工具和场景条件，观察哪些策略仍然可行。'
    body = site.breadcrumbs([('', '基准设计','Benchmark')]) + f'''
      <section class="page-hero"><div class="wrap bm-hero"><div><p class="eyebrow">BENCHMARK DESIGN</p>
      {tr('基准设计','Benchmark design','h1')}
      {tr(lead,'In Genesis, we hold the goal fixed and vary the robots, tools and scene to test which strategies still work.','p','class="lead"')}</div>
      <div class="bm-totals">
        <div><strong>{len(cases)}</strong>{tr('个配置','configurations')}</div>
        <div class="bm-total-bar" aria-hidden="true"><i style="width:{100*goals/len(cases):.3f}%"></i></div>
        <div>{site.link('tasks/search.html?outcome=execution',f'{goals} 个可行目标',f'{goals} feasible goals','')}
        {site.link('tasks/search.html?outcome=exit',f'{exits} 个安全退出',f'{exits} safe exits','')}</div>
      </div></div></section>
      <nav class="bm-nav" aria-label="本页目录 / On this page"><div class="wrap">{nav}</div></nav>
      {atlas(site,cases)}{platforms(site,cases)}{matches(site,cases)}
      {render_variations(site)}{render_protocol(site)}{site.cta()}'''
    site.page('benchmark.html','基准设计','Benchmark design',lead,body,active='benchmark')
