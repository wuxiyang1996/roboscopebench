"""Interactive research questions, episode evaluation and sandbox diagrams."""
from html import escape

from benchmark_data import benchmark_data


def measured_cases(site, ids):
    """Use the same retained success flags as the results page, never the example traces."""
    data = benchmark_data(site)
    return {case['id']: list(zip(data['models'], case['passed'], strict=True))
            for case in data['cases'] if case['id'] in ids}


def question_panel(question, results, tr, link, player):
    sid, cid = question['id'], question['case']

    def text(source, key, tag='span', cls=''):
        return tr(source[key+'_zh'], source[key+'_en'], tag, f'class="{cls}"' if cls else '')

    choices, records = '', ''
    for i, action in enumerate(question['actions']):
        choices += (f'<button type="button" data-rq-choice="{i}" aria-controls="{sid}-trace-{i}">'
                    + text(action, 'action') + '</button>')
        verdict = tr('通过', 'Pass') if action['passed'] else tr('未通过', 'Fail')
        state = 'pass' if action['passed'] else 'fail'
        records += f"""
          <div data-rq-trace="{i}" id="{sid}-trace-{i}" class="rq-trace">
            <div class="rq-observation">
              {text(action, 'action', 'strong', 'rq-action-copy')}
              {tr('示例轨迹', 'Illustrative trajectory', 'small')}
              {text(action, 'trace', 'p')}
            </div>
            <div data-rq-verdict class="rq-verdict rq-{state}">
              <div><strong>{verdict}</strong>{tr('独立评分器', 'Independent verifier', 'small')}</div>
              {text(action, 'reason', 'p')}
            </div>
          </div>"""

    measured = ''
    for name, passed in results:
        status = tr('通过', 'Pass') if passed else tr('未通过', 'Fail')
        measured += (f'<li class="rq-{"pass" if passed else "fail"}">'
                     f'<span>{escape(name)}</span><strong>{status}</strong></li>')
    scope = (tr('预设桥面', 'Preinstalled bridge') if sid == 'rq3' else
             tr('简化场景，时限放宽', 'Simplified run with extended time'))
    return f"""
      <article class="rq-panel {sid}" id="{sid}-panel" data-rq-panel aria-labelledby="{sid}">
        <div class="rq-scene">
          <div class="rq-media">
            {player(cid)}
            <div class="rq-caption">
              <span>{tr('参考执行', 'Reference run')} · {scope}</span>
              {link('tasks/families/H4.html#'+cid, '任务详情', 'Task details')}
            </div>
          </div>
          <div class="rq-decision">
            <p class="rq-case">Galaxea R1 &nbsp;·&nbsp; {escape(cid)}</p>
            {text(question, 'body', 'h2')}
            {text(question, 'prompt', 'p', 'rq-prompt')}
            <div class="rq-lab">
              <div class="rq-controls">
                {tr('选择动作', 'Choose an action', 'strong')}
                <label><input type="checkbox" data-rq-invalid aria-controls="{sid}-records">{tr('模拟完整性检查失败', 'Simulate an integrity failure')}</label>
              </div>
              <div class="rq-choices" role="group" aria-label="假设动作 / Hypothetical action">{choices}</div>
            </div>
          </div>
          <div class="rq-records" id="{sid}-records" aria-live="polite" aria-atomic="true">
            {records}
            <div class="rq-verdict rq-void" data-rq-void>
              <div><strong>VOID</strong>{tr('独立评分器', 'Independent verifier', 'small')}</div>
              {tr('完整性检查未通过，整条记录作废。评分器不再判断目标或退出条件。', 'The trace failed the integrity check. The verifier discards the episode before checking the goal or exit conditions.', 'p')}
            </div>
          </div>
        </div>
        <div class="rq-measured">
          <div><strong>{tr('本项实测', 'Measured results')}</strong>
            <span>{tr('通过', 'Passed')} {sum(ok for _, ok in results)} / {len(results)}</span>
          </div>
          <ul>{measured}</ul>
        </div>
        <div class="rq-finding">
          {text(question, 'finding', 'p')}
          {link('results.html#exits', '比较匹配目标', 'Compare matched goals') if sid == 'rq3' else link('results.html#overview', '查看通过重叠', 'Explore pass overlap')}
        </div>
      </article>"""


