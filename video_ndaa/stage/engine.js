// Deterministic frame renderer: render(t) draws the frame at time t (seconds).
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

const CAM0 = { x: 0, y: 0, z: 0, rx: 0, ry: 0, rz: 0 };
function camAt(s, lt, d) {
  const c = s.cam || { from: { z: -120 }, to: { z: 120 }, e: 'inOut' };
  const p = E[c.e || 'inOut'](cl(lt / (c.d || d)));
  const o = {};
  for (const k in CAM0) o[k] = lerp((c.from || {})[k] ?? 0, (c.to || {})[k] ?? (c.from || {})[k] ?? 0, p) * (k[0] === 'r' ? .4 : 1);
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
  const el = document.createElement('div'); el.className = 'shot'; el.id = 'shot' + i;
  // background
  if (s.bg && !window.FOOTAGE) {
    const b = s.bg;
    const wrap = document.createElement('div'); wrap.style.cssText = 'position:absolute;inset:0;overflow:hidden';
    const ph = document.createElement('div'); ph.className = 'photo';
    ph.style.backgroundImage = `url(${img(b.src)})`;
    if (b.pos) ph.style.backgroundPosition = b.pos;
    const f = { cold: 'grayscale(1) contrast(1.25) brightness(.62)', sepia: 'sepia(.75) contrast(1.15) brightness(.62) saturate(.85)', color: 'contrast(1.1) brightness(.55) saturate(.8)', dark: 'grayscale(.7) brightness(.35) contrast(1.2)' }[b.treat || 'cold'];
    ph.style.filter = f + (b.blur ? ` blur(${b.blur}px)` : '');
    wrap.appendChild(ph);
    const tint = document.createElement('div'); tint.className = 'tint';
    tint.style.background = b.treat === 'sepia' ? 'linear-gradient(180deg,rgba(40,24,6,.25),rgba(10,8,5,.55))' : 'linear-gradient(180deg,rgba(16,30,62,.45),rgba(6,8,14,.75))';
    if (b.treat !== 'sepia') tint.style.mixBlendMode = 'multiply';
    wrap.appendChild(tint);
    el.appendChild(wrap); s._ph = ph;
  }
  const world = document.createElement('div'); world.className = 'world'; el.appendChild(world);
  s._items = (s.items || []).map(it => {
    const l = document.createElement('div'); l.className = 'L';
    l.innerHTML = it.h;
    if (it.w) l.style.width = it.w + 'px';
    if (it.style) l.style.cssText += it.style;
    world.appendChild(l);
    return { it, l };
  });
  s._dyn = {
    hl: [...el.querySelectorAll('[data-hl]')],
    strike: [...el.querySelectorAll('[data-strike]')],
    count: [...el.querySelectorAll('[data-count]')],
    draw: [...el.querySelectorAll('[data-draw]')],
    wd: [...el.querySelectorAll('[data-wd]')],
    typ: [...el.querySelectorAll('[data-type]')],
  };
  s._dyn.draw.forEach(p => { const L = p.getTotalLength ? p.getTotalLength() : 1000; p.style.strokeDasharray = L; p._L = L; });
  s._dyn.typ.forEach(p => { p._full = p.textContent; });
  s._world = world; s._el = el;
  document.getElementById('shots').appendChild(el);
}

function updateShot(s, t) {
  const lt = t - s.at, d = s.end - s.at;
  // background ken burns
  if (s._ph) {
    const kb = s.bg.kb || [1.08, 0, 0, 1.2, 0, 0];
    const p = E.inOut(cl(lt / d));
    const sc = lerp(kb[0], kb[3], p), x = lerp(kb[1], kb[4], p), y = lerp(kb[2], kb[5], p);
    s._ph.style.transform = `translate(${x}px,${y}px) scale(${sc})`;
  }
  const c = camAt(s, lt, d);
  let shx = 0, shy = 0;
  (s.shake || []).forEach(st => { if (t >= st && t < st + .45) { const q = 1 - (t - st) / .45; shx += Math.sin((t - st) * 60) * 7 * q; shy += Math.cos((t - st) * 50) * 5 * q; } });
  s._world.style.transform = `translate3d(${-c.x + shx}px,${-c.y + shy}px,${c.z}px) rotateX(${c.rx}deg) rotateY(${c.ry}deg) rotateZ(${c.rz}deg)`;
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
    const a = +e.dataset.at, dd = +(e.dataset.dur || 1.2), to = +e.dataset.count, dec = +(e.dataset.dec || 0);
    const v = to * E.expo(cl((t - a) / dd));
    e.textContent = (e.dataset.pre || '') + (dec ? v.toFixed(dec) : Math.round(v).toLocaleString('en-US')) + (e.dataset.suf || '');
  });
  D.draw.forEach(p => { const a = +p.dataset.draw, dd = +(p.dataset.dd || .8); p.style.strokeDashoffset = p._L * (1 - E.inOut(cl((t - a) / dd))); });
  D.wd.forEach(w => { const a = +w.dataset.wd; const q = cl((t - a) / .25); w.style.opacity = q; w.style.filter = q < 1 ? `blur(${(1 - q) * 10}px)` : 'none'; });
  D.typ.forEach(p => { const a = +p.dataset.type, cps = +(p.dataset.cps || 40); const n = Math.max(0, Math.floor((t - a) * cps)); p.textContent = p._full.slice(0, n); });
}

