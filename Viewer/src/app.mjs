import { Grid, Walker, clamp, dist, nearestStreet } from './navigation.mjs';
import { Session } from './session.mjs';
import { makeWorld, profiles } from './world.mjs';
import { makeMaps } from './cartography.mjs';
import itinerary from '../route.json';

const el = (id) => document.getElementById(id);
const text = (id, val) => {
  if (el(id).textContent !== val) el(id).textContent = val;
};
const on = (id, fn) => el(id).addEventListener('click', fn);
const canvas = el('scene');
const saveKey = 'getafe-centro.paseo.1';
const touch = () => matchMedia('(pointer:coarse),(max-width:760px)').matches;
const stamp = (v) => String(v).padStart(2, '0');
const clock = (hour) => stamp(Math.floor(hour)) + ':' + stamp(Math.floor(hour * 60) % 60);
const units = (d) => (d > 999 ? (d / 1000).toFixed(1).replace('.', ',') + ' km' : Math.round(d) + ' m');

function stage(percent, msg) {
  el('progress').value = percent;
  text('stage', msg);
}
async function unpack(name, asJSON = true) {
  const block = el(name);
  if (!('DecompressionStream' in window))
    throw new Error('Actualiza tu navegador para abrir el paquete comprimido.');
  const raw = atob(block.textContent.trim());
  const zip = new Uint8Array(raw.length);
  for (let i = 0; i < raw.length; i++) zip[i] = raw.charCodeAt(i);
  const stream = new Blob([zip]).stream().pipeThrough(new DecompressionStream('gzip'));
  const buffer = await new Response(stream).arrayBuffer();
  if (crypto.subtle) {
    const hash = await crypto.subtle.digest('SHA-256', buffer);
    const hex = Array.from(new Uint8Array(hash), (n) => n.toString(16).padStart(2, '0')).join('');
    if (hex !== block.dataset.sha)
      throw new Error('El fichero ' + name + ' ha cambiado. Verifica los hashes de la descarga.');
  }
  block.remove();
  return asJSON ? JSON.parse(new TextDecoder().decode(buffer)) : buffer;
}

let audio = null;
function unlock() {
  if (!el('sound').checked || !window.AudioContext) return;
  audio ??= new AudioContext();
  if (audio.state === 'suspended') audio.resume().catch(() => {});
}
function tone(hz, duration, gain = 0.038, type = 'sine') {
  if (!audio || audio.state !== 'running' || !el('sound').checked) return;
  const osc = audio.createOscillator(),
    amp = audio.createGain(),
    now = audio.currentTime;
  osc.type = type;
  osc.frequency.setValueAtTime(hz, now);
  osc.frequency.exponentialRampToValueAtTime(hz * 0.75, now + duration);
  amp.gain.setValueAtTime(gain, now);
  amp.gain.exponentialRampToValueAtTime(0.0001, now + duration);
  osc.connect(amp);
  amp.connect(audio.destination);
  osc.start(now);
  osc.stop(now + duration + 0.01);
}

