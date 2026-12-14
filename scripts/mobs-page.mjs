// Turns Steve's ranked mob list (docs/mobs.csv) into a page that reads well on a phone: mobs.html on the deployed
// site, made fresh by every build (vite.config.ts), so it never falls behind the CSV. Not part of the game.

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
const statusOf = r => /^done/i.test(r.Status) ? 'done' : /basic/i.test(r.Status) ? 'basic' : 'todo';
const tierLetter = r => (r['Iconic tier'] || '').split(' ')[0];
const PRIORITY = { High: 0, Medium: 1, Low: 2 };

/** Groups the rows into families: the first row of each rank is the mob, the rest of that rank its variants. */
export function families(rows) {
  const out = [];
  for (const r of rows) {
    const last = out[out.length - 1];
    if (last && last.mob['Iconic rank'] === r['Iconic rank'] && r['Iconic rank'] !== '') last.variants.push(r);
    else out.push({ mob: r, variants: [] });
  }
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

const STATUS_LABEL = { done: '✓ done', basic: 'basic: to rebuild', todo: '' };

function card(r, { variant = false, note = '' } = {}) {
  const st = statusOf(r);
  const name = variant ? (r['Mob family'].match(/\(([^)]*)\)/)?.[1] ?? r['Mob family']) : r['Mob family'];
  const pri = r.Priority && r.Priority !== 'Done' ? `<span class="pill p-${esc(r.Priority.toLowerCase())}">${esc(r.Priority)}</span>` : '';
  const diff = (r['Revised difficulty'] || r.Difficulty || '').split(' ')[0];
  const label = [STATUS_LABEL[st], note].filter(Boolean).join(' · ');
  return `<details class="card ${st}${variant ? ' variant' : ''}"${variant ? ` data-done="${st === 'done' ? 1 : 0}" data-pri="${PRIORITY[r.Priority] ?? 3}"` : ''}>
<summary><span class="rank">${variant ? '' : esc(r['Iconic rank'])}</span><span class="name">${esc(name)}${label ? `<span class="st">${esc(label)}</span>` : ''}</span>${pri}${diff && diff !== 'Done' ? `<span class="diff">${esc(diff)}</span>` : ''}</summary>
${details(r)}</details>`;
}

