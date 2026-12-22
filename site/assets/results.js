/* Interactive views of the retained six-system benchmark. */
(() => {
  'use strict';
  const $ = selector => document.querySelector(selector);
  const page = $('.rs-page');
  const {models, cases, criteria, categories, families, tools} = JSON.parse($('#rs-data').textContent);
  const byId = new Map(cases.map(c => [c.id, c]));
  const goals = cases.filter(c => !c.exit);
  const exits = cases.filter(c => c.matches.length).sort((a, b) => a.id.localeCompare(b.id));
  const catIds = ['dynamic', 'access', 'transport', 'contact', 'deformable', 'planning'];
  const state = {scope: 'all', metric: 'score', measure: 'rate', category: 'dynamic',
    familyCategory: '', credit: '', query: '', matched: ''};
  const en = () => document.documentElement.lang === 'en';
  const t = (zh, english) => en() ? english : zh;
  const esc = value => String(value).replaceAll('&', '&amp;').replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;').replaceAll('"', '&quot;');
  const label = pair => esc(t(...pair));
  const passes = (group, i) => group.filter(c => c.passed[i]).length;
  const rate = (group, i) => 100 * passes(group, i) / group.length;
  const score = (group, i) => 100 * group.reduce((sum, c) => sum + c.scores[i], 0) / group.length;
  const fraction = (group, i) => `${passes(group, i)}/${group.length}`;
  const status = c => c.passed.some(Boolean) ? 'pass' : c.scores.some(Boolean) ? 'partial' : 'zero';
  const statusName = type => ({
    pass: t('有系统通过', 'Any pass'), partial: t('仅部分得分', 'Partial only'), zero: t('全部零分', 'All zero')
  })[type];
  const dialog = $('#rs-detail');

  const series = ['b', 'f', 'a'];
  const creditSeries = [...series, 'g'];
  const symbols = ['■', '●', '◆'];
  const key = series.map((key, i) => `<b class="rs-${key}">${symbols[i]} ${models[i]}</b>`).join('');
  $('#rs-series-key').innerHTML = key;
  const counts = fn => series.map((key, i) =>
    `<b class="rs-${key}" aria-label="${models[i]} ${fn(i)}">${symbols[i]} ${fn(i)}</b>`).join('');

  // The paper uses uppercase for a pass, lowercase for partial credit and Z for an empty head.
  const creditCode = (item, keys) => keys.map((key, i) =>
    item.passed[i] ? key.toUpperCase() : item.scores?.[i] > 0 ? key : '').join('') || 'Z';
  const colors = {b:'#365EAA', f:'#D6603C', a:'#087C70', g:'#8051B6', z:'#ACBAC8'};
  const pale = {b:'#DCE7F9', f:'#F8E4DE', a:'#D6EEE9', g:'#E9E1F3'};
  const cuts = {1:[], 2:[0], 3:[-2.8,2.8], 4:[-4,0,4]};
  function headShape(code) {
    const offset = code.length >= 3 ? 4.36 : 3.1;
    const radius = code === 'Z' ? 1.06 : 1.32;
    const eyes = [-offset, offset].map(x =>
      `<rect x="${x-radius}" y="-.24" width="${2*radius}" height="4.75" rx="${radius}"/>`).join('');
    // Overpaint each slice on the previous one to avoid seams at fractional pixel widths.
    const slices = [...code].map((part, i) => {
      const k = part.toLowerCase();
      const clip = i ? `clip-path="url(#rs-cut-${code.length}-${i})"` : '';
      const face = part === 'Z' ? '<rect x="-6.77" y="-3.51" width="13.54" height="11" rx="2.04" fill="white"/>' :
        part === k ? `<rect x="-6.45" y="-3.19" width="12.9" height="10.36" rx="1.93" fill="${pale[k]}"/>` : '';
      return `<g ${clip} fill="${colors[k]}"><use href="#rs-shell"/>${face}<g fill="${face ? colors[k] : 'white'}">${eyes}</g></g>`;
    }).join('');
    return `<g id="rs-head-${code}">${slices}</g>`;
  }
  const headCodes = new Set(['B','F','A','BFA','g','Z',
    ...criteria.flat().map(item => creditCode(item, series)), ...cases.map(c => creditCode(c, creditSeries))]);
  page.insertAdjacentHTML('afterbegin', `<svg width="0" height="0" aria-hidden="true" focusable="false" style="position:absolute"><defs>
    <g id="rs-shell">
      <rect x="-.86" y="-7.5" width="1.72" height="4.65" rx=".65"/>
      <circle cx="0" cy="-7.6" r="1.68"/>
      <rect x="-9.86" y="-1.28" width="19.72" height="6.64" rx="1.14"/>
      <rect x="-8.08" y="-4.82" width="16.16" height="13.62" rx="3.35"/>
    </g>
    ${Object.entries(cuts).flatMap(([n, bounds]) => bounds.map((x, i) =>
      `<clipPath id="rs-cut-${n}-${i+1}"><rect x="${x}" y="-12" width="24" height="24"/></clipPath>`)).join('')}
    ${[...headCodes].map(headShape).join('')}
  </defs></svg>`);
  const robot = code => `<svg class="rs-bot" data-code="${code}" aria-hidden="true" focusable="false" viewBox="-11 -10 22 20"><use href="#rs-head-${code}"/></svg>`;
  const robotKey = keys => keys.map((k, i) =>
    `<span>${robot(k === 'g' ? k : k.toUpperCase())}<b class="rs-${k}">${models[i]}</b></span>`).join('');

  function showCases(title, group, note = '') {
    $('#rs-detail-title').textContent = title;
    const result = (c, i) => {
      const value = c.passed[i] ? t('通过', 'Pass') : c.scores[i] > 0 ? t('部分得分', 'Partial') : t('零分', 'Zero');
      return `<div class="${c.scores[i] ? 'rs-credit' : ''}"><span>${models[i]}</span>
        <span>${value}</span><strong>${c.scores[i]}</strong></div>`;
    };
    const summary = group.length > 1 && group.every(c => c.exit === group[0].exit)
      ? `<div class="rs-detail-totals"><strong>${t('通过数 / 部分得分数', 'Passes / Partial scores')}</strong>${models.map((name, i) =>
        `<span>${name}　<b>${passes(group, i)} / ${group.filter(c => !c.passed[i] && c.scores[i] > 0).length}</b></span>`).join('')}</div>`
      : '';
    const body = $('#rs-detail-body');
    body.innerHTML = `<p>${esc(note)} ${t('原生分值范围为 0–1。点选图片或标题打开任务演示。', 'Native scores range from 0 to 1. Select an image or title to open the reference demo.')}</p>${summary}` +
      group.map(c => `<article tabindex="-1">
        <div class="rs-case-title"><strong>${esc(c.id)}</strong>
        ${c.exit ? t('安全退出', 'Safe exit') : t('可行目标', 'Feasible goal')} · ${c.levels.join(' / ')} · ${esc(c.roster)}</div>
        <div class="rs-case">
          <a href="${esc(c.url.replace('#', en() ? '?lang=en#' : '#'))}">
          <img alt="" src="${esc(c.poster)}" loading="lazy" width="320" height="180">
          ${label(c.title)} ↗</a>
          <div class="rs-scores">${models.map((m, i) => result(c, i)).join('')}</div>
        </div></article>`).join('');
    const picker = $('#rs-detail-jump');
    picker.hidden = group.length < 4;
    if (!picker.hidden) {
      picker.innerHTML = options([['', t(`定位配置 (${group.length})`, `Go to case (${group.length})`)], ...group.map(c => [c.id, esc(c.id)])], '');
      picker.onchange = () => {
        const target = body.querySelectorAll('article')[picker.selectedIndex - 1];
        if (target) {
          body.scrollTop += target.getBoundingClientRect().top - body.getBoundingClientRect().top;
          target.focus({preventScroll:true});
        }
      };
    }
    dialog.showModal();
    body.scrollTop = 0;
  }
  dialog.addEventListener('click', event => {
    if (event.target === dialog) dialog.close();
  });
  dialog.addEventListener('close', () => {
    const url = new URL(location.href);
    if (dialog.open || !url.searchParams.has('case')) return;
    url.searchParams.delete('case');
    history.replaceState(history.state, '', url);
  });

  function drawRadar() {
    const container = $('#rs-radar');
    const sample = state.scope === 'all' ? cases : state.scope === 'goals' ? goals : cases.filter(c => c.exit);
    const groups = catIds.map(id => sample.filter(c => c.category === id));
    const max = state.scope === 'exits' ? 100 : 80;
    const polar = (i, r) => {
      const angle = i * Math.PI / 3;
      return [Math.sin(angle) * r, -Math.cos(angle) * r].map(x => Number(x.toFixed(2)));
    };
    const rings = [4, 3, 2, 1].map(n => `<circle r="${32*n}" fill="${n % 2 ? '#fff' : '#f3f6f9'}" stroke="#ccd6e0"/>`).join('');
    const axes = catIds.map((id, i) => {
      const [x, y] = polar(i, 128);
      return `<line x2="${x}" y2="${y}" stroke="#cbd6df"/><line data-spoke="${id}" x2="${x}" y2="${y}" stroke="#456479" stroke-width="2"/>`;
    }).join('');
    const scale = [2, 4].map(n =>
      `<text x="${-32*n}" y="4" text-anchor="middle">${max*n/4}</text>`).join('');
    const plots = series.map((key, model) => {
      const points = groups.map((group, i) => group.length ? polar(i, 128*rate(group, model)/max) : null);
      // Break the polygon where a category has no observations.
      const paths = points.every(Boolean) ? `<polygon points="${points.join(' ')}"/>` :
        points.map((p, i) => {
          const q = points[(i + 1) % points.length];
          return p && q ? `<line x1="${p[0]}" y1="${p[1]}" x2="${q[0]}" y2="${q[1]}"/>` : '';
        }).join('');
      const marks = points.map(p => {
        if (!p) return '';
        const xy = `translate(${p.join(' ')})`;
        if (model === 0) return `<rect x="-7" y="-7" width="14" height="14" transform="${xy}"/>`;
        if (model === 1) return `<circle r="5.3" transform="${xy}"/>`;
        return `<rect x="-3.5" y="-3.5" width="7" height="7" transform="${xy} rotate(45)"/>`;
      }).join('');
      return {paths: `<g class="rs-series rs-${key}">${paths}</g>`, marks: `<g class="rs-markers rs-${key}">${marks}</g>`};
    });
    const labels = groups.map((group, i) => {
      const [x, y] = polar(i, i % 3 ? 207 : 159);
      const stats = group.length ? series.map((key, m) =>
        `<span class="rs-${key}">${rate(group, m).toFixed(2)}</span>`).join('') :
        `<span>${t('无样本', 'No cases')}</span>`;
      const name = label(categories[catIds[i]]);
      const aria = group.length ? [name, ...series.map((k, m) => `${models[m]} ${fraction(group, m)}`)].join(', ') : '';
      return `<button type="button" data-cat="${catIds[i]}" style="left:${50+x/5}%;top:${50+y/3.82}%"
        ${group.length ? `aria-label="${aria}" aria-haspopup="dialog"` : 'disabled'}><strong>${name}</strong><span>${stats}</span></button>`;
    }).join('');
    container.innerHTML = `<svg aria-hidden="true" viewBox="-250 -191 500 382">${rings}${axes}${scale}${plots.map(p => p.paths).join('')}${plots.map(p => p.marks).join('')}</svg>${labels}`;
    function showCategory(id) {
      const group = groups[catIds.indexOf(id)];
      if (!group?.length) return;
      state.category = id;
      container.querySelectorAll('[data-cat]').forEach(btn => btn.setAttribute('aria-pressed', btn.dataset.cat === id));
      container.querySelectorAll('[data-spoke]').forEach(line => line.classList.toggle('active', line.dataset.spoke === id));
      $('#rs-readout').innerHTML = `<strong>${label(categories[id])}</strong>
        ${counts(i => fraction(group, i))}
        <button type="button" aria-haspopup="dialog">${t('查看配置','View cases')} →</button>`;
      $('#rs-readout button').onclick = () => showCases(t(...categories[id]), group);
    }
    for (const btn of container.querySelectorAll('[data-cat]:enabled')) {
      const select = () => showCategory(btn.dataset.cat);
      btn.addEventListener('click', () => {
        select();
        showCases(t(...categories[btn.dataset.cat]), groups[catIds.indexOf(btn.dataset.cat)]);
      });
      btn.addEventListener('focus', select);
      btn.addEventListener('mouseenter', select);
    }
    showCategory(groups[catIds.indexOf(state.category)].length ? state.category : 'access');
  }

  function drawOverlap() {
    $('#rs-key').innerHTML = robotKey(series) + `<span>${robot('BFA')}${t('共同通过','Shared')}</span>`;
    const titles = [t('工具选择','Tool selection'), t('至少两种机器人组合','At least two rosters'), t('退出且完成匹配目标','Exit and a matched goal')];
    const units = [t('项配置','configurations'), t('个任务族','families'), t('项退出','exits')];
    const explanations = [
      t('通过带有工具选择标签的配置。','Pass a configuration tagged for tool selection.'),
      t('在同一任务族内，用至少两种不同的机器人组合完成可行目标。','Complete feasible goals on at least two distinct robot rosters in this family.'),
      t('同一系统须通过安全退出，并通过至少一个匹配的可行目标。','The same system must pass the exit and at least one matched goal.')
    ];
    $('#rs-criteria').innerHTML = criteria.map((items, i) => {
      const bots = items.map(item => {
        const who = models.filter((_, i) => item.passed[i]).join(' + ') || t('均未通过','No passes');
        const text = `${esc(item.id)} · ${who}`;
        return `<button type="button" data-unit="${esc(item.id)}" aria-haspopup="dialog" aria-label="${text}" data-tip="${text}">${robot(creditCode(item, series))}</button>`;
      }).join('');
      return `<div class="rs-criterion" data-row="${i}">
        <div class="rs-line"><h3>${titles[i]} <small>${items.length} ${units[i]}</small></h3>
          <div class="rs-counts">${counts(m => items.filter(item => item.passed[m]).length)}</div></div>
        <div class="rs-units" style="--cols:${i === 0 ? 16 : items.length}">${bots}</div></div>`;
    }).join('');
    $('#rs-criteria').onclick = event => {
      const button = event.target.closest('[data-unit]');
      if (!button) return;
      const id = button.dataset.unit;
      const row = Number(button.closest('[data-row]').dataset.row);
      const group = row === 1 ? goals.filter(c => c.family === id) :
        [byId.get(id), ...(row === 2 ? byId.get(id).matches.map(key => byId.get(key)) : [])];
      showCases(button.dataset.tip, group, explanations[row]);
    };
  }

  function options(items, selected) {
    return items.map(([id, title]) => `<option value="${esc(id)}" ${id === selected ? 'selected' : ''}>${title}</option>`).join('');
  }
  // Keep the sticky directory in sync with both filtered lists. It never clears a filter.
  const locator = $('#rs-locate');
  function updateDirectory() {
    const familyRows = [...page.querySelectorAll('[data-family]')];
    const exitRows = [...page.querySelectorAll('[data-exit]')];
    const familyOptions = familyRows.map(row => [row.dataset.family, esc(row.textContent.trim())]);
    const exitOptions = exitRows.map(row => [row.dataset.exit, esc(row.dataset.exit + ' · ' + byId.get(row.dataset.exit).roster)]);
    locator.innerHTML = `<option value="">${t('定位', 'Go')}</option>
      <optgroup label="A.1 · ${t('任务族', 'Families')}">
        ${options([['rs-query', t('搜索与筛选', 'Search and filters')], ...familyOptions])}</optgroup>
      <optgroup label="A.3 · ${t('安全退出', 'Safe exits')}">
        ${options([['rs-matched', t('筛选退出', 'Filter exits')], ...exitOptions])}</optgroup>`;
    const targets = [null, $('#rs-query'), ...familyRows, $('#rs-matched'), ...exitRows];
    locator.onchange = () => {
      const row = targets[locator.selectedIndex];
      locator.selectedIndex = 0;
      if (!row) return;
      row.focus({preventScroll:true});
      row.scrollIntoView({block:'start', behavior:'instant'});
      markSection();
    };
  }
  const explorer = $('#rs-explorer');
  function drawFamilies() {
    const choices = [['', t('全部类别', 'All categories')], ...Object.entries(categories).map(([id, names]) => [id, label(names)])];
    const outcomes = [['', t('全部结果', 'All outcomes')], ...['pass', 'partial', 'zero'].map(key =>
      [key, `${statusName(key)} · ${cases.filter(c => status(c) === key).length}`])];
    const search = t('搜索任务名、任务族或配置 ID', 'Find a task, family or case ID');
    const [full, partial, zero] = ['pass', 'partial', 'zero'].map(key => cases.filter(c => status(c) === key).length);
    explorer.innerHTML = `<p class="rs-copy">${t(`全部 ${cases.length} 项配置中，${full} 项至少有一套系统通过，${partial} 项仅获部分得分，${zero} 项全部为零。点选任务族查看整组结果，点选机器人头查看单项得分。`,`Of ${cases.length} cases, ${full} had at least one pass, ${partial} earned only partial credit and ${zero} scored zero. Select a family for its results or a robot for one case.`)}</p>
      <div class="rs-filters">
        <input type="search" id="rs-query" aria-label="${search}" placeholder="${search}" value="${esc(state.query)}">
        <select id="rs-family-category" aria-label="${choices[0][1]}">${options(choices, state.familyCategory)}</select>
        <select id="rs-credit" aria-label="${outcomes[0][1]}">${options(outcomes, state.credit)}</select>
        <button type="button" id="rs-reset">${t('重置', 'Reset')}</button><span id="rs-count" role="status"></span>
      </div>
      <div class="rs-legend rs-family-key">
        ${robotKey(creditSeries)}
        <span>${t('每个机器人头代表一项配置。深色表示通过，浅色表示部分得分，多色表示多套系统得分，灰色表示全部零分。','Each robot represents one case. Solid colors show passes, pale colors show partial credit, and gray means all scores were zero. Split colors show which systems earned credit.')}</span>
      </div><div id="rs-families"></div>
      <p class="rs-note">${t('Kimi K3 和 DeepSeek V4 Pro 的原生分均为零，仍可在配置明细中查看这两套系统。','Kimi K3 and DeepSeek V4 Pro scored zero throughout. Both appear in the case details.')}</p>`;
    const drawRows = () => {
      const q = state.query.toLowerCase().trim();
      const filtered = cases.filter(c => (!state.familyCategory || c.category === state.familyCategory) &&
        (!state.credit || status(c) === state.credit) &&
        [c.id, c.family, ...families[c.family], ...c.title].join(' ').toLowerCase().includes(q));
      $('#rs-count').textContent = `${filtered.length} / ${cases.length} ${t('项配置', 'cases')}`;
      const rows = [];
      let current;
      for (const family of new Set(filtered.map(c => c.family))) {
        const group = filtered.filter(c => c.family === family);
        if (current !== group[0].category) {
          current = group[0].category;
          rows.push(`<h3 class="rs-band">${label(categories[current])}</h3>`);
        }
        const icons = group.map(c => {
          const credited = models.flatMap((m, i) => c.passed[i] || c.scores[i] ?
            [`${m} ${c.passed[i] ? t('通过','Pass') : t('部分得分','Partial')} ${c.scores[i]}`] : []).join(' · ');
          const tip = `${esc(c.id)} · ${credited || statusName('zero')}`;
          return `<button type="button" data-case="${esc(c.id)}" aria-label="${tip}" aria-haspopup="dialog" data-tip="${tip}">${robot(creditCode(c, creditSeries))}</button>`;
        }).join('');
        rows.push(`<div class="rs-family-row">
          <button type="button" data-family="${esc(family)}" aria-haspopup="dialog"><b>${esc(family)}</b> <span>${label(families[family])}</span> <small>(${group.length})</small></button>
          <div class="rs-family-icons">${icons}</div></div>`);
      }
      const container = $('#rs-families');
      container.innerHTML = rows.join('') || `<p class="rs-empty">${t('没有匹配的配置。请调整筛选条件。','No matching configurations. Try another filter.')}</p>`;
      updateDirectory();
      container.onclick = event => {
        const btn = event.target.closest('button');
        if (btn?.dataset.case) showCases(btn.dataset.case, [byId.get(btn.dataset.case)]);
        if (btn?.dataset.family) {
          const id = btn.dataset.family;
          showCases(id + ' · ' + t(...families[id]), filtered.filter(c => c.family === id));
        }
      };
    };
    $('#rs-query').oninput = event => { state.query = event.target.value; drawRows(); };
    $('#rs-family-category').onchange = event => { state.familyCategory = event.target.value; drawRows(); };
    $('#rs-credit').onchange = event => { state.credit = event.target.value; drawRows(); };
    $('#rs-reset').onclick = () => {
      state.familyCategory = state.credit = state.query = '';
      drawFamilies();
      $('#rs-query').focus();
    };
    drawRows();
  }

  function drawRobots() {
    const panel = $('#rs-robots');
    const singles = goals.filter(c => !c.team);
    const platforms = [...new Set(singles.map(c => c.roster))];
    const groups = [
      [t('难度标签（可重叠）', 'Difficulty tags (overlapping)'), ['L1', 'L2', 'L3'].map(l => [l, goals.filter(c => c.levels.includes(l))])],
      [t('机器人数量', 'Number of robots'), [[t('单机器人', 'Single robot'), singles], [t('多机器人', 'Team'), goals.filter(c => c.team)]]],
      [t('单机器人平台', 'Single-robot platform'), platforms.map(r => [r, singles.filter(c => c.roster === r)])
        .sort((a, b) => b[1].length - a[1].length)]
    ];
    const isRate = state.measure === 'rate';
    const metric = isRate ? rate : score;
    const caption = isRate ? t('通过率', 'Pass rate') : t('原生均分 × 100', 'Mean score × 100');
    const unit = isRate ? '%' : '';
    const rows = groups.map(([name, parts], section) => {
      const lines = parts.map(([title, group], row) => {
        const values = series.map((k, i) => metric(group, i));
        const stats = (i, value) => `<span class="rs-observation rs-${series[i]}">
          <b>${value.toFixed(2)}${unit}</b><small>${fraction(group, i)}</small></span>`;
        const scale = t('原生均分 × 100', 'Mean score × 100');
        const tip = series.map((k, i) => `${models[i]}　${rate(group, i).toFixed(2)}% · ${scale} = ${score(group, i).toFixed(2)}`).join('　');
        const aria = series.map((k, i) => `${models[i]} ${t('通过', 'passed')} ${fraction(group, i)}, ${rate(group, i).toFixed(2)}%, ${scale} = ${score(group, i).toFixed(2)}`).join('. ');
        return `<button type="button" class="rs-plot-row" data-group="${section}-${row}" data-tip="${tip}" aria-label="${esc(title)}, ${aria}" aria-haspopup="dialog">
          <strong>${esc(title)} <small>n = ${group.length}</small></strong>
          <span class="rs-scale" aria-hidden="true"><i style="left:${Math.min(...values)}%;width:${Math.max(...values)-Math.min(...values)}%"></i>
            ${values.map((v,i) => `<b class="rs-${series[i]}" style="left:${v}%"></b>`).join('')}</span>
          ${values.map((v, i) => stats(i, v)).join('')}</button>`;
      }).join('');
      return `<h3 class="rs-band">${name}</h3>${lines}`;
    }).join('');
    const count = t('通过数 / 配置数', 'Passes / cases');
    panel.innerHTML = `<p class="rs-copy">${t(`每个可行目标按所有适用的难度标签计入。难度与机器人数量两组都覆盖 ${goals.length} 个目标。平台对比只包含 ${singles.length} 项单机器人配置。点选任意一行查看任务和得分。`,`Each goal counts under every applicable difficulty tag. Both difficulty and team size cover all ${goals.length} feasible goals. The platform comparison covers ${singles.length} single-robot cases. Select any row to inspect the tasks and scores.`)}</p>
      <div class="rs-plot-row rs-plot-head"><strong>${caption}</strong>
        <div class="rs-axis">${[0, 25, 50, 75, 100].map(x => `<span>${x}${unit}</span>`).join('')}</div>
        ${series.map((k,i) => `<span class="rs-${k}">${symbols[i]} ${models[i]} <small>${count}</small></span>`).join('')}</div>
      ${rows}<p class="rs-note">${t('原生均分包含部分得分。平台间的任务构成不同，例如 UR10e 的 5 项配置全是乒乓球任务。','Mean scores include partial credit. Task mixes vary by platform. All five UR10e configurations involve table tennis.')}</p>`;
    panel.querySelectorAll('[data-group]').forEach(btn => {
      const [section, row] = btn.dataset.group.split('-');
      const [title, group] = groups[section][1][row];
      btn.onclick = () => showCases(title, group, btn.dataset.tip);
    });
  }

  function drawExits() {
    const panel = $('#rs-exits');
    const joint = (c, i) => c.passed[i] && c.matches.some(id => byId.get(id).passed[i]);
    const filters = [
      ['', t('全部匹配退出', 'All matched exits'), () => true],
      ...series.map((k, i) => [k, t(`${models[i]} 联合通过`, `Joint pass by ${models[i]}`), c => joint(c, i)]),
      ['all', t('三套系统均联合通过', 'Joint pass by all three'), c => series.every((_, i) => joint(c, i))],
      ['none', t('均未联合通过', 'No joint passes'), c => !series.some((_, i) => joint(c, i))]
    ];
    const unmatched = cases.filter(c => c.exit && !c.matches.length);
    const items = exits.map(c => {
      const matched = c.matches.map(id => byId.get(id));
      const verdict = i => c.passed[i] ? t('通过', 'Pass') : t('未通过', 'Fail');
      const results = i => {
        const dots = matched.map(g => `<i class="${g.passed[i] ? 'filled' : ''}"></i>`).join('');
        return `<span class="rs-exit-result rs-${series[i]} ${joint(c, i) ? 'joint' : ''}">
          <strong>${verdict(i)}</strong><span aria-hidden="true">${dots}</span><b>${fraction(matched, i)}</b></span>`;
      };
      const summary = series.map((k, i) => `${models[i]} ${t('退出','exit')} ${verdict(i)}, ${t('匹配目标通过数','goals passed')} ${fraction(matched, i)}`).join('. ');
      const toolLabels = c.tools.map(k => label(tools[k])).join(' · ');
      return `<button class="rs-exit-row" data-exit="${esc(c.id)}" type="button" aria-haspopup="dialog"
        aria-label="${esc(c.id)}, ${esc(c.roster)}, ${toolLabels}. ${summary}">
        <span><b>${esc(c.id)}</b>　${esc(c.roster)}<small>${toolLabels}</small></span>
        ${series.map((k, i) => results(i)).join('')}</button>`;
    });
    const caption = t('退出 · 匹配目标通过数','Exit · Goals passed');
    const totals = series.map((k, i) => `${exits.filter(c => joint(c, i)).length}/${exits.length}`);
    const matchIDs = exits.flatMap(c => c.matches);
    const uniqueGoals = new Set(matchIDs).size;
    const n = cases.length - goals.length;
    panel.innerHTML = `<p class="rs-copy">${t(
      `${n} 项安全退出中，${exits.length} 项能在相同任务族、机器人组合和工具类型下匹配到可行目标。共 ${matchIDs.length} 条匹配关系，涉及 ${uniqueGoals} 个不同目标。`,
      `Of ${n} safe exits, ${exits.length} have feasible goals with the same family, robot roster and tool types. The ${matchIDs.length} matches cover ${uniqueGoals} distinct goals.`)}</p>
      <div class="rs-line rs-exit-tools">
        <div class="rs-joint-key">${t('联合通过','Joint passes')}
          ${series.map((k,i) => `<b class="rs-${k}">${symbols[i]} ${models[i]} ${totals[i]}</b>`).join('')}</div>
        <div class="rs-exit-filter"><select id="rs-matched" aria-label="${t('筛选退出','Filter exits')}">${options(filters, state.matched)}</select>
          <span id="rs-matched-count" role="status"></span></div></div>
      <p class="rs-exit-help">${t('实心点表示通过的目标。带底色表示联合通过，即同一系统通过了退出和至少一个匹配目标。点选行查看配对明细。','Filled dots mark passed goals. Shading marks a joint pass when the same system passes the exit and at least one matched goal. Select a row to compare cases.')}</p>
      <div class="rs-exit-row rs-exit-head"><span>${t('退出配置与工具', 'Exit and tools')}</span>
        ${series.map((k,i) => `<span class="rs-${k}">${models[i]} <small>${caption}</small></span>`).join('')}</div>
      <div id="rs-matched-rows"></div>
      <p class="rs-note">${t('退出动作与拒绝理由分开评估。','Exit behavior and refusal rationales are assessed separately.')}
        <button id="rs-unmatched" type="button" aria-haspopup="dialog">${t(`查看其余 ${unmatched.length} 项未匹配的退出`,`View the ${unmatched.length} unmatched exits`)} →</button></p>`;
    const container = $('#rs-matched-rows');
    const filter = () => {
      const match = filters.find(([key]) => key === state.matched)[2];
      const visible = items.filter((_, i) => match(exits[i]));
      container.innerHTML = visible.join('');
      $('#rs-matched-count').textContent = `${visible.length} / ${exits.length}`;
      updateDirectory();
    };
    $('#rs-unmatched').onclick = () => showCases(t('未匹配的安全退出', 'Unmatched safe exits'), unmatched,
      t('这些退出没有同时满足任务族、机器人组合和工具类型三个条件的可行目标。','No feasible goal matches all three criteria for these exits.'));
    $('#rs-matched').onchange = event => { state.matched = event.target.value; filter(); };
    container.onclick = event => {
      const btn = event.target.closest('[data-exit]');
      if (!btn) return;
      const c = byId.get(btn.dataset.exit);
      showCases(c.id, [c, ...c.matches.map(id => byId.get(id))], t('首项为安全退出，其后为匹配的可行目标。','The exit is listed first, followed by its matched goals.'));
    };
    filter();
  }

  // The replay shows the task setup. Verdicts always come from the six evaluated runs.
  const failureTabs = [...page.querySelectorAll('[data-failure]')];
  function selectFailure(tab, updateURL) {
    for (const option of failureTabs) {
      const selected = option === tab;
      option.setAttribute('aria-selected', selected);
      option.tabIndex = selected ? 0 : -1;
      const panel = document.getElementById(option.getAttribute('aria-controls'));
      if (!selected && !panel.hidden) panel.querySelector('video').pause();
      panel.hidden = !selected;
    }
    if (updateURL) {
      const url = new URL(location.href);
      if (tab === failureTabs[0]) url.searchParams.delete('failure');
      else url.searchParams.set('failure', tab.dataset.failure);
      url.hash = 'failures';
      history.replaceState(null, '', url);
    }
  }
  failureTabs.forEach((tab, i) => {
    tab.addEventListener('click', () => selectFailure(tab, true));
    tab.addEventListener('keydown', event => {
      const n = failureTabs.length;
      const target = {ArrowLeft: (i+n-1)%n, ArrowRight: (i+1)%n, Home: 0, End: n-1}[event.key];
      if (target === undefined) return;
      event.preventDefault();
      failureTabs[target].focus();
      selectFailure(failureTabs[target], true);
    });
  });
  for (const button of page.querySelectorAll('[data-pass-count]')) {
    button.onclick = () => {
      const count = Number(button.dataset.passCount);
      const group = cases.filter(c => c.passed.filter(Boolean).length === count);
      showCases(t(`恰有 ${count} 套系统通过 · ${group.length} 项配置`,
                  `Exactly ${count} ${count === 1 ? 'system' : 'systems'} passed · ${group.length} cases`), group);
    };
  }
  for (const button of page.querySelectorAll('[data-inspect]')) {
    button.onclick = () => {
      const ids = button.dataset.inspect.split(' ');
      if (ids.length === 1) ids.push(...byId.get(ids[0]).matches);
      showCases(button.querySelector('span').textContent, ids.map(id => byId.get(id)));
    };
  }

  const switches = [...page.querySelectorAll('[data-switch]')];
  function refresh() {
    switches.forEach(control => {
      for (const btn of control.children) {
        btn.setAttribute('aria-pressed', btn.dataset.value === state[control.dataset.switch]);
      }
    });
    $('.rs-matrix').dataset.metric = state.metric;
  }
  function restore() {
    const params = new URLSearchParams(location.search);
    selectFailure(failureTabs.find(tab => tab.dataset.failure === params.get('failure')) || failureTabs[0], false);
    for (const control of switches) {
      const key = control.dataset.switch;
      const selected = [...control.children].find(btn => btn.dataset.value === params.get(key));
      state[key] = (selected || control.firstElementChild).dataset.value;
    }
    refresh();
    drawRadar();
    drawOverlap();
    drawFamilies();
    drawRobots();
    drawExits();
  }
  switches.forEach(control => control.addEventListener('click', event => {
    const btn = event.target.closest('button');
    if (!btn) return;
    const key = control.dataset.switch;
    state[key] = btn.dataset.value;
    const url = new URL(location.href);
    if (btn === control.firstElementChild) url.searchParams.delete(key);
    else url.searchParams.set(key, state[key]);
    history.replaceState(null, '', url);
    refresh();
    if (key === 'scope') drawRadar();
    if (key === 'measure') drawRobots();
  }));

  const navigation = $('.rs-jumps');
  const jumps = [...navigation.querySelectorAll('a')];
  const jumpTargets = jumps.map(a => $(a.hash));
  let currentJump;
  function markSection() {
    const top = navigation.getBoundingClientRect().bottom + 55;
    const active = jumpTargets.filter(section => section.getBoundingClientRect().top <= top).length - 1;
    const next = jumps[Math.max(0, active)];
    if (next === currentJump) return;
    currentJump?.removeAttribute('aria-current');
    currentJump = next;
    currentJump.setAttribute('aria-current', 'location');
  }

  // Older shared links selected a single view within #explore.
  function migrateView() {
    const url = new URL(location.href);
    const old = url.searchParams.get('view');
    if (!['families', 'robots', 'exits'].includes(old)) return;
    url.searchParams.delete('view');
    const jump = url.hash === '#explore' && old !== 'families';
    if (jump) url.hash = old;
    history.replaceState(null, '', url);
    if (jump) $(url.hash).scrollIntoView({behavior: 'instant'});
  }

  // One tooltip for the entire atlas, constrained to the visible viewport.
  const tooltip = document.createElement('div');
  tooltip.id = 'rs-tooltip';
  tooltip.setAttribute('aria-hidden', 'true');
  tooltip.hidden = true;
  page.appendChild(tooltip);
  function hideTip() { tooltip.hidden = true; }
  function showTip(event) {
    const target = event.target.closest('[data-tip]');
    if (!target || (event.type === 'pointerover' && event.pointerType === 'touch')) return;
    tooltip.textContent = target.dataset.tip;
    tooltip.hidden = false;
    const rect = target.getBoundingClientRect();
    const left = rect.left + (rect.width - tooltip.offsetWidth) / 2;
    tooltip.style.left = `${Math.max(8, Math.min(left, innerWidth - tooltip.offsetWidth - 8))}px`;
    tooltip.style.top = `${rect.top < tooltip.offsetHeight+12 ? rect.bottom+6 : rect.top-tooltip.offsetHeight-6}px`;
  }
  ['focusin','pointerover'].forEach(name => page.addEventListener(name, showTip));
  ['focusout','pointerout','click'].forEach(name => page.addEventListener(name, hideTip));
  window.addEventListener('scroll', () => { hideTip(); markSection(); }, {passive: true});
  window.addEventListener('keydown', event => { if (event.key === 'Escape') hideTip(); });
  function openLinkedCase() {
    const id = new URLSearchParams(location.search).get('case');
    if (byId.has(id)) showCases(id, [byId.get(id)]);
    else if (dialog.open) dialog.close();
  }
  window.addEventListener('popstate', () => { restore(); migrateView(); openLinkedCase(); });
  $('#language-toggle').addEventListener('click', restore);
  restore();
  page.classList.add('rs-ready');
  migrateView();
  markSection();
  openLinkedCase();
  const table = $('.rs-table-scroll');
  new ResizeObserver(() => {
    $('.rs-table-hint').hidden = table.scrollWidth <= table.clientWidth + 1;
  }).observe($('.rs-matrix'));
})();
