import { readFileSync } from 'node:fs';
import { defineConfig } from 'vite';
// @ts-ignore (plain JS, shared with its test)
import { renderMobsPage } from './scripts/mobs-page.mjs';

const BUILT_AT = new Date().toISOString();

export default defineConfig({
  base: './',
  define: { __BUILT_AT__: JSON.stringify(BUILT_AT) },
  plugins: [
    // version.txt: this build's time, so a game left open in the background can tell a newer one has been deployed.
    { name: 'version', apply: 'build', generateBundle() { this.emitFile({ type: 'asset', fileName: 'version.txt', source: BUILT_AT }); } },
    // mobs.html: Steve's ranked mob list (docs/mobs.csv) as a page to read on his phone; not part of the game.
    { name: 'mobs', apply: 'build', generateBundle() {
      this.emitFile({ type: 'asset', fileName: 'mobs.html', source: renderMobsPage(readFileSync('docs/mobs.csv', 'utf8'), BUILT_AT) });
    } },
  ],
});