def render_research(site, p, interactive):
    tr, link, player = site.tr, site.link, site.player
    sections = {s['id']: s for s in p['sections']}

    def body(sid):
        s = sections[sid]
        zh, en = s['body_zh'].split('\n\n'), s['body_en'].split('\n\n')
        assert len(zh) == len(en), 'Research paragraphs must be bilingual'
        return ''.join(tr(z, e, 'p') for z, e in zip(zh, en))

    def anchor(sid, zh, en, cls=''):
        return f'<a href="#{sid}" class="{cls}">'+tr(zh, en)+'</a>'

    def heading(sid, number):
        s = sections[sid]
        return '<p class="section-kicker">'+number+'</p>'+tr(s['title_zh'], s['title_en'], 'h2')

    questions = [sections[sid] for sid in ('rq1', 'rq2', 'rq3')]
    measured = measured_cases(site, {q['case'] for q in questions})
    tabs, panels = '', ''
    for question in questions:
        sid = question['id']
        tabs += (f'<button type="button" class="rq-tab {sid}" id="{sid}" data-rq-tab aria-controls="{sid}-panel">'
                 f'<span class="rq-index">{sid.upper()}</span>'
                 + tr(question['title_zh'], question['title_en'], 'strong') + '</button>')
        panels += question_panel(question, measured[question['case']], tr, link, player)

    result = f"""
      <section class="wrap rq-intro" id="problem">
        <p class="eyebrow">FIG. 1 &nbsp;/&nbsp; {tr('研究问题', 'Research questions')}</p>
        {tr(p['title_zh'], p['title_en'], 'h1')}
        {tr(p['lead_zh'], p['lead_en'], 'p', 'class="rq-lead"')}
      </section>
      <section class="wrap rq-explorer" data-rq-explorer aria-label="交互式研究问题 / Interactive research questions">
        <div class="rq-tabs" aria-label="研究问题 / Research questions">{tabs}</div>
        {panels}
        <div class="rq-note">{body('problem')}{anchor('agent-interface', '查看评测流程 ↓', 'Explore the evaluation loop ↓')}</div>
      </section>"""

    toc_items = [
        ('problem', '研究问题', 'Questions'),
        ('task-design', '任务可行性', 'Feasibility'),
        ('tracks', '评测阶段', 'Evaluation phases'),
        ('agent-interface', '执行流程', 'Episode loop'),
        ('scoring-and-acceptance', '评分', 'Scoring'),
        ('budgets-and-evaluation', '预算与重试', 'Budgets and retries'),
        ('reuse-and-evidence', '结果解读', 'Interpretation'),
    ]
    toc = ''.join(anchor(*item) for item in toc_items)
    categories_html = ''.join(link('tasks/categories/'+c['id']+'.html', c['title_zh'], c['title_en'], '')
                              for c in site.CONFIG['categories'])
    classes = [
        ('直接完成', 'Direct', '机器人的自身能力足以完成任务。', 'The robot can complete the task using its native capabilities.'),
        ('借助工具或协作', 'Assisted', '需要工具、工具组合或其他机器人的协助。', 'Success requires a tool, a combination of tools or help from another robot.'),
        ('物理不可行', 'Infeasible', '现有资源无法突破物理限制。一次尝试失败还不足以得出这一结论。', 'The available resources cannot overcome a physical limit. One failed attempt alone cannot establish this.'),
    ]
    design = ''.join(f'<div class="rq-class rq{i}">{tr(z,e,"h3")}{tr(bz,be,"p")}</div>'
                     for i, (z,e,bz,be) in enumerate(classes, 1))
    result += f"""
      <div class="wrap research-layout">
        <aside class="research-toc" aria-label="页内目录 / On this page">{tr('页内目录','On this page','p')}{toc}</aside>
        <div class="research-body">
          <section class="research-section" id="task-design">
            {heading('task-design','02 / FEASIBILITY')}{body('task-design')}
            <div class="rq-classes">{design}</div>
            <details class="research-details">
              <summary>{tr('浏览六类任务', 'Browse the six task categories')}</summary>
              <div class="research-category-links">{categories_html}</div>
            </details>
            <div class="resource-links">
              {link('benchmark.html#variations','比较任务变体','Compare variations')}
              {link('benchmark.html#atlas','任务与平台分布','Explore families and robots')}
            </div>
          </section>
          <section class="research-section" id="tracks">
            {heading('tracks','03 / EVALUATION PHASES')}{body('tracks')}
            {evaluation_phases(interactive['tracks'], tr)}
          </section>
          <section class="research-section" id="agent-interface">
            {heading('agent-interface','04 / EXECUTION')}
            {tr('以 H4-B01.W 为例，选择流程中的环节，查看 R1 如何根据反馈调整动作。六套系统均使用特权模式。', 'Select a component to see how R1 can use feedback during H4-B01.W. All six systems used Privileged mode.', 'p')}
            {episode_diagram(interactive, tr, anchor)}
            <details class="research-details">
              <summary>{tr('标准与特权模式有什么区别？','How do Standard and Privileged modes differ?')}</summary>
              {body('agent-interface')}
            </details>
            <div class="resource-links">
              {link('benchmark.html#protocol','查看评测协议','Explore the protocol')}
              {link('guide.html','接入智能体','Connect an agent')}
            </div>
          </section>
          <div class="research-two-column">"""
    for sid, number in [('scoring-and-acceptance','05 / SCORING'),('budgets-and-evaluation','06 / BUDGETS')]:
        result += f'<section class="research-section" id="{sid}">{heading(sid,number)}{body(sid)}</section>'
    result += f"""
          </div>
          <section class="research-section research-closing" id="reuse-and-evidence">
            {heading('reuse-and-evidence','07 / INTERPRETATION')}
            <div class="rq-rates">
              <div><strong>224</strong>{tr('可行目标', 'Feasible goals')}</div>
              <div><strong>22</strong>{tr('安全退出', 'Safe exits')}</div>
              <div><strong>17</strong>{tr('有匹配目标的退出', 'Exits with matched goals')}</div>
            </div>
            {body('reuse-and-evidence')}
            <div class="resource-links">
              {link('results.html#exits','对照可行目标与退出','Compare matched goals and exits')}
              {link('results.html#scores','查看完整结果','View the full results')}
            </div>
          </section>
        </div>
      </div>"""
    return result