async function start() {
  if (!canvas.getContext('webgl2', { antialias: true, powerPreference: 'high-performance' }))
    throw new Error('Activa WebGL 2 y la aceleración gráfica en el navegador.');
  stage(17, 'Leyendo calles y relieve…');
  const [data, terrain, walk, cells, landmarks] = await Promise.all([
    unpack('map.json'),
    unpack('terrain.json'),
    unpack('walk.json'),
    unpack('walk.bin', false),
    unpack('landmarks.json'),
  ]);
  const grid = new Grid(walk, new Uint8Array(cells));
  const player = new Walker(grid, itinerary.spawn);
  const session = new Session(player, itinerary);
  const maps = makeMaps(data, el('mini'), el('big'), itinerary);
  stage(38, 'Comprobando la escena 3D…');
  const glb = await unpack('scene.glb', false);
  stage(68, 'Preparando los edificios y las calles…');
  const world = await makeWorld(canvas, glb, terrain, grid);
  const controls = { first: false, zoom: 5.1, pitch: 0.16, hour: 9.25, cycle: false };
  const keys = new Set();
  const stick = { forward: 0, right: 0, jump: false, sprint: false };
  let active = '',
    mode = 'walk',
    selected = null,
    flashTimer,
    prevTime = performance.now(),
    time = 0,
    lastMap = -2,
    lastSave = -5,
    lastStep = 0,
    lastPosition = null,
    lastCompass = null,
    stampTour = false,
    hidden = false;
  const interests = landmarks.filter((r) => r.recipe !== 'procedural');
  text(
    'stats',
    world.objects.length +
      ' mallas · ' +
      interests.length +
      ' modelos específicos · cuadrícula de paso de 0,5 m.',
  );
  const drawMap = (large = false) =>
    maps.draw(
      large,
      player,
      large ? selected : session.target,
      session.path.length > 1 ? [player.xy, ...session.path.slice(1)] : [],
      session.done,
    );

  function notify(message) {
    clearTimeout(flashTimer);
    text('bubble', message);
    el('bubble').hidden = false;
    flashTimer = setTimeout(() => (el('bubble').hidden = true), 3100);
  }
  function save() {
    try {
      localStorage.setItem(
        saveKey,
        JSON.stringify({
          ...session.save(),
          hour: controls.hour,
          quality: el('quality').value,
          scale: el('scale').value,
          sound: el('sound').checked,
          cycle: controls.cycle,
        }),
      );
    } catch {
      /* Algunos navegadores prohíben persistencia desde file:. */
    }
  }
  function quality() {
    const key = el('quality').value;
    el('custom').hidden = key !== 'custom';
    world.quality(profiles[key] ?? { ...profiles.medio, resolution: Number(el('scale').value) / 100 });
  }
  function changeTime(value) {
    controls.hour = (value + 24) % 24;
    el('solar').value = String(Math.floor(controls.hour * 4));
    text('hour', clock(controls.hour));
    text('solar-readout', clock(controls.hour));
  }
  function restore() {
    el('quality').value = touch() ? 'bajo' : 'medio';
    try {
      const data = JSON.parse(localStorage.getItem(saveKey));
      if (session.restore(data)) {
        if ([...Object.keys(profiles), 'custom'].includes(data.quality))
          el('quality').value = data.quality;
        if (Number.isFinite(Number(data.scale))) el('scale').value = data.scale;
        if (Number.isFinite(data.hour) && data.hour >= 0 && data.hour < 24) controls.hour = data.hour;
        el('sound').checked = data.sound !== false;
        controls.cycle = el('cycle').checked = data.cycle === true;
        notify('Paseo recuperado');
      }
    } catch {
      /* Se conserva el inicio seguro en la plaza. */
    }
    changeTime(controls.hour);
    quality();
  }
  function resetInput() {
    keys.clear();
    stick.right = stick.forward = 0;
    stick.jump = stick.sprint = false;
    el('joystick').firstElementChild.style.transform = '';
  }
  function setMode(next) {
    mode = next;
    world.setMode(next);
    text('aerial', mode === 'aerial' ? 'Volver a pie' : 'Vista aérea');
    text(
      'mode-label',
      mode === 'aerial' ? 'Vista aérea' : controls.first ? 'Primera persona' : 'Exploración libre',
    );
  }
  function setView() {
    controls.first = !controls.first;
    setMode('walk');
    controls.pitch = 0;
  }
  function goHome() {
    player.reset(itinerary.spawn);
    controls.first = false;
    controls.zoom = 5.1;
    controls.pitch = 0.16;
    setMode('walk');
    session.clear();
    lastMap = -1;
    save();
  }
  function refreshTask() {
    const t = session.target,
      done = session.done.length === itinerary.stops.length;
    const ready = !!session.ready;
    text(
      'objective-type',
      t
        ? session.tour
          ? 'PARADA ' + stamp(session.done.length + 1)
          : 'DESTINO'
        : done
          ? 'RUTA COMPLETADA'
          : 'RUTA A PIE',
    );
    text('objective-name', t ? t.name : itinerary.title);
    text('distance', t ? units(session.distance()) : '');
    text(
      'objective-hint',
      t
        ? ready
          ? touch()
            ? 'Toca para registrar'
            : 'Pulsa R para registrar'
          : 'Sigue la línea del mapa'
        : (touch() ? 'Toca' : 'Pulsa R') + (done ? ' para repetir' : ' para empezar'),
    );
    const children = el('dots').children;
    for (let i = 0; i < children.length; i++)
      children[i].className = session.done.includes(itinerary.stops[i].id)
        ? 'done'
        : t?.id === itinerary.stops[i].id
          ? 'active'
          : '';
    text(
      'tour',
      session.tour
        ? 'Continuar ruta'
        : session.done.length && !done
          ? 'Retomar ruta'
          : done
            ? 'Repetir ruta'
            : 'Iniciar ruta',
    );
  }
  function choose(stop) {
    selected = stop;
    for (const b of el('stops').children) b.classList.toggle('active', b.dataset.id === selected?.id);
    el('guide').disabled = !stop;
    el('travel').disabled = !stop || session.tour;
    el('travel').title = session.tour ? 'Quita la ruta para viajar libremente' : '';
    text(
      'selection',
      stop ? stop.name + ' · ' + units(dist(player.xy, stop.xy)) : 'Selecciona un punto transitable',
    );
    drawMap(true);
  }
  function showPanel(id = '') {
    active = id;
    resetInput();
    for (const panel of document.querySelectorAll('.panel')) panel.hidden = panel.id !== id;
    el('shade').hidden = !id;
    el('hud').hidden = !!id || hidden;
    if (id === 'map') {
      choose(session.target ?? itinerary.stops[session.done.length] ?? itinerary.stops[0]);
      requestAnimationFrame(() => drawMap(true));
    }
    if (id) {
      el('leave').focus();
      save();
    } else {
      canvas.focus({ preventScroll: true });
      lastMap = -2;
      prevTime = performance.now();
    }
  }
  function resume() {
    if (active === 'postcard' && stampTour && session.done.length < itinerary.stops.length) {
      if (!session.start()) notify('No hay ruta desde este punto');
    }
    stampTour = false;
    showPanel();
    save();
  }
  function navigate(stop, tour = false) {
    if (!stop || !session.setTarget(stop, tour)) {
      notify('No hay un trayecto libre hasta este punto');
      return;
    }
    save();
    refreshTask();
    lastMap = -2;
    tone(523, 0.16);
  }
  function objective() {
    if (!session.target) {
      if (!session.start()) {
        notify('No hay un trayecto desde este punto');
        return;
      }
      tone(583, 0.23);
      refreshTask();
      lastMap = -2;
      save();
    } else if (session.ready) {
      stampTour = session.tour;
      const item = session.collect();
      tone(632, 0.25);
      setTimeout(() => tone(849, 0.3), 95);
      if (item.story) {
        const completed = stampTour && session.done.length === itinerary.stops.length;
        text(
          'stamp',
          completed
            ? 'RUTA COMPLETADA'
            : stampTour
              ? 'POSTAL ' + stamp(session.done.length) + ' / ' + stamp(itinerary.stops.length)
              : 'DESTINO ALCANZADO',
        );
        text('post-title', item.name);
        text(
          'post-story',
          item.story + (completed ? ' Has reunido todas las postales del recorrido.' : ''),
        );
        text('next', stampTour && !completed ? 'Siguiente parada' : 'Seguir explorando');
        showPanel('postcard');
      } else notify('Has llegado al destino');
      refreshTask();
      lastMap = -2;
      save();
    } else showPanel('map');
  }
  function toggleHud() {
    hidden = !hidden;
    el('hud').hidden = hidden;
    if (hidden)
      setTimeout(() => {
        if (hidden && touch()) {
          hidden = false;
          el('hud').hidden = !!active;
        }
      }, 6000);
  }
  restore();
  for (const [i, s] of [...itinerary.stops, ...itinerary.places].entries()) {
    const btn = document.createElement('button');
    btn.dataset.id = s.id;
    const badge = document.createElement('span');
    const onTour = i < itinerary.stops.length;
    badge.textContent = onTour ? stamp(i + 1) : 'T';
    if (!onTour) btn.title = 'Destino de exploración libre';
    btn.append(badge, s.short);
    btn.onclick = () => {
      maps.focus(s.xy);
      choose(s);
    };
    el('stops').append(btn);
    if (onTour) el('dots').append(document.createElement('i'));
  }
  for (const btn of document.querySelectorAll('[data-panel]'))
    btn.onclick = () => showPanel(btn.dataset.panel);
  for (const btn of document.querySelectorAll('[data-resume]')) btn.onclick = resume;
  on('objective', objective);
  on('next', resume);
  on('leave', resume);
  on('return', () => {
    goHome();
    resume();
  });
  on('view', setView);
  on('aerial', () => {
    setMode(mode === 'walk' ? 'aerial' : 'walk');
    resume();
  });
  on('time', () => {
    changeTime(controls.hour + 3);
    save();
  });
  on('tour', () => {
    if (!session.tour && !session.start()) notify('No hay un trayecto desde este punto');
    refreshTask();
    resume();
  });
  on('clean', () => {
    resume();
    toggleHud();
  });
  on('travel', () => {
    if (!selected || !session.warp(selected)) return;
    controls.pitch = selected.look
      ? Math.atan2(selected.look[2] - 1.65, dist(selected.xy, selected.look))
      : 0;
    setMode('walk');
    refreshTask();
    resume();
    notify(selected.name);
  });
  on('guide', () => {
    const t = selected,
      keep = session.tour && session.target?.id === t?.id;
    resume();
    navigate(t, keep);
  });
  on('cancel', () => {
    session.clear();
    refreshTask();
    resume();
  });
  function zoom(k) {
    maps.zoom(k, selected ?? player);
    drawMap(true);
  }
  on('plus', () => zoom(1.55));
  on('minus', () => zoom(1 / 1.55));
  el('quality').onchange = quality;
  el('scale').onchange = quality;
  el('solar').oninput = (e) => changeTime(+e.target.value / 4);
  el('cycle').onchange = (e) => (controls.cycle = e.target.checked);
  el('sound').onchange = () => {
    unlock();
    tone(525, 0.16);
  };
  el('big').onwheel = (e) => {
    e.preventDefault();
    zoom(e.deltaY < 0 ? 1.2 : 0.83);
  };
  let drag = null;
  el('big').onpointerdown = (e) => {
    drag = { x: e.clientX, y: e.clientY, moved: 0 };
    e.currentTarget.setPointerCapture(e.pointerId);
  };
  el('big').onpointermove = (e) => {
    if (!drag) return;
    const x = e.clientX - drag.x,
      y = e.clientY - drag.y;
    drag.moved += Math.hypot(x, y);
    maps.pan(x, y);
    drag.x = e.clientX;
    drag.y = e.clientY;
    drawMap(true);
  };
  el('big').onpointerup = (e) => {
    if (drag && drag.moved < 7) {
      const bounds = el('big').getBoundingClientRect();
      let goal = maps.pick(e.clientX - bounds.left, e.clientY - bounds.top);
      if (goal?.id === 'cursor') {
        goal.xy = grid.nearest(goal.xy, 12);
        if (!goal.xy) goal = null;
      }
      choose(goal);
    }
    drag = null;
  };
  el('big').onpointercancel = () => (drag = null);
  const actions = {
    KeyH: toggleHud,
    KeyV: setView,
    KeyB: () => setMode(mode === 'aerial' ? 'walk' : 'aerial'),
    KeyM: () => showPanel('map'),
    KeyR: objective,
    Home: goHome,
    KeyF: () => {
      if (document.fullscreenElement) document.exitFullscreen();
      else
        document.documentElement
          .requestFullscreen?.()
          .catch(() => notify('Pantalla completa no disponible'));
    },
    Space: () => {
      stick.jump = true;
    },
  };
  window.addEventListener('keydown', (e) => {
    if (e.ctrlKey || e.altKey || e.metaKey) return;
    if (e.code === 'Escape') {
      e.preventDefault();
      if (e.repeat) return;
      if (active) resume();
      else if (hidden) toggleHud();
      else showPanel('menu');
      return;
    }
    if (active) {
      if (active === 'map' && e.code === 'KeyM' && !e.repeat) resume();
      if (active === 'postcard' && e.code === 'KeyR' && !e.repeat) resume();
      return;
    }
    if (e.code === 'Space' || e.code.startsWith('Arrow')) e.preventDefault();
    if (e.repeat) return;
    unlock();
    keys.add(e.code);
    actions[e.code]?.();
  });
  window.addEventListener('keyup', (e) => keys.delete(e.code));
  window.addEventListener('pointerdown', unlock, { passive: true });
  window.addEventListener('blur', () => {
    resetInput();
    save();
  });
  window.addEventListener('pagehide', save);
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) {
      save();
      resetInput();
    }
  });
  window.addEventListener('resize', () => {
    world.size();
    if (active === 'map') drawMap(true);
    lastMap = -2;
  });
  let look = null;
  canvas.onpointerdown = (e) => {
    if (look) return;
    canvas.setPointerCapture(e.pointerId);
    look = { id: e.pointerId, x: e.clientX, y: e.clientY };
  };
  canvas.onpointermove = (e) => {
    if (!look || look.id !== e.pointerId || active) return;
    player.yaw += (e.clientX - look.x) * 0.0054;
    controls.pitch = clamp(controls.pitch - (e.clientY - look.y) * 0.0042, -1.05, 1.08);
    look.x = e.clientX;
    look.y = e.clientY;
  };
  canvas.onlostpointercapture = () => (look = null);
  canvas.onwheel = (e) => {
    e.preventDefault();
    controls.zoom = clamp(controls.zoom + 0.003 * e.deltaY, 1.3, 9);
  };
  function stickMove(e) {
    const r = el('joystick').getBoundingClientRect(),
      x = e.clientX - r.left - r.width / 2,
      y = e.clientY - r.top - r.height / 2;
    const scale = Math.max(r.width * 0.33, Math.hypot(x, y));
    stick.forward = -y / scale;
    stick.right = x / scale;
    el('joystick').firstElementChild.style.transform =
      'translate(' + (x / scale) * 28 + 'px,' + (y / scale) * 28 + 'px)';
  }
  el('joystick').onpointerdown = (e) => {
    e.currentTarget.setPointerCapture(e.pointerId);
    stickMove(e);
  };
  el('joystick').onpointermove = (e) => {
    if (e.currentTarget.hasPointerCapture(e.pointerId)) stickMove(e);
  };
  el('joystick').onlostpointercapture = () => {
    stick.forward = stick.right = 0;
    el('joystick').firstElementChild.style.transform = '';
  };
  el('sprint').onpointerdown = (e) => {
    stick.sprint = true;
    e.currentTarget.setPointerCapture(e.pointerId);
  };
  el('sprint').onlostpointercapture = () => (stick.sprint = false);
  el('jump').onpointerdown = () => (stick.jump = true);
  const down = (...codes) => Number(codes.some((key) => keys.has(key)));
  function step(now) {
    const dt = clamp((now - prevTime) / 1000, 0, 0.1);
    prevTime = now;
    time += dt;
    player.yaw += (down('KeyE') - down('KeyQ')) * dt * 1.76;
    player.step(dt, {
      forward: down('KeyW', 'ArrowUp') - down('KeyS', 'ArrowDown') + stick.forward,
      right: down('KeyD', 'ArrowRight') - down('KeyA', 'ArrowLeft') + stick.right,
      run: !!down('ShiftLeft', 'ShiftRight') || stick.sprint,
      crouch: !!down('KeyC'),
      jump: stick.jump,
    });
    stick.jump = false;
    if (player.speed > 0.2 && player.z === 0 && time - lastStep > (player.speed > 4 ? 0.26 : 0.42)) {
      lastStep = time;
      tone(105 + Math.cos(time * 7) * 11, 0.059, 0.042, 'triangle');
    }
    if (controls.cycle) changeTime(controls.hour + dt * 0.036);
    if (time - lastMap > 0.14) {
      lastMap = time;
      if (!lastPosition || dist(lastPosition, player.xy) > 1.1) {
        lastPosition = player.xy;
        text('street', nearestStreet(data.roads, player.xy, data.places));
        session.progress();
      }
      drawMap();
      refreshTask();
      const direction = Math.round((player.yaw * 4) / Math.PI);
      if (lastCompass !== direction) {
        lastCompass = direction;
        text('heading', ['N', 'NE', 'E', 'SE', 'S', 'SO', 'O', 'NO'][((direction % 8) + 8) % 8]);
      }
    }
    if (time - lastSave > 4) {
      save();
      lastSave = time;
    }
    if (time > 11) el('hint').style.opacity = '0';
    world.render(player, controls, time, dt, session.target);
  }
  function frame(now) {
    if (!active && !document.hidden) step(now);
    else prevTime = now;
    requestAnimationFrame(frame);
  }
  canvas.addEventListener('webglcontextlost', (e) => {
    e.preventDefault();
    save();
    stage(0, 'La GPU perdió el contexto. Vuelve a abrir el visor con calidad baja.');
    el('loading').hidden = false;
  });
  stage(92, 'Situando al personaje…');
  el('hud').hidden = false;
  refreshTask();
  step(performance.now());
  el('loading').hidden = true;
  canvas.focus();
  requestAnimationFrame(frame);
}
start().catch((e) => {
  console.error(e);
  stage(0, 'No se pudo abrir la escena. ' + e.message);
  el('loading').hidden = false;
});
