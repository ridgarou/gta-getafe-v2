import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { makeWalker } from './avatar.mjs';
import { clamp, dist, terrainHeight } from './navigation.mjs';

export const profiles = {
  bajo: { resolution: 0.68, range: 105, details: 68, shadow: 0 },
  medio: { resolution: 0.91, range: 192, details: 108, shadow: 1024 },
  alto: { resolution: 1, range: 310, details: 166, shadow: 2048 },
  ultra: { resolution: 1.55, range: 640, details: 280, shadow: 4096 },
};

function marker() {
  const ring = new T.Group();
  for (let i = 0; i < 2; ++i) {
    const material = new T.MeshBasicMaterial({
      color: i ? 0xff933e : 0xffe6aa,
      transparent: true,
      opacity: 0.93,
      side: T.DoubleSide,
    });
    const disc = new T.Mesh(new T.RingGeometry(i ? 0.93 : 1.56, i ? 1.52 : 1.63, 60), material);
    disc.rotation.x = -Math.PI / 2;
    ring.add(disc);
  }
  const pointer = new T.Mesh(
    new T.OctahedronGeometry(0.31, 0),
    new T.MeshStandardMaterial({ color: 0xffc566, emissive: 0xfd6929, emissiveIntensity: 0.75 }),
  );
  pointer.scale.y = 1.44;
  ring.add(pointer);
  return { ring, pointer };
}