def evaluation_phases(phases, tr):
    """Keep the original track IDs for bookmarked links and the shared tab controls."""
    tabs, panels = '', ''
    for index, phase in enumerate(phases, 1):
        key = escape(phase['id'], quote=True)
        tabs += f"""
          <button type="button" class="track-tab" id="track-tab-{key}" data-track-tab="{key}" aria-controls="track-panel-{key}">
            <span class="track-letter">{index:02}</span>
            {tr(phase['label_zh'], phase['label_en'], 'strong')}
            {tr(phase['summary_zh'], phase['summary_en'], 'span', 'class="track-summary"')}
          </button>"""
        fields = ''.join(f"""<div class="track-field">
            {tr(field['label_zh'],field['label_en'],'small')}{tr(field['text_zh'],field['text_en'],'p')}
          </div>""" for field in phase['fields'])
        notes = ''.join(tr(z, e, 'p') for z, e in zip(phase['paragraphs_zh'], phase['paragraphs_en']))
        panels += f"""
          <section class="track-panel" id="track-panel-{key}" data-track-panel="{key}" aria-labelledby="track-tab-{key}">
            <div class="track-field-grid">{fields}</div>
            <div class="track-detail">{notes}</div>
          </section>"""
    return f"""<div class="track-explorer" data-track-explorer>
        <div class="track-tabs" data-track-tablist aria-label="评测阶段 / Evaluation phases">{tabs}</div>
        {panels}
      </div>"""


