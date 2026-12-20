import assert from 'node:assert/strict';
import { test } from 'node:test';
import {
  Grid,
  Walker,
  angleTo,
  dist,
  length,
  nearestStreet,
  terrainHeight,
} from '../src/navigation.mjs';
import { Session } from '../src/session.mjs';

function board(rows) {
  const w = rows[0].length,
    h = rows.length;
  return new Grid(
    { width: w, height: h, bounds: [0, 0, w, h], step: 1 },
    Uint8Array.from(rows.join(''), Number),
  );
}
const flat = () => board(Array(10).fill('1111111111'));
const route = {
  stops: [
    { id: 'a', xy: [1.5, 1.5], radius: 0.8 },
    { id: 'b', xy: [7.5, 7.5], radius: 1 },
  ],
};
function setup() {
  return new Session(new Walker(flat(), [1.5, 5.5, 0]), route);
}

test('metric coordinates increase east and north, y=0 is outside', () => {
  const g = board(['10', '11']);
  assert.deepEqual(g.center(0), [0.5, 1.5]);
  assert.equal(g.index(0.5, 0.3), 2);
  assert.equal(g.index(0, 0), -1);
  assert.equal(g.index(2, 1.5), -1);
  assert.equal(g.index(1.25, 2), 1);
  assert.equal(g.valid(1.25, 2), false);
  assert.throws(() => new Walker(g, [1.5, 1.5, 0]));
  assert.throws(() => new Walker(g, [0.5, 1.5]));
  assert.throws(
    () => new Grid({ width: 2, height: 2, step: 1, bounds: [0, 0, 2, 2] }, new Uint8Array(2)),
  );
});
test('A* and sight cannot slip between diagonally touching obstacles', () => {
  const g = board(['10', '01']);
  assert.ok(g.sight([0.5, 1.5], [1.5, 0.5]) < 0.51);
  assert.deepEqual(g.route([0.5, 1.5], [1.5, 0.5]), []);
  assert.equal(g.index(...g.move(0.5, 1.5, 1, -1)), 0);
  assert.deepEqual(g.route([0.5, 0.5], [1.5, 0.5]), []);
  assert.equal(g.sight([1.5, 1.5], [1, 1]), 0);
});
test('segments grazing a wall do not skip narrow intersections', () => {
  const g = board(['110', '111', '101']);
  assert.ok(g.sight([0.4, 0.9999], [2.5, 1.0001]) < 0.4);
  assert.ok(g.sight([2.5, 1.0001], [0.4, 0.9999]) < 0.65);
  assert.ok(g.sight([0, 2], [2, 1]) < 1);
  assert.equal(g.sight([0, 2], [2, 2]), 1);
  assert.equal(g.sight([2, 2], [0, 2]), 1);
  assert.equal(g.sight([0.5, 0.5], [0.5, 0.5]), 1);
  assert.ok(g.sight([0, 2], [-1, 1]) === 0);
});
test('route curves around a wall and finds a reachable point near an occupied spot', () => {
  const g = board(['11111', '11011', '11011', '11011', '11011']);
  const a = [0.5, 0.5],
    b = [4.5, 0.5],
    path = g.route(a, b);
  assert.deepEqual(path[0], a);
  assert.deepEqual(path.at(-1), b);
  assert.ok(length(path) > 8);
  assert.ok(path.every((p, i) => !i || g.sight(path[i - 1], p) === 1));
  assert.deepEqual(g.route(b, a).at(-1), a);
  assert.ok(g.valid(...g.nearest([2.5, 0.5])));
  assert.equal(g.nearest([2.5, 0.5], 0.1), null);
  const clipped = g.move(0.5, 0.5, 4, 1.5);
  assert.ok(clipped[0] < 2 && Math.abs(clipped[1] - 2) < 1e-6);
});
test('elevation interpolates centimetres in metres and clamps at the edge', () => {
  const t = {
    northWest: [10, 20],
    step: 5,
    width: 2,
    height: 2,
    values: [
      [-100, 200],
      [100, 200],
    ],
  };
  assert.equal(terrainHeight(t, 12.5, 17.5), 1);
  assert.equal(terrainHeight(t, 0, 50), -1);
  assert.equal(terrainHeight(t, 15, 12), 2);
});
test('nearest named street is based on segments, even at duplicate points', () => {
  const roads = [
    {
      name: 'A',
      points: [
        [0, 0],
        [0, 0],
        [1, 0],
      ],
    },
    {
      name: 'B',
      points: [
        [2, 1],
        [2, 11],
      ],
    },
  ];
  assert.equal(nearestStreet(roads, [2, 6]), 'B');
  assert.equal(nearestStreet(roads, [0.1, 0]), 'A');
  assert.equal(nearestStreet(roads, [200, 200]), 'Getafe Centro');
  assert.equal(angleTo([0, 0], [2, 0]), Math.PI / 2);
});
test('a square takes precedence over a street, conserving courtyards', () => {
  const ring = (r) => [
    [-r, -r],
    [r, -r],
    [r, r],
    [-r, r],
    [-r, -r],
  ];
  const street = [
    {
      name: 'Ferrocarril',
      points: [
        [0, -5],
        [0, 5],
      ],
    },
  ];
  const places = [
    { kind: 'green', name: 'Jardín', rings: [ring(6)] },
    { kind: 'square', name: 'Plaza', rings: [ring(3), ring(1)] },
  ];
  assert.equal(nearestStreet(street, [0, 2], places), 'Plaza');
  assert.equal(nearestStreet(street, [0, 0], places), 'Ferrocarril');
  assert.equal(nearestStreet(street, [0, 4], places), 'Ferrocarril');
});
test('stair treads use the facade axes and never cut the terrain', () => {
  const ground = {
    northWest: [0, 20],
    step: 20,
    width: 2,
    height: 2,
    values: [
      [100, 100],
      [100, 100],
    ],
    stairs: [
      {
        anchor: [5, 5],
        axis: [0, 1],
        x: [1, 3],
        y: [-4, 0],
        count: 3,
        top: 1.75,
        rise: 0.25,
        tread: 0.5,
      },
    ],
  };
  assert.equal(terrainHeight(ground, 9.1, 7), 1);
  assert.equal(terrainHeight(ground, 8.85, 7), 1.25);
  assert.equal(terrainHeight(ground, 8.5, 7), 1.5);
  assert.equal(terrainHeight(ground, 7.99, 7), 1.75);
  assert.equal(terrainHeight(ground, 6, 8.1), 1);
  assert.equal(terrainHeight(ground, 4.9, 7), 1);
  ground.stairs[0].top = 0.5;
  assert.equal(terrainHeight(ground, 6, 7), 1);
});
test('walk, sprint and crouch normalize direction, jump always lands', () => {
  const p = setup().player;
  const from = p.xy;
  p.step(0.1, { forward: 1, right: 1, run: true });
  assert.ok(Math.abs(dist(from, p.xy) - 0.58) < 1e-7);
  p.step(0.05, { forward: 1, crouch: true, jump: true });
  assert.ok(p.speed < 1.6 && p.z === 0);
  p.step(0.05, { forward: 1, jump: true });
  assert.ok(p.z > 0 && p.speed > 2);
  for (let i = 0; i < 24; i++) p.step(0.05, {});
  assert.equal(p.z, 0);
  assert.equal(p.vz, 0);
  assert.equal(p.speed, 0);
});
test('the tour forbids fast travel and requires reaching stops in order', () => {
  const s = setup();
  assert.ok(s.start());
  assert.equal(s.warp(route.stops[0]), false);
  assert.equal(s.collect(), null);
  assert.equal(s.distance(), 4);
  s.player.reset([1.5, 1.8, 0]);
  assert.equal(s.collect().id, 'a');
  assert.deepEqual(s.done, ['a']);
  assert.ok(s.start());
  s.player.reset([7.5, 7.5, 0]);
  assert.equal(s.collect().id, 'b');
  assert.deepEqual(s.done, ['a', 'b']);
  assert.ok(s.start());
  assert.deepEqual(s.done, []);
  s.clear();
  assert.equal(s.warp({ xy: [20, 20] }), false);
  assert.equal(s.warp(route.stops[1]), true);
  assert.ok(s.setTarget(route.stops[1]));
  assert.ok(s.collect());
  assert.deepEqual(s.done, []);
});
test('collection across an intervening wall is forbidden', () => {
  const g = board(['111', '101', '111']);
  const s = new Session(new Walker(g, [0.5, 1.5, 0]), route);
  assert.ok(s.setTarget({ xy: [2.5, 1.5], radius: 3 }));
  assert.equal(s.ready, false);
  assert.equal(s.collect(), null);
});
test('reject malformed or out-of-order saves without changing state', () => {
  const s = setup();
  s.start();
  const save = s.save();
  for (const changes of [
    { version: 0 },
    { xy: [-1, 4] },
    { xy: [1, NaN] },
    { yaw: Infinity },
    { tour: 'true' },
    { done: ['b'] },
    { done: ['a', 'b', 'a'] },
  ]) {
    assert.equal(s.restore({ ...save, ...changes }), false);
    assert.deepEqual(s.save(), save);
  }
  assert.ok(s.restore({ ...save, done: ['a'] }));
  assert.equal(s.target.id, 'b');
  assert.deepEqual(s.done, ['a']);
});
test('keep a valid leg until actually off route', () => {
  const s = setup();
  s.start();
  const path = s.path;
  s.player.reset([1.5, 3.5, 0]);
  s.progress();
  assert.strictEqual(s.path, path);
  s.player.reset([7.5, 3.5, 0]);
  s.progress();
  assert.notStrictEqual(s.path, path);
  assert.ok(s.distance() > 5);
});
