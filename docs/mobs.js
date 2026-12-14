// Steve's ranked mob list (docs/mobs.csv) as a page that reads well on a phone: docs/mobs.html loads this, which
// fetches the CSV from main on GitHub, so it is never behind. Served by raw.githack.com, not GitHub Pages: on Pages
// it would sit inside the installed game's scope and Android would open it in the game.
const CSV_URL = 'https://raw.githubusercontent.com/stephen-gale/questfall/main/docs/mobs.csv';

/** Parses CSV text (quoted fields, doubled quotes, commas and newlines inside quotes) into objects keyed by header. */
export function parseCsv(text) {
  const rows = [];
  let row = [], field = '', quoted = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quoted) {
      if (c === '"' && text[i + 1] === '"') { field += '"'; i++; }
      else if (c === '"') quoted = false;
      else field += c;
    } else if (c === '"') quoted = true;
    else if (c === ',') { row.push(field); field = ''; }
    else if (c === '\n' || c === '\r') {
      if (c === '\r' && text[i + 1] === '\n') i++;
      row.push(field); field = '';
      if (row.some(f => f !== '')) rows.push(row);
      row = [];
    } else field += c;
  }
  row.push(field);
  if (row.some(f => f !== '')) rows.push(row);
  const [head, ...body] = rows;
  return body.map(r => Object.fromEntries(head.map((h, i) => [h.trim(), (r[i] ?? '').trim()])));
}

const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const statusOf = r => /^done/i.test(r.Status) ? 'done' : /^later/i.test(r.Status) ? 'later' : /basic/i.test(r.Status) ? 'basic' : 'todo'; // (later: Steve has put it off)
const tierLetter = r => (r['Iconic tier'] || '').split(' ')[0];
const PRIORITY = { High: 0, Medium: 1, Low: 2 };

/** Groups the rows by rank into families. A family with more than one form (its rows named "Family (role)", the
 *  base form included, e.g. Naga (tidewarden) and Naga (caster)) shows as a header over its forms. */
export function families(rows) {
  const out = [];
  for (const r of rows) {
    const last = out[out.length - 1];
    if (last && r['Iconic rank'] !== '' && last.forms[0]['Iconic rank'] === r['Iconic rank']) last.forms.push(r);
    else out.push({ forms: [r] });
  }
  for (const f of out) f.name = f.forms.length > 1 ? f.forms[0]['Mob family'].replace(/\s*\(.*$/, '') : f.forms[0]['Mob family'];
  return out;
}

function details(r) {
  const bits = [
    ['Why', r['Why familiar']],
    ['Where', r['Vanilla examples / where']],
    ['Build', r['Build approach']],
    ['Base', [r['Best KayKit base'], r['Recommended source'] && `(${r['Recommended source']})`].filter(Boolean).join(' ')],
    ['Fallback', /^not needed/i.test(r['Quaternius fallback']) ? '' : r['Quaternius fallback']],
    ['Difficulty', r['Revised difficulty'] || r.Difficulty],
    ['Phase', r['Build phase']],
    ['In game', r['In game as']],
    ['Done on', r['Done on']],
  ].filter(([, v]) => v);
  return `<dl>${bits.map(([k, v]) => `<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`).join('')}</dl>`;
}

const STATUS_LABEL = { done: '✓ done', basic: 'basic: to rebuild', todo: '', later: 'later' };

function card(r, { variant = false } = {}) {
  const st = statusOf(r);
  const role = r['Mob family'].match(/\(([^)]*)\)/)?.[1];
  const name = variant && role ? role[0].toUpperCase() + role.slice(1) : r['Mob family'];
  const pri = r.Priority && r.Priority !== 'Done' ? `<span class="pill p-${esc(r.Priority.toLowerCase())}">${esc(r.Priority)}</span>` : '';
  const diff = (r['Revised difficulty'] || r.Difficulty || '').split(' ')[0];
  const label = STATUS_LABEL[st];
  return `<details class="card ${st}${variant ? ' variant' : ''}"${variant ? ` data-done="${st === 'done' ? 1 : 0}" data-pri="${PRIORITY[r.Priority] ?? 3}"` : ''}>
<summary><span class="rank">${variant ? '' : esc(r['Iconic rank'])}</span><span class="name">${esc(name)}${label ? `<span class="st">${esc(label)}</span>` : ''}</span>${pri}${diff && diff !== 'Done' ? `<span class="diff">${esc(diff)}</span>` : ''}</summary>
${details(r)}</details>`;
}