// ---- transitions ----
const TD = { whip: .3, zoom: .3, glitch: .3, flash: .3, cut: 0, fade: .4, push: .3 };
const TMAP = k => (k === 'cut' ? 'cut' : 'fade');
function applyTrans(kind, el, p, incoming) {
  // p: 0..1 progress of transition
  let tf = '', f = '', o = 1;
  const q = incoming ? 1 - p : p; // amount of displacement
  switch (kind) {
    case 'whip': { const dir = incoming ? 1 : -1; tf = `translateX(${dir * q * 1400}px)`; f = `blur(${q * 46}px)`; break; }
    case 'push': { const dir = incoming ? 1 : -1; tf = `translateY(${dir * q * 1100}px)`; f = `blur(${q * 36}px)`; break; }
    case 'zoom': { tf = incoming ? `scale(${lerp(1, .35, q)})` : `scale(${1 + q * 2.4})`; f = `blur(${q * 30}px)`; o = incoming ? 1 : 1 - E.in(p); break; }
    case 'fade': o = incoming ? E.inOut(p) : 1 - E.inOut(p); break;
    case 'glitch': case 'flash': default: break;
  }
  el.style.transform = tf; el.style.filter = f; el.style.opacity = o;
}

// ---- fx ----
let NOISE = [];
function makeNoise() {
  const c = document.getElementById('grain'), x = c.getContext('2d');
  for (let k = 0; k < 8; k++) {
    const id = x.createImageData(960, 540);
    let seed = k * 9973 + 1;
    for (let i = 0; i < id.data.length; i += 4) { seed = (seed * 16807) % 2147483647; const v = seed % 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; }
    NOISE.push(id);
  }
}

let CAPS = [];
function renderCaps(t) {
  const el = document.getElementById('caps');
  const c = CAPS.find(c => t >= c.s && t < c.e);
  if (!c || (window.NOCAP || []).some(([a, b]) => t >= a && t < b)) { el.innerHTML = ''; return; }
  const p = P(t, c.s, .12, 'out');
  el.style.transform = `scale(${lerp(.9, 1, p)})`; el.style.opacity = p;
  el.innerHTML = c.w.map(w => `<span class="${t >= w.s - .02 ? (t < w.e + .05 || w === c.w[c.w.length - 1] ? 'on' : '') : ''}">${w.w}</span>`).join('');
  // only the currently spoken word is yellow
  const spans = el.children; let last = -1;
  c.w.forEach((w, i) => { if (t >= w.s - .02) last = i; });
  for (let i = 0; i < spans.length; i++) spans[i].className = i === last ? 'on' : '';
}

