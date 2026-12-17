// Deterministic frame renderer: setFoot(t) then render(t) draws the frame at time t (seconds).
const W = 1920, H = 1080, FPS = 30;
const E = {
  lin: x => x,
  out: x => 1 - Math.pow(1 - x, 3),
  in: x => x * x * x,
  inOut: x => (x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2),
  expo: x => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x)),
  back: x => { const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); },
};
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const P = (t, a, d = .5, e = 'out') => E[e](cl((t - a) / Math.max(d, 1e-4)));
const lerp = (a, b, p) => a + (b - a) * p;
// deterministic pseudo-random
function rnd(n) { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }

let SHOTS = [], TOTAL = 0;
const IMGS = new Set();
function img(src) { IMGS.add(src); return src; }
const $ = id => document.getElementById(id);

const CAM0 = { x: 0, y: 0, z: 0, rx: 0, ry: 0, rz: 0 };
function camAt(s, lt, d) {
  const c = s.cam || { from: { z: -120 }, to: { z: 120 }, e: 'inOut' };
  const o = {};
  if (c.keys) {
    // keyframes: [[absolute time, {x,y,z,rx,ry,rz}], ...], eased between neighbours
    const t = s.at + lt, K = c.keys;
    let k = 0; while (k < K.length - 1 && t >= K[k + 1][0]) k++;
    const [ta, A] = K[k], [tb, B] = K[Math.min(k + 1, K.length - 1)];
    const p = tb > ta ? E[c.e || 'inOut'](cl((t - ta) / (tb - ta))) : 1;
    for (const key in CAM0) o[key] = lerp(A[key] ?? 0, B[key] ?? 0, p) * (key[0] === 'r' ? .4 : 1);
  } else {
    const p = E[c.e || 'inOut'](cl(lt / (c.d || d)));
    for (const k in CAM0) o[k] = lerp((c.from || {})[k] ?? 0, (c.to || {})[k] ?? (c.from || {})[k] ?? 0, p) * (k[0] === 'r' ? .4 : 1);
  }
  // optional handheld drift
  const dr = c.drift ?? 1;
  o.x += Math.sin(lt * .7 + s.at) * 6 * dr; o.y += Math.cos(lt * .5 + s.at) * 4 * dr; o.rz += Math.sin(lt * .4) * .15 * dr;
  return o;
}

function inState(it, t) {
  // returns {o,dx,dy,dz,s,b,rz,clip}
  const r = { o: 1, dx: 0, dy: 0, dz: 0, s: 1, b: 0, rz: 0, clip: null };
  if (it.at != null) {
    const d = it.d ?? .55, k = it.k || 'up', p = P(t, it.at, d, k === 'pop' || k === 'stamp' ? 'back' : (k === 'fly' || k === 'slam' ? 'expo' : 'out'));
    const raw = cl((t - it.at) / d);
    if (t < it.at) { r.o = 0; }
    else switch (k) {
      case 'up': r.o = raw * 1.6; r.dy = (1 - p) * 70; r.b = (1 - p) * 8; break;
      case 'down': r.o = raw * 1.6; r.dy = -(1 - p) * 70; r.b = (1 - p) * 8; break;
      case 'left': r.o = raw * 1.6; r.dx = (1 - p) * 140; r.b = (1 - p) * 10; break;
      case 'right': r.o = raw * 1.6; r.dx = -(1 - p) * 140; r.b = (1 - p) * 10; break;
      case 'pop': r.o = raw * 2.5; r.s = lerp(.55, 1, p); break;
      case 'blur': r.o = raw * 1.4; r.b = (1 - p) * 26; r.s = lerp(1.18, 1, p); break;
      case 'fly': r.o = raw * 3; r.dz = -(1 - p) * 2200; break;
      case 'slam': r.o = raw * 4; r.dz = (1 - p) * 900; r.b = (1 - p) * 14; break;
      case 'stamp': r.o = raw * 4; r.s = lerp(2.4, 1, p); r.rz = (1 - p) * -12; break;
      case 'wipe': r.o = 1; r.clip = `inset(-20% ${(1 - E.inOut(raw)) * 100}% -20% 0)`; break;
      case 'wipeu': r.o = 1; r.clip = `inset(${(1 - E.inOut(raw)) * 100}% -20% 0 -20%)`; break;
      case 'fade': r.o = raw; break;
      default: r.o = 1;
    }
    r.o = cl(r.o);
  }
  if (it.out != null && t > it.out) {
    const q = P(t, it.out, it.outd ?? .4, 'in');
    r.o *= 1 - q; r.b += q * 16; r.dz += q * (it.outz ?? 300);
  }
  return r;
}