/** The whole page, from the CSV's text. */
export function renderMobsPage(csvText) {
  const fams = families(parseCsv(csvText));
  // Core forms (Form "core": chosen per family by what was commonplace and iconic in Classic WoW, often one melee and one caster) and single-form mobs make the checklist;
  // Form "extra" rows are optional variants, kept for browsing under "More variants" and never holding a mob back.
  const extra = r => /^extra/i.test(r.Form || '');
  const core = fams.flatMap(f => f.forms.filter(r => !extra(r)));
  const extras = fams.flatMap(f => f.forms.filter(extra));
  const count = (rows, s) => rows.filter(r => statusOf(r) === s).length;

  // One list by rank. A family is finished when its core forms are done (hidden unless "Show completed"). A family
  // with several core forms is a header that folds them away; tap it to see them.
  const list = fams.map(f => {
    const forms = f.forms.filter(r => !extra(r));
    if (!forms.length) return '';
    const more = f.forms.length - forms.length;
    const open = forms.filter(r => !['done', 'later'].includes(statusOf(r)));
    const pri = Math.min(...open.map(r => PRIORITY[r.Priority] ?? 3), 3);
    const finished = open.length === 0;
    const attrs = `class="fam" data-cat="${esc(f.forms[0].Category)}" data-done="${finished ? 1 : 0}"`;
    if (forms.length === 1 && !more) return `<div ${attrs}>${card(forms[0])}</div>`;
    const done = count(forms, 'done');
    const label = [finished ? `✓ all ${forms.length} forms done` : `${done} of ${forms.length} forms done`,
      more && `${more} more in More variants`].filter(Boolean).join(' · ');
    const p = ['High', 'Medium', 'Low'][pri];
    return `<div ${attrs}><button class="card head${finished ? ' done' : ''}" aria-expanded="false"><span class="rank">${esc(f.forms[0]['Iconic rank'])}</span><span class="name">${esc(f.name)}<span class="st">${esc(label)}</span></span>${p ? `<span class="pill p-${p.toLowerCase()}">${p}</span>` : ''}<span class="chev">▸</span></button><div class="vars" hidden>${forms.map(v => card(v, { variant: true })).join('')}</div></div>`;
  });

  // More variants: the optional extras, by family, for picking one to add.
  const moreList = fams.filter(f => f.forms.some(extra)).map(f => `<div class="fam" data-cat="${esc(f.forms[0].Category)}"><h3>${esc(f.forms[0]['Iconic rank'])} ${esc(f.name)}</h3>${f.forms.filter(extra).map(v => card(v, { variant: true })).join('')}</div>`);

  const cats = [...fams.reduce((m, f) => m.set(f.forms[0].Category, (m.get(f.forms[0].Category) ?? 0) + 1), new Map())]
    .sort((x, y) => y[1] - x[1]);
  return `<h1>Questfall mobs</h1>
<div class="sub">${count(core, 'todo')} to do · ${count(core, 'basic')} basic (in game, to rebuild) · ${count(core, 'done')} done${count(core, 'later') ? ` · ${count(core, 'later')} later` : ''} · ${extras.length} more variants</div>
<div class="filters">
<button id="filterBtn" aria-expanded="false">Filter</button>
<label><input type="checkbox" id="showDone"> Show completed</label>
</div>
<div id="cats" hidden><div class="catbar"><button data-all="1">Show all</button><button data-all="0">Hide all</button></div>
${cats.map(([c, n]) => `<label class="cat"><input type="checkbox" value="${esc(c)}" checked> ${esc(c)} <span>${n}</span></label>`).join('')}</div>
<div id="list">${list.join('\n')}</div>
<details class="group" id="more"><summary>More variants (${extras.length}: ${count(extras, 'done')} built)</summary>
<p class="key">Optional extras (elites, bosses, archers, healers). A mob is done once its core forms are (often a melee and a caster); build any of these when you want more.</p>
${moreList.join('\n')}</details>
<p class="key">Tap a mob for its details; a family with several forms opens to show them. Ranked by how iconic it is; the pill is priority, the letter build difficulty (A direct, B reshape, C new rig). From docs/mobs.csv.</p>`;
}

/** Wires the category filter, the "Show completed" box and the family headers. Choices are remembered. */
export function wire(document) {
  const one = q => document.querySelector(q), all = q => [...document.querySelectorAll(q)];
  const showDone = one('#showDone'), boxes = all('#cats input'), btn = one('#filterBtn'), panel = one('#cats');
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem('mobs-filter') || '{}'); } catch { /* none */ }
  showDone.checked = !!saved.done;
  for (const b of boxes) b.checked = !(saved.hidden || []).includes(b.value);
  function apply() {
    const hidden = boxes.filter(b => !b.checked).map(b => b.value);
    all('.fam').forEach(f => f.classList.toggle('hide', (f.dataset.done === '1' && !showDone.checked) || hidden.includes(f.dataset.cat)));
    all('.variant').forEach(v => v.classList.toggle('hide', v.dataset.done === '1' && !showDone.checked));
    all('#more .fam').forEach(f => { if (!f.querySelector('.variant:not(.hide)')) f.classList.add('hide'); });
    btn.textContent = hidden.length ? `Filter (${hidden.length} hidden)` : 'Filter';
    btn.classList.toggle('on', hidden.length > 0);
    try { localStorage.setItem('mobs-filter', JSON.stringify({ done: showDone.checked, hidden })); } catch { /* fine */ }
  }
  btn.onclick = () => { const open = panel.hidden; panel.hidden = !open; btn.setAttribute('aria-expanded', open); };
  for (const b of all('.catbar button')) b.onclick = () => { boxes.forEach(x => { x.checked = b.dataset.all === '1'; }); apply(); };
  boxes.forEach(b => { b.onchange = apply; });
  showDone.onchange = apply;
  for (const t of all('.head')) t.onclick = () => {
    const open = t.getAttribute('aria-expanded') !== 'true';
    t.setAttribute('aria-expanded', open); t.nextElementSibling.hidden = !open;
  };
  apply();
}

// In the browser: fetch the list from GitHub (always the latest on main) and show it.
if (typeof document !== 'undefined' && document.getElementById('app')) {
  const app = document.getElementById('app');
  fetch(CSV_URL, { cache: 'no-store' }).then(r => { if (!r.ok) throw new Error(r.status); return r.text(); })
    .then(t => { app.innerHTML = renderMobsPage(t); wire(document); })
    .catch(e => { app.textContent = `Couldn't load the mob list (${e.message}).`; });
}
