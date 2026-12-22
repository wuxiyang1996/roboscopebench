"""Build the research site, galleries and explicit historical redirects.

Uses only the Python standard library. Editorial content is separate from the
immutable recording manifest; a normal build refuses incomplete task copy.
"""
from pathlib import Path
from html import escape
from urllib.parse import urlsplit
from collections import Counter
from itertools import groupby
import argparse
import hashlib
import json
import shutil
import subprocess
import re
import sys
from workspace_leaderboard_page import export_astra_results
from four_model_results_page import export_model_totals, export_four_model_rewards
from benchmark_page import render_benchmark
from benchmark import render_design
from overview import overview
from research_page import render_research
from playback_media import materialize_media

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'site'
OUT = ROOT / 'dist'
CONFIG = json.loads((SOURCE / 'content/site.json').read_text(encoding='utf-8'))
NAME = CONFIG['name']
PAPER_TITLE = NAME + ': ' + CONFIG['paper_subtitle']
CATALOG = json.loads((ROOT / 'data/video-gallery.json').read_text(encoding='utf-8'))
RECORDS = {r['record_id']: r for r in CATALOG['records']}
PREFIX = CONFIG['base_path']
BASE = CONFIG['base_url']
FAMILIES = {}
TASKS = {}
PAGES = {}
FACETS = {}
PLAYBACK = {}
DIMENSIONS = ('embodiment', 'tools', 'task', 'difficulty')
ACTIVE = []
COUNTS = Counter(r['family'] for r in RECORDS.values())
BY_CATEGORY = {f: c for c in CONFIG['categories'] for f in c['families']}

def e(value): return escape(str(value), quote=True)
def tr(zh, en, tag='span', extra=''):
    return f'<{tag} data-zh="{e(zh)}" data-en="{e(en)}" {extra}>{escape(zh)}</{tag}>'
def local(path): return PREFIX + path.lstrip('/')
def asset(path):
    digest=hashlib.sha256((SOURCE/path).read_bytes().replace(b'\r\n',b'\n')).hexdigest()[:12]
    return local(path)+'?v='+digest
def link(path, zh, en, cls='text-link'):
    return f'<a class="{cls}" data-local href="{e(local(path))}">{tr(zh,en)}</a>'
def external(url, zh, en, cls='text-link'):
    return f'<a class="{cls}" href="{e(url)}">{tr(zh,en)}</a>'
def family_url(fid): return 'tasks/families/' + fid + '.html'
def category_url(cid): return 'tasks/categories/' + cid + '.html'

def write(path, content):
    target = OUT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding='utf-8')

def header(active):
    nav = [('research.html','研究问题','Research','research'),('benchmark.html','基准设计','Benchmark','benchmark'),('tasks/','任务图集','Tasks','tasks'),('results.html','实验结果','Results','results'),('guide.html','使用与下载','Get started','guide')]
    items = ''.join(f'<a data-local href="{local(path)}"'+(' aria-current="page"' if key==active else '')+'>'+tr(zh,en)+'</a>' for path,zh,en,key in nav)
    return f'''<a class="skip-link" href="#main">{tr('跳到正文','Skip to content')}</a>
    <header class="site-nav"><div class="wrap nav-inner"><a class="brand" data-local href="{PREFIX}"><img alt="" width="46" height="46" src="{asset('assets/scope.svg')}">{e(NAME)}</a>
    <nav id="main-nav" class="main-nav" aria-label="主导航 / Main navigation">{items}<a href="https://github.com/wuxiyang1996/robo-si-results">GitHub ↗</a></nav>
    <button class="language-toggle" id="language-toggle" type="button" lang="en" aria-label="Switch to English">English</button>
    <button class="nav-menu" type="button" aria-label="菜单" data-label-zh="菜单" data-label-en="Menu" aria-controls="main-nav" aria-expanded="false" hidden><svg width="22" height="22" aria-hidden="true" viewBox="0 0 24 24"><path d="M3 6h18M3 12h18M3 18h18" fill="none" stroke="currentColor" stroke-width="1.8"/></svg></button></div></header>'''

def footer():
    return f'''<footer class="footer"><div class="wrap">
      <div class="footer-inner">
        <div><a class="footer-brand" data-local href="{PREFIX}"><img alt="" width="38" height="38" src="{asset('assets/scope.svg')}">{e(NAME)}</a>
        <p class="footer-subtitle" lang="en">{e(CONFIG['paper_subtitle'])}</p></div>
        <nav aria-label="研究 / Research" class="footer-links">
          {link('research.html','研究问题','Research questions','')}
          {link('benchmark.html','基准设计','Benchmark design','')}
          {link('results.html','实验结果','Results','')}
        </nav>
        <nav aria-label="资源 / Resources" class="footer-links">
          {link('tasks/','任务图集','Task gallery','')}
          {link('tasks/search.html','查找配置','Search tasks','')}
          {link('guide.html','使用与下载','Get started','')}
        </nav>
        <a href="#main" class="to-start" data-top>{tr('回到顶部','Back to top')} ↑</a>
      </div>
      <div class="footer-base"><span>{tr('246 个配置 · 29 个任务族 · 9 种机器人','246 configurations · 29 families · 9 platforms')}</span>
        <a href="https://github.com/wuxiyang1996/robo-si-results">GitHub ↗</a></div>
    </div></footer>'''