function buildShot(s, i) {
  const el = document.createElement('div'); el.className = 'shot' + (s.host ? ' hostshot' : ''); el.id = 'shot' + i;
  const world = document.createElement('div'); world.className = 'world'; el.appendChild(world);
  s._items = (s.items || []).filter(Boolean).map(it => {
    const l = document.createElement('div'); l.className = 'L';
    l.innerHTML = it.h;
    if (it.w) l.style.width = it.w + 'px';
    if (it.style) l.style.cssText += it.style;
    world.appendChild(l);
    return { it, l };
  });
  // overlay that rides on the footage (tracks its push-in): highlight boxes on documents, etc.
  if (s.fov) { const fo = document.createElement('div'); fo.className = 'fovl'; fo.innerHTML = s.fov; $('fov').appendChild(fo); s._fov = fo; }
  const q = sel => [...el.querySelectorAll(sel), ...(s._fov ? s._fov.querySelectorAll(sel) : [])];
  s._dyn = { hl: q('[data-hl]'), strike: q('[data-strike]'), count: q('[data-count]'), draw: q('[data-draw]'), wd: q('[data-wd]'), typ: q('[data-type]'), box: q('[data-box]'), rot: q('[data-rot]'), clock: q('[data-clock]') };
  s._dyn.draw.forEach(p => { const L = p.getTotalLength ? p.getTotalLength() : 1000; p.style.strokeDasharray = L; p._L = L; });
  s._dyn.typ.forEach(p => { p._full = p.textContent; });
  s._world = world; s._el = el;
  $('shots').appendChild(el);
}

function updateShot(s, t) {
  const lt = t - s.at, d = s.end - s.at;
  const c = camAt(s, lt, d);
  s._world.style.transform = `translate3d(${-c.x}px,${-c.y}px,${c.z}px) rotateX(${c.rx}deg) rotateY(${c.ry}deg) rotateZ(${c.rz}deg)`;
  const focus = s.focusFixed ? (s.focus ?? 0) : c.z + (s.focus ?? 0), dofK = s.dof ?? .011;
  for (const { it, l } of s._items) {
    const st = inState(it, t);
    const z = (it.z || 0) + st.dz;
    const az = z + c.z;
    let blur = st.b + (it.dof === false ? 0 : Math.min(18, Math.abs(az - focus) * dofK));
    let o = st.o * (it.o ?? 1);
    if (az > 1250) o = 0; else if (az > 850) o *= (1250 - az) / 400;
    if (it.float) { st.dy += Math.sin(t * 1.3 + (it.x || 0)) * it.float; }
    l.style.transform = `translate3d(${(it.x || 0) + st.dx}px,${(it.y || 0) + st.dy}px,${z}px) rotateX(${it.rx || 0}deg) rotateY(${it.ry || 0}deg) rotateZ(${(it.rz || 0) + st.rz}deg) scale(${(it.s || 1) * st.s}) translate(-50%,-50%)`;
    l.style.opacity = o.toFixed(3);
    l.style.filter = blur > .3 ? `blur(${blur.toFixed(1)}px)` : 'none';
    l.style.clipPath = st.clip || 'none';
    l.style.display = o < .002 ? 'none' : 'block';
  }
  const D = s._dyn;
  D.hl.forEach(e => { const a = +e.dataset.hl, dd = +(e.dataset.hd || .6); e.style.setProperty('--p', (E.inOut(cl((t - a) / dd)) * 100).toFixed(1) + '%'); });
  D.strike.forEach(e => { const a = +e.dataset.strike; e.style.setProperty('--sp', (E.out(cl((t - a) / .35)) * 100).toFixed(1) + '%'); });
  D.count.forEach(e => {
    const a = +e.dataset.at, dd = +(e.dataset.dur || 1.2), to = +e.dataset.count, from = +(e.dataset.from || 0), dec = +(e.dataset.dec || 0);
    const v = from + (to - from) * E.expo(cl((t - a) / dd));
    e.textContent = (e.dataset.pre || '') + (dec ? v.toFixed(dec) : Math.round(v).toLocaleString('en-US')) + (e.dataset.suf || '');
  });
  D.draw.forEach(p => { const a = +p.dataset.draw, dd = +(p.dataset.dd || .8); p.style.strokeDashoffset = p._L * (1 - E.inOut(cl((t - a) / dd))); });
  D.wd.forEach(w => { const a = +w.dataset.wd; const q = cl((t - a) / .25); w.style.opacity = q; w.style.filter = q < 1 ? `blur(${(1 - q) * 10}px)` : 'none'; });
  D.typ.forEach(p => { const a = +p.dataset.type, cps = +(p.dataset.cps || 40); const n = Math.max(0, Math.floor((t - a) * cps)); p.textContent = p._full.slice(0, n); });
  // rotation: data-rot="t0,dur,deg0,deg1[,ease]"
  D.rot.forEach(e => { const [a, dd, r0, r1, ee] = e.dataset.rot.split(','); const q = E[ee || 'inOut'](cl((t - +a) / +dd)); e.style.transform = `rotate(${lerp(+r0, +r1, q).toFixed(2)}deg)`; });
  // clock readout: data-clock="t0,dur,sec0,sec1" -> HH:MM:SS, linear
  D.clock.forEach(e => { const [a, dd, s0, s1] = e.dataset.clock.split(',').map(Number); let v = Math.floor(lerp(s0, s1, cl((t - a) / dd))); v = ((v % 86400) + 86400) % 86400; const h = Math.floor(v / 3600), m = Math.floor(v / 60) % 60, sc = v % 60; e.textContent = [h, m, sc].map(x => String(x).padStart(2, '0')).join(':'); });
  // marker boxes drawn around regions of the footage: scale in from the left
  D.box.forEach(b => { const a = +b.dataset.box, dd = +(b.dataset.bd || .45); const q = E.out(cl((t - a) / dd)); b.style.opacity = t < a ? 0 : 1; b.style.clipPath = `inset(-10% ${(1 - q) * 100}% -10% -10%)`; });
}

