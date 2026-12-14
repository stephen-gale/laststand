import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { families, parseCsv, renderMobsPage } from './mobs-page.mjs';

describe('mob list page', () => {
  const csv = readFileSync('docs/mobs.csv', 'utf8');
  it('parses every row with a status', () => {
    const rows = parseCsv(csv);
    expect(rows.length).toBeGreaterThan(100);
    for (const r of rows) expect(r.Status, r['Mob family']).toMatch(/^(done|have \(basic\)|to do)$/);
  });
  it('puts variants under their mob', () => {
    const kobold = families(parseCsv(csv)).find(f => f.mob['Mob family'] === 'Kobold (digger)');
    expect(kobold?.variants.map(v => v['Mob family'])).toContain('Kobold (taskmaster)');
  });
  it('renders a page', () => {
    const html = renderMobsPage(csv);
    expect(html).toContain('Murloc');
    expect(html).toContain('taskmaster');
  });
});
