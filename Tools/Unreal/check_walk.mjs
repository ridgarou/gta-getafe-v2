// Reensamblar el campo de paso de las celdas y recorrerlo con el controlador real del visor.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { join } from 'node:path';
import { angleTo, dist, Grid, terrainHeight, Walker } from '../../Viewer/src/navigation.mjs';

const [bundle = '.world/interop/centro', source = '.world/output/getafe-centro', mode] =
  process.argv.slice(2);
assert(mode === undefined || mode === '--vectors');
const native = mode === '--vectors';
const json = (file) => JSON.parse(readFileSync(file, 'utf8'));
const plan = json(join(bundle, 'plan.json'));
const region = json(join(source, 'walk.json'));
const original = readFileSync(join(source, 'walk.bin'));
const terrain = json(join(source, 'terrain.json'));
const route = json(new URL('../../Viewer/route.json', import.meta.url));
const data = Buffer.alloc(original.length);
const seen = new Set();
const side = plan.walk.side;
const blocks = [];
const frames = [];
const limits = [];
assert.equal(plan.walk.step_cm / 100, region.step);
for (const cell of plan.cells) {
  const name = cell.id + '.bin';
  assert.match(name, /^e\d+_n\d+\.bin$/);
  assert(!seen.has(cell.id));
  seen.add(cell.id);
  const bytes = readFileSync(join(bundle, name));
  assert.equal(bytes.length, side * side);
  assert.equal(createHash('sha256').update(bytes).digest('hex'), plan.files[name]);
  const [west, south, east, north] = cell.bounds_m;
  assert.deepEqual(cell.location_cm, [(north + south) * 50, (east + west) * 50, 0]);
  if (native) {
    blocks.push(cell.location_cm.join(' '), bytes.join(' '));
    // Juntas, vértices y 1 mm a cada lado. El borde común tiene un único propietario.
    for (const x of [west, (west + east) / 2, east]) {
      for (const y of [south, (south + north) / 2, north]) {
        for (const d of [-0.001, 0, 0.001]) limits.push([x + d, y], [x, y + d]);
      }
    }
  }
  const column = (west - region.bounds[0]) / region.step;
  const row = (region.bounds[3] - north) / region.step;
  for (let j = 0; j < side; j++) {
    const start = (row + j) * region.width + column;
    const strip = bytes.subarray(j * side, (j + 1) * side);
    assert.deepEqual(strip, original.subarray(start, start + side));
    strip.copy(data, start);
  }
}
const grid = new Grid(region, data);
const player = new Walker(grid, route.spawn);
const goals = route.stops.slice(0, 3);
const checkpoints = [{ id: 'spawn', xy: player.xy }, ...goals];
assert.equal(checkpoints.length, plan.controls.length);
for (const [i, goal] of checkpoints.entries()) {
  const point = plan.controls[i];
  assert.equal(point.id, goal.id);
  assert.deepEqual(point.xy_m, goal.xy);
  const [east, north] = goal.xy;
  assert.equal(data[grid.index(east, north)], point.cost);
  assert(grid.valid(east, north));
  assert(Math.abs(terrainHeight(terrain, east, north) * 100 - point.terrain_z_cm) < 0.0001);
  assert.deepEqual(point.feet_cm.slice(0, 2), [north * 100, east * 100]);
}
assert(Math.abs((player.yaw * 180) / Math.PI - plan.controls[0].yaw_deg) < 1e-8);
if (native) frames.push([...player.xy]);
let metres = 0;
for (const goal of goals) {
  const path = grid.route(player.xy, goal.xy);
  assert(path.length >= 2, goal.id);
  for (const to of path.slice(1)) {
    for (let i = 0; dist(player.xy, to) > 1e-5; i++) {
      const before = player.xy;
      player.yaw = angleTo(before, to);
      player.step(Math.min(1 / 60, dist(before, to) / 2.78), { forward: 1 });
      assert(grid.valid(...player.xy) && dist(before, player.xy) > 1e-7 && i < 40000);
      if (native) frames.push([...player.xy]);
      metres += dist(before, player.xy);
    }
  }
  assert(dist(player.xy, goal.xy) < 1e-5, goal.id);
}
if (native) {
  const full = new Grid(region, original);
  const vectors = [...frames, ...limits].map(([east, north]) => {
    const owner = plan.cells.findIndex(
      ({ bounds_m: [w, s, e, n] }) => w <= east && east < e && s < north && north <= n,
    );
    const cost = owner < 0 ? -1 : original[full.index(east, north)];
    assert(Number.isInteger(cost));
    return [north * 100, east * 100, owner, cost].join(' ');
  });
  const header = [seen.size, side, plan.walk.step_cm, frames.length, limits.length];
  process.stdout.write([header.join(' '), ...blocks, ...vectors, ''].join('\n'));
}
const report = native ? console.error : console.log;
report(
  JSON.stringify({
    cells: seen.size,
    samples: side * side * seen.size,
    metres: +metres.toFixed(2),
    ...(native && { frames: frames.length, boundaries: limits.length }),
    goals: goals.map((g) => g.id),
  }),
);
