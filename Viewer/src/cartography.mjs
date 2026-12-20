import { clamp } from './navigation.mjs';

const stone = '#3e5054',
  accent = '#ffbd60',
  paper = '#fff6df';

function line(c, points, convert, close = false) {
  points.forEach((v, i) => {
    const [x, y] = convert(v);
    if (!i) c.moveTo(x, y);
    else c.lineTo(x, y);
  });
  if (close) c.closePath();
}

function district(data) {
  const img = document.createElement('canvas'),
    s = 3;
  const [a, b, u, v] = data.bounds;
  img.width = (u - a) * s;
  img.height = (v - b) * s;
  const c = img.getContext('2d', { alpha: false });
  const xy = (p) => [(p[0] - a) * s, (v - p[1]) * s];
  c.fillStyle = '#192d35';
  c.fillRect(0, 0, img.width, img.height);
  c.lineJoin = 'round';
  c.lineCap = 'round';
  function area(rings, color) {
    c.fillStyle = color;
    c.beginPath();
    rings.forEach((r) => line(c, r, xy, true));
    c.fill('evenodd');
  }
  for (const p of data.places)
    area(p.rings, p.kind === 'water' ? '#345e76' : p.kind === 'green' ? '#426e60' : '#8c8a7f');
  for (const r of data.roads) {
    c.strokeStyle = ['pedestrian', 'living_street', 'footway'].includes(r.class)
      ? '#909b95'
      : '#86989a';
    c.lineWidth = Math.max(2, r.width * 0.82) * s;
    c.beginPath();
    line(c, r.points, xy);
    c.stroke();
  }
  for (const p of data.buildings) area(p.rings, stone);
  for (const r of data.roads) {
    if (!r.name || r.class === 'footway') continue;
    c.lineWidth = 0.6 * s;
    c.strokeStyle = '#c9d0c177';
    c.beginPath();
    line(c, r.points, xy);
    c.stroke();
  }
  return { img, xy, s };
}

function pin(c, p, label, color, large = false) {
  const [x, y] = p;
  c.fillStyle = '#142429';
  c.beginPath();
  c.arc(x, y, large ? 13 : 8, 0, Math.PI * 2);
  c.fill();
  c.fillStyle = color;
  c.beginPath();
  c.arc(x, y, large ? 10 : 5.7, 0, Math.PI * 2);
  c.fill();
  if (large) {
    c.fillStyle = '#142429';
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.font = 'bold 11px sans-serif';
    c.fillText(label, x, y + 0.5);
  }
}

function arrow(c, [x, y], angle, size = 10) {
  c.save();
  c.translate(x, y);
  c.rotate(angle);
  c.beginPath();
  c.moveTo(0, -size * 1.52);
  c.lineTo(size, size);
  c.lineTo(0, size * 0.58);
  c.lineTo(-size, size);
  c.closePath();
  c.lineWidth = 3.5;
  c.strokeStyle = '#132631';
  c.stroke();
  c.fillStyle = paper;
  c.fill();
  c.restore();
}

