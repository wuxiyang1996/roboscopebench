"""Interactive rendering of the paper's Fig. 2, using the published gallery as the census."""
from math import cos, sin, pi
from benchmark_data import benchmark_data

COLORS = ('#16786d', '#4472a3', '#985886', '#b35a37', '#7466ac', '#9d7626')
STAGES = [
    ('stool', '167.6', '搬凳子', 'Move stool', '把凳子搬到货架前', 'Bring the stool to the shelf', 557, 380, 365, 240),
    ('grasp', '830.8', '登高取箱', 'Reach up', '站上凳子，抓住红箱', 'Stand on the stool to reach the box', 740, 275, 420, 185),
    ('lower', '855.4', '低处暂放', 'Set down', '把箱子暂放在下层', 'Set the box on a lower shelf', 738, 333, 400, 230),
    ('deliver', '1009.0', '送达目标', 'Deliver', '下凳后再取箱，送到绿区', 'Step down and deliver the box', 198, 498, 460, 324),
]


def stage_view(site):
    tr = site.tr
    slides, buttons = [], []
    for i, (key, time, zh, en, label, title, x, y, tx, ty) in enumerate(STAGES, 1):
        active = i == 2
        edge = tx - 65 if x > tx else tx + 65
        slides.append(f'''<div class="scene" data-scene="{key}" {'' if active else 'hidden'}>
          <img src="{site.asset('assets/h1-'+key+'.webp')}" width="1440" height="936" alt="" {'fetchpriority="high"' if active else 'loading="lazy"'}>
          <svg viewBox="0 0 1000 650" aria-hidden="true"><path d="M{x} {y} L{edge} {ty} H{tx}"/><circle cx="{x}" cy="{y}" r="8"/></svg>
          <span class="scene-label" style="top:{ty / 6.5:.2f}%;left:{tx / 10}%">{tr(label,title)}</span>
          <span class="scene-time">{tr('仿真时间','Sim time')} · {time} s</span></div>''')
        buttons.append(f'''<button type="button" data-step="{key}" aria-pressed="{str(active).lower()}" aria-controls="stage-frames">
          <b>0{i}</b>{tr(zh,en)}</button>''')
    return f'''<figure class="stage-view" id="walkthrough">
      <div class="scene-frame" id="stage-frames" aria-live="polite">
        {''.join(slides)}
        <span class="scene-id">FIG. 2 &nbsp; / &nbsp; G1 · H1S-01</span>
        {site.link(site.family_url('H1')+'#H1S-01','▶ 完整录像','▶ Full replay','scene-play')}
      </div>
      <figcaption class="scene-controls">{''.join(buttons)}</figcaption>
    </figure>'''


def point(r, a):
    return f'{300+r*sin(a):.3f},{300-r*cos(a):.3f}'


def sector(ri, ro, left, right):
    flag = int(right-left > pi)
    return (f'M{point(ro,left)} A{ro},{ro} 0 {flag},1 {point(ro,right)} '
            f'L{point(ri,right)} A{ri},{ri} 0 {flag},0 {point(ri,left)} Z')


def wheel(site):
    tr, e = site.tr, site.e
    total = sum(site.COUNTS.values())
    rings, legend, shortcuts = [], [], []
    start = 0
    for index, category in enumerate(site.CONFIG['categories']):
        cid, color = category['id'], COLORS[index]
        zh, en = category['title_zh'], category['title_en']
        group = [f for f in category['families'] if site.COUNTS[f]]
        n = sum(site.COUNTS[f] for f in group)
        end = start + 2*pi*n/total
        angle = (start+end)/2
        xy = point(172,angle).split(',')
        rings.append(f'''<a href="#{cid}" data-wheel="{cid}" data-count="{n}" data-name-zh="{e(zh)}" data-name-en="{e(en)}" aria-label="{e(zh)} / {e(en)}">
          <path d="{sector(130,212,start,end)}" fill="{color}"/>
          <text x="{xy[0]}" y="{xy[1]}" fill="white">{n}</text></a>''')
        left = start
        for j, fid in enumerate(group):
            family = site.FAMILIES[fid]
            count = site.COUNTS[fid]
            right = left + 2*pi*count/total
            a = (right+left)/2
            x,y = point(251,a).split(',')
            deg = a*180/pi-90 if a<=pi else a*180/pi-270
            size = 12 if count == 2 else 16
            guide = ''
            if count == 1:
                # Two neighboring single-record slices are too narrow for inline labels.
                direction = 1 if a < pi else -1
                first = j+1 < len(group) and site.COUNTS[group[j+1]] == 1
                x, y, deg = 300 + 322*direction, float(y) + direction*(-11 if first else 11), 0
                guide = f'<line x1="{point(289,a).split(",")[0]}" y1="{point(289,a).split(",")[1]}" x2="{x-16*direction}" y2="{y}" stroke="{color}"/><rect x="{x-18}" y="{y-13}" width="36" height="26" fill="transparent"/>'
            rings.append(f'''<a href="{site.local(site.family_url(fid))}" data-local data-sector="{fid}" data-group="{cid}" data-count="{count}"
              data-name-zh="{e(family['title_zh'])}" data-name-en="{e(family['title_en'])}" aria-label="{fid} · {e(family['title_zh'])} / {e(family['title_en'])}">
              <path d="{sector(212,292,left,right)}" fill="{color}" fill-opacity=".21"/>{guide}
              <text transform="translate({x} {y}) rotate({deg:.2f})" fill="{color}" style="font-size:{size}px">{fid}</text></a>''')
            left = right
        links = ''.join(site.link(site.family_url(fid),fid,fid,'') for fid in group)
        shortcuts.append(f'<div data-wheel-links="{cid}" hidden>{links}</div>')
        legend.append(f'''<a href="#{cid}" data-wheel="{cid}" style="--swatch:{color}" data-count="{n}" data-name-zh="{e(zh)}" data-name-en="{e(en)}">
          {tr(zh,en)}<small>{tr(f'{len(group)} 个任务族',f'{len(group)} families' if len(group)>1 else '1 family')}</small><strong>{n}</strong></a>''')
        start = end
    return f'''<div class="scope-wheel" id="atlas-wheel">
      <div class="wheel-plot"><svg viewBox="0 0 600 600" aria-label="任务分布 / Distribution of tasks">{''.join(rings)}</svg>
        <div class="wheel-info"><strong id="wheel-count">{total}</strong>
          {tr('个任务配置','configurations','span','id="wheel-title"')}
          {tr('6 类 · 29 个任务族','6 categories · 29 families','small','id="wheel-detail"')}</div>
      </div>
      <div class="wheel-copy"><p class="eyebrow">FIG. 2 &nbsp; / &nbsp; TASK DISTRIBUTION</p>
        {tr('六类任务，29 个任务族','Six categories, 29 families','h2')}
        {tr('扇区大小表示任务配置数。选择内环或列表筛选下方图集，选择外环直接打开任务族。','Sector size shows the number of configurations. Select a category to filter the gallery below, or open a family from the outer ring.','p')}
        <div class="wheel-legend">{''.join(legend)}</div>
        {''.join(shortcuts)}
        <div class="wheel-keys"><button type="button" data-wheel="all">{tr('显示全部','Show all')}</button>
        <a class="text-link" href="#categories">{tr('浏览所选任务','Browse selection')}</a></div>
      </div></div>'''


