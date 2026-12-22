"""Render the bilingual interactive results with a static score table and public CSV."""
import csv
import io
import json
from statistics import mean

from benchmark_data import benchmark_data
from four_model_results_page import BRANDS
from result_discussion import render_findings


CATEGORIES = {
    'access': ('取物与通路', 'Access'),
    'transport': ('搬运', 'Transport'),
    'contact': ('精细操作', 'Contact'),
    'deformable': ('柔性物体', 'Deformable'),
    'planning': ('多步规划', 'Planning'),
    'dynamic': ('动态响应', 'Dynamic'),
}


def export_data(site, data):
    out = io.StringIO(newline='')
    writer = csv.writer(out)
    writer.writerow(['case', 'family', 'category', 'objective', 'roster', 'highest_difficulty',
                     'tool_selection', 'tools', 'matched_goals', *data['models'],
                     *(name + '_pass' for name in data['models']), 'difficulty_tags'])
    for case in data['cases']:
        writer.writerow([case['id'], case['family'], case['category'], 'exit' if case['exit'] else 'goal',
                         case['roster'], case['level'], int(case['toolSelection']), '|'.join(case['tools']),
                         '|'.join(case['matches']), *case['scores'], *map(int, case['passed']),
                         '|'.join(case['levels'])])
    target = site.OUT / 'data/roboscope-results.csv'
    target.write_bytes(out.getvalue().encode('utf-8-sig'))


def main_table(site, data):
    tr = site.tr
    cases = data['cases']
    groups = [('全部', 'All', cases),
              ('可行目标', 'Goals', [c for c in cases if not c['exit']]),
              ('安全退出', 'Exits', [c for c in cases if c['exit']])]
    for key, labels in CATEGORIES.items():
        groups.append((*labels, [c for c in cases if c['category'] == key]))
    head = ''.join(f'<th scope="col">{tr(zh, en)}<small>n = {len(group)}</small></th>'
                   for zh, en, group in groups)
    indices = range(len(data['models']))
    scores = [[mean(c['scores'][i] for c in group) * 100 for i in indices] for _, _, group in groups]
    rates = [[mean(c['passed'][i] for c in group) * 100 for i in indices] for _, _, group in groups]

    def number(col, i):
        def value(kind, values, unit):
            v = values[i] if i is not None else mean(values)
            intensity = (v / max(values) if max(values) else 0) if i is not None else 0
            text = f'{v:.2f}{unit}'
            if intensity == 1:
                text = f'<b>{text}</b>'
            return f'<span class="rs-{kind}" style="--heat:{intensity:.3f}">{text}</span>'
        return value('score', scores[col], '') + value('rate', rates[col], '%')

    rows = []
    for i, model in enumerate(data['models']):
        brand = 'Astra' if model.startswith('Astra ') else model
        logo = site.asset('assets/logo-' + BRANDS[brand][1] + '.svg')
        cells = ''.join(f'<td>{number(j, i)}</td>' for j in range(len(groups)))
        rows.append(f'<tr><th scope="row"><img alt="" width="18" height="18" src="{logo}">{model}</th>{cells}</tr>')
    avg = ''.join(f'<td>{number(j, None)}</td>' for j in range(len(groups)))
    return f'''<div class="rs-table-scroll" role="region" tabindex="0" aria-label="系统对比 / System comparison">
        <table class="rs-matrix" data-metric="score"><thead><tr><th scope="col">{tr('系统','System')}</th>{head}</tr></thead>
        <tbody>{''.join(rows)}</tbody><tfoot><tr><th scope="row">{tr('系统平均','Mean')}</th>{avg}</tr></tfoot></table></div>'''