export async function makeWorld(canvas, bytes, terrain, grid) {
  const renderer = new T.WebGLRenderer({
    canvas,
    antialias: true,
    alpha: false,
    powerPreference: 'high-performance',
  });
  renderer.setClearColor(0xa6c9df);
  renderer.outputColorSpace = T.SRGBColorSpace;
  renderer.shadowMap.type = T.PCFShadowMap;
  renderer.shadowMap.autoUpdate = false;
  const scene = new T.Scene(),
    camera = new T.PerspectiveCamera(61, 1, 0.075, 1450);
  scene.fog = new T.Fog(0xc8d7e1, 86, 280);
  const city = (await new GLTFLoader().parseAsync(bytes, '')).scene;
  const objects = [];
  for (const node of city.children) {
    const bounds = new T.Box3().setFromObject(node);
    const center = bounds.getCenter(new T.Vector3()),
      size = bounds.getSize(new T.Vector3());
    objects.push({
      node,
      x: center.x,
      y: -center.z,
      radius: Math.hypot(size.x, size.z) * 0.5,
      details: node.name.includes('_details'),
    });
  }
  const replacements = new Map();
  city.traverse((m) => {
    if (!m.isMesh) return;
    if (!replacements.has(m.material)) {
      const o = m.material;
      if (o.map) o.map.anisotropy = Math.min(4, renderer.capabilities.getMaxAnisotropy());
      replacements.set(
        o,
        new T.MeshLambertMaterial({ map: o.map, vertexColors: o.vertexColors, color: o.color }),
      );
    }
    m.material = replacements.get(m.material);
    m.castShadow = true;
    m.receiveShadow = true;
    m.updateMatrix();
    m.matrixAutoUpdate = false;
  });
  scene.add(city);
  // A gradient sky stays centred on the camera. It has no network-loaded environment texture.
  const sky = new T.Mesh(
    new T.SphereGeometry(1100, 32, 18),
    new T.ShaderMaterial({
      side: T.BackSide,
      depthWrite: false,
      uniforms: { top: { value: new T.Color() }, horizon: { value: new T.Color() } },
      vertexShader: `varying vec3 dir; void main(){dir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
      fragmentShader: `varying vec3 dir; uniform vec3 top; uniform vec3 horizon;
      void main(){vec3 v=normalize(dir);float x=pow(max(0.,v.y),.52);
      gl_FragColor=vec4(mix(horizon,top,x),1.);
      #include <colorspace_fragment>
      }`,
    }),
  );
  sky.renderOrder = -5;
  scene.add(sky);
  const sun = new T.DirectionalLight(0xffe9cf, 2.4);
  sun.castShadow = true;
  const s = sun.shadow;
  s.camera.left = -53;
  s.camera.right = 53;
  s.camera.top = 53;
  s.camera.bottom = -53;
  s.camera.near = 8;
  s.camera.far = 235;
  s.camera.updateProjectionMatrix();
  s.bias = -0.00034;
  s.normalBias = 0.042;
  s.radius = 1.7;
  scene.add(sun, sun.target);
  const fill = new T.HemisphereLight(0xe4f0ff, 0xd3c0ac, 1.93);
  scene.add(fill);
  const actor = makeWalker();
  const goal = marker();
  scene.add(actor.root, actor.shadow, goal.ring);
  const height = (x, y) => terrainHeight(terrain, x, y);
  let profile = profiles.medio,
    lastShadow = [],
    lastTime = -1;
  let previousLocation = [1e6, 1e6],
    needsCull = true;
  let mode = 'walk',
    overview = null;
  function size() {
    const w = canvas.clientWidth,
      h = canvas.clientHeight;
    const dpr = clamp(Math.min(window.devicePixelRatio, 1.35) * profile.resolution, 0.45, 1.6);
    renderer.setPixelRatio(dpr);
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.fov = Math.max(59, Math.min(83, 68 / Math.sqrt(camera.aspect * 0.71)));
    camera.updateProjectionMatrix();
  }
  function quality(p) {
    profile = p;
    size();
    renderer.shadowMap.enabled = !!p.shadow;
    sun.castShadow = !!p.shadow;
    if (s.map) {
      s.map.dispose();
      s.map = null;
    }
    s.mapSize.set(p.shadow || 256, p.shadow || 256);
    lastShadow = [];
    needsCull = true;
    for (const m of replacements.values()) m.needsUpdate = true;
    renderer.shadowMap.needsUpdate = true;
  }
  const temp = new T.Color();
  function lighting(hour, x, y, z, t) {
    const rounded = Math.round(hour * 60);
    const moved = !lastShadow.length || Math.hypot(lastShadow[0] - x, lastShadow[1] - y) > 9;
    if (lastTime === rounded && !moved) return;
    const elev = Math.sin(((hour - 6) * Math.PI) / 12);
    const day = clamp(elev * 2.7 + 0.16, 0, 1);
    const dusk = clamp(1 - Math.abs(elev) * 2.1, 0, 1);
    const horizon = sky.material.uniforms.horizon.value
      .set(0x263850)
      .lerp(temp.set(0xd8e8f0), day)
      .lerp(temp.set(0xffb47d), dusk * 0.68);
    sky.material.uniforms.top.value.set(0x0c1832).lerp(temp.set(0x397ec0), day);
    scene.fog.color.copy(horizon);
    fill.color.set(0x829cc4).lerp(temp.set(0xf1f6ff), day);
    fill.groundColor.set(0x756e80).lerp(temp.set(0xe2c7af), day);
    fill.intensity = 0.71 + day * 1.14;
    sun.color.set(0x91b3ee).lerp(temp.set(0xffead1), day).lerp(temp.set(0xffb062), dusk);
    sun.intensity = day * 2.06 + 0.34;
    if (moved || Math.abs(lastTime - rounded) >= 1) {
      sun.target.position.set(x, z, -y);
      const east = -Math.sin(((hour - 12) / 12) * Math.PI);
      sun.position.set(x + east * 105, z + Math.max(31, elev * 105), -y + 58);
      lastShadow = [x, y, t];
      renderer.shadowMap.needsUpdate = true;
    }
    lastTime = rounded;
  }
  function setMode(next, eye = null) {
    mode = next;
    overview = eye;
    needsCull = true;
    lastShadow = [];
  }
  function render(player, control, t, dt, stop) {
    const [x, y] = player.xy,
      z = height(x, y);
    actor.pose(player, t, dt, z);
    actor.root.visible = !control.first && mode === 'walk';
    actor.shadow.visible = actor.root.visible;
    goal.ring.visible = !!stop && mode === 'walk';
    if (stop) {
      goal.ring.position.set(stop.xy[0], height(...stop.xy) + 0.13, -stop.xy[1]);
      goal.pointer.position.y = 1.61 + Math.sin(t * 2.9) * 0.13;
      goal.pointer.rotation.y = t * 1.82;
      goal.ring.children[1].material.opacity = 0.33 + Math.sin(t * 2.1) * 0.11;
    }
    if (mode === 'inspect' && overview) {
      const [u, v, w, a, b, c] = overview;
      camera.position.set(u, height(u, v) + w, -v);
      camera.lookAt(a, height(a, b) + c, -b);
    } else if (mode === 'aerial') {
      const d = control.zoom * 10,
        yaw = player.yaw;
      camera.position.set(x - d * Math.sin(yaw), z + d * 0.7, -y + d * Math.cos(yaw));
      camera.lookAt(x, z + 3, -y);
    } else {
      const px = player.yaw,
        pitch = control.pitch,
        sin = Math.sin(px),
        cos = Math.cos(px);
      const radius = control.first ? 0 : control.zoom;
      const arm = control.first ? 0 : 0.32;
      const back = [x - radius * sin + arm * cos, y - radius * cos - arm * sin];
      let f = grid.sight(player.xy, back);
      if (f < 1) f = Math.max(0.015, f - 0.065);
      if (f * radius < 0.79) {
        actor.root.visible = false;
        actor.shadow.visible = false;
      }
      const cx = x + (back[0] - x) * f,
        cy = y + (back[1] - y) * f;
      const offset = control.first ? 1.615 : 1.76 + (0.076 - pitch) * radius * f * 0.89;
      const camZ = Math.max(height(cx, cy) + 0.48, z + offset + player.z - (player.crouch ? 0.34 : 0));
      camera.position.set(cx, camZ, -cy);
      camera.lookAt(cx + sin, camZ + Math.tan(pitch), -cy - cos);
    }
    const cx = camera.position.x,
      cy = -camera.position.z;
    sky.position.copy(camera.position);
    lighting(control.hour, x, y, z, t);
    if (needsCull || Math.hypot(cx - previousLocation[0], cy - previousLocation[1]) > 5) {
      const aerial = mode === 'aerial';
      scene.fog.near = aerial ? 180 : profile.range * 0.48;
      scene.fog.far = aerial ? 512 : profile.range;
      for (const item of objects) {
        const range = item.details ? profile.details : profile.range;
        item.node.visible =
          Math.hypot(item.x - cx, item.y - cy) < (aerial ? Math.max(range, 320) : range) + item.radius;
      }
      previousLocation = [cx, cy];
      needsCull = false;
    }
    renderer.render(scene, camera);
  }
  return { render, quality, size, setMode, height, objects, renderer };
}
