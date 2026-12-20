// Drive the same controller used by the browser through every leg of the exported grid.
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';
import assert from 'node:assert/strict';
import { Grid, Walker, angleTo, dist } from '../src/navigation.mjs';
import { Session } from '../src/session.mjs';

const dir =
  process.argv[2] || fileURLToPath(new URL('../../.world/output/getafe-centro/', import.meta.url));
const grid = new Grid(
  JSON.parse(readFileSync(join(dir, 'walk.json'))),
  readFileSync(join(dir, 'walk.bin')),
);
const route = JSON.parse(readFileSync(new URL('../route.json', import.meta.url)));
const player = new Walker(grid, route.spawn);
const tour = new Session(player, route);
const legs = [];
const arrivals = [];
for (const goal of route.stops) {
  assert.ok(tour.start(), goal.name);
  const path = tour.path.slice(1);
  let length = 0;
  for (const to of path) {
    for (let i = 0; dist(player.xy, to) > 1e-5; i++) {
      const before = player.xy;
      const distance = dist(player.xy, to);
      player.yaw = angleTo(player.xy, to);
      player.step(Math.min(1 / 60, distance / 2.78), { forward: 1 });
      const moved = dist(before, player.xy);
      assert.ok(moved > 1e-7, 'Atasco en ' + goal.name + ': ' + before + ' → ' + to);
      assert.ok(grid.valid(...player.xy));
      length += moved;
      assert.ok(i < 40001);
    }
    tour.progress();
  }
  assert.ok(tour.ready);
  arrivals.push(tour.save());
  assert.equal(tour.collect().id, goal.id);
  legs.push({ stop: goal.id, metres: +length.toFixed(2), segments: path.length });
  assert.ok(tour.restore(JSON.parse(JSON.stringify(tour.save()))));
}
assert.deepEqual(
  tour.done,
  route.stops.map((s) => s.id),
);
const result = { legs, metres: +legs.reduce((s, l) => s + l.metres, 0).toFixed(2) };
if (process.argv[3] === '--arrivals') result.arrivals = arrivals;
console.log(JSON.stringify(result));