// ---- transitions ----
// whip/push/zoom/glitch/flash switch at the midpoint (footage too); fade/leak cross-dissolve.
const TD = { whip: .32, push: .32, zoom: .34, glitch: .3, flash: .3, fade: .4, leak: .7, cut: 0 };
const DISSOLVE = k => k === 'fade' || k === 'leak';
function shotIdx(t) { let i = 0; for (let k = 0; k < SHOTS.length; k++) if (t >= SHOTS[k].at) i = k; return i; }
function transInfo(t) {
  const i = shotIdx(t), s = SHOTS[i];
  const kind = s.tin || 'cut', td = TD[kind] ?? 0;
  const p = td > 0 ? (t - s.at) / td : 1;
  return { i, s, kind, td, p, inTrans: i > 0 && td > 0 && p < 1 };
}

// ---- fx ----
let NOISE = [];
function makeNoise() {
  const c = $('grain'), x = c.getContext('2d');
  for (let k = 0; k < 8; k++) {
    const id = x.createImageData(960, 540);
    let seed = k * 9973 + 1;
    for (let i = 0; i < id.data.length; i += 4) { seed = (seed * 16807) % 2147483647; const v = seed % 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; }
    NOISE.push(id);
  }
}
function setRGB(px) { $('rgbR').setAttribute('dx', px.toFixed(1)); $('rgbB').setAttribute('dx', (-px).toFixed(1)); }
function setMB(x, y) { $('mbB').setAttribute('stdDeviation', `${x.toFixed(1)} ${y.toFixed(1)}`); }

function toOld(t) {
  const W = window.TW; if (!W) return t;
  const o = W.o, n = W.n;
  let lo = 0, hi = n.length - 1;
  if (t <= n[0]) return t; if (t >= n[hi]) return o[hi] + (t - n[hi]);
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (n[m] <= t) lo = m; else hi = m; }
  return o[lo] + (t - n[lo]) * (o[hi] - o[lo]) / (n[hi] - n[lo]);
}

function footTf(s, t) {
  if (!s || !s.fz) return { tf: '', or: '50% 50%' };
  const [a, b, ox = 50, oy = 50] = s.fz, p = E.inOut(cl((t - s.at) / (s.end - s.at)));
  return { tf: `scale(${lerp(a, b, p).toFixed(4)})`, or: `${ox}% ${oy}%` };
}