export function makeMaps(data, mini, big, route) {
  const { img, xy, s } = district(data);
  const markers = [...route.stops, ...route.places];
  const recent = new Set();
  const labels = data.roads
    .filter((r) => r.name && r.class !== 'footway')
    .sort((a, b) => a.name.localeCompare(b.name, 'es'));
  const [a, b, u, v] = data.bounds;
  const center = [(a + u) / 2, (b + v) / 2];
  const overview = { center, zoom: 1 };
  let inverse = null,
    project = null;
  function paint(canvas, large, player, stop, path, done) {
    const c = canvas.getContext('2d'),
      dpr = Math.min(window.devicePixelRatio, 2);
    const w = canvas.clientWidth,
      h = canvas.clientHeight;
    if (w === 0 || h === 0) return;
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
    }
    c.setTransform(dpr, 0, 0, dpr, 0, 0);
    c.fillStyle = '#10212a';
    c.fillRect(0, 0, w, h);
    const k = large ? Math.min(w / (u - a), h / (v - b)) * 0.96 * overview.zoom : w / 130;
    const origin = large ? overview.center : player.xy;
    const pos = (p) => [(p[0] - origin[0]) * k + w / 2, (origin[1] - p[1]) * k + h / 2];
    if (large) {
      inverse = (x, y) => [(x - w / 2) / k + origin[0], origin[1] - (y - h / 2) / k];
      project = pos;
    }
    const [ox, oy] = xy(origin);
    c.drawImage(
      img,
      w / 2 - (ox * k) / s,
      h / 2 - (oy * k) / s,
      (img.width * k) / s,
      (img.height * k) / s,
    );
    if (large) {
      c.strokeStyle = '#fcf1d51c';
      c.lineWidth = 1;
      for (let x = a; x <= u; x += 100) {
        c.beginPath();
        line(
          c,
          [
            [x, b],
            [x, v],
          ],
          pos,
        );
        c.stroke();
      }
      for (let y = b; y <= v; y += 100) {
        c.beginPath();
        line(
          c,
          [
            [a, y],
            [u, y],
          ],
          pos,
        );
        c.stroke();
      }
      recent.clear();
      const occupied = [];
      c.textBaseline = 'middle';
      c.textAlign = 'center';
      c.font = '600 11px system-ui';
      for (const r of labels) {
        if (recent.has(r.name)) continue;
        const p = pos(r.points[0]),
          q = pos(r.points.at(-1)),
          dx = q[0] - p[0],
          dy = q[1] - p[1];
        const textWidth = c.measureText(r.name).width;
        if (Math.hypot(dx, dy) < textWidth * 1.25) continue;
        const x = (p[0] + q[0]) / 2,
          y = (p[1] + q[1]) / 2;
        if (
          x < 0 ||
          x > w ||
          y < 0 ||
          y > h ||
          occupied.some(([u, v]) => Math.abs(u - x) < 98 && Math.abs(v - y) < 34)
        )
          continue;
        occupied.push([x, y]);
        recent.add(r.name);
        c.save();
        c.translate(x, y);
        c.rotate(Math.atan2(dy, dx) + (dx < 0 ? Math.PI : 0));
        c.strokeStyle = '#213038';
        c.fillStyle = '#ecf3e5';
        c.lineWidth = 3;
        c.strokeText(r.name, 0, 0);
        c.fillText(r.name, 0, 0);
        c.restore();
      }
    }
    if (path.length > 1) {
      c.lineJoin = 'round';
      c.lineCap = 'round';
      c.beginPath();
      line(c, path, pos);
      c.lineWidth = large ? 6 : 5;
      c.strokeStyle = '#162632';
      c.stroke();
      c.lineWidth = large ? 3.5 : 2.7;
      c.strokeStyle = accent;
      c.stroke();
    }
    markers.forEach((item, i) => {
      const p = pos(item.xy);
      if (large || stop?.id === item.id)
        pin(
          c,
          p,
          i < route.stops.length ? String(i + 1) : 'T',
          done.includes(item.id) ? '#79ddbc' : stop?.id === item.id ? accent : '#fcf1de',
          large,
        );
    });
    if (stop) {
      const p = pos(stop.xy);
      if (stop.id === 'cursor') pin(c, p, '+', accent, large);
      if (!large && (p[0] < 5 || p[0] > w - 5 || p[1] < 5 || p[1] > h - 5)) {
        const x = p[0] - w / 2,
          y = p[1] - h / 2;
        const k = Math.min((w / 2 - 9) / Math.abs(x), (h / 2 - 9) / Math.abs(y));
        pin(c, [w / 2 + x * k, h / 2 + y * k], '', accent);
      }
    }
    arrow(c, pos(player.xy), player.yaw, large ? 9 : 7);
    if (large) {
      c.fillStyle = paper;
      c.textAlign = 'left';
      c.font = 'bold 11px sans-serif';
      const scale = overview.zoom > 1.6 ? 50 : 100;
      c.fillText(scale + ' m', 18, h - 32);
      c.fillRect(18, h - 22, scale * k, 2);
    }
  }
  function focus(point) {
    if (overview.zoom > 1) overview.center = point.slice();
  }
  function zoom(ratio, anchor) {
    overview.zoom = clamp(overview.zoom * ratio, 1, 6);
    if (overview.zoom === 1) overview.center = center;
    else if (overview.center === center) overview.center = anchor.xy.slice();
  }
  function pan(dx, dy) {
    if (!inverse || overview.zoom === 1) return;
    const p = inverse(0, 0),
      q = inverse(dx, dy);
    overview.center = [
      clamp(overview.center[0] + p[0] - q[0], a, u),
      clamp(overview.center[1] + p[1] - q[1], b, v),
    ];
  }
  function pick(x, y) {
    if (!inverse) return null;
    let near = null,
      radius = 17;
    for (const point of markers) {
      const [u, v] = project(point.xy);
      const d = Math.hypot(x - u, y - v);
      if (d < radius) {
        near = point;
        radius = d;
      }
    }
    if (near) return near;
    const p = inverse(x, y);
    return p[0] >= a && p[0] < u && p[1] >= b && p[1] < v
      ? { id: 'cursor', xy: p, name: 'Punto del mapa', radius: 2.3 }
      : null;
  }
  return {
    zoom,
    pan,
    pick,
    focus,
    draw: (large, ...state) => paint(large ? big : mini, large, ...state),
  };
}