def page(path, title_zh, title_en, description, body, active='tasks', image=None, keywords=None):
    if NAME not in title_zh:
        title_zh += ' · ' + NAME
    if NAME not in title_en:
        title_en += ' · ' + NAME
    modules = {'index.html': ['overview'], 'benchmark.html': ['benchmark', 'variations'],
               'research.html': ['questions']}.get(path, [])
    layouts = ['gallery'] if active in ('home','tasks') or path=='404.html' else ['guide'] if active=='guide' else []
    styles = ''.join(f'<link rel="stylesheet" href="{asset("assets/" + name + ".css")}">' for name in ['design', *layouts, *modules])
    scripts = ''.join(f'<script defer src="{asset("assets/" + name + ".js")}"></script>' for name in ['site', *modules])
    canonical = BASE + ('' if path == 'index.html' else path.replace('/index.html','/'))
    poster = image or RECORDS[CONFIG['categories'][0]['demo']]['poster_url']
    for rid,record in RECORDS.items():
        if record['poster_url']==poster:
            poster=BASE+PLAYBACK[rid]['poster_path']
            break
    words = [NAME] + CONFIG['keywords_zh'] + CONFIG['keywords_en'] + (keywords or [])
    indexing='<meta name="robots" content="noindex,follow">' if path in ('404.html','tasks/search.html') else ''
    text = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title data-zh="{e(title_zh)}" data-en="{e(title_en)}">{escape(title_zh)}</title><meta name="description" content="{e(description)}"><meta name="keywords" content="{e(', '.join(dict.fromkeys(words)))}">
    <meta name="theme-color" content="#fafaf8"><link rel="canonical" href="{canonical}"><meta property="og:type" content="website"><meta property="og:site_name" content="{e(NAME)}"><meta property="og:title" content="{e(title_zh)}"><meta property="og:description" content="{e(description)}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{e(poster)}"><meta name="twitter:card" content="summary_large_image">
    {indexing}<link rel="stylesheet" href="{asset('assets/site.css')}"><link rel="icon" type="image/svg+xml" sizes="any" href="{asset('assets/scope.svg')}"><link rel="apple-touch-icon" href="{asset('assets/roboscopebench.png')}">{styles}{scripts}</head><body data-page="{active}">
    {header(active)}<main id="main">{body}</main>{footer()}</body></html>'''
    write(path, text)
    ACTIVE.append(path)

def breadcrumbs(parts):
    items = [link('', '首页','Home','')]
    for path,zh,en in parts:
        items.append('<span aria-hidden="true">/</span>' + (link(path,zh,en,'') if path else tr(zh,en)))
    return '<nav class="wrap breadcrumbs" aria-label="当前位置 / Breadcrumb">'+''.join(items)+'</nav>'

def player(record_id):
    r = RECORDS[record_id]
    media = PLAYBACK[record_id]
    video_url = local(media['video_path'])
    poster_url = local(media['poster_path'])
    task = TASKS.get(record_id, r)
    zh,en = task['title_zh'],task['title_en']
    quality = f'{media["height"]}p · '
    return f'''<figure class="player" data-record="{e(record_id)}" data-state="poster"><video controls playsinline webkit-playsinline preload="none" tabindex="-1" data-video-src="{e(video_url)}" data-video-poster="{e(poster_url)}" aria-label="{e(zh)}" data-label-zh="{e(zh)}" data-label-en="{e(en)}"></video>
    <button class="video-start" data-play-video type="button" aria-label="播放：{e(zh)}" data-label-zh="播放：{e(zh)}" data-label-en="Play: {e(en)}"><img class="poster" src="{e(poster_url)}" alt="{e(zh)}" loading="lazy" decoding="async" width="{media.get('width',960)}" height="{media.get('height',540)}"><span class="play-icon" aria-hidden="true"><svg viewBox="0 0 20 20"><path fill="currentColor" d="M4 2L18 10 4 18Z"/></svg></span></button><span class="speed">{quality}8×</span>
    <button type="button" data-fullscreen-video aria-label="全屏观看" data-label-zh="全屏观看" data-label-en="View fullscreen"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M8 3H3v5M16 3h5v5M3 16v5h5M21 16v5h-5" fill="none" stroke="currentColor" stroke-width="2"/></svg></button>
    <p class="video-status" hidden role="status"><span data-video-error-message>{tr('视频暂时无法加载，请重试。','The video could not load. Please retry.')}</span> <button type="button" data-retry-video>{tr('重试播放','Retry playback')}</button></p>
    <noscript><p class="video-status"><a href="{e(video_url)}">{tr('播放视频','Play video')}</a></p></noscript></figure>'''

def robots(values):
    return '<div class="robots">'+''.join('<span>'+e(x)+'</span>' for x in values)+'</div>'

def facet_values(records, dimension):
    return list(dict.fromkeys(v for r in records for v in FACETS['records'][r['record_id']][dimension]))

def facet_controls(records, family=False):
    fields=[]
    for dimension in DIMENSIONS:
        spec=FACETS['dimensions'][dimension]
        present=facet_values(records,dimension)
        values=list(spec['values']) if dimension=='difficulty' else present
        counts=Counter(v for r in records for v in FACETS['records'][r['record_id']][dimension])
        options='<option value="" data-zh="全部" data-en="All">全部</option>'
        for value in values:
            item=spec['values'][value]; n=counts[value]
            options+=f'<option value="{e(value)}" data-zh="{e(item["label_zh"])} ({n})" data-en="{e(item["label_en"])} ({n})">{e(item["label_zh"])} ({n})</option>'
        control_id=('family-' if family else '')+dimension+'-filter'
        attr=f'data-facet-filter="{dimension}"' if family else ''
        fields.append(f'<div class="facet-field"><label for="{control_id}">'+tr(spec['label_zh'],spec['label_en'])+f'</label><select id="{control_id}" {attr}>{options}</select></div>')
    return '<div class="facet-controls">'+''.join(fields)+'</div>'

def facet_guide():
    scheme = FACETS['difficulty_scheme']
    items = []
    for value in scheme['levels'].values():
        items.append(tr(value['label_zh'] + '。' + value['criteria_zh'],
                        value['label_en'] + '. ' + value['criteria_en'], 'li'))
    return ('<details class="facet-guide"><summary>' + tr('标签说明', 'About the tags') + '</summary>'
            + tr('工具标签包括场景中的候选工具。同一任务可以有多个难度标签，选择任一等级都能找到含该等级的任务。',
                 'Tool tags include the tools available in the scene. A task can have several difficulty tags and appears under each matching level.', 'p')
            + '<ul>' + ''.join(items) + '</ul>'
            + tr(scheme['decision_rule_zh'], scheme['decision_rule_en'], 'p') + '</details>')

def facet_summary(records):
    rows=[]
    for dimension in DIMENSIONS:
        spec=FACETS['dimensions'][dimension];present=set(facet_values(records,dimension))
        values=[value for value in spec['values'] if value in present]
        chips=[]
        for value in values:
            item=spec['values'][value]
            chips.append(f'<span class="family-facet-tag" data-facet-value="{e(value)}">'+tr(item['label_zh'],item['label_en'])+'</span>')
        rows.append(f'<div class="family-facet-row" data-facet-dimension="{dimension}">'+tr(spec['label_zh'],spec['label_en'],'dt','class="facet-caption"')+'<dd class="family-facet-values">'+''.join(chips)+'</dd></div>')
    return '<dl class="family-facet-summary">'+''.join(rows)+'</dl>'

def task_facet_tags(rid, single=False):
    record=FACETS['records'][rid];rows=[]
    for dimension in DIMENSIONS:
        spec=FACETS['dimensions'][dimension];chips=[]
        for value in record[dimension]:
            item=spec['values'][value]
            chip = f'<button type="button" class="facet-chip" data-set-facet="{dimension}" data-facet-value="{e(value)}">'+tr(item['label_zh'],item['label_en'])+'</button>'
            if single:
                chip = link('tasks/search.html?'+dimension+'='+value,item['label_zh'],item['label_en'],'facet-chip')
            if dimension == 'difficulty' and chips:
                chip = '<span class="additional-level"><span aria-hidden="true">+</span>' + chip + '</span>'
            chips.append(chip)
        anchor = f' id="capabilities-{e(rid)}"' if dimension == 'difficulty' else ''
        rows.append(f'<div class="facet-row" data-facet-dimension="{dimension}"{anchor}>'+tr(spec['label_zh'],spec['label_en'],'dt')+'<dd>'+''.join(chips)+'</dd></div>')
    notes=[]
    if record.get('difficulty_basis')=='editorial-assessment':
        notes.append(tr(record['difficulty_note_zh'],record['difficulty_note_en'],'p','class="difficulty-rationale"'))
    source=record.get('source_scene_layer')
    if source:
        level={'layer-1':'L1','layer-2':'L2','layer-3':'L3'}[source['value']]
        notes.append(tr('原始工具场景层：'+level,'Original tool-scene layer: '+level,'p','class="source-scene-layer"'))
    explanation='<div class="task-difficulty-note">'+''.join(notes)+'</div>' if notes else ''
    return '<dl class="task-facets">'+''.join(rows)+'</dl>'+explanation

def gallery_note():
    return '<p class="gallery-note">'+tr('视频以 8 倍速展示物理仿真中的参考执行。','Videos show reference executions in physics simulation at 8× speed.')+'</p>'

def cta():
    return f'''<section class="bottom-cta"><div class="wrap cta-inner"><div>
        {tr('在本地运行任务','Run the benchmark locally','h2')}
        {tr('查看环境要求、下载权限和首次运行步骤。','Check system requirements, access and setup instructions.','p')}
        </div><div class="hero-actions">
        {link('guide.html','打开使用指南','Read the guide','button')}
        {link('tasks/search.html','查找任务','Find a task')}</div></div></section>'''

def home():
    overview(sys.modules[__name__])

def family_card(fid):
    f=FAMILIES[fid]
    rid=CATALOG['family_representatives'].get(fid)
    if not rid or rid not in RECORDS: return ''
    c=BY_CATEGORY[fid]
    records=[record for record in RECORDS.values() if record['family']==fid]
    tags=facet_summary(records)
    featured=' data-featured' if RECORDS[c['demo']]['family']==fid else ''
    title=tr(f['title_zh'],f['title_en'])
    url=local(family_url(fid))
    n=len(records)
    return f'''<article class="family-tile" data-family-card="{fid}" data-family-category="{c['id']}" data-preview-record="{e(rid)}"{featured}>
      {player(rid)}
      <div class="family-tile-body">
        <div class="family-tile-meta"><span class="family-code">{fid}</span>{link(category_url(c['id']),c['title_zh'],c['title_en'],'family-kind')}</div>
        <h3><a data-family-link data-local href="{url}">{title}</a></h3>
        <details class="family-tags"><summary>{tr('机器人、工具与难度','Robots, tools & difficulty')}</summary>{tags}</details>
        <div class="family-tile-bottom"><span class="family-preview-label">▶ {e(rid)}</span>
          <a data-family-link data-local class="text-link" href="{url}">{tr(f'查看 {n} 个配置',f'View {n} configurations' if n>1 else 'View configuration')}</a>
        </div>
      </div></article>'''

def family_gallery(featured=False):
    buttons=[];captions=[]
    recorded=[fid for c in CONFIG['categories'] for fid in c['families'] if COUNTS[fid]]
    for key,zh,en,n in [('all','全部','All',len(recorded))]+[
        (c['id'],c['title_zh'],c['title_en'],sum(COUNTS[f]>0 for f in c['families'])) for c in CONFIG['categories']]:
        anchor = f' id="{key}"' if key!='all' else ''
        buttons.append(f'<button class="gallery-tag" type="button"{anchor} data-family-filter="{key}" aria-pressed="{str(key=="all").lower()}" aria-controls="family-grid">{tr(zh,en)}<span class="tag-count" aria-hidden="true">{n}</span></button>')
    for c in CONFIG['categories']:
        captions.append(f'<p data-category-caption="{c["id"]}" hidden>'+link(category_url(c['id']),c['title_zh'],c['title_en'])+'</p>')
    records=list(RECORDS.values())
    data=json.dumps([{'family':r['family'],**{d:FACETS['records'][r['record_id']][d] for d in DIMENSIONS}} for r in records],ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    count=tr('29 个任务族 · 246 个配置','29 families · 246 configurations')
    more = f'''<div class="gallery-more" data-gallery-more hidden><button type="button" class="button secondary" aria-controls="family-grid">
        {tr('展开全部 29 个任务族','Show all 29 families')}</button></div>''' if featured else ''
    return f'''<div class="family-browser" data-family-gallery data-default-category="all">
      <div class="gallery-tools">
        <div class="gallery-tags" role="group" aria-label="任务类别 / Task categories">{''.join(buttons)}</div>
        <div class="facet-toolbar">{facet_controls(records,True)}<button type="button" class="reset-filter" data-reset-facets>{tr('重置筛选','Reset filters')}</button></div>
      </div>
      <div class="gallery-context"><div>{facet_guide()}{''.join(captions)}</div>
        <span class="family-result-count" data-family-count role="status" aria-live="polite">{count}</span>
      </div>
      <div class="family-grid" id="family-grid">{''.join(family_card(f) for f in recorded)}</div>{more}
      <div class="empty-results" data-family-empty hidden>{tr('没有匹配的任务，请重置筛选后重试。','No matches. Reset the filters to see all tasks.')}</div>
      <script type="application/json" data-facet-records>{data}</script></div>'''

def task_card(r,single=False):
    rid=r['record_id']; t=TASKS[rid]
    is_exit=r.get('accepted_exit') or 'safe-exit' in FACETS['records'][rid]['task']
    all_text=' '.join([rid,*r.get('public_case_ids',[]),t['title_zh'],t['title_en'],t['description_zh'],t['description_en'],t.get('goal_zh',''),t.get('goal_en',''),*t.get('conditions_zh',[]),*t.get('conditions_en',[]),*t['robots'],*t['tags'],FAMILIES[r['family']]['title_zh'],r['family']])
    scope=('<div class="task-scope">'+tr('演示说明','About this demonstration','h3')+tr(t.get('scope_zh',''),t.get('scope_en',''),'p')+'</div>' if t.get('scope_zh') else '')
    goal=tr(t.get('goal_zh',t['description_zh']),t.get('goal_en',t['description_en']),'p')
    conditions='<ul>'+''.join(tr(zh,en,'li') for zh,en in zip(t.get('conditions_zh',[]),t.get('conditions_en',[])))+'</ul>'
    aliases=''.join(f'<span id="{e(alias)}"></span>' for alias in r.get('public_case_ids',[]) if alias!=rid)
    facets=FACETS['records'][rid]
    attributes=' '.join(f'data-{d}="{e("|".join(facets[d]))}"' for d in DIMENSIONS)
    all_text+=' '+' '.join(FACETS['dimensions'][d]['values'][v][lang] for d in DIMENSIONS for v in facets[d] for lang in ('label_zh','label_en'))
    family=r['family']
    path=family_url(family)+'#'+rid
    label = tr('可行目标','Feasible goal') if not is_exit else tr('安全退出','Safe exit')
    levels=' + '.join(x.upper() for x in facets['difficulty'])
    return f'''<article class="task-card" id="{e(rid)}" data-filter-card data-search="{e(all_text)}" {attributes} data-outcome="{'exit' if is_exit else 'execution'}">
      {aliases}{player(rid)}
      <div class="task-meta"><a data-local href="{local(path)}" class="task-card-id">{e(' · '.join(r.get('public_case_ids') or [rid]))}</a>
        <span class="goal-kind">{label}</span><span class="task-level">{levels}</span>
      </div>
      {tr(t['title_zh'],t['title_en'],'h2')}
      <div class="task-goal">{goal}</div>
      <details class="task-explainer"{' open' if single else ''}><summary>{tr('场景、约束与难度','Scene, constraints & difficulty')}</summary>
        <div class="task-brief"><div>{conditions}</div></div>{task_facet_tags(rid,single)}{scope}
      </details>
      <div class="task-foot">
        {link(family_url(family),f'任务族 {family}',f'Family {family}','task-family-link')}
        {link('results.html?case='+rid+'#explore','查看六套系统得分','Compare six scores')}
      </div></article>'''

def toolbar(records):
    return f'''<div class="toolbar task-toolbar" id="task-filters">
      <div class="search-field"><label for="task-search">{tr('查找任务','Search')}</label>
      <input id="task-search" type="search" placeholder="编号、机器人、工具或关键词" data-placeholder-zh="编号、机器人、工具或关键词" data-placeholder-en="ID, robot, tool or keyword"></div>
      <select id="outcome-filter" aria-label="目标类型 / Goal type"><option value="" data-zh="全部目标" data-en="All goal types">全部目标</option><option value="execution" data-zh="可行目标" data-en="Feasible goals">可行目标</option><option value="exit" data-zh="安全退出" data-en="Safe exits">安全退出</option></select>
      <button class="reset-filter" type="button" data-reset-filter>{tr('重置筛选','Reset filters')}</button>
      {facet_controls(records)}</div>
      <div class="gallery-context">{facet_guide()}<span class="filter-count" id="filter-count" role="status" aria-live="polite">{len(records)} / {len(records)}</span></div>'''

def tasks_grid(records):
    if len(records)==1:
        return '<div class="gallery single-config">'+task_card(records[0],single=True)+'</div>'
    return toolbar(records)+'<div class="gallery">'+''.join(task_card(r) for r in records)+'</div><div class="empty-results" id="empty-results" hidden>'+tr('没有匹配的任务，请缩短关键词或重置筛选。','No matching tasks. Try a shorter search or reset the filters.')+'</div>'

def task_nav(current, items):
    pos=items.index(current)
    links=[]
    for delta, arrow in ((-1,'←'),(1,'→')):
        fid=items[(pos+delta)%len(items)]
        label=tr(FAMILIES[fid]['title_zh'],FAMILIES[fid]['title_en'])
        links.append(f'<a data-local href="{local(family_url(fid))}"><span aria-hidden="true">{arrow}</span><div><small>{fid}</small>{label}</div></a>')
    return '<nav class="related-tasks" aria-label="相邻任务族 / Adjacent task families">'+''.join(links)+'</nav>'

def categories():
    for c in CONFIG['categories']:
        intro=breadcrumbs([('tasks/','任务图集','Tasks'),('',c['title_zh'],c['title_en'])])+f'<section class="page-hero"><div class="wrap"><p class="eyebrow">{c["number"]} / TASK CATEGORY</p>'+tr(c['title_zh'],c['title_en'],'h1')+tr(c['description_zh'],c['description_en'],'p','class="lead"')+'</div></section>'
        if len(c['families'])==1:
            fid=c['families'][0];f=FAMILIES[fid]
            content=tr(f['intro_zh'],f['intro_en'],'p','class="card-description"')+tasks_grid([r for r in RECORDS.values() if r['family']==fid])
        else:
            content='<div class="family-grid">'+''.join(family_card(f) for f in c['families'] if COUNTS[f])+'</div>'
        page(category_url(c['id']),c['title_zh'],c['title_en'],c['description_zh'],intro+'<section class="section" style="padding-top:0"><div class="wrap">'+content+gallery_note()+'</div></section>',image=RECORDS[c['demo']]['poster_url'],keywords=[f for f in c['families'] if COUNTS[f]])

def families():
    recorded=[fid for cat in CONFIG['categories'] for fid in cat['families'] if COUNTS[fid]]
    for fid in recorded:
        f=FAMILIES[fid];c=BY_CATEGORY[fid];records=[r for r in RECORDS.values() if r['family']==fid]
        n=len(records)
        body=breadcrumbs([('tasks/','任务图集','Tasks'),(category_url(c['id']),c['title_zh'],c['title_en']),('',fid,fid)])
        tasks=tr(f'{n} 个配置', f'{n} configurations' if n>1 else '1 configuration')
        body+=f'''<section class="page-hero"><div class="wrap"><p class="eyebrow">{e(fid)}　/　{tasks}</p>
          {tr(f['title_zh'],f['title_en'],'h1')}{tr(f['intro_zh'],f['intro_en'],'p','class="lead"')}{robots(f['robots'])}</div></section>
          <section class="section" style="padding-top:0"><div class="wrap">{tasks_grid(records)}{gallery_note()}{task_nav(fid,recorded)}</div></section>'''
        poster=RECORDS[CATALOG['family_representatives'][fid]]['poster_url']
        page(family_url(fid),f['title_zh'],f['title_en'],f['intro_zh'],body,image=poster,keywords=[fid,*f['robots'],*f['tags']])

def search_form():
    return f'''<form class="quick-find" action="{local("tasks/search.html")}" method="get">
      <label for="global-search">{tr('在全部配置中查找','Search all configurations')}</label>
      <div><input id="global-search" type="search" name="q" placeholder="例如 H1S-01、G1、钩杆" data-placeholder-zh="例如 H1S-01、G1、钩杆" data-placeholder-en="Try H1S-01, G1 or hook">
      <input type="hidden" name="lang" value="zh">
      <button class="button" type="submit">{tr('搜索','Search')}</button></div></form>'''

def directory():
    body=breadcrumbs([('','任务图集','Tasks')])+f'''<section class="page-hero"><div class="wrap directory-head">
        <div><p class="eyebrow">29 FAMILIES　/　246 CONFIGURATIONS</p>{tr('任务图集','Task gallery','h1')}
        {tr('每个任务族展示一段参考录像。打开任务族，比较不同配置的目标、约束和得分。','Play a reference run or open a family to compare goals, constraints and scores.','p','class="lead"')}</div>
        {search_form()}</div></section>
        <section class="section" style="padding-top:0"><div class="wrap">{family_gallery()}{gallery_note()}</div></section>'''
    page('tasks/index.html','任务图集','Task gallery','按任务类别、机器人、工具和难度浏览参考录像。',body)
    body=breadcrumbs([('tasks/','任务图集','Tasks'),('','查找任务','Search')])+f'''<section class="page-hero"><div class="wrap">
        <p class="eyebrow">246 CONFIGURATIONS</p>{tr('查找任务','Find a task','h1')}
      </div></section><section class="section search-page" style="padding-top:0"><div class="wrap">
        {tasks_grid(list(RECORDS.values()))}
        <div class="gallery-more" data-search-more hidden><button type="button" class="button secondary">{tr('显示更多任务','Show more tasks')}</button></div>
        {gallery_note()}</div></section>'''
    page('tasks/search.html','查找任务','Find a task','搜索全部 246 个配置，查看任务约束、演示与实验评分。',body)

def document_block(block):
    kind=block['type']
    if kind=='code':
        return '<div class="code-example"><div class="code-heading"><span>'+e(block.get('language',''))+'</span><button type="button" data-copy-code>'+tr('复制命令','Copy commands')+'</button></div><pre><code>'+escape(block['text'])+'</code></pre><span class="copy-status" role="status" aria-live="polite"></span></div>'
    if kind=='list':
        return '<ul class="document-list">'+''.join(tr(zh,en,'li') for zh,en in zip(block['items_zh'],block['items_en']))+'</ul>'
    if kind=='table':
        head=''.join(tr(zh,en,'th','scope="col"') for zh,en in zip(block['columns_zh'],block['columns_en']))
        rows=''.join('<tr>'+''.join(tr(zh,en,'td') for zh,en in zip(zrow,erow))+'</tr>' for zrow,erow in zip(block['rows_zh'],block['rows_en']))
        return '<div class="table-scroll" role="region" tabindex="0" aria-label="说明表 / Reference table"><table class="document-table"><thead><tr>'+head+'</tr></thead><tbody>'+rows+'</tbody></table></div>'
    if kind=='note':
        return '<aside class="document-note">'+tr(block['text_zh'],block['text_en'],'p')+'</aside>'
    if kind=='paragraph':
        return tr(block['text_zh'],block['text_en'],'p')
    raise ValueError('Unknown document block: '+kind)

def guide_blocks(blocks):
    output=[]
    def group(block):
        if block.get('optional'):
            return block['group_zh'],block['group_en']
        return None
    for title, items in groupby(blocks,group):
        html=''.join(document_block(b) for b in items)
        if title:
            html=f'<details class="guide-extra"><summary>{tr(*title)}</summary>{html}</details>'
        output.append(html)
    return ''.join(output)

def render_guide(p):
    tr_title=tr(p['title_zh'],p['title_en'],'h1')
    navigation=''.join(f'<a href="#{s["id"]}">{tr(s["title_zh"],s["title_en"])}</a>' for s in p['sections'])
    sections=[]
    for s in p['sections']:
        resources=''.join(external(a['url'],a['label_zh'],a['label_en']) for a in s.get('links',[]))
        if resources:
            resources=f'<div class="resource-links">{resources}</div>'
        sections.append(f'''<section class="document-section" id="{s['id']}">
          {tr(s['title_zh'],s['title_en'],'h2')}{tr(s['body_zh'],s['body_en'],'p')}
          {guide_blocks(s.get('blocks',[]))}{resources}</section>''')
    return f'''<section class="page-hero"><div class="wrap">
        <p class="eyebrow">GET STARTED</p>{tr_title}
        {tr(p['lead_zh'],p['lead_en'],'p','class="lead"')}
        <div class="guide-start"><a href="#download" class="button">{tr('首次安装','First installation')}</a>
          <a href="#first-run" class="button secondary">{tr('已有基础环境','Update an installation')}</a>
          {link('tasks/','在线查看演示','Watch demos')}</div></div></section>
      <div class="wrap document-layout"><nav class="document-toc" aria-label="页内目录 / On this page">{navigation}</nav>
        <div class="document-body">{''.join(sections)}
          <div class="guide-end">{link('benchmark.html#protocol','了解评测流程','Review evaluation')}{link('results.html','查看实验结果','Explore results')}</div>
        </div></div>'''

def documents():
    for name in ('research','guide'):
        if name not in PAGES:continue
        p=PAGES[name]
        body=breadcrumbs([('',p['title_zh'],p['title_en'])])
        if name=='research':
            interactive=json.loads((SOURCE/'content/research_interactive.json').read_text(encoding='utf-8'))
            body+=render_research(sys.modules[__name__],p,interactive)
        else:
            body+=render_guide(p)
        page(name+'.html',p['title_zh'],p['title_en'],p['lead_zh'],body,active=name)

def redirect(path, target, aliases=None):
    aliases=aliases or {}
    lang='en' if '-en.' in path else 'zh'
    script='const target=new URL('+json.dumps(local(target))+',location.origin),aliases='+json.dumps(aliases)+';const q=new URLSearchParams(location.search);if('+json.dumps(lang)+"==='en'&&!q.has('lang'))q.set('lang','en');target.search=q;let hash=location.hash.slice(1);try{hash=decodeURIComponent(hash)}catch{}if(hash)target.hash=aliases[hash]||hash;location.replace(target.pathname+target.search+target.hash);"
    write(path,f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="robots" content="noindex,follow"><link rel="canonical" href="{BASE+target}"><title>{e(NAME)}</title></head><body><p><a href="{local(target)}">打开当前页面 / Open page</a></p><script>{script}</script></body></html>')

def legacy_redirects(paths):
    family_by_slug={f.lower():f for f in FAMILIES}
    family_by_slug.update({
        'assembly':'ASM','tabletop-assembly':'ASM','reference-assembly':'ASM',
        'gear-assembly':'GEAR','diskflip':'DF','disk-flip':'DF','disk-rotation':'DR',
        'fragile-flask':'FT','jenga':'JNG','sokoban':'SK',
        'g1-table-tennis':'TT','table-tennis':'TT',
    })
    source_families={}
    for r in RECORDS.values():
        for key in ('source_page','historical_source_original_url'):
            stem=Path(urlsplit(r.get(key,'')).path).stem.lower()
            if stem:source_families.setdefault(stem,set()).add(r['family'])
    routes={}
    for path in sorted(set(paths)|{'archive.html',family_url('F3')}):
        stem=Path(path).stem.lower()
        fid=family_by_slug.get(stem)
        if not fid and len(source_families.get(stem,[]))==1:fid=next(iter(source_families[stem]))
        slug=re.sub(r'^(?:archive-)?(?:task-)?','',stem)
        slug=re.sub(r'-(?:zh|en)$','',slug)
        slug=re.sub(r'-(?:\d{8}|release|progress|acceptance|family|evidence|metrics|design)$','',slug)
        fid=fid or family_by_slug.get(slug)
        if re.fullmatch(r'dr-\d+',slug):fid='DR'
        if path.startswith('doc/m2-'):fid='M2'
        if path.startswith('infra/m4-autonomous/'):fid='M4'
        if path.startswith('infra/planning/h1-extension/'):fid='H1'
        if fid:target=family_url(fid) if COUNTS[fid] else category_url(BY_CATEGORY[fid]['id'])
        else:
            if path.startswith('infra/categories/') and stem in {c['id'] for c in CONFIG['categories']}:target=category_url(stem)
            elif 'result' in stem:target='results.html'
            elif 'h3-extension' in path or slug in ('h3','space-extraction'):target=category_url('access')
            elif slug in ('support-block-extraction','tabletop'):target=category_url('contact')
            elif 'self-modeling' in stem or slug in ('research','sandbox','verifier','acceptance','glossary'):target='research.html'
            elif 'task-design' in stem or slug in ('protocol','reference-designs'):target='benchmark.html'
            elif any(x in stem for x in ('guide','deployment','download')):target='guide.html'
            elif stem=='index' or slug in ('status','contribute'):target=''
            else:target='tasks/'
        aliases={}
        if fid:
            for r in RECORDS.values():
                if r['family']!=fid:continue
                for alias in [r['record_id'],*r.get('public_case_ids',[]),urlsplit(r.get('historical_source_original_url','')).fragment]:
                    if alias:aliases[alias]=r['record_id']
        for old_path in (path,'archive/pages/'+path):
            if old_path in ACTIVE:continue
            routes[old_path]={'target':target,'aliases':aliases}
            redirect(old_path,target,aliases)
    # Keep bookmarks for the retired rankings and case tables useful.
    aliases = {'four-model-results': 'scores', 'model-ranking': 'scores', 'methodology': 'scores',
               'paired-results': 'overview', 'case-matrix': 'explore', 'task-results': 'explore'}
    routes['leaderboard.html'] = {'target': 'results.html', 'aliases': aliases}
    redirect('leaderboard.html', 'results.html', aliases)
    write('data/legacy-routes.json',json.dumps(routes,ensure_ascii=False,separators=(',',':')))
    return routes

def not_found():
    body=f'''<section class="wrap missing-page">
      <img src="{asset('assets/roboscopebench.png')}" width="92" height="92" alt="">
      <div><p class="eyebrow">404</p>{tr('找不到这个页面','Page not found','h1')}
        {tr('可以按任务编号搜索，或从首页继续浏览。','Search by task ID or return to the homepage.','p')}
        {search_form()}<div class="hero-actions">{link('','返回首页','Home')}{link('results.html','实验结果','Results')}{link('tasks/','任务图集','Task gallery')}</div>
      </div></section>'''
    script='''<script>(async()=>{const prefix='/robo-si-results/';if(!location.pathname.startsWith(prefix))return;let key;try{key=decodeURIComponent(location.pathname.slice(prefix.length))}catch{return}try{const res=await fetch(prefix+'data/legacy-routes.json');if(!res.ok)return;const routes=await res.json();const route=routes[key]||routes[key+'.html'];if(!route)return;const target=new URL(prefix+route.target,location.origin);target.search=location.search;let hash=location.hash.slice(1);try{hash=decodeURIComponent(hash)}catch{}if(hash)target.hash=route.aliases[hash]||hash;location.replace(target.pathname+target.search+target.hash)}catch{}})();</script>'''
    page('404.html','找不到页面','Page not found','查找任务、实验结果和当前页面。',body+script,active='')

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--allow-incomplete-content',action='store_true',help='Local layout preview only; validation will reject incomplete content.')
    args=parser.parse_args()
    assert OUT.resolve()==ROOT.resolve()/'dist', 'Unexpected build target'
    for path in sorted((SOURCE/'content').glob('tasks_*.json')):
        obj=json.loads(path.read_text(encoding='utf-8'))
        assert not (set(FAMILIES)&set(obj['families'])),path
        assert not (set(TASKS)&set(obj['tasks'])),path
        FAMILIES.update(obj['families']);TASKS.update(obj['tasks'])
    missing=set(RECORDS)-set(TASKS)
    missing_families=set(BY_CATEGORY)-set(FAMILIES)
    if not args.allow_incomplete_content:
        assert not missing and not missing_families, f'Missing editorial content: {sorted(missing)} / {sorted(missing_families)}'
    for fid in missing_families:FAMILIES[fid]={'title_zh':fid,'title_en':fid,'intro_zh':'任务说明正在整理。','intro_en':'Task description in progress.','robots':[],'tags':[]}
    for rid in missing:
        r=RECORDS[rid];TASKS[rid]={**r,'description_zh':'任务说明正在整理。','description_en':'Task description in progress.','robots':[],'tags':[],'scope_zh':'','scope_en':''}
    assert set(TASKS)==set(RECORDS)
    assert set(FAMILIES)==set(BY_CATEGORY)
    FACETS.update(json.loads((SOURCE/'content/task_facets.json').read_text(encoding='utf-8')))
    assert set(FACETS['records'])==set(RECORDS), 'Task facets must cover every recording'
    assert set(FACETS['dimensions'])==set(DIMENSIONS), 'Expected four independent tag dimensions'
    for rid,entry in FACETS['records'].items():
        for dimension in DIMENSIONS:
            assert entry.get(dimension) and len(entry[dimension])==len(set(entry[dimension])), (rid,dimension)
            assert all(value in FACETS['dimensions'][dimension]['values'] for value in entry[dimension]), (rid,dimension)
        assert entry['difficulty'] == sorted(entry['difficulty']), f'{rid}: difficulty tags must be in level order'
        assert entry.get('difficulty_note_zh') and entry.get('difficulty_note_en'), rid
    pages_path=SOURCE/'content/pages.json'
    if pages_path.exists():PAGES.update(json.loads(pages_path.read_text(encoding='utf-8')))
    elif args.allow_incomplete_content:
        for key,zh,en in [('research','研究问题','Research'),('guide','使用与下载','Get started')]:PAGES[key]={'title_zh':zh,'title_en':en,'lead_zh':'','lead_en':'','sections':[]}
    else:raise ValueError('Missing document content')
    # Only remove this repository's generated deploy directory, never sources.
    if OUT.exists():shutil.rmtree(OUT.resolve())
    OUT.mkdir()
    (OUT/'assets').mkdir(exist_ok=True)
    for source in (SOURCE/'assets').iterdir():
        if source.name in {'leaderboard.js', 'leaderboard.css'}:
            continue
        if source.is_file():shutil.copyfile(source,OUT/'assets'/source.name)
    (OUT/'data').mkdir(exist_ok=True)
    playback_path=SOURCE/'content/playback_media.json'
    playback=materialize_media(ROOT,OUT,playback_path)
    PLAYBACK.update({r['record_id']:r for r in playback['records']})
    assert len(PLAYBACK)==len(playback['records']) and set(PLAYBACK)==set(RECORDS),'Browser media must cover all recordings once'
    assert all(PLAYBACK[rid]['source_sha256']==r['source_8x_sha256'] for rid,r in RECORDS.items()),'Browser media must derive from the current selected Nyx source'
    shutil.copyfile(playback_path,OUT/'data/playback-media.json')
    shutil.copyfile(ROOT/'data/video-gallery.json',OUT/'data/video-gallery.json')
    shutil.copyfile(SOURCE/'content/task_facets.json',OUT/'data/task-facets.json')
    browser_qa='not_performed'
    qa_path=SOURCE/'quality/browser-review.json'
    if qa_path.exists():
        qa=json.loads(qa_path.read_text(encoding='utf-8'))
        def reviewed_hash(path):
            data=path.read_bytes()
            if qa.get('source_hash_format')=='sha256-utf8-lf':data=data.replace(b'\r\n',b'\n')
            return hashlib.sha256(data).hexdigest()
        qa_current=all((ROOT/path).is_file() and reviewed_hash(ROOT/path)==value for path,value in qa['source_sha256'].items())
        browser_qa=qa['status'] if qa_current else 'source_changed_since_review'
        if qa_current:
            shutil.copyfile(qa_path,OUT/'data/browser-review.json')
    home();directory();categories();families();documents();not_found()
    site = sys.modules[__name__]
    export_astra_results(site)
    export_model_totals(site)
    export_four_model_rewards(site)
    render_benchmark(site)
    render_design(site)
    tracked=subprocess.check_output(['git','ls-tree','-r','-z','--name-only',CONFIG['archive_commit']],cwd=ROOT).decode('utf-8').rstrip('\0').split('\0')
    routes=legacy_redirects([p for p in tracked if p.endswith('.html')])
    public={'categories':CONFIG['categories'],'families':FAMILIES,'tasks':TASKS,'facets':FACETS,'unique_recordings':len(RECORDS),'public_configurations':CATALOG['public_configurations']}
    write('data/task-index.json',json.dumps(public,ensure_ascii=False,separators=(',',':')))
    write('robots.txt','User-agent: *\nAllow: /robo-si-results/\nDisallow: /robo-si-results/archive/\nDisallow: /robo-si-results/404.html\nSitemap: '+BASE+'sitemap.xml\n')
    urls=[BASE+('' if p=='index.html' else p.replace('/index.html','/')) for p in ACTIVE if p not in ('404.html','tasks/search.html')]
    write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+escape(u)+'</loc></url>' for u in urls)+'</urlset>')
    files=[p for p in OUT.rglob('*') if p.is_file()]
    summary={'editorial_complete':not missing and not missing_families,'records':len(RECORDS),'families':len(FAMILIES),'categories':len(CONFIG['categories']),'active_pages':ACTIVE,'archived_html':0,'legacy_redirects':len(routes),'files':len(files),'bytes':sum(p.stat().st_size for p in files),'video_manifest_sha256':hashlib.sha256((OUT/'data/video-gallery.json').read_bytes()).hexdigest(),'browser_visual_qa':browser_qa}
    summary['playback_manifest_sha256']=hashlib.sha256((OUT/'data/playback-media.json').read_bytes()).hexdigest()
    summary['browser_media']=playback['summary']
    write('data/site-build.json',json.dumps(summary,ensure_ascii=False,indent=2))
    print(json.dumps({k:summary[k] for k in ['editorial_complete','records','families','categories','archived_html','files','bytes']}))

if __name__=='__main__':main()
