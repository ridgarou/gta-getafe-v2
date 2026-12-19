import * as T from 'three';

// Rig articulated in metres. The local front looks towards -Z.
export function makeWalker() {
  const root = new T.Group();
  const materials = new Map();
  function color(hex) {
    if (!materials.has(hex))
      materials.set(hex, new T.MeshStandardMaterial({ color: hex, roughness: 0.82 }));
    return materials.get(hex);
  }
  function joint(parent, x, y, z) {
    const g = new T.Group();
    g.position.set(x, y, z);
    parent.add(g);
    return g;
  }
  function part(parent, geometry, c, x, y, z) {
    const m = new T.Mesh(geometry, color(c));
    m.position.set(x, y, z);
    parent.add(m);
    // The directional shadow map is cached for the static city only.
    m.receiveShadow = true;
    return m;
  }
  const ellipsoid = (p, x, y, z, w, h, d, c) => {
    const m = part(p, new T.SphereGeometry(1, 14, 9), c, x, y, z);
    m.scale.set(w / 2, h / 2, d / 2);
    return m;
  };
  const box = (p, x, y, z, w, h, d, c) => part(p, new T.BoxGeometry(w, h, d), c, x, y, z);
  const pill = (p, x, y, z, r, h, c) =>
    part(p, new T.CapsuleGeometry(r, Math.max(0.001, h - 2 * r), 5, 12), c, x, y, z);
  const skin = 0xb97852,
    dark = 0x33262b,
    jacket = 0xd65327,
    rib = 0x9d351e;
  const jeans = 0x273446,
    boot = 0x343238,
    sole = 0xf5dfc1,
    bag = 0x294a4d,
    trim = 0xe6a13e;
  const pelvis = joint(root, 0, 0.948, 0),
    body = joint(pelvis, 0, 0.025, 0);
  ellipsoid(pelvis, 0, 0, 0, 0.355, 0.27, 0.25, jeans);
  const torso = part(body, new T.CylinderGeometry(0.215, 0.174, 0.47, 16), jacket, 0, 0.249, 0);
  torso.scale.z = 0.66;
  ellipsoid(body, 0, 0.468, 0, 0.472, 0.163, 0.27, jacket);
  ellipsoid(body, 0, 0.035, 0, 0.365, 0.095, 0.257, rib);
  box(body, 0, 0.295, -0.138, 0.018, 0.405, 0.016, 0x732f1e);
  pill(body, 0, 0.533, 0, 0.074, 0.21, skin);
  ellipsoid(body, 0, 0.492, 0.048, 0.367, 0.158, 0.296, rib);
  const head = joint(body, 0, 0.587, -0.018);
  ellipsoid(head, 0, 0.096, 0, 0.225, 0.289, 0.235, skin);
  ellipsoid(head, 0, 0.143, 0.032, 0.247, 0.257, 0.244, dark);
  ellipsoid(head, 0, 0.031, -0.072, 0.174, 0.111, 0.084, 0x754233);
  ellipsoid(head, 0, 0.073, -0.118, 0.041, 0.046, 0.048, skin);
  for (const s of [-1, 1]) {
    ellipsoid(head, s * 0.112, 0.085, 0, 0.037, 0.068, 0.04, skin);
    ellipsoid(head, s * 0.041, 0.11, -0.109, 0.021, 0.015, 0.013, dark);
    box(head, s * 0.045, 0.133, -0.106, 0.054, 0.013, 0.012, dark);
  }
  ellipsoid(head, 0, 0.203, 0.002, 0.269, 0.199, 0.266, 0x203946);
  ellipsoid(head, 0, 0.175, -0.124, 0.237, 0.024, 0.173, 0x243b43);
  box(head, 0, 0.196, 0.134, 0.063, 0.029, 0.008, 0xd3874b);
  // Canvas backpack, flap, pocket and both shoulder straps.
  const backpack = joint(body, 0, 0.256, 0.154);
  ellipsoid(backpack, 0, 0.04, 0, 0.333, 0.435, 0.194, bag);
  box(backpack, 0, -0.013, 0.038, 0.286, 0.28, 0.126, bag);
  box(backpack, 0, -0.072, 0.111, 0.235, 0.123, 0.048, 0x386063);
  box(backpack, 0, -0.028, 0.138, 0.235, 0.014, 0.009, trim);
  ellipsoid(backpack, 0, 0.126, 0.065, 0.329, 0.185, 0.126, 0x36595a);
  box(backpack, 0, 0.108, 0.13, 0.066, 0.052, 0.009, 0xde8b46);
  const legs = [],
    arms = [];
  for (const s of [-1, 1]) {
    const leg = joint(pelvis, 0.096 * s, -0.043, 0);
    pill(leg, 0, -0.187, 0, 0.091, 0.524, jeans);
    const knee = joint(leg, 0, -0.408, 0);
    pill(knee, 0, -0.167, 0, 0.071, 0.466, 0x324456);
    const foot = joint(knee, 0, -0.38, 0);
    ellipsoid(foot, 0, -0.016, -0.05, 0.159, 0.154, 0.298, boot);
    ellipsoid(foot, 0, -0.066, -0.055, 0.168, 0.069, 0.302, sole);
    box(foot, 0, -0.004, 0.064, 0.125, 0.055, 0.03, rib);
    legs.push({ leg, knee, foot, s });
    const arm = joint(body, s * 0.209, 0.454, 0);
    arm.rotation.z = s * 0.102;
    pill(arm, 0, -0.116, 0, 0.077, 0.386, jacket);
    const elbow = joint(arm, 0, -0.275, 0);
    pill(elbow, 0, -0.114, 0, 0.064, 0.326, jacket);
    pill(elbow, 0, -0.245, 0, 0.059, 0.095, rib);
    ellipsoid(elbow, 0, -0.32, -0.008, 0.104, 0.173, 0.108, skin);
    arms.push({ arm, elbow, s });
    const strap = pill(body, s * 0.136, 0.356, -0.1, 0.022, 0.34, bag);
    strap.rotation.z = s * 0.11;
    ellipsoid(body, s * 0.148, 0.494, 0.014, 0.061, 0.071, 0.263, bag);
    box(backpack, s * 0.09, 0.093, 0.132, 0.022, 0.083, 0.012, 0x78462e);
  }
  const shaderCanvas = document.createElement('canvas');
  shaderCanvas.width = 128;
  shaderCanvas.height = 128;
  const ctx = shaderCanvas.getContext('2d'),
    g = ctx.createRadialGradient(64, 64, 3, 64, 64, 63);
  g.addColorStop(0, 'rgba(24,22,29,.46)');
  g.addColorStop(1, 'rgba(24,22,29,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 128, 128);
  const shadow = new T.Mesh(
    new T.PlaneGeometry(1.13, 1.04),
    new T.MeshBasicMaterial({
      map: new T.CanvasTexture(shaderCanvas),
      transparent: true,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -2,
    }),
  );
  shadow.rotation.x = -Math.PI / 2;
  let blend = 0;
  function pose(player, t, dt, ground) {
    const [x, y] = player.xy;
    root.position.set(x, ground + player.z, -y);
    shadow.position.set(x, ground + 0.036, -y);
    shadow.material.opacity = 1 - Math.min(0.8, player.z * 0.55);
    root.rotation.y = -player.heading;
    const run = player.speed > 4,
      crouch = player.crouch,
      air = player.z > 0.01;
    blend += (Math.min(1, player.speed / 2.5) - blend) * Math.min(1, dt * 14);
    const cycle = player.stride,
      phase = Math.sin(cycle) * blend;
    pelvis.position.y = 0.94 + (air ? 0 : 0.042 * Math.abs(phase)) - (crouch ? 0.325 : 0);
    pelvis.rotation.y = phase * 0.1;
    body.rotation.y = -phase * 0.21;
    body.rotation.x =
      -(run ? 0.19 : crouch ? 0.34 : 0.045) * Math.max(blend, crouch ? 1 : 0) -
      0.018 * Math.sin(t * 2.7);
    head.rotation.x = -body.rotation.x * 0.74;
    for (const { leg, knee, foot, s } of legs) {
      const swing = s * phase;
      leg.rotation.x = air ? s * 0.45 + 0.32 : (crouch ? 0.87 : 0) + swing * (run ? 0.85 : 0.57);
      knee.rotation.x = air
        ? -0.84
        : -(crouch ? 1.57 : 0.065) - Math.max(0, Math.cos(cycle) * s) * blend * (run ? 1.12 : 0.53);
      foot.rotation.x = -(leg.rotation.x + knee.rotation.x) * 0.69;
    }
    for (const { arm, elbow, s } of arms) {
      arm.rotation.x = air ? -0.72 : -s * phase * (run ? 0.81 : 0.5) - (run ? 0.48 : 0.12);
      elbow.rotation.x = air ? 1.01 : run ? 1.06 : 0.25 + blend * 0.21;
    }
  }
  return { root, shadow, pose };
}
