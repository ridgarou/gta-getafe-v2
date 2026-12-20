// Exercise the real grid and terrain independently of the five-postcard tour.
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';
import assert from 'node:assert/strict';
import { Grid, Walker, angleTo, dist, terrainHeight } from '../src/navigation.mjs';
import { Session } from '../src/session.mjs';

const dir =
  process.argv[2] || fileURLToPath(new URL('../../.world/output/getafe-centro/', import.meta.url));
const grid = new Grid(
  JSON.parse(readFileSync(join(dir, 'walk.json'))),
  readFileSync(join(dir, 'walk.bin')),
);
const ground = JSON.parse(readFileSync(join(dir, 'terrain.json')));
const route = JSON.parse(readFileSync(new URL('../route.json', import.meta.url)));
const theatre = route.stops.find((s) => s.id === 'lorca');
const station = route.places.find((s) => s.id === 'central');
const player = new Walker(grid, route.spawn);
const tour = new Session(player, route);
const altitude = () => terrainHeight(ground, ...player.xy);

function walkTo(point) {
  let length = 0;
  let maxRise = 0;
  let steps = 0;
  while (dist(player.xy, point) > 1e-5) {
    const before = player.xy;
    const z = altitude();
    player.yaw = angleTo(before, point);
    player.step(Math.min(1 / 60, dist(before, point) / 2.78), { forward: 1 });
    const delta = dist(before, player.xy);
    assert.ok(delta > 1e-7 && length < 150, 'Paso interrumpido en ' + before + ' hacia ' + point);
    assert.ok(grid.valid(...player.xy));
    length += delta;
    const rise = altitude() - z;
    if (rise > 0.1) steps++;
    maxRise = Math.max(maxRise, Math.abs(rise));
  }
  return { length, maxRise, steps };
}

assert.ok(tour.warp(theatre));
const start = altitude();
const landing = [theatre.look[0], theatre.look[1] - 1.22];
const climb = walkTo(landing);
const gain = altitude() - start;
assert.equal(climb.steps, 7);
assert.ok(climb.maxRise < 0.175 && gain > 1.1 && gain < 1.15);
assert.ok(!grid.valid(theatre.look[0], theatre.look[1] - 0.18), 'La puerta debe detener al personaje');
assert.ok(!grid.valid(-49.3, 425), 'Pasamanos');
assert.ok(!grid.valid(-37.93, 425), 'Pasamanos');
const restore = new Session(new Walker(grid, route.spawn), route);
assert.ok(restore.restore(JSON.parse(JSON.stringify(tour.save()))));
assert.equal(terrainHeight(ground, ...restore.player.xy), altitude());
assert.ok(walkTo(theatre.xy).maxRise < 0.175);

assert.ok(tour.setTarget(station));
const toPlaza = tour.path.slice(1).reduce((sum, p) => sum + walkTo(p).length, 0);
assert.ok(tour.ready);
assert.equal(tour.collect().id, 'central');
assert.deepEqual(tour.done, []);
const door = [station.look[0] + 1.6, station.look[1] - 0.62];
assert.ok(tour.setTarget({ ...station, xy: door }));
const toDoors = tour.path.slice(1).reduce((sum, p) => sum + walkTo(p).length, 0);
assert.ok(tour.ready);
assert.ok(!grid.valid(...station.look.slice(0, 2)));
assert.ok(tour.start());
assert.equal(tour.warp(station), false);
assert.deepEqual(tour.done, []);
console.log(
  JSON.stringify({
    steps: climb.steps,
    gain: +gain.toFixed(3),
    maxRise: +climb.maxRise.toFixed(3),
    toPlaza: +toPlaza.toFixed(2),
    toDoors: +toDoors.toFixed(2),
    stamps: tour.done.length,
  }),
);