def overview(site):
    tr, link = site.tr, site.link
    paper = benchmark_data(site)
    model = paper['models'].index('Astra 6.3')
    count = sum(case['passed'][model] for case in paper['cases'])
    total = len(paper['cases'])
    rate = f'{count / total:.2%}'
    facts = [('246','任务配置','Configurations','benchmark.html#atlas'),('29','任务族','Task families','#atlas-wheel'),
             ('9','机器人平台','Robot platforms','benchmark.html#platforms'),('224','可行目标','Feasible goals','results.html#robots'),
             ('22','安全退出任务','Safe exits','benchmark.html#matches')]
    stats = ''.join(f'<a data-local href="{site.local(url)}"><strong>{value}</strong>{tr(zh,en)}</a>' for value,zh,en,url in facts)
    questions = [
        ('hook','H1S-11.B','工具选择','Tool use','够不到箱子时，Stretch 3 能用钩杆把它拉近吗？','Can Stretch 3 use a hook to pull the box within reach?'),
        ('ramp','H1S-10.C','机器人能力','Robot capabilities','换成轮式 R1，怎样利用斜坡和平台够到高处？','How can a wheeled R1 use a ramp and platform to reach a high shelf?'),
        ('exit','H1S-06','可行性判断','Feasibility','只剩 2.95 厘米的间隙时，G1 知道该退出吗？','With only 2.95 cm of clearance, can G1 tell when to walk away?'),
    ]
    cards = ''.join(f'''<article class="rq-preview">
        <a class="rq-photo" data-local href="{site.local(site.family_url('H1')+'#'+rid)}"><img src="{site.asset('assets/h1-'+key+'.webp')}" alt="" loading="lazy" width="1440" height="936"><small>▶ {rid} · {tr('录像','Replay')}</small></a>
        <a data-local href="{site.local(f'research.html#rq{i}')}"><h3><b>RQ{i}</b>{tr(zh,en)}</h3>{tr(body,text,'p')}</a></article>''' for i,(key,rid,zh,en,body,text) in enumerate(questions,1))
    body = f'''<div class="opening-band"><section class="wrap opening"><div>
        <p class="eyebrow">{tr('具身推理与工具使用','Embodied reasoning')}</p>
        <h1 lang="en">{site.e(site.NAME)} <span>{site.e(site.CONFIG['paper_subtitle'])}</span></h1>
        {tr(site.CONFIG['intro_zh'],site.CONFIG['intro_en'],'p','class="lead"')}
        <div class="hero-actions">{link('benchmark.html','探索基准设计','Explore the benchmark','button')}{link('results.html','查看实验结果','View results','button secondary')}</div>
        <a class="opening-result" data-local href="{site.local('results.html#scores')}">
          <b>Astra 6.3</b> {tr(f'通过 {count}/{total} 项配置（{rate}）',f'Passed {count}/{total} configurations ({rate})')}
          <span aria-hidden="true">→</span></a>
      </div>{stage_view(site)}</section></div>
      <div class="wrap fact-row">{stats}</div>
      <section class="wrap questions-preview"><div class="section-head"><div><p class="eyebrow">RESEARCH QUESTIONS</p>
      {tr('同一个取箱目标，三种判断','One goal, three decisions','h2')}</div>
      {link('research.html','在跨沟任务中试做判断','Try the gap-crossing scenarios')}</div>
      <div class="rq-previews">{cards}</div></section>
      <section class="wheel-band"><div class="wrap">{wheel(site)}</div></section>
      <section class="section" id="categories"><div class="wrap"><div class="section-head"><div><p class="eyebrow">REFERENCE RUNS</p>
        {tr('参考演示','Reference runs','h2')}</div>{link('tasks/','完整任务图集','Full task gallery')}</div>
        {site.family_gallery(featured=True)}{site.gallery_note()}</div></section>{site.cta()}'''
    site.page('index.html',site.PAPER_TITLE,site.PAPER_TITLE,site.CONFIG['intro_zh'],body,
              active='home',image=site.BASE+'assets/h1-grasp.webp')
