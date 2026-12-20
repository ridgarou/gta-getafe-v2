import fs from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { gzipSync } from 'node:zlib';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { build } from 'esbuild';
import { Grid, dist } from './src/navigation.mjs';

const root = path.dirname(fileURLToPath(import.meta.url));
const dir = path.resolve(process.argv[2] || path.join(root, '../.world/output/getafe-centro'));
const dest = path.resolve(process.argv[3] || path.join(root, '../.world/viewer/Getafe-Centro.html'));
const src = (p) => fs.readFile(path.join(root, p), 'utf8');
const sha = (data) => createHash('sha256').update(data).digest('hex');
const manifest = JSON.parse(await fs.readFile(path.join(dir, 'manifest.json'), 'utf8'));
if (
  manifest.id !== 'getafe-centro' ||
  manifest.scope !== 'region' ||
  manifest.distribution !== 'technical'
)
  throw new Error('El visor público solo admite una región técnica completa de Getafe Centro');
const embedded = {};
for (const name of [
  'scene.glb',
  'map.json',
  'walk.bin',
  'walk.json',
  'terrain.json',
  'landmarks.json',
]) {
  const blob = await fs.readFile(path.join(dir, name));
  if (sha(blob) !== manifest.files[name]) throw new Error('Fallo de integridad en ' + name);
  embedded[name] = blob;
}
const grid = new Grid(JSON.parse(embedded['walk.json']), embedded['walk.bin']);
const route = JSON.parse(await src('route.json'));
let last = route.spawn.slice(0, 2);
for (const stop of [...route.stops, ...route.places]) {
  const track = grid.route(last, stop.xy);
  if (
    !track.length ||
    dist(track.at(-1), stop.xy) > 0.1 ||
    !track.every((p, i) => !i || grid.sight(track[i - 1], p) === 1)
  )
    throw new Error('Ruta inválida hasta ' + stop.name);
  last = stop.xy;
}
const buildResult = await build({
  entryPoints: [path.join(root, 'src/app.mjs')],
  write: false,
  bundle: true,
  format: 'iife',
  platform: 'browser',
  minify: true,
  target: 'es2022',
  legalComments: 'inline',
  charset: 'utf8',
});
const script = buildResult.outputFiles[0].text.replaceAll(/<\/script/gi, '<\\/script');
const credit = (await src('node_modules/three/LICENSE'))
  .replaceAll('&', '&amp;')
  .replaceAll('<', '&lt;');
const assets = Object.entries(embedded)
  .map(
    ([name, data]) =>
      '<script type="application/octet-stream" id="' +
      name +
      '" data-sha="' +
      sha(data) +
      '">' +
      gzipSync(data, { level: 7 }).toString('base64') +
      '</script>',
  )
  .join('\n');
const css = await src('src/ui.css');
const result = (await src('index.html'))
  .replace('/*STYLES*/', () => css)
  .replace('<!--LICENSE-->', () => credit)
  .replace('<!--DATA-->', () => assets)
  .replace('<!--BUNDLE-->', () => '<script>' + script + '</script>');

await fs.mkdir(path.dirname(dest), { recursive: true });
await fs.writeFile(dest, result);
console.log(
  JSON.stringify({
    output: dest,
    bytes: Buffer.byteLength(result),
    sha256: sha(result),
    map: manifest.content_sha256,
  }),
);
