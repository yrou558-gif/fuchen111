/* Three.js 場景：程序化建模、手繪描邊（toon + 反向外框）、粒子、鏡頭運鏡 */
const Scene = (() => {
  const COL = [0xd9473b, 0x3b78d9, 0xe8b923, 0x3fa34d], BG = new THREE.Color(0xf3ead2);
  let renderer, scene, camera, sun, fx, plots = [], tweens = [], parts = [], pts, pos, colr, T = 0, last = performance.now(), riverTex, pedestal;
  const MAXP = 1200, cam = { p: new THREE.Vector3(0, 31, 24), t: new THREE.Vector3(0, 0, 1) };
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const ease = k => k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
  const back = k => 1 + 2.7 * Math.pow(k - 1, 3) + 1.7 * Math.pow(k - 1, 2);
  const tween = (ms, fn) => new Promise(res => tweens.push({ t0: performance.now(), ms, fn, res }));

  function mk(geo, c, x = 0, y = 0, z = 0, ol = true) {
    const m = new THREE.Mesh(geo, new THREE.MeshToonMaterial({ color: c }));
    m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true;
    if (ol) { const o = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: 0x3a2a1a, side: THREE.BackSide })); o.scale.setScalar(1.07); m.add(o); }
    return m;
  }
  const flat = (w, h, c, x, y, z, r = 0) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshToonMaterial({ color: c })); m.rotation.x = -Math.PI / 2; m.position.set(x, y, z); m.receiveShadow = true; return m; };
  const disc = (r, c, x, y, z, sz = 1) => { const m = new THREE.Mesh(new THREE.CircleGeometry(r, 32), new THREE.MeshToonMaterial({ color: c })); m.rotation.x = -Math.PI / 2; m.position.set(x, y, z); m.scale.y = sz; return m; };

  function init(canvas, fxEl) {
    fx = fxEl;
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
    renderer.shadowMap.enabled = true;
    scene = new THREE.Scene(); scene.background = BG;
    camera = new THREE.PerspectiveCamera(45, 1, .1, 200);
    scene.add(new THREE.HemisphereLight(0xfff4d6, 0x8aa070, .85));
    sun = new THREE.DirectionalLight(0xfff0c0, .9); sun.castShadow = true;
    Object.assign(sun.shadow.camera, { left: -30, right: 30, top: 22, bottom: -22, far: 80 }); sun.shadow.mapSize.set(2048, 2048);
    scene.add(sun);
    buildMap();
    const g = new THREE.BufferGeometry(); pos = new Float32Array(MAXP * 3); colr = new Float32Array(MAXP * 3);
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(colr, 3));
    pts = new THREE.Points(g, new THREE.PointsMaterial({ size: .45, vertexColors: true, depthWrite: false })); pts.frustumCulled = false; scene.add(pts);
    addEventListener('resize', resize); resize(); loop();
  }
  function resize() { renderer.setSize(innerWidth, innerHeight, false); camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); }

  function buildMap() {
    // 左：濕地山林 / 右：古城
    scene.add(flat(24, 44, 0x9dd17f, -12, 0, 0), flat(24, 44, 0xe3c49a, 12, 0, 0));
    scene.add(disc(6, 0x58b4e0, -13, .03, -15, .45));                       // 七股潟湖
    for (const [x, z] of [[-21, -13], [-19.5, -16], [-22.5, -16.5], [-18, -12.5]]) scene.add(mk(new THREE.ConeGeometry(1, .9, 3), 0xffffff, x, .45, z)); // 鹽田
    for (const [x, z, h] of [[-21, 14, 4], [-16, 16, 3.2], [-11, 14.5, 3.6]]) scene.add(mk(new THREE.ConeGeometry(2.6, h, 6), 0x5fa860, x, h / 2, z)); // 楠西山林
    scene.add(disc(2.6, 0x4aa5d8, -5.5, .03, 14.5, .8));                    // 水庫
    for (let i = 0; i < 8; i++) { scene.add(mk(new THREE.BoxGeometry(2.4, 1.6, .9), 0xb5523b, 3 + i * 2.5, .8, -15)); scene.add(mk(new THREE.BoxGeometry(.7, .5, .9), 0xb5523b, 3 + i * 2.5, 1.85, -15)); } // 安平古堡城牆
    scene.add(mk(new THREE.BoxGeometry(2.2, 3, 2.2), 0xa8452f, 23, 1.5, -15));
    for (let i = 0; i < 5; i++) { scene.add(mk(new THREE.ConeGeometry(.9, 1, 4), i % 2 ? 0xe05a3a : 0xf2c14e, 4 + i * 3.6, .5, 15).rotateY(.78)); scene.add(mk(new THREE.SphereGeometry(.25, 8, 8), 0xff5a2a, 4 + i * 3.6, 1.7, 15, false)); } // 老街市集
    const t = new THREE.Group(); t.add(mk(new THREE.BoxGeometry(3, 1.6, 2), 0xb5523b, 0, .8, 0), mk(new THREE.ConeGeometry(2.7, 1.2, 4), 0xe0902b, 0, 2.2, 0).rotateY(.78)); t.position.set(20.5, 0, 0); scene.add(t); // 廟宇飛簷
    // 曾文溪（流動水紋）
    const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'); x.fillStyle = '#5fb3d9'; x.fillRect(0, 0, 128, 128); x.strokeStyle = '#bfe6f5'; x.lineWidth = 4;
    for (let y = 16; y < 128; y += 32) { x.beginPath(); for (let i = 0; i <= 128; i += 8) x.lineTo(i, y + Math.sin(i / 10) * 5); x.stroke(); }
    riverTex = new THREE.CanvasTexture(c); riverTex.wrapS = riverTex.wrapT = THREE.RepeatWrapping;
    const cv = new THREE.CatmullRomCurve3([V(0, .05, -22), V(-2.5, .05, -9), V(2.5, .05, 0), V(-2.5, .05, 9), V(0, .05, 22)]), N = 60, vs = [], uv = [], ix = [];
    for (let i = 0; i <= N; i++) { const p = cv.getPoint(i / N), tg = cv.getTangent(i / N), nx = -tg.z, nz = tg.x; vs.push(p.x + nx * 1.4, p.y, p.z + nz * 1.4, p.x - nx * 1.4, p.y, p.z - nz * 1.4); uv.push(0, i / N * 10, 1, i / N * 10); if (i < N) ix.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); }
    const rg = new THREE.BufferGeometry(); rg.setAttribute('position', new THREE.Float32BufferAttribute(vs, 3)); rg.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); rg.setIndex(ix);
    const river = new THREE.Mesh(rg, new THREE.MeshBasicMaterial({ map: riverTex, side: THREE.DoubleSide })); scene.add(river);
    pedestal = new THREE.Mesh(new THREE.CylinderGeometry(1.7, 1.9, .3, 6), new THREE.MeshToonMaterial({ color: 0xffd23f, emissive: 0x553300 })); pedestal.position.set(0, .2, 0); scene.add(pedestal);
  }

  function meeple(col) {
    const g = new THREE.Group(), skin = 0xffdcb0;
    g.add(mk(new THREE.CylinderGeometry(.28, .34, .6, 12), col, 0, .4, 0));
    const head = new THREE.Group(); head.position.y = .95; head.add(mk(new THREE.SphereGeometry(.34, 14, 12), skin));
    const hel = mk(new THREE.SphereGeometry(.38, 14, 8, 0, 6.283, 0, 1.57), col, 0, .05, 0); head.add(hel);
    head.add(mk(new THREE.ConeGeometry(.16, .3, 6), 0xe8c050, 0, .5, 0), mk(new THREE.SphereGeometry(.07, 6, 6), 0x222222, -.12, 0, .32, false), mk(new THREE.SphereGeometry(.07, 6, 6), 0x222222, .12, 0, .32, false));
    g.add(head); g.userData.head = head;
    const sc = mk(new THREE.CylinderGeometry(.08, .08, .6, 8), 0x9ec9f0, .38, .6, .1); sc.rotation.z = 1.2; g.add(sc); g.userData.scroll = sc;
    const sp = mk(new THREE.CylinderGeometry(.05, .05, .4, 6), 0x333333, -.38, .6, .15); sp.rotation.z = -.5; g.add(sp);
    return g;
  }
  function setPlayers(players) {
    plots.forEach(p => scene.remove(p.g)); plots = [];
    const lay = { 2: [[-11, 0], [11, 0]], 3: [[-11, -6.5], [11, -6.5], [-11, 6.5]], 4: [[-11, -6.5], [11, -6.5], [-11, 6.5], [11, 6.5]] }[players.length];
    players.forEach((pl, i) => {
      const [x, z] = lay[i], g = new THREE.Group(); g.position.set(x, 0, z);
      const tile = mk(new THREE.BoxGeometry(9, .2, 7), 0xf6efd6, 0, .1, 0, false); tile.material.color.set(COL[i]).lerp(new THREE.Color(0xf6efd6), .75); g.add(tile);
      const m = meeple(COL[i]); m.position.set(-3.7, .2, 2.6); g.add(m);
      const ce = mk(new THREE.OctahedronGeometry(.4), 0x2fd15f, 1.6, 1, 2.6); ce.material.transparent = true; ce.material.opacity = .85; const cc = mk(new THREE.OctahedronGeometry(.4), 0xd22c3a, 3, 1, 2.6); cc.material.transparent = true; cc.material.opacity = .85;
      ce.scale.y = cc.scale.y = 1.6; g.add(ce, cc);
      const ring = new THREE.Mesh(new THREE.RingGeometry(.6, .8, 24), new THREE.MeshBasicMaterial({ color: 0xff2222, side: THREE.DoubleSide, transparent: true })); ring.rotation.x = -Math.PI / 2; ring.position.set(1.6, .25, 2.6); ring.visible = false; g.add(ring);
      scene.add(g); plots.push({ g, x, z, tile, m, ce, cc, ring, used: [], items: [], warn: false, base: tile.material.color.clone() });
    });
    setScores(players); cam.p.copy(over().p); cam.t.copy(over().t);
  }
  function setScores(players) {
    players.forEach((p, i) => { const pl = plots[i]; pl.ce.scale.setScalar(.6 + Math.min(p.eco, 12) * .07); pl.ce.scale.y *= 1.6; pl.cc.scale.setScalar(.6 + Math.min(p.cul, 20) * .04); pl.cc.scale.y *= 1.6; pl.ce.visible = true; pl.warn = p.eco < 5; pl.ring.visible = pl.warn; });
  }

  const over = () => ({ p: V(0, innerWidth < innerHeight ? 42 : 31, innerWidth < innerHeight ? 31 : 24), t: V(0, 0, 1) });
  function fly(p, t, ms = 900) { const p0 = cam.p.clone(), t0 = cam.t.clone(); return tween(ms, k => { k = ease(k); cam.p.lerpVectors(p0, p, k); cam.t.lerpVectors(t0, t, k); }); }
  const overview = () => { const o = over(); return fly(o.p, o.t); };
  const focus = pid => { const p = plots[pid]; return fly(V(p.x * .7, 11, p.z + 11), V(p.x, 0, p.z)); };

  function emit(p, n, o = {}) {
    const cols = (o.colors || [0xffffff]).map(c => new THREE.Color(c));
    for (let i = 0; i < n; i++) {
      const a = Math.random() * 6.283, sp = (o.speed ?? 2) * Math.random();
      parts.push({ x: p.x + (Math.random() - .5) * (o.area || 0), y: p.y, z: p.z + (Math.random() - .5) * (o.area || 0), vx: Math.cos(a) * sp, vz: Math.sin(a) * sp,
        vy: o.sphere ? (Math.random() - .5) * 2 * sp : (o.up ?? 2) * (.5 + Math.random()), g: o.g ?? -3, life: (o.life || 1.2) * (.6 + Math.random() * .6), age: 0, c: cols[(Math.random() * cols.length) | 0] });
    }
    if (parts.length > MAXP) parts.splice(0, parts.length - MAXP);
  }
  const wp = (pid, x = 0, y = 0, z = 0) => V(plots[pid].x + x, y, plots[pid].z + z);

  function landmark(c) {
    const g = new THREE.Group(), tg = c.tags || [];
    if (c.type === 'eco') {
      const wet = tg.some(t => ['濕地', '水庫', '保護區', '七股', '紅樹林'].includes(t));
      if (wet) g.add(disc(.9, 0x4aa5d8, 0, .03, 0));
      const n = tg.includes('山林') || tg.includes('果園') ? 3 : 2;
      for (let i = 0; i < n; i++) { const x = (i - (n - 1) / 2) * .8, z = i % 2 ? .3 : -.3; g.add(mk(new THREE.CylinderGeometry(.08, .1, .5, 6), 0x7a5230, x, .25, z), mk(new THREE.ConeGeometry(.42, 1.1, 7), tg.includes('果園') ? 0x7cc04a : 0x3f9a4a, x, .95, z)); }
      if (c.name.includes('黑面琵鷺') || tg.includes('濕地')) { g.add(mk(new THREE.SphereGeometry(.32, 10, 8), 0xffffff, 0, .45, .7), mk(new THREE.SphereGeometry(.15, 8, 8), 0x222222, .0, .8, .9), mk(new THREE.BoxGeometry(.1, .05, .4), 0x333333, 0, .8, 1.15)); }
    } else {
      const temple = tg.includes('廟會'), museum = tg.includes('博物館');
      g.add(mk(new THREE.BoxGeometry(1.6, museum ? .9 : .8, 1.3), museum ? 0xf2efe6 : 0xb5523b, 0, .45, 0));
      if (museum) g.add(mk(new THREE.SphereGeometry(.6, 12, 8, 0, 6.283, 0, 1.57), 0xdcd6c4, 0, .9, 0));
      else g.add(mk(new THREE.ConeGeometry(1.3, temple ? .9 : .6, 4), temple ? 0xe0902b : 0x8a2f25, 0, temple ? 1.25 : 1.1, 0).rotateY(.78));
      if (temple || tg.includes('老街')) g.add(mk(new THREE.SphereGeometry(.17, 8, 8), 0xff4a1a, .9, .8, .7, false));
    }
    return g;
  }
  async function build(pid, card) {
    await focus(pid);
    const pl = plots[pid]; let i = pl.used.indexOf(false); if (i < 0) i = pl.used.length; pl.used[i] = true;
    const g = landmark(card); g.userData = { name: card.name, i };
    g.position.set(-3.4 + (i % 6) * 1.36, .2, -2.6 + (Math.floor(i / 6) % 4) * 1.2); g.scale.set(.55, .001, .55); pl.g.add(g); pl.items.push(g);
    const w = V(pl.x + g.position.x, .3, pl.z + g.position.z), eco = card.type === 'eco', ringc = eco ? 0x6fe07a : 0xff8a3d;
    const ring = new THREE.Mesh(new THREE.RingGeometry(.3, .6, 24), new THREE.MeshBasicMaterial({ color: ringc, transparent: true, side: THREE.DoubleSide })); ring.rotation.x = -Math.PI / 2; ring.position.copy(w); scene.add(ring);
    emit(w, 50, eco ? { colors: [0x3fbf5a, 0x8ee07a, 0x4aa5d8], up: 3.5, speed: 1.6, g: -2 } : { colors: [0xffc34d, 0xff8a3d, 0xffe28a], up: 2.2, speed: 1.4, g: -.6, life: 1.8 });
    await tween(1100, k => { g.scale.y = .55 * Math.max(.001, back(k)); ring.scale.setScalar(1 + k * 3.5); ring.material.opacity = 1 - k; pl.m.position.y = .2 + Math.abs(Math.sin(k * 12.5)) * .45; pl.m.userData.scroll.rotation.z = 1.2 + Math.sin(k * 25) * .6; });
    pl.m.position.y = .2; scene.remove(ring);
  }
  function removeLandmark(pid, name) {
    const pl = plots[pid], g = pl.items.find(x => x.userData.name === name); if (!g) return;
    pl.items = pl.items.filter(x => x !== g); pl.used[g.userData.i] = false; emit(V(pl.x + g.position.x, .5, pl.z + g.position.z), 30, { colors: [0x8a8a8a, 0xb5523b], up: 2, g: -5 });
    tween(500, k => g.scale.y = .55 * (1 - k)).then(() => pl.g.remove(g));
  }

  async function hit(pid, d) {
    const pl = plots[pid], cl = new THREE.Group(); cl.position.set(pl.x, 6, pl.z);
    for (let i = 0; i < 6; i++) cl.add(mk(new THREE.SphereGeometry(1 + Math.random() * .6, 10, 8), 0x4a4a5a, (i - 2.5) * 1.1, Math.random() * .6, (Math.random() - .5) * 2));
    const sign = mk(new THREE.CylinderGeometry(.9, .9, .15, 3), 0xe01818, 0, -1.8, 0); sign.rotation.x = Math.PI / 2; cl.add(sign); cl.scale.setScalar(.01); scene.add(cl);
    const fl = new THREE.PointLight(0xffffff, 0, 40); fl.position.set(pl.x, 5, pl.z); scene.add(fl);
    await tween(500, k => cl.scale.setScalar(Math.max(.01, k)));
    for (let n = 0; n < 3; n++) {
      const pts = [V(pl.x, 5.5, pl.z)]; for (let i = 1; i < 6; i++) pts.push(V(pl.x + (Math.random() - .5) * 1.6, 5.5 - i, pl.z + (Math.random() - .5) * 1.6));
      const bolt = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 20, .08, 4), new THREE.MeshBasicMaterial({ color: 0xfff3a0 })); scene.add(bolt);
      if (n === 0 && d && d.eco < 0) { pl.ce.visible = false; emit(wp(pid, 1.6, 1, 2.6), 60, { colors: [0x2fd15f, 0xbdf5c8, 0xffffff], speed: 4, up: 5, g: -10, life: 1.4 }); }
      if (d && d.cul < 0 && n === 1) emit(wp(pid, 3, 1, 2.6), 40, { colors: [0xd22c3a, 0xff8a8a], speed: 3, up: 4, g: -9 });
      fl.intensity = 6; emit(wp(pid, 0, .5, 0), 25, { colors: [0x777777, 0x444444], up: 1.5, speed: 1.5, g: .3, life: 1.6 });
      await tween(300, k => { fl.intensity = 6 * (1 - k); pl.m.rotation.z = Math.sin(k * 40) * .3; pl.m.userData.head.rotation.z = Math.sin(k * 30) * .3; }); scene.remove(bolt);
    }
    pl.m.rotation.z = 0; pl.m.userData.head.rotation.z = 0;
    await tween(500, k => cl.scale.setScalar(Math.max(.01, 1 - k))); scene.remove(cl, fl);
  }
  async function attack(targets, deltas) {
    if (targets.length === 1) await focus(targets[0]); else await overview();
    await Promise.all(targets.map(t => hit(t, deltas.find(d => d.pid === t))));
  }
  const shake = pid => tween(700, k => { plots[pid].m.rotation.z = Math.sin(k * 40) * .3 * (1 - k); });

  async function event(kind) {
    await fly(V(0, 14, 11), V(0, 0, 0));
    const run = (ms, fn) => tween(ms, fn);
    if (kind === 'fireworks') await run(2800, () => { if (Math.random() < .07) emit(V((Math.random() - .5) * 24, 7 + Math.random() * 4, (Math.random() - .5) * 12), 70, { colors: [0xff5a36, 0xffd23f, 0xff9f1c, 0xffffff], speed: 5, sphere: true, g: -2.5, life: 1.4 }); });
    else if (kind === 'birds') {
      const bs = []; for (let i = 0; i < 10; i++) { const b = new THREE.Group(), w1 = mk(new THREE.PlaneGeometry(.7, .3), 0xffffff, -.35, 0, 0, false), w2 = mk(new THREE.PlaneGeometry(.7, .3), 0xffffff, .35, 0, 0, false); w1.rotation.x = w2.rotation.x = -1.4; b.add(w1, w2, mk(new THREE.SphereGeometry(.18, 8, 6), 0xffffff, 0, 0, 0, false), mk(new THREE.ConeGeometry(.05, .3, 5), 0xe86a8a, 0, 0, .25, false).rotateX(1.57)); b.userData = { z: (Math.random() - .5) * 18, y: 5 + Math.random() * 2, o: Math.random() * .4, w: [w1, w2] }; scene.add(b); bs.push(b); }
      await run(3600, k => bs.forEach((b, i) => { const kk = Math.max(0, Math.min(1, k * 1.3 - b.userData.o)); b.position.set(-26 + 52 * kk, b.userData.y + Math.sin(kk * 9) * .3, b.userData.z); b.userData.w[0].rotation.z = Math.sin(T * 14 + i) * .6; b.userData.w[1].rotation.z = -Math.sin(T * 14 + i) * .6; }));
      bs.forEach(b => scene.remove(b));
    }
    else if (kind === 'rain' || kind === 'storm') {
      const fl = new THREE.PointLight(0xffffff, 0, 60); fl.position.set(0, 12, 0); scene.add(fl);
      await run(2800, k => { emit(V(0, 12, 0), 8, { colors: [0x4aa3df, 0x8ac4ee], area: 30, up: -12, speed: .2, g: 0, life: .9 }); fl.intensity = kind === 'storm' && Math.random() < .04 ? 8 : fl.intensity * .8; });
      scene.remove(fl);
    }
    else if (kind === 'dust') await run(2500, () => emit(V(0, .5, 0), 5, { colors: [0xb08a5a, 0xc9a672], area: 36, up: .6, speed: 1.5, g: 0, life: 2 }));
    else await run(2800, () => emit(V(0, .3, 0), 4, { colors: [0xffc34d, 0xff8a3d], area: 30, up: 1.6, speed: .3, g: .3, life: 3 })); // lanterns
  }

  function floatText(pid, text, color) {
    const p = plots[pid], v = V(p.x, 2.5, p.z).project(camera), d = document.createElement('div');
    d.className = 'float'; d.textContent = text; d.style.color = color; d.style.left = (v.x * .5 + .5) * innerWidth + 'px'; d.style.top = (-v.y * .5 + .5) * innerHeight + 'px';
    fx.appendChild(d); setTimeout(() => d.remove(), 1700);
    emit(V(p.x, 1, p.z), 18, color === '#c2452d' || color === '#2f9e4f' ? { colors: [0xffe066, 0xfff0a0], up: 3, g: -2 } : { colors: [0x777777, 0x555555], up: 1.5, g: .5, life: 1.5 });
  }

  function loop() {
    requestAnimationFrame(loop);
    const now = performance.now(), dt = Math.min(.05, (now - last) / 1000); last = now; T += dt;
    for (const w of tweens.slice()) { const k = Math.min(1, (now - w.t0) / w.ms); w.fn(k); if (k >= 1) { tweens.splice(tweens.indexOf(w), 1); w.res(); } }
    let n = 0;
    for (let i = parts.length - 1; i >= 0; i--) { const p = parts[i]; p.age += dt; if (p.age > p.life) { parts.splice(i, 1); continue; } p.vy += p.g * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; }
    for (const p of parts) { pos.set([p.x, p.y, p.z], n * 3); const c = p.c.clone().lerp(BG, Math.pow(p.age / p.life, 2)); colr.set([c.r, c.g, c.b], n * 3); n++; }
    pts.geometry.setDrawRange(0, n); pts.geometry.attributes.position.needsUpdate = pts.geometry.attributes.color.needsUpdate = true;
    riverTex.offset.y -= dt * .25;
    sun.position.set(Math.cos(T * .08) * 20, 17 + Math.sin(T * .08) * 3, 10); sun.intensity = .85 + Math.sin(T * .08) * .15;
    pedestal.material.emissive.setScalar(.25 + .15 * Math.sin(T * 3));
    plots.forEach((p, i) => { p.m.userData.head.position.y = .95 + Math.sin(T * 2.5 + i) * .04; p.items.forEach(g => { g.rotation.y = Math.sin(T + g.userData.i) * .02; });
      if (p.warn) { const k = .5 + .5 * Math.sin(T * 8); p.tile.material.color.copy(p.base).lerp(new THREE.Color(0xff4040), k * .6); p.ring.material.opacity = .3 + k * .7; } else p.tile.material.color.copy(p.base); });
    camera.position.copy(cam.p); camera.lookAt(cam.t); renderer.render(scene, camera);
  }
  return { init, setPlayers, setScores, build, removeLandmark, attack, shake, event, overview, floatText, sleep };
})();
