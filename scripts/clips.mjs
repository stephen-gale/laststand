// A model's clips as a contact sheet (clips.html, src/clips.ts): a row of frames per clip, for checking animation.
//   node scripts/clips.mjs <model>[,<model>...] [clip,clip,...] [frames]      -> shots/clips/<model>.png (no clips: all)
import { spawn } from 'node:child_process';
import { mkdirSync } from 'node:fs';
import { createServer } from 'node:net';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright'); // (the one installed globally, with its browser)

const [keys, clips = '', frames = '6'] = process.argv.slice(2);
const out = process.env.OUT ?? 'shots/clips';
mkdirSync(out, { recursive: true });
const port = await new Promise(res => { const s = createServer().listen(0, () => { const p = s.address().port; s.close(() => res(p)); }); });
const vite = spawn('npx', ['vite', '--port', String(port), '--strictPort', '--host', '127.0.0.1'], { detached: true, stdio: 'ignore' });
try {
  for (let i = 0; i < 120; i++) { try { await fetch(`http://127.0.0.1:${port}/`); break; } catch { await new Promise(r => setTimeout(r, 500)); } }
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const rows = clips ? clips.split(',').length : 16;
  for (const key of keys.split(',')) {
    const pg = await b.newPage({ viewport: { width: 150 * Number(frames), height: 150 * rows } });
    await pg.goto(`http://127.0.0.1:${port}/clips.html?key=${key}&clips=${clips}&frames=${frames}&show=${process.env.SHOW ?? ''}`);
    await pg.waitForFunction('window.__ready || window.__error', null, { timeout: 180000 });
    const err = await pg.evaluate('window.__error');
    if (err) throw new Error(err);
    const path = `${out}/${key}.png`;
    await pg.screenshot({ path, fullPage: true });
    console.log(path);
    await pg.close();
  }
  await b.close();
} finally { process.kill(-vite.pid); }