/** The whole page, from the CSV's text. */
export function renderMobsPage(csvText, builtAt = '') {
  const fams = families(parseCsv(csvText));
  const all = fams.flatMap(f => [f.mob, ...f.variants]);
  const count = s => all.filter(r => statusOf(r) === s).length;

  // One list by rank. A family counts as finished when the mob and all its variants are done (hidden unless
  // "Show completed"); a finished mob with variants still to do stays, saying so. Variants fold under a toggle.
  const list = fams.map(f => {
    const open = f.variants.filter(v => statusOf(v) !== 'done');
    const done = f.variants.length - open.length;
    const finished = statusOf(f.mob) === 'done' && open.length === 0;
    const note = statusOf(f.mob) === 'done' && open.length ? `${open.length} variant${open.length > 1 ? 's' : ''} to do` : '';
    const pri = Math.min(...[statusOf(f.mob) !== 'done' ? f.mob : null, ...open].filter(Boolean).map(r => PRIORITY[r.Priority] ?? 3), 3);
    const toggle = f.variants.length
      ? `<button class="vt" aria-expanded="false">▸ Variants: ${[open.length && `${open.length} to do`, done && `${done} done`].filter(Boolean).join(', ')}</button><div class="vars" hidden>${f.variants.map(v => card(v, { variant: true })).join('')}</div>`
      : '';
    return `<div class="fam" data-pri="${pri}" data-done="${finished ? 1 : 0}">${card(f.mob, { note })}${toggle}</div>`;
  });

  return `<!DOCTYPE html>
<html lang="en-GB"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#16130f">
<title>Questfall mob list</title>
<style>
:root { color-scheme: dark; --bg:#16130f; --card:#221d17; --line:#3a3128; --text:#eee4d4; --dim:#a8998a; --gold:#e0b65a; }
* { box-sizing: border-box; }
body { margin:0; background:var(--bg); color:var(--text); font:16px/1.4 system-ui, -apple-system, sans-serif; padding:12px 12px 40px; max-width:640px; margin-inline:auto; }
h1 { font-size:22px; margin:4px 0 2px; color:var(--gold); }
.sub { color:var(--dim); font-size:13px; }
.filters { display:flex; gap:6px; flex-wrap:wrap; align-items:center; position:sticky; top:0; background:var(--bg); padding:8px 0; z-index:1; }
.filters button { min-height:44px; padding:0 14px; border-radius:22px; border:1px solid var(--line); background:var(--card); color:var(--text); font-size:15px; }
.filters button.on { background:var(--gold); color:#1a140c; border-color:var(--gold); font-weight:600; }
.filters label { display:flex; align-items:center; gap:8px; min-height:44px; padding:0 4px; font-size:15px; }
.filters input { width:22px; height:22px; accent-color:var(--gold); }
.fam { margin-bottom:8px; }
.card { background:var(--card); border:1px solid var(--line); border-radius:10px; }
.card.done { opacity:.7; }
.card.variant { margin:4px 0 0 22px; }
summary { list-style:none; display:flex; align-items:center; gap:8px; min-height:48px; padding:6px 12px; cursor:pointer; }
summary::-webkit-details-marker { display:none; }
.rank { min-width:30px; color:var(--gold); font-weight:700; font-variant-numeric:tabular-nums; }
.name { flex:1; font-weight:600; }
.st { display:block; font-weight:400; font-size:12px; color:var(--dim); }
.done > summary .st { color:#7fc48a; }
.pill { font-size:12px; padding:2px 8px; border-radius:10px; }
.p-high { background:#6b2a22; color:#ffd3c8; } .p-medium { background:#5a4a1f; color:#f5e3a8; } .p-low { background:#2f3a2c; color:#cfe3c6; }
.diff { font-size:12px; color:var(--dim); min-width:12px; text-align:right; }
dl { margin:0; padding:0 12px 10px 50px; font-size:14px; display:grid; grid-template-columns:auto 1fr; gap:4px 10px; }
dt { color:var(--dim); } dd { margin:0; }
.vt { display:block; margin:2px 0 0 22px; min-height:44px; padding:0 12px; background:none; border:none; color:var(--gold); font-size:14px; text-align:left; }
.hide { display:none !important; }
.key { color:var(--dim); font-size:12px; margin-top:24px; }
</style></head><body>
<h1>Questfall mobs</h1>
<div class="sub">${count('todo')} to do · ${count('basic')} basic (in game, to rebuild) · ${count('done')} done${builtAt ? ` · updated ${esc(builtAt.slice(0, 10))}` : ''}</div>
<div class="filters">
<button class="on" data-f="9">All</button><button data-f="0">High</button><button data-f="1">High + Medium</button>
<label><input type="checkbox" id="showDone"> Show completed</label>
</div>
<div id="list">${list.join('\n')}</div>
<p class="key">Tap a mob for its details, and "Variants" for its casters, elites and bosses. Ranked by how iconic it is; the pill is priority, the letter build difficulty (A direct, B reshape, C new rig). From docs/mobs.csv.</p>
<script>
let maxPri = 9;
const showDone = document.getElementById('showDone');
function apply() {
  document.querySelectorAll('.fam').forEach(f => f.classList.toggle('hide', (f.dataset.done === '1' && !showDone.checked) || +f.dataset.pri > maxPri));
  document.querySelectorAll('.variant').forEach(v => v.classList.toggle('hide', v.dataset.done === '1' && !showDone.checked));
}
for (const b of document.querySelectorAll('.filters button')) b.onclick = () => {
  document.querySelectorAll('.filters button').forEach(x => x.classList.toggle('on', x === b));
  maxPri = +b.dataset.f; apply();
};
showDone.onchange = apply;
for (const t of document.querySelectorAll('.vt')) t.onclick = () => {
  const open = t.getAttribute('aria-expanded') !== 'true';
  t.setAttribute('aria-expanded', open); t.textContent = (open ? '▾' : '▸') + t.textContent.slice(1);
  t.nextElementSibling.hidden = !open;
};
apply();
</script>
</body></html>
`;
}
