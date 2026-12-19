import { angleTo, clamp, dist, length } from './navigation.mjs';

export class Session {
  constructor(player, route) {
    this.player = player;
    this.route = route;
    this.clear();
    this.done = [];
  }
  clear() {
    this.target = null;
    this.path = [];
    this.tour = false;
  }
  get ready() {
    return (
      !!this.target &&
      dist(this.player.xy, this.target.xy) <= this.target.radius &&
      this.player.grid.sight(this.player.xy, this.target.xy) === 1
    );
  }
  setTarget(stop, tour = false) {
    const path = this.player.grid.route(this.player.xy, stop.xy);
    if (!path.length) return false;
    this.target = stop;
    this.path = path;
    this.tour = tour;
    return true;
  }
  start() {
    if (this.done.length === this.route.stops.length) this.done = [];
    return this.setTarget(this.route.stops[this.done.length], true);
  }
  collect() {
    if (!this.target || !this.ready) return null;
    const goal = this.target;
    if (this.tour && this.route.stops[this.done.length]?.id === goal.id) this.done.push(goal.id);
    this.clear();
    return goal;
  }
  distance() {
    if (this.path.length < 2) return Infinity;
    return dist(this.player.xy, this.path[1]) + length(this.path.slice(1));
  }
  progress() {
    if (!this.target || !this.path.length) return;
    const p = this.player.xy;
    while (
      this.path.length > 2 &&
      dist(p, this.path[1]) < 2.2 &&
      this.player.grid.sight(p, this.path[2]) === 1
    )
      this.path.shift();
    const [a, b] = this.path;
    const dx = b[0] - a[0],
      dy = b[1] - a[1];
    const t = clamp(((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy || 1), 0, 1);
    const deviation = Math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy);
    if (deviation > 3 || this.player.grid.sight(p, b) < 1) {
      const next = this.player.grid.route(p, this.target.xy);
      if (next.length) this.path = next;
    }
  }
  warp(goal) {
    if (this.tour) return false;
    if (!this.player.grid.valid(...goal.xy)) return false;
    const yaw = goal.look ? angleTo(goal.xy, goal.look) : this.player.yaw;
    this.player.reset([...goal.xy, yaw]);
    this.clear();
    return true;
  }
  save() {
    const { xy, yaw } = this.player;
    return { version: 1, xy, yaw, done: [...this.done], tour: this.tour };
  }
  restore(state) {
    if (
      !state ||
      typeof state.tour !== 'boolean' ||
      state.version !== 1 ||
      !Array.isArray(state.xy) ||
      state.xy.length !== 2 ||
      !state.xy.every(Number.isFinite) ||
      !this.player.grid.valid(...state.xy) ||
      !Number.isFinite(state.yaw) ||
      !Array.isArray(state.done) ||
      state.done.length > this.route.stops.length ||
      state.done.some((id, i) => this.route.stops[i].id !== id)
    )
      return false;
    this.clear();
    this.done = state.done.slice();
    this.player.reset([...state.xy, state.yaw]);
    if (state.tour && this.done.length < this.route.stops.length) this.start();
    return true;
  }
}
