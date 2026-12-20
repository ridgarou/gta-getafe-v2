// Coordinates are east, north in local metres. Grid rows grow southward.
export const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
export const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
export const angleTo = (a, b) => Math.atan2(b[0] - a[0], b[1] - a[1]);
export const length = (path) => path.reduce((s, p, i) => (i ? s + dist(p, path[i - 1]) : 0), 0);

export function terrainHeight(t, east, north) {
  const x = clamp((east - t.northWest[0]) / t.step, 0, t.width - 1);
  const y = clamp((t.northWest[1] - north) / t.step, 0, t.height - 1);
  const i = Math.min(Math.floor(x), t.width - 2),
    j = Math.min(Math.floor(y), t.height - 2);
  const u = x - i,
    v = y - j,
    row = t.values[j],
    next = t.values[j + 1];
  let height =
    ((row[i] * (1 - u) + row[i + 1] * u) * (1 - v) + (next[i] * (1 - u) + next[i + 1] * u) * v) / 100;
  // El MDT conserva sus centros de muestreo. Las escaleras locales proceden de la misma receta que el GLB.
  for (const s of t.stairs ?? []) {
    const a = east - s.anchor[0],
      b = north - s.anchor[1];
    const along = a * s.axis[0] + b * s.axis[1],
      inside = b * s.axis[0] - a * s.axis[1];
    if (along < s.x[0] || along > s.x[1] || inside < s.y[0] || inside > s.y[1]) continue;
    const steps = Math.min(s.count - 1, Math.floor((inside - s.y[0]) / s.tread));
    height = Math.max(height, s.top - (s.count - 1 - steps) * s.rise);
  }
  return height;
}

class Heap {
  ids = [];
  weights = [];
  push(id, w) {
    let k = this.ids.length;
    while (k > 0) {
      const p = (k - 1) >> 1;
      if (this.weights[p] <= w) break;
      this.weights[k] = this.weights[p];
      this.ids[k] = this.ids[p];
      k = p;
    }
    this.weights[k] = w;
    this.ids[k] = id;
  }
  pop() {
    const first = this.ids[0],
      v = this.ids.pop(),
      w = this.weights.pop();
    const length = this.ids.length;
    if (length === 0) return first;
    let k = 0;
    while (k * 2 + 1 < length) {
      let p = k * 2 + 1;
      if (p + 1 < length && this.weights[p + 1] < this.weights[p]) ++p;
      if (this.weights[p] >= w) break;
      this.ids[k] = this.ids[p];
      this.weights[k] = this.weights[p];
      k = p;
    }
    this.ids[k] = v;
    this.weights[k] = w;
    return first;
  }
}

export class Grid {
  constructor(grid, data) {
    const {
      width: w,
      height: h,
      step: s,
      bounds: [x, y, u, v],
    } = grid;
    if (
      !Number.isInteger(w) ||
      !Number.isInteger(h) ||
      w < 2 ||
      h < 2 ||
      s <= 0 ||
      data.length !== w * h ||
      u - x !== w * s ||
      v - y !== h * s
    )
      throw new Error('Campo de paso incoherente');
    this.w = w;
    this.h = h;
    this.s = s;
    this.x = x;
    this.y = v;
    this.data = data;
  }
  index(x, y) {
    const i = Math.floor((x - this.x) / this.s),
      j = Math.floor((this.y - y) / this.s);
    return i >= 0 && i < this.w && j >= 0 && j < this.h ? j * this.w + i : -1;
  }
  center(id) {
    return [this.x + ((id % this.w) + 0.5) * this.s, this.y - (Math.floor(id / this.w) + 0.5) * this.s];
  }
  valid(x, y) {
    return this.data[this.index(x, y)] > 0;
  }
  move(x, y, dx, dy) {
    const n = Math.max(1, Math.ceil(Math.hypot(dx, dy) / (this.s * 0.34)));
    for (let i = 0; i < n; ++i) {
      if (this.valid(x + dx / n, y)) x += dx / n;
      if (this.valid(x, y + dy / n)) y += dy / n;
    }
    return [x, y];
  }
  // Returns an unobstructed fraction of a segment, also used to retract the camera.
  sight(a, b) {
    // Traverse every crossed cell, including the two neighbours at corner ties.
    // Endpoints exactly on a grid edge use index()'s half-open convention.
    if (!this.valid(...a)) return 0;
    const ax = (a[0] - this.x) / this.s,
      ay = (this.y - a[1]) / this.s;
    const bx = (b[0] - this.x) / this.s,
      by = (this.y - b[1]) / this.s;
    if (!Number.isFinite(bx) || !Number.isFinite(by)) return 0;
    let x = Math.floor(ax),
      y = Math.floor(ay);
    const ex = Math.floor(bx),
      ey = Math.floor(by);
    const sx = Math.sign(bx - ax),
      sy = Math.sign(by - ay);
    const free = (i, j) =>
      i >= 0 && j >= 0 && i < this.w && j < this.h && this.data[i + j * this.w] > 0;
    while (x !== ex || y !== ey) {
      const tx = x === ex ? Infinity : (x + (sx > 0 ? 1 : 0) - ax) / (bx - ax);
      const ty = y === ey ? Infinity : (y + (sy > 0 ? 1 : 0) - ay) / (by - ay);
      const hit = Math.max(0, Math.min(tx, ty) - 1e-8);
      if (Math.abs(tx - ty) < 1e-11) {
        if (!free(x + sx, y) || !free(x, y + sy)) return hit;
        x += sx;
        y += sy;
      } else if (tx < ty) x += sx;
      else y += sy;
      if (!free(x, y)) return hit;
    }
    return 1;
  }
  nearest(point, radius = 6) {
    if (this.valid(...point)) return point;
    let best = null,
      nearest = radius + 0.001;
    for (let x = -radius; x <= radius; x += this.s)
      for (let y = -radius; y <= radius; y += this.s) {
        const id = this.index(point[0] + x, point[1] + y);
        if (!this.data[id]) continue;
        const p = this.center(id),
          d = dist(point, p);
        if (d < nearest) {
          nearest = d;
          best = p;
        }
      }
    return best;
  }
  route(start, goal) {
    if (!this.valid(...start) || !this.valid(...goal)) return [];
    if (this.sight(start, goal) === 1) return [start, goal];
    const w = this.w,
      src = this.index(...start),
      dst = this.index(...goal),
      gx = dst % w,
      gy = Math.floor(dst / w);
    if (!this.cost) {
      this.cost = new Uint32Array(this.data.length);
      this.parent = new Int32Array(this.data.length);
      this.closed = new Uint8Array(this.data.length);
    }
    const { cost, parent, closed } = this;
    cost.fill(0xffffffff);
    closed.fill(0);
    cost[src] = 0;
    parent[src] = -1;
    const queue = new Heap();
    queue.push(src, 0);
    while (queue.ids.length) {
      const u = queue.pop();
      if (u === dst) {
        const path = [goal];
        for (let i = u; i !== -1; i = parent[i]) path.push(this.center(i));
        path.push(start);
        path.reverse();
        const smooth = [start];
        for (let i = 0; i < path.length - 1;) {
          let j = Math.min(i + 34, path.length - 1);
          while (j > i + 1 && this.sight(path[i], path[j]) < 1) --j;
          smooth.push(path[j]);
          i = j;
        }
        return smooth;
      }
      if (closed[u]) continue;
      closed[u] = 1;
      const x = u % w,
        y = Math.floor(u / w);
      for (let j = -1; j <= 1; ++j)
        for (let i = -1; i <= 1; ++i) {
          const ax = x + i,
            ay = y + j;
          if (ax < 0 || ax >= w || ay < 0 || ay >= this.h || (!i && !j)) continue;
          const id = u + i + j * w,
            rate = this.data[id];
          if (!rate || closed[id] || (i && j && (!this.data[u + i] || !this.data[u + j * w]))) continue;
          const g = cost[u] + (i && j ? 14 : 10) * rate;
          if (g >= cost[id]) continue;
          parent[id] = u;
          cost[id] = g;
          const dx = Math.abs(gx - ax),
            dy = Math.abs(gy - ay);
          queue.push(id, g + 10 * Math.max(dx, dy) + 4 * Math.min(dx, dy));
        }
    }
    return [];
  }
}