def episode_diagram(interactive, tr, anchor):
    """The diagram and case walkthrough share the same selected component."""
    parts, panels, steps = {}, '', ''
    count = len(interactive['components'])
    for i, c in enumerate(interactive['components'], 1):
        key = escape(c['id'], quote=True)
        parts[key] = f"""
          <button type="button" class="sandbox-part" id="sandbox-part-{key}" data-sandbox-part="{key}" aria-controls="sandbox-panel-{key}">
            <span class="part-number">{i:02}</span>
            {tr(c['label_zh'], c['label_en'], 'strong')}{tr(c['summary_zh'], c['summary_en'], 'small')}
          </button>"""
        panels += f"""
          <section id="sandbox-panel-{key}" data-sandbox-panel="{key}" aria-labelledby="sandbox-part-{key}">
            {anchor('sandbox-map','↑ 返回流程图','↑ Back to the diagram','sandbox-back')}
            {tr(f'环节 {i} / {count}', f'STEP {i} / {count}', 'p', 'class="section-kicker"')}
            {tr(c['label_zh'], c['label_en'], 'h3')}{tr(c['role_zh'], c['role_en'], 'p')}
            <div class="sandbox-io">
              <div>{tr('输入','Input','h4')}{tr(c['input_zh'], c['input_en'], 'p')}</div>
              <div>{tr('输出','Output','h4')}{tr(c['output_zh'], c['output_en'], 'p')}</div>
            </div>
            <div class="sandbox-boundary">{tr(c['boundary_zh'], c['boundary_en'], 'p')}</div>
            <div class="sandbox-example">
              {tr('R1 跨沟取物','Bridge retrieval with R1','h4')}{tr(c['example_zh'], c['example_en'], 'p')}
            </div>
          </section>"""
    for i, step in enumerate(interactive['steps']):
        steps += f"""
          <li>
            <button type="button" data-sandbox-step="{i}" data-component="{step['component']}">
              <span aria-hidden="true">{i+1:02}</span>{tr(step['title_zh'],step['title_en'])}
            </button>
            {tr(step['text_zh'],step['text_en'],'p','class="walkthrough-copy"')}
          </li>"""
    return f"""
      <div class="sandbox-explorer" data-sandbox-explorer>
        <div class="sandbox-layout">
          <div class="sandbox-map" id="sandbox-map" aria-label="执行流程 / Episode flow">
            <div class="rq-band">
              {tr('从目标到程序','From goal to program','p')}
              <div>{parts['task']}{parts['agent']}</div>
            </div>
            <div class="rq-band">
              {tr('动作与反馈循环','Action and feedback loop','p')}
              <div>{parts['executor']}{parts['physics']}{parts['sensors']}</div>
            </div>
            <div class="rq-band">
              {tr('全程记录，回合后验证','Record throughout and verify after execution','p')}
              <div>{parts['record']}{parts['scorer']}</div>
            </div>
          </div>
          <div class="sandbox-detail">{panels}</div>
        </div>
        <div class="sandbox-walkthrough">
          <div class="sandbox-walkthrough-heading">
            {tr('分步演示搭桥取物','Bridge retrieval, step by step','h3')}
            {anchor('rq2','回到 RQ2 ↑','Back to RQ2 ↑')}
          </div>
          <ol data-sandbox-walkthrough>{steps}</ol>
          <div class="sandbox-step-controls">
            <button type="button" data-sandbox-prev>{tr('← 上一步','← Previous')}</button>
            <span data-sandbox-step-count aria-live="polite">1 / {count}</span>
            <button type="button" data-sandbox-next>{tr('下一步 →','Next →')}</button>
          </div>
        </div>
      </div>"""
