import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { families, parseCsv, renderMobsPage } from './mobs.js';

describe('mob list page', () => {
  const csv = readFileSync('docs/mobs.csv', 'utf8');
  it('parses every row with a status', () => {
    const rows = parseCsv(csv);
    expect(rows.length).toBeGreaterThan(100);
    for (const r of rows) expect(r.Status, r['Mob family']).toMatch(/^(done|have \(basic\)|to do|later\b.*)$/);
  });
  it('groups every form of a mob, the base included', () => {
    const kobold = families(parseCsv(csv)).find(f => f.name === 'Kobold');
    expect(kobold?.forms.map(v => v['Mob family'])).toEqual(expect.arrayContaining(['Kobold (digger)', 'Kobold (taskmaster)']));
  });
  it('renders a page', () => {
    const html = renderMobsPage(csv);
    expect(html).toContain('Murloc');
    expect(html).toContain('Taskmaster');
  });
});
