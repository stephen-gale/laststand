import { defineConfig, type Plugin } from 'vite';
import { createHash } from 'node:crypto';
import { readdirSync, readFileSync } from 'node:fs';
import { join, relative } from 'node:path';

const BUILT_AT = new Date().toISOString();

/** `virtual:asset-hashes`: a short hash of every file in public/ (by its contents), built in, so the game asks for
 *  `models/knight.glb?v=1a2b3c4d` (src/ui/asset.ts) and the service worker can keep what's cached for good, fetching a
 *  file again only once it has changed (public/sw.js). Empty while developing: nothing's cached then. */
function assetHashes(): Plugin {
  const ID = 'virtual:asset-hashes', RESOLVED = '\0' + ID;
  let build = false;
  return {
    name: 'asset-hashes',
    configResolved(c) { build = c.command === 'build' && !c.mode.includes('test'); },
    resolveId(id) { return id === ID ? RESOLVED : null; },
    load(id) {
      if (id !== RESOLVED) return null;
      const out: Record<string, string> = {};
      if (build) {
        const walk = (dir: string) => {
          for (const e of readdirSync(dir, { withFileTypes: true })) {
            const p = join(dir, e.name);
            if (e.isDirectory()) walk(p);
            else out[relative('public', p).split('\\').join('/')] = createHash('sha1').update(readFileSync(p)).digest('hex').slice(0, 10);
          }
        };
        walk('public');
      }
      return `export default ${JSON.stringify(out)};`;
    },
  };
}

export default defineConfig({
  base: './',
  define: { __BUILT_AT__: JSON.stringify(BUILT_AT) },
  // version.txt: this build's time, so a game left open in the background can tell a newer one has been deployed.
  plugins: [assetHashes(), { name: 'version', apply: 'build', generateBundle() { this.emitFile({ type: 'asset', fileName: 'version.txt', source: BUILT_AT }); } }],
});