function render(tNew) {
  const t = toOld(tNew);
  const { i, s, kind, p, inTrans } = transInfo(t);
  const prev = i > 0 ? SHOTS[i - 1] : null;
  const dis = inTrans && DISSOLVE(kind);
  const showPrev = inTrans && (dis || p < .5);
  const showCur = !inTrans || dis || p >= .5;
  const A = showPrev && !showCur ? prev : s;       // shot that owns the global look this frame
  SHOTS.forEach((x, k) => {
    const on = (k === i && showCur) || (k === i - 1 && showPrev);
    x._el.style.display = on ? 'block' : 'none';
    if (x._fov) x._fov.style.display = on ? 'block' : 'none';
  });
  if (showCur) updateShot(s, t);
  if (showPrev) updateShot(prev, t);
  s._el.style.opacity = dis ? E.inOut(p).toFixed(3) : 1; s._el.style.zIndex = 2;
  if (prev) { prev._el.style.opacity = dis ? (1 - E.inOut(p)).toFixed(3) : 1; prev._el.style.zIndex = 1; }
  if (s._fov) s._fov.style.opacity = dis ? E.inOut(p).toFixed(3) : 1;
  if (prev && prev._fov) prev._fov.style.opacity = dis ? (1 - E.inOut(p)).toFixed(3) : 1;
  // footage push-in (current footage) and the frozen previous frame for dissolves
  const ft = footTf(A, t);
  const fw = $('fwrap'); fw.style.transform = ft.tf; fw.style.transformOrigin = ft.or;
  const fgw = $('fgw'); fgw.style.display = (A.host && !dis && FGON) ? 'block' : 'none';
  $('fgwrap').style.transform = ft.tf; $('fgwrap').style.transformOrigin = ft.or;
  const fp = $('footp');
  if (dis && s.foot) { const pt = footTf(prev, s.at); fp.style.transform = pt.tf; fp.style.transformOrigin = pt.or; fp.style.opacity = (1 - E.inOut(p)).toFixed(3); }
  else fp.style.opacity = 0;

  // whole-frame transition moves (footage + graphics together)
  let tf = '', flt = [], rgb = 0, mbx = 0, mby = 0, flash = 0, barsOn = 0;
  if (inTrans && !dis) {
    const a = p < .5 ? p / .5 : (1 - p) / .5;   // 0 -> 1 at the cut -> 0
    const out = p < .5;
    switch (kind) {
      case 'whip': tf = `translateX(${(out ? -1 : 1) * E.in(a) * 760}px)`; mbx = a * 70; rgb = a * 10; break;
      case 'push': tf = `translateY(${(out ? -1 : 1) * E.in(a) * 520}px)`; mby = a * 55; break;
      case 'zoom': tf = `scale(${out ? 1 + E.in(a) * 1.1 : 1 + E.in(a) * .45})`; flt.push(`blur(${(a * 26).toFixed(1)}px)`); rgb = a * 8; flash = a * .18; break;
      case 'glitch': { const f = Math.floor(t * FPS); tf = `translateX(${((rnd(f) - .5) * 90 * a).toFixed(1)}px) skewX(${((rnd(f + 3) - .5) * 9 * a).toFixed(2)}deg)`; rgb = 6 + a * 26; barsOn = a; break; }
      case 'flash': flash = (1 - Math.abs(p - .5) * 2) * .88; tf = `scale(${1 + a * .04})`; break;
    }
  }
  // glitch hits inside a shot: s.gl = [t, ...]
  for (const g of (A.gl || [])) if (t >= g && t < g + .22) { const f = Math.floor(t * FPS), a = 1 - (t - g) / .22; tf += ` translateX(${((rnd(f) - .5) * 50 * a).toFixed(1)}px)`; rgb = Math.max(rgb, 5 + a * 18); barsOn = Math.max(barsOn, a * .8); }
  // impact shake: s.shake = [t, ...] moves the whole frame
  for (const st of (A.shake || [])) if (t >= st && t < st + .45) { const q = 1 - (t - st) / .45; tf += ` translate(${(Math.sin((t - st) * 60) * 9 * q).toFixed(1)}px,${(Math.cos((t - st) * 50) * 6 * q).toFixed(1)}px)`; }
  if (rgb > .5) { setRGB(rgb); flt.unshift('url(#rgb)'); }
  if (mbx > .5 || mby > .5) { setMB(mbx, mby); flt.unshift('url(#mb)'); }
  const stg = $('stage'); stg.style.transform = tf; stg.style.filter = flt.join(' ');
  $('flash').style.opacity = flash.toFixed(3);
  const bars = $('bars');
  if (barsOn > 0) { const f = Math.floor(t * FPS); bars.style.opacity = (.6 * barsOn).toFixed(2); bars.style.background = `repeating-linear-gradient(0deg,transparent 0px,transparent ${20 + rnd(f + 1) * 60}px,rgba(249,63,61,.32) ${20 + rnd(f + 1) * 60}px,rgba(242,128,74,.22) ${30 + rnd(f + 2) * 70}px)`; }
  else bars.style.opacity = 0;

  // grain, vignette, scrim per look
  $('grain').getContext('2d').putImageData(NOISE[Math.floor(t * 24) % 8], 0, 0);
  $('grain').style.opacity = A.host ? .05 : .11;
  $('vig').style.opacity = A.host ? .32 : (A.vig ?? 1);
  $('scrim').style.opacity = A.host ? 0 : (A.scrim ?? 1);
  // light leak: on flagged shots, and as the 'leak' transition
  const lk = $('leak');
  let lo = 0, lx = 50;
  if (A.leak) { const lp = (t - A.at) / (A.end - A.at); lo = .5 * Math.sin(Math.PI * cl(lp)); lx = lerp(-10, 110, lp); }
  if (inTrans && kind === 'leak') { lo = Math.max(lo, Math.sin(Math.PI * p) * .95); lx = lerp(-20, 120, p); }
  lk.style.opacity = lo.toFixed(3);
  if (lo > 0) lk.style.background = `radial-gradient(circle at ${lx}% 35%,rgba(242,128,74,.75),rgba(249,63,61,.25) 30%,transparent 62%)`;
  const fc = (window.FOOTCREDITS || []).find(([a, b]) => tNew >= a && tNew < b);
  const cr = [A.credit || '', A.host ? '' : (fc ? fc[2] : '')].filter(Boolean);
  $('credit').innerHTML = cr.join('<br>');
  $('credit').className = A.host ? 'dk' : '';
  $('bug').style.opacity = A.nobug ? 0 : 1;
  $('bug').className = A.host ? 'dk' : '';
}