function containsPoint(ring, x, y) {
  let inside = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [a, b] = ring[i],
      [c, d] = ring[j];
    if (b > y !== d > y && x < a + ((c - a) * (y - b)) / (d - b)) inside = !inside;
  }
  return inside;
}

export function nearestStreet(roads, point, places = []) {
  let nearest = Infinity,
    name = '';
  const [x, y] = point;
  // Prefer the actual square to a nearby connecting road. Interior rings are holes.
  for (const place of places) {
    if (place.kind !== 'square' || !place.name || !place.rings.length) continue;
    if (
      containsPoint(place.rings[0], x, y) &&
      !place.rings.slice(1).some((ring) => containsPoint(ring, x, y))
    )
      return place.name;
  }
  for (const road of roads) {
    if (!road.name) continue;
    for (let i = 1; i < road.points.length; ++i) {
      const a = road.points[i - 1],
        b = road.points[i],
        dx = b[0] - a[0],
        dy = b[1] - a[1];
      const t = clamp(((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy || 1), 0, 1);
      const d = (x - a[0] - dx * t) ** 2 + (y - a[1] - dy * t) ** 2;
      if (d < nearest) {
        nearest = d;
        name = road.name;
      }
    }
  }
  return nearest < 1600 ? name : 'Getafe Centro';
}

export class Walker {
  constructor(grid, spawn) {
    this.grid = grid;
    this.reset(spawn);
  }
  reset(spawn) {
    if (spawn.length !== 3 || !this.grid.valid(spawn[0], spawn[1]) || !spawn.every(Number.isFinite))
      throw new Error('Inicio fuera de la zona transitable');
    this.xy = spawn.slice(0, 2);
    this.yaw = spawn[2];
    this.heading = spawn[2];
    this.vz = this.z = this.stride = this.speed = 0;
    this.crouch = false;
  }
  step(dt, keys) {
    dt = clamp(dt, 0, 0.1);
    const { forward = 0, right = 0, run = false, crouch = false, jump = false } = keys;
    this.crouch = crouch;
    if (jump && this.z === 0 && !crouch) this.vz = 4.75;
    this.z = Math.max(0, this.z + this.vz * dt - 4.9 * dt * dt);
    this.vz = this.z === 0 ? 0 : this.vz - dt * 9.8;
    const scale = (crouch ? 1.55 : run ? 5.8 : 2.78) / Math.max(1, Math.hypot(forward, right));
    const dx = (Math.sin(this.yaw) * forward + Math.cos(this.yaw) * right) * scale;
    const dy = (Math.cos(this.yaw) * forward - Math.sin(this.yaw) * right) * scale;
    const initial = this.xy;
    this.xy = this.grid.move(...this.xy, dx * dt, dy * dt);
    const delta = dist(initial, this.xy);
    this.speed = delta / (dt || 1);
    if (delta > 0.0001) {
      const turn = Math.atan2(dx, dy) - this.heading;
      this.heading += Math.atan2(Math.sin(turn), Math.cos(turn)) * Math.min(1, dt * 17);
      this.stride += delta * (run ? 2.9 : 4.6);
    }
  }
}