function toOld(t) {
  const W = window.TW; if (!W) return t;
  const o = W.o, n = W.n;
  let lo = 0, hi = n.length - 1;
  if (t <= n[0]) return t; if (t >= n[hi]) return o[hi] + (t - n[hi]);
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (n[m] <= t) lo = m; else hi = m; }
  return o[lo] + (t - n[lo]) * (o[hi] - o[lo]) / (n[hi] - n[lo]);
}
function render(tNew) {
  const t = toOld(tNew);
  let i = 0;
  for (let k = 0; k < SHOTS.length; k++) if (t >= SHOTS[k].at) i = k;
  const s = SHOTS[i];
  const kind = TMAP(s.tin || 'cut'), td = TD[s.tin || 'cut'] ?? 0;
  const inTrans = i > 0 && t - s.at < td;
  SHOTS.forEach((x, k) => { x._el.style.display = (k === i || (inTrans && k === i - 1)) ? 'block' : 'none'; });
  updateShot(s, t);
  const sh = document.getElementById('shots');
  sh.style.filter = ''; sh.style.transform = '';
  if (inTrans) {
    const p = (t - s.at) / td;
    const prev = SHOTS[i - 1];
    updateShot(prev, t);
    if (kind === 'glitch' || kind === 'flash' || kind === 'cut') {
      // hard switch at midpoint
      prev._el.style.display = p < .5 ? 'block' : 'none'; s._el.style.display = p < .5 ? 'none' : 'block';
    }
    applyTrans(kind, prev._el, p, false); applyTrans(kind, s._el, p, true);
    prev._el.style.zIndex = 1; s._el.style.zIndex = 2;
    if (kind === 'zoom') { prev._el.style.zIndex = 3; }
  } else { applyTrans('none', s._el, 1, true); s._el.style.zIndex = 2; }
  // glitch / flash overlays
  const fl = document.getElementById('flash'), bars = document.getElementById('bars');
  fl.style.opacity = 0; bars.style.opacity = 0;
  if (inTrans && kind === 'flash') { const p = (t - s.at) / td; fl.style.opacity = (1 - Math.abs(p - .5) * 2) * .85; }
  const g = false;
  if (g) {
    const f = Math.floor(t * FPS);
    sh.style.transform = `translateX(${(rnd(f) - .5) * 60}px) skewX(${(rnd(f + 3) - .5) * 10}deg)`;
    sh.style.filter = `hue-rotate(${rnd(f + 7) > .5 ? 120 : -60}deg) saturate(2.2) contrast(1.4)`;
    bars.style.opacity = .55;
    bars.style.background = `repeating-linear-gradient(0deg,rgba(255,214,10,.0) 0px,rgba(255,214,10,.0) ${20 + rnd(f + 1) * 40}px,rgba(255,40,80,.35) ${20 + rnd(f + 1) * 40}px,rgba(0,230,255,.3) ${26 + rnd(f + 2) * 50}px)`;
  }
  // background drift
  // grain
  const gc = document.getElementById('grain').getContext('2d');
  gc.putImageData(NOISE[Math.floor(t * 24) % 8], 0, 0);
  // light leak on flagged shots
  const lk = document.getElementById('leak');
  if (s.leak) { const lp = (t - s.at) / (s.end - s.at); lk.style.opacity = .5 * Math.sin(Math.PI * cl(lp)); lk.style.background = `radial-gradient(circle at ${lerp(-10, 110, lp)}% 30%,rgba(242,128,74,.5),rgba(249,63,61,.14) 30%,transparent 60%)`; }
  else lk.style.opacity = 0;
  const fc = (window.FOOTCREDITS || []).find(([a, b]) => tNew >= a && tNew < b);
  const cr = [s.credit || '', fc ? fc[2] : ''].filter(Boolean);
  document.getElementById('credit').innerHTML = cr.join('<br>');
  document.getElementById('bug').style.opacity = s.nobug ? 0 : 1;
  renderCaps(t);
}

async function setFoot(t) {
  const im = document.getElementById('foot');
  const f = Math.max(0, Math.min(Math.round((window.TW ? window.TW.total : 266.5) * FPS) - 1, Math.round(t * FPS)));
  im.src = '../footage/frames/f_' + String(f).padStart(5, '0') + '.jpg';
  try { await im.decode(); } catch (e) { console.error('FOOT FAIL ' + f); }
}
async function boot() {
  SHOTS = window.SHOTLIST;
  SHOTS.sort((a, b) => a.at - b.at);
  TOTAL = window.TOTAL_DUR;
  SHOTS.forEach((s, i) => { s.end = i < SHOTS.length - 1 ? SHOTS[i + 1].at : TOTAL; });
  CAPS = window.CAPTIONS || [];
  SHOTS.forEach(buildShot);
  makeNoise();
  await document.fonts.ready;
  await Promise.all([...IMGS].map(src => new Promise(res => { const im = new Image(); im.onload = res; im.onerror = () => { console.error('IMG FAIL ' + src); res(); }; im.src = src; })));
  window.READY = true;
}