const fsrc = f => '../footage/frames/f_' + String(f).padStart(5, '0') + '.jpg';
async function setFoot(tNew) {
  const t = toOld(tNew);
  const { s, kind, p, inTrans } = transInfo(t);
  const N = Math.round(TOTAL * FPS);
  let f = Math.max(0, Math.min(N - 1, Math.round(t * FPS))), fp = -1;
  if (inTrans && s.foot) {
    const last = Math.max(0, Math.round(s.at * FPS) - 1);   // last frame of the outgoing footage
    if (DISSOLVE(kind)) fp = last; else if (p < .5) f = last;
  }
  const w = [], im = $('foot'), ip = $('footp');
  const a = fsrc(f);
  if (im._src !== a) { im._src = a; im.src = a; w.push(im.decode().catch(() => console.error('FOOT FAIL ' + f))); }
  if (fp >= 0) { const b = fsrc(fp); if (ip._src !== b) { ip._src = b; ip.src = b; w.push(ip.decode().catch(() => console.error('FOOT FAIL ' + fp))); } }
  await Promise.all(w);
  // foreground: the host cut out by his matte, drawn above the graphics so text sits behind him
  const owner = inTrans && !DISSOLVE(kind) && p < .5 ? SHOTS[SHOTS.indexOf(s) - 1] : s;
  FGON = false;
  if (owner && owner.host && !(inTrans && DISSOLVE(kind))) {
    const ms = '../footage/mattes/m_' + String(f).padStart(5, '0') + '.png';
    const mk = new Image(); mk.src = ms;
    try { await mk.decode(); } catch (e) { console.error('MATTE FAIL ' + f); return; }
    const c = $('fg'), x = c.getContext('2d');
    x.globalCompositeOperation = 'copy'; x.drawImage(mk, 0, 0, 3840, 2160);
    x.globalCompositeOperation = 'source-in'; x.drawImage(im, 0, 0, 3840, 2160);
    x.globalCompositeOperation = 'source-over';
    FGON = true;
  }
}
let FGON = false;
async function boot() {
  SHOTS = window.SHOTLIST;
  SHOTS.sort((a, b) => a.at - b.at);
  TOTAL = window.TOTAL_DUR;
  SHOTS.forEach((s, i) => { s.end = i < SHOTS.length - 1 ? SHOTS[i + 1].at : TOTAL; });
  SHOTS.forEach(buildShot);
  makeNoise();
  await document.fonts.ready;
  await Promise.all([...IMGS].map(src => new Promise(res => { const im = new Image(); im.onload = res; im.onerror = () => { console.error('IMG FAIL ' + src); res(); }; im.src = src; })));
  window.READY = true;
}
