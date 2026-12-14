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

function card(r, { variant = false, extra = '' } = {}) {
  const st = statusOf(r);
  const name = variant ? (r['Mob family'].match(/\(([^)]*)\)/)?.[1] ?? r['Mob family']) : r['Mob family'];
  const pri = r.Priority && r.Priority !== 'Done' ? `<span class="pill p-${esc(r.Priority.toLowerCase())}">${esc(r.Priority)}</span>` : '';
  const diff = (r['Revised difficulty'] || r.Difficulty || '').split(' ')[0];
  return `<details class="card ${st}${variant ? ' variant' : ''}" data-priority="${esc(r.Priority)}">
<summary>${variant ? '<span class="rank">↳</span>' : `<span class="rank">${esc(r['Iconic rank'])}</span>`}<span class="name">${esc(name)}${st !== 'todo' ? `<span class="st">${st === 'done' ? '✓ done' : 'basic'}</span>` : ''}</span>${pri}${diff && diff !== 'Done' ? `<span class="diff">${esc(diff)}</span>` : ''}</summary>
${details(r)}${extra}</details>`;
}

/** The whole page, from the CSV's text. */
export function renderMobsPage(csvText, builtAt = '') {
  const fams = families(parseCsv(csvText));
  const all = fams.flatMap(f => [f.mob, ...f.variants]);
  const count = s => all.filter(r => statusOf(r) === s).length;

  // To do: each family with anything left to do, by rank; a built mob shows only as the parent of its open variants.
  const todo = fams.filter(f => [f.mob, ...f.variants].some(r => statusOf(r) === 'todo')).map(f => {
    const open = f.variants.filter(v => statusOf(v) === 'todo');
    const parentOpen = statusOf(f.mob) === 'todo';
    const pri = Math.min(...[parentOpen ? f.mob : null, ...open].filter(Boolean).map(r => PRIORITY[r.Priority] ?? 3));
    return `<div class="fam" data-pri="${pri}" data-tier="${esc(tierLetter(f.mob))}">${card(f.mob)}${open.map(v => card(v, { variant: true })).join('')}</div>`;
  });
  // Basic and done: flat, by rank, variants under their full name ("Harpy (caster)").
  const groupOf = s => all.filter(r => statusOf(r) === s).map(r => card(r));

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
.sub { color:var(--dim); font-size:13px; margin-bottom:12px; }
h2 { font-size:17px; margin:20px 0 8px; }
.filters { display:flex; gap:6px; flex-wrap:wrap; position:sticky; top:0; background:var(--bg); padding:8px 0; z-index:1; }
.filters button { min-height:44px; padding:0 14px; border-radius:22px; border:1px solid var(--line); background:var(--card); color:var(--text); font-size:15px; }
.filters button.on { background:var(--gold); color:#1a140c; border-color:var(--gold); font-weight:600; }
.fam { margin-bottom:8px; }
.card { background:var(--card); border:1px solid var(--line); border-radius:10px; margin-bottom:4px; }
.card.variant { margin-left:22px; }
summary { list-style:none; display:flex; align-items:center; gap:8px; min-height:48px; padding:6px 12px; cursor:pointer; }
summary::-webkit-details-marker { display:none; }
.rank { min-width:30px; color:var(--gold); font-weight:700; font-variant-numeric:tabular-nums; }
.name { flex:1; font-weight:600; }
.st { font-weight:400; font-size:12px; color:var(--dim); margin-left:8px; }
.done .st { color:#7fc48a; }
.pill { font-size:12px; padding:2px 8px; border-radius:10px; }
.p-high { background:#6b2a22; color:#ffd3c8; } .p-medium { background:#5a4a1f; color:#f5e3a8; } .p-low { background:#2f3a2c; color:#cfe3c6; }
.diff { font-size:12px; color:var(--dim); min-width:12px; text-align:right; }
dl { margin:0; padding:0 12px 10px 50px; font-size:14px; display:grid; grid-template-columns:auto 1fr; gap:4px 10px; }
dt { color:var(--dim); } dd { margin:0; }
details.group > summary { background:var(--card); border:1px solid var(--line); border-radius:10px; font-weight:600; margin:16px 0 8px; }
details.group[open] > summary { border-color:var(--gold); }
.hide { display:none; }
.key { color:var(--dim); font-size:12px; margin-top:24px; }
</style></head><body>
<h1>Questfall mobs</h1>
<div class="sub">${count('todo')} to do · ${count('basic')} basic · ${count('done')} done${builtAt ? ` · updated ${esc(builtAt.slice(0, 10))}` : ''}</div>
<h2>Next to plan</h2>
<div class="filters">
<button class="on" data-f="all">All</button><button data-f="0">High</button><button data-f="1">High + Medium</button>
</div>
<div id="todo">${todo.join('\n')}</div>
<details class="group"><summary>Basic: in game, to rebuild (${count('basic')})</summary>${groupOf('basic').join('\n')}</details>
<details class="group"><summary>Done (${count('done')})</summary>${groupOf('done').join('\n')}</details>
<p class="key">Tap a mob for its details. Ranked by how iconic it is; the pill is priority, the letter build difficulty (A direct, B reshape, C new rig). From docs/mobs.csv.</p>
<script>
for (const b of document.querySelectorAll('.filters button')) b.onclick = () => {
  document.querySelectorAll('.filters button').forEach(x => x.classList.toggle('on', x === b));
  const max = b.dataset.f === 'all' ? 9 : +b.dataset.f;
  document.querySelectorAll('#todo .fam').forEach(f => f.classList.toggle('hide', +f.dataset.pri > max));
};
</script>
</body></html>
`;
}