def render_benchmark(site):
    tr = site.tr
    data = benchmark_data(site)
    export_data(site, data)
    data['categories'] = CATEGORIES
    data['families'] = {k: [f['title_zh'], f['title_en']] for k, f in site.FAMILIES.items() if site.COUNTS[k]}
    data['tools'] = {k: [v['label_zh'], v['label_en']] for k, v in site.FACETS['dimensions']['tools']['values'].items()}
    for case in data['cases']:
        rid = case['id']
        task = site.TASKS[rid]
        case['title'] = [task['title_zh'], task['title_en']]
        case['url'] = site.local(site.family_url(case['family']) + '#' + rid)
        case['poster'] = site.local(site.PLAYBACK[rid]['poster_path'])
    payload = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
    pass_summary, failures, discussion = render_findings(site, data)

    def switch(name, options):
        scope = {'scope': '任务范围 / Task scope', 'metric': '主表指标 / Table metric',
                 'measure': '分组指标 / Group metric'}[name]
        return f'<div class="rs-switch" role="group" aria-label="{scope}" data-switch="{name}">' + ''.join(
            f'<button type="button" data-value="{key}" aria-pressed="{str(i == 0).lower()}">{tr(zh, en)}</button>'
            for i, (key, zh, en) in enumerate(options)) + '</div>'

    sections = [
        ('overview', '', '总览', 'Overview'),
        ('scores', '', '主表', 'Scores'),
        ('failures', '', '失败分析', 'Failure analysis'),
        ('discussion', '', '结果讨论', 'Discussion'),
        ('explore', 'A.1', '任务族', 'Families'),
        ('robots', 'A.2', '难度与机器人', 'Difficulty & robots'),
        ('exits', 'A.3', '退出与目标', 'Exits & goals'),
    ]
    short = {'overview': ('总览','Intro'), 'scores': ('主表','Scores'),
             'failures': ('案例','Cases'), 'discussion': ('讨论','Insights')}
    jumps = ''
    for anchor, figure, zh, en in sections:
        number = f'<b>{figure}</b>' if figure else ''
        compact = '' if figure else tr(*short[anchor], 'span', 'class="rs-short"')
        jumps += f'<a href="#{anchor}">{number}{tr(zh, en)}{compact}</a>'
    jumps = f'''<nav class="rs-jumps rs-interactive" aria-label="实验结果目录 / Results sections">{jumps}
        <select id="rs-locate" data-label-zh="定位任务族或退出配置" data-label-en="Jump to a family or exit"
          aria-label="定位任务族或退出配置"></select></nav>'''

    def appendix(anchor, zh, en, container, controls=''):
        figure = next(f for sid, f, _, _ in sections if sid == anchor)
        return f'''<section class="rs-block rs-appendix rs-interactive" id="{anchor}" aria-labelledby="{anchor}-title">
            <div class="rs-line"><h2 id="{anchor}-title"><span class="rs-figure">{tr('图','Fig.')} {figure}</span>
            {tr(zh, en)}</h2>{controls}</div><div id="{container}"></div></section>'''

    assets = f'''<link rel="stylesheet" href="{site.asset("assets/results.css")}">
        <script defer src="{site.asset("assets/results.js")}"></script>'''
    title = (site.NAME + ' 实验结果', site.NAME + ' results')
    header = f'''<header class="rs-intro">
        <div><p class="eyebrow">{tr('6 套系统　/　29 个任务族　/　246 项配置','6 systems　/　29 families　/　246 configurations')}</p>
        {tr(*title,'h1')}</div>
        <a class="rs-download" download href="{site.local('data/roboscope-results.csv')}"><svg aria-hidden="true" viewBox="0 0 20 20" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M10 2v10m-4-4 4 4 4-4M3 12v5h14v-5"/></svg>{tr('下载 CSV','Download CSV')}</a>
        </header>
        {tr('Astra 6.3 通过了 96 项配置（39.02%），Fable 5.2 通过 63 项（25.61%），Astra 6 通过 27 项（10.98%）。Astra 6.3 完成了 86 个可行目标，在 22 项安全退出测试中通过 10 项，比另外两套系统各少 2 项。',
            'Astra 6.3 passed 96 configurations (39.02%), Fable 5.2 passed 63 (25.61%) and Astra 6 passed 27 (10.98%). Astra 6.3 completed 86 feasible goals and passed 10 of 22 safe exits, two fewer than either Fable 5.2 or Astra 6.',
            'p','class="rs-lead"')}'''
    overview = f'''<section id="overview" class="rs-overview rs-interactive">
        <div class="rs-radar-panel">
            <div class="rs-line">{tr('六类任务通过率 (%)','Pass rate by category (%)','h2')}
            {switch('scope',[('all','全部','All'),('goals','可行目标','Goals'),('exits','安全退出','Exits')])}</div>
            <div class="rs-legend" id="rs-series-key"></div>
            <div id="rs-radar"></div><div id="rs-readout" aria-live="polite"></div>
        </div>
        <div class="rs-overlap-panel">
            {tr('哪些任务由多套系统共同通过？','Where did passes overlap?','h2')}
            <div id="rs-key" class="rs-legend"></div><div id="rs-criteria"></div>
            {tr('每个机器人头代表一项配置、一个任务族或一次退出。多色表示多套系统通过，灰色表示均未通过。点选查看详情。','Each robot represents one case, family or exit. Split colors show shared passes. Gray means no system passed. Select a robot for details.','p','class="rs-hint"')}
        </div>{pass_summary}</section>'''
    matrix = f'''<section class="rs-block" id="scores">
        <div class="rs-line">{tr('六套系统的表现','System comparison','h2')}
        {switch('metric',[('score','原生均分 × 100','Mean score × 100'),('rate','通过率','Pass rate')])}</div>
        {tr('均分包含部分得分，通过率只统计通过的配置。每列颜色越深，数值越高。','Means include partial credit. Pass rates count only native passes. Darker cells mark higher values within each column.','p','class="rs-copy"')}
        {tr('左右滚动查看全部类别','Scroll sideways to see all categories','p','class="rs-table-hint" hidden')}
        {main_table(site,data)}</section>'''
    explore = appendix('explore', '各任务族的得分明细', 'Scores by task family', 'rs-explorer')
    measure = switch('measure', [('rate', '通过率', 'Pass rate'), ('score', '原生均分 × 100', 'Mean score × 100')])
    robots = appendix('robots', '难度与机器人', 'Difficulty and robot platforms', 'rs-robots', measure)
    exits = appendix('exits', '安全退出与匹配目标', 'Safe exits and matched goals', 'rs-exits')
    dialog = f'''<dialog id="rs-detail" aria-labelledby="rs-detail-title"><header><h2 id="rs-detail-title"></h2>
        <select id="rs-detail-jump" aria-label="定位配置 / Jump to case" hidden></select>
        <form method="dialog"><button autofocus aria-label="关闭 / Close">×</button></form></header>
        <div id="rs-detail-body"></div></dialog>'''
    body = f'''{assets}<div class="rs-page wrap">{header}{jumps}{overview}{matrix}{failures}{discussion}{explore}{robots}{exits}{dialog}
        <script type="application/json" id="rs-data">{payload}</script></div>'''
    site.page('results.html', *title, site.NAME + ' 六套系统在 246 项机器人配置上的得分与通过率，含 Astra 6.3、Fable 5.2 和 Astra 6。', body, active='results')
