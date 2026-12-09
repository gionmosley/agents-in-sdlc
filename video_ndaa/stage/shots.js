// Shot list. Times are seconds on the final narration track.
window.TOTAL_DUR = 266.5;
const IM = window.IMGMAP || {};
const PH = k => '../assets/img/' + (IM[k] || k) + '.jpg';

// ---------- item helpers ----------
const T = (h, o = {}) => Object.assign({ h }, o);
const big = (txt, o = {}) => T(`<div class="anton nowrap ${o.c || ''}" style="font-size:${(o.fs || 160) * .7}px;${o.css || ''}">${txt}</div>`, o);
const lab = (txt, o = {}) => T(`<div class="bebas nowrap ${o.c || ''}" style="font-size:${(o.fs || 40) * .6}px;${o.css || ''}">${txt}</div>`, o);
const ser = (txt, o = {}) => T(`<div class="serif nowrap ${o.c || ''}" style="font-size:${o.fs || 110}px;${o.css || ''}">${txt}</div>`, o);
const mono = (txt, o = {}) => T(`<div class="mono nowrap ${o.c || ''}" style="font-size:${o.fs || 26}px;${o.css || ''}">${txt}</div>`, o);
const pill = (txt, o = {}) => T(`<div class="pill nowrap" style="${o.css || ''}">${txt}</div>`, o);
const outline = (txt, o = {}) => T(`<div class="anton nowrap" style="font-size:${(o.fs || 520) * .7}px;color:transparent;-webkit-text-stroke:${o.sw || 3}px ${o.col || 'rgba(242,128,74,.55)'}">${txt}</div>`, Object.assign({ dof: true }, o));
const print = (src, o = {}) => T(`<div class="print" style="position:relative;width:${o.pw || 400}px;height:${o.ph || 500}px"><div class="img" style="background-image:url(${img(src)});${o.ipos ? 'background-position:' + o.ipos : ''}"></div><div class="tape"></div></div>`, o);
const tag = (name, sub, o = {}) => T(`<div class="tag" style="position:relative"><span class="t1" style="${o.fs ? 'font-size:' + o.fs * .72 + 'px' : ''}">${name}</span>${sub ? `<span class="t2">${sub}</span>` : ''}</div>`, o);
const stamp = (txt, o = {}) => T(`<div class="stamp" style="position:relative;font-size:${(o.fs || 96) * .7}px">${txt}</div>`, Object.assign({ k: 'stamp', d: .35 }, o));
const node = (txt, o = {}) => T(`<div class="bebas nowrap" style="font-size:${(o.fs || 42) * .6}px;padding:14px 30px 12px;border:2px solid ${o.col || 'var(--y)'};color:${o.col || 'var(--y)'};background:rgba(10,12,17,.88);letter-spacing:3px;${o.css || ''}">${txt}</div>`, o);
const box = (title, sub, o = {}) => T(`<div class="card" style="position:relative;width:${o.bw || 520}px;padding:34px 38px;${o.css || ''}"><div class="bebas" style="font-size:${(o.fs || 54) * .6}px;line-height:1.1;color:${o.col || 'var(--w)'}">${title}</div>${sub ? `<div class="mono" style="font-size:22px;color:var(--mute);margin-top:12px">${sub}</div>` : ''}</div>`, o);
const numcard = (n, title, o = {}) => T(`<div class="card" style="position:relative;width:${o.bw || 470}px;height:${o.bh || 330}px;padding:34px 38px;border-top:6px solid var(--y)"><div class="anton" style="font-size:84px;line-height:1;color:transparent;-webkit-text-stroke:2px var(--y)">${n}</div><div class="anton" style="font-size:${(o.fs || 54) * .7}px;line-height:1.05;margin-top:18px;text-transform:uppercase">${title}</div></div>`, o);
const svgline = (pts, at, o = {}) => T(`<svg width="10" height="10" style="left:0;top:0"><path data-draw="${at}" data-dd="${o.dd || .7}" d="${pts}" fill="none" stroke="${o.col || 'var(--y)'}" stroke-width="${o.sw || 4}" ${o.dash ? '' : ''} stroke-linecap="round"/></svg>`, Object.assign({ x: 0, y: 0, dof: false }, o));
const bars = (n, wmin = 55) => Array.from({ length: n }, (_, i) => `<div class="bar" style="width:${wmin + rnd(i * 3.3 + n) * (100 - wmin)}%"></div>`).join('');
const paper = (o) => T(`<div class="paper" style="position:relative;width:${o.pw || 1000}px;${o.css || ''}"><div class="hd">${o.hd || ''}</div>${o.body || ''}</div>`, o);
const env = (o) => T(`<svg width="220" height="140" viewBox="0 0 220 140"><rect x="2" y="2" width="216" height="136" fill="#ECE5D4" stroke="#999" /><path d="M2 2 L110 80 L218 2" fill="none" stroke="#9b917c" stroke-width="3"/><rect x="150" y="14" width="50" height="30" fill="#E63946" opacity=".8"/></svg>`, o);

function chapter(at, num, title, sub, o = {}) {
  return Object.assign({
    at, tin: o.tin || 'fade', nobug: true, focusFixed: true,
    cam: { from: { z: 700 }, to: { z: 0 }, e: 'expo', d: 1.2 },
    items: [
      outline(num, { x: 330, y: -20, z: -700, fs: 640 }),
      lab('PART ' + num, { x: -560, y: -150, z: 0, fs: 44, c: 'y', at: at + .1, k: 'right', css: 'transform:translateX(50%)' }),
      big(title, { x: -560, y: -40, z: 0, fs: 150, at: at + .15, k: 'up', css: 'transform:translateX(50%)' }),
      sub ? ser(sub, { x: -560, y: 90, z: 60, fs: 70, c: 'y', at: at + .35, k: 'up', css: 'transform:translateX(50%)' }) : null,
      T(`<div style="width:120px;height:8px;background:var(--y)"></div>`, { x: -500, y: -205, z: 0, at: at + .05, k: 'wipe' }),
    ].filter(Boolean),
  }, o);
}
// left-anchored helper: shift by half width using wrapper translate
const LEFT = 'transform:translateX(50%)';

const papers = Array.from({ length: 16 }, (_, i) => paper({
  pw: 520, hd: 'FY2027 NDAA · PAGE ' + (100 + Math.floor(rnd(i) * 1900)), body: bars(9),
  x: (rnd(i + 1) - .5) * 1500, y: (rnd(i + 2) - .5) * 700, z: -i * 260 - 150, rz: (rnd(i + 3) - .5) * 24, s: .9,
}));

window.SHOTLIST = [
  // ===== HOOK =====
  { at: 0, tin: 'cut', nobug: true, focusFixed: true, cam: { from: { z: 650 }, to: { z: 0 }, e: 'expo', d: 1.6 }, focus: 0,
    items: [
      mono('SEC. 219 · SEC. 1217 · SEC. 618 · SEC. 219 · SEC. 1217 · SEC. 618', { x: 0, y: -330, z: -900, c: 'm', fs: 40 }),
      mono('NATIONAL DEFENSE AUTHORIZATION ACT FOR FISCAL YEAR 2027', { x: 0, y: 360, z: -1200, c: 'm', fs: 44 }),
      big('TWO', { x: 0, y: -70, z: 0, fs: 420, c: 'y' }),
      big('SHORT SECTIONS', { x: 0, y: 190, z: 160, fs: 120, at: .9, k: 'up' }),
    ] },
  { at: 2.2, tin: 'whip', focusFixed: true, cam: { from: { z: -2600 }, to: { z: 120 }, e: 'inOut' }, focus: 0, dof: .008,
    items: [
      pill('FY2027 NATIONAL DEFENSE AUTHORIZATION ACT', { x: 0, y: -150, z: 60, at: 2.6, k: 'up', dof: false }),
      big('<span data-count="1000" data-at="4.4" data-dur="1.1" data-suf="+">0</span> PAGES', { x: 0, y: 10, z: 60, fs: 190, at: 4.3, k: 'pop', c: 'y', dof: false, css: 'text-shadow:0 10px 40px rgba(0,0,0,.8)' }),
    ] },
  { at: 5.8, tin: 'zoom', bg: { src: PH('pentagon'), treat: 'cold', kb: [1.25, 0, 0, 1.05, 0, 40] }, shake: [6.75], credit: '',
    cam: { from: { z: -150, ry: -6 }, to: { z: 120, ry: 4 } },
    items: [
      svgline('M-960 -300 C -400 -300, -300 120, 0 40 S 500 -200, 960 -40', 6.6, { col: 'var(--y)', sw: 5, dd: 1.2 }),
      svgline('M-960 260 C -500 260, -200 -60, 100 0 S 600 300, 960 200', 6.8, { col: 'rgba(255,255,255,.6)', sw: 3, dd: 1.2 }),
      big('WIRED', { x: -360, y: -150, z: 120, fs: 230, c: 'y', at: 6.7, k: 'slam' }),
      lab('DIRECTLY INTO', { x: 240, y: -170, z: 40, fs: 54, at: 7.4, k: 'left' }),
      big("THE PENTAGON'S", { x: 120, y: 0, z: 0, fs: 150, at: 8.2, k: 'up' }),
      ser('most advanced weapons programs', { x: 60, y: 150, z: 80, fs: 84, c: 'y', at: 8.8, k: 'blur' }),
    ] },
  { at: 10.8, tin: 'whip', focusFixed: true, cam: { from: { z: -60, x: -80 }, to: { z: 1560, x: 60 }, e: 'lin' }, focus: 0, dof: .014,
    items: [
      mono('01 / ARTIFICIAL INTELLIGENCE', { x: -300, y: -260, z: 0, c: 'm', at: 11.0, k: 'fade' }),
      big('A.I.', { x: -300, y: -120, z: 0, fs: 260, c: 'y', at: 11.0, k: 'blur' }),
      mono('02 / AUTONOMOUS SYSTEMS', { x: 380, y: -160, z: -500, c: 'm', at: 12.6, k: 'fade' }),
      big('AUTONOMOUS<br>SYSTEMS', { x: 300, y: 0, z: -500, fs: 135, at: 12.6, k: 'blur', css: 'text-align:center' }),
      mono('03 / QUANTUM', { x: -300, y: -40, z: -1000, c: 'm', at: 14.2, k: 'fade' }),
      big('QUANTUM', { x: -300, y: 90, z: -1000, fs: 230, c: 'y', at: 14.2, k: 'blur' }),
      mono('04 / CYBER', { x: 280, y: -200, z: -1420, c: 'm', at: 15.5, k: 'fade' }),
      big('CYBER', { x: 280, y: -70, z: -1420, fs: 260, at: 15.5, k: 'blur' }),
      ...Array.from({ length: 14 }, (_, i) => mono(['0101', '∑', 'ISR', 'USA', '⟨ψ⟩', 'C2', 'UAS', 'RF'][i % 8], { x: (rnd(i * 7) - .5) * 1700, y: (rnd(i * 5) - .5) * 900, z: -rnd(i * 11) * 1800, c: 'm', fs: 40, o: .5 })),
    ] },
  { at: 16.5, tin: 'flash', bg: { src: PH('capitol'), treat: 'cold', kb: [1.05, 0, 30, 1.18, 0, -10] }, shake: [19.3],
    cam: { from: { z: -100 }, to: { z: 100 } },
    items: [
      pill('THIS WEEK', { x: 0, y: -290, z: 0, at: 16.7, k: 'up' }),
      big('CONGRESS', { x: 0, y: -130, z: 0, fs: 230, at: 17.8, k: 'up' }),
      big('<span data-strike="19.0">SEC. 219</span> &nbsp; <span data-strike="19.1">SEC. 1217</span>', { x: 0, y: 60, z: 40, fs: 110, c: 'y', at: 18.2, k: 'up' }),
      stamp('THROWN OUT?', { x: 360, y: 220, z: 160, fs: 96, at: 19.2, rz: -6, css: '' }),
    ] },
  { at: 20.0, tin: 'whip', dof: .004, cam: { from: { z: -250, ry: 10, x: -60 }, to: { z: 160, ry: -8, x: 60 } },
    items: [
      lab('01', { x: -620, y: -240, z: 0, c: 'y', fs: 60, at: 20.1, k: 'fade' }),
      big('WHAT WAS IN THEM?', { x: -40, y: -240, z: 0, fs: 120, at: 20.1, k: 'up' }),
      lab('02', { x: -560, y: -40, z: -150, c: 'y', fs: 60, at: 22.0, k: 'fade' }),
      big('WHO KILLED THEM?', { x: 40, y: -40, z: -150, fs: 120, c: 'y', at: 22.0, k: 'up' }),
      lab('03', { x: -500, y: 160, z: -300, c: 'y', fs: 60, at: 22.9, k: 'fade' }),
      big('WHY IT MATTERS', { x: 80, y: 160, z: -300, fs: 120, at: 22.9, k: 'up' }),
    ] },
  { at: 24.0, tin: 'glitch', nobug: true, focusFixed: true, shake: [24.05], cam: { from: { z: 500 }, to: { z: 0 }, e: 'expo', d: 1 },
    items: [
      lab('POLITICAL LENS · BREAKDOWN', { x: 0, y: -220, z: 0, c: 'y', fs: 44 }),
      big('THE DEFENSE DEAL', { x: 0, y: -90, z: 0, fs: 150 }),
      big('CONGRESS IS DROPPING', { x: 0, y: 60, z: 40, fs: 130, c: 'y' }),
      mono('FY2027 NDAA · §219 · §1217 · §618', { x: 0, y: 190, z: 0, c: 'm', fs: 34 }),
    ] },

  // ===== 01 THE BILL =====
  chapter(25.4, '01', 'THE BILL', 'every year, without fail'),
  { at: 26.9, tin: 'whip', cam: { from: { z: -200, ry: 8 }, to: { z: 120, ry: -4 } },
    items: [
      big('<span class="y">N</span>ATIONAL', { x: -330, y: -230, z: 0, fs: 150, at: 27.15, k: 'right' }),
      big('<span class="y">D</span>EFENSE', { x: -330, y: -80, z: 0, fs: 150, at: 27.55, k: 'right' }),
      big('<span class="y">A</span>UTHORIZATION', { x: -330, y: 70, z: 0, fs: 150, at: 27.85, k: 'right' }),
      big('<span class="y">A</span>CT', { x: -330, y: 220, z: 0, fs: 150, at: 28.3, k: 'right' }),
      big('NDAA', { x: 500, y: -10, z: 60, fs: 260, c: 'y', at: 29.15, k: 'slam' }),
    ], shake: [29.2] },
  { at: 30.8, tin: 'push', bg: { src: PH('pentagon2'), treat: 'cold', kb: [1.3, -40, 0, 1.1, 40, 0] },
    cam: { from: { z: -120, rx: 6 }, to: { z: 120, rx: -2 } },
    items: [
      ser('the policy', { x: -300, y: -200, z: 0, fs: 100, c: 'y', at: 31.1, k: 'blur' }),
      big('BLUEPRINT', { x: 0, y: -60, z: 0, fs: 250, at: 31.5, k: 'up', css: 'color:transparent;-webkit-text-stroke:3px #fff' }),
      big('BLUEPRINT', { x: 0, y: -60, z: 0, fs: 250, at: 31.7, k: 'wipe', d: .8 }),
      lab('FOR THE ENTIRE U.S. MILITARY', { x: 0, y: 110, z: 60, fs: 64, c: 'y', at: 32.4, k: 'up' }),
    ] },
  { at: 34.1, tin: 'whip', cam: { from: { z: -80 }, to: { z: 120 } },
    items: [
      lab('HOUSE FLOOR VOTE · JULY 22, 2026', { x: 0, y: -230, z: 0, fs: 48, c: 'm', at: 34.15, k: 'up' }),
      big('216 – 212', { x: 0, y: -40, z: 0, fs: 250, at: 34.25, k: 'pop' }),
      stamp('PASSED', { x: 330, y: 110, z: 120, fs: 100, at: 34.9, rz: -8, css: '' }),
    ], shake: [34.95] },
  { at: 35.7, tin: 'zoom', cam: { from: { z: -300, rx: 14 }, to: { z: 80, rx: 6 } },
    items: [
      paper({ pw: 900, hd: 'FY2027 NDAA · MUST-PASS DEFENSE POLICY BILL', body: bars(14), x: 0, y: 40, z: -200, rz: -2 }),
      lab('THE MUST-PASS BILL', { x: 0, y: -330, z: 80, fs: 60, c: 'y', at: 35.8, k: 'up' }),
      box('AMENDMENT', null, { bw: 340, fs: 50, x: -470, y: -60, z: 60, rz: -8, at: 36.8, k: 'slam', css: 'background:#F2804A;color:#111', col: '#111' }),
      box('PROVISION', null, { bw: 320, fs: 50, x: 460, y: -130, z: 100, rz: 7, at: 37.5, k: 'slam', css: 'background:#F2804A', col: '#111' }),
      box('RIDER', null, { bw: 260, fs: 50, x: 380, y: 170, z: 140, rz: -5, at: 38.0, k: 'slam', css: 'background:#F2804A', col: '#111' }),
    ], shake: [36.85, 37.55, 38.05] },
  { at: 39.2, tin: 'whip', bg: { src: PH('house'), treat: 'cold', kb: [1.1, 0, 0, 1.25, -60, 20] },
    cam: { from: { z: -100, ry: 5 }, to: { z: 100, ry: -3 } },
    items: [
      tag('THE HOUSE BILL', 'PASSED JULY 22, 2026', { x: -420, y: -200, z: 0, at: 40.1, k: 'right' }),
      big('SECTION', { x: 0, y: -10, z: 0, fs: 120, at: 40.8, k: 'up' }),
      big('219', { x: 0, y: 150, z: 120, fs: 260, c: 'y', at: 41.2, k: 'slam' }),
    ], shake: [41.25] },
  { at: 42.5, tin: 'whip', bg: { src: PH('senate'), treat: 'cold', kb: [1.25, 40, 0, 1.08, -20, 0] },
    cam: { from: { z: -100, ry: -5 }, to: { z: 100, ry: 3 } },
    items: [
      tag('SENATE ARMED SERVICES', 'COMMITTEE VERSION', { x: 380, y: -200, z: 0, at: 42.8, k: 'left' }),
      ser('its twin', { x: -470, y: -40, z: 60, fs: 110, c: 'y', at: 44.4, k: 'blur' }),
      big('SECTION', { x: 120, y: -10, z: 0, fs: 120, at: 45.1, k: 'up' }),
      big('1217', { x: 120, y: 150, z: 120, fs: 260, c: 'y', at: 45.35, k: 'slam' }),
    ], shake: [45.4] },
  { at: 46.8, tin: 'zoom', cam: { from: { z: -420, rx: 22, ry: -12, y: 120 }, to: { z: 220, rx: 6, ry: 6, y: -20 } },
    items: [
      paper({ pw: 1240, x: 0, y: 40, z: 0, hd: 'HOUSE §219 &nbsp;·&nbsp; SENATE §1217',
        body: `<div class="ti"><span class="hl" data-hl="48.9" data-hd="2.8">UNITED STATES–ISRAEL DEFENSE TECHNOLOGY COOPERATION INITIATIVE.</span></div>${bars(6)}` }),
      lab('BOTH VERSIONS WOULD CREATE:', { x: -330, y: -330, z: 120, fs: 50, c: 'y', at: 47.1, k: 'up' }),
    ] },

  // ===== 02 WHAT IT DID =====
  chapter(53.0, '02', 'WHAT IT DID', 'the fine print'),
  { at: 54.2, tin: 'whip', cam: { from: { z: -150, ry: 14 }, to: { z: 150, ry: -12 } },
    items: [
      ser('on paper', { x: -430, y: -200, z: -100, fs: 100, c: 'm', at: 54.2, k: 'blur' }),
      big('TECHNICAL', { x: -380, y: -80, z: -100, fs: 140, at: 54.4, k: 'up', css: 'font-family:Mono;font-size:110px' }),
      ser('in practice', { x: 330, y: -40, z: 80, fs: 90, c: 'y', at: 55.3, k: 'blur' }),
      big('A STRUCTURAL<br>SHIFT', { x: 330, y: 140, z: 80, fs: 140, c: 'y', at: 56.35, k: 'slam', css: 'text-align:center' }),
    ], shake: [56.4] },
  { at: 57.5, tin: 'push', cam: { from: { z: -200, ry: 16 }, to: { z: 120, ry: -10 } },
    items: [
      lab('THE INITIATIVE WOULD HAVE MANDATED', { x: 0, y: -300, z: 0, fs: 52, c: 'y', at: 57.7, k: 'up' }),
      numcard('01', 'JOINT<br>RESEARCH', { x: -540, y: 20, z: -60, at: 59.05, k: 'up' }),
      numcard('02', 'TECHNOLOGY<br>SHARING', { x: 0, y: 20, z: 0, at: 60.35, k: 'up' }),
      numcard('03', 'CO-PRODUCTION<br>OF WEAPONS', { x: 540, y: 20, z: -60, at: 61.65, k: 'up', fs: 50 }),
      pill('WITH ISRAEL', { x: 0, y: 260, z: 80, at: 63.5, k: 'pop' }),
    ] },
  { at: 64.0, tin: 'zoom', cam: { from: { z: -250, ry: -12 }, to: { z: 100, ry: 10 } }, dof: .006,
    items: [
      svgline('M-560 0 L560 0', 64.1, { col: 'rgba(255,255,255,.35)', sw: 3, dd: .9 }),
      ...[[-360, -230, 65.0], [-180, 240, 66.0], [0, -280, 67.3], [180, 240, 68.0], [360, -230, 68.95]].flatMap(([x, y, a], i) => [
        svgline(`M-560 0 Q ${x / 2 - 200} ${y / 2} ${x} ${y}`, a, { col: 'rgba(242,128,74,.8)', sw: 3, dd: .45 }),
        svgline(`M560 0 Q ${x / 2 + 200} ${y / 2} ${x} ${y}`, a + .1, { col: 'rgba(242,128,74,.8)', sw: 3, dd: .45 }),
      ]),
      node('UNITED STATES', { x: -560, y: 0, z: 0, at: 64.1, k: 'pop', col: '#fff' }),
      node('ISRAEL', { x: 560, y: 0, z: 0, at: 64.25, k: 'pop', col: '#fff' }),
      node('A.I.', { x: -360, y: -230, z: 60, at: 65.0, k: 'pop', fs: 52 }),
      node('AUTONOMOUS SYSTEMS', { x: -180, y: 240, z: 60, at: 66.0, k: 'pop', fs: 46 }),
      node('QUANTUM', { x: 0, y: -280, z: 60, at: 67.3, k: 'pop', fs: 52 }),
      node('BIOTECH', { x: 180, y: 240, z: 60, at: 68.0, k: 'pop', fs: 52 }),
      node('CYBER WARFARE', { x: 360, y: -230, z: 60, at: 68.95, k: 'pop', fs: 46 }),
    ] },
  { at: 70.2, tin: 'whip', bg: { src: PH('pentagon'), treat: 'dark', blur: 6, kb: [1.15, 0, 0, 1.25, 0, 0] },
    cam: { from: { z: -150, rx: 8 }, to: { z: 120, rx: -4 } },
    items: [
      box('DEPARTMENT OF DEFENSE', 'THE PENTAGON', { bw: 640, x: 0, y: -250, z: -80, at: 73.2, k: 'down' }),
      svgline('M0 -175 L0 -95', 73.5, { sw: 4, dd: .4 }),
      box('A DEDICATED OFFICIAL', 'NEW EXECUTIVE AGENT FOR THE INITIATIVE', { bw: 700, fs: 70, col: 'var(--y)', x: 0, y: 0, z: 60, at: 71.2, k: 'slam', css: 'border:3px solid var(--y)' }),
      lab('IN CHARGE OF', { x: -150, y: 175, z: 60, fs: 44, c: 'm', at: 75.2, k: 'up' }),
      big('INTEGRATION', { x: 150, y: 180, z: 60, fs: 90, c: 'y', at: 75.9, k: 'up' }),
    ], shake: [71.25] },
  { at: 77.0, tin: 'push', cam: { from: { z: -150, x: -260, ry: 12 }, to: { z: 120, x: 220, ry: -10 } },
    items: [
      big('ISRAELI<br>TECHNOLOGY', { x: -470, y: -20, z: -200, fs: 140, at: 77.45, k: 'up', css: 'text-align:center' }),
      svgline('M-170 0 L170 0 M120 -40 L170 0 L120 40', 78.5, { sw: 8, dd: .5 }),
      big('AMERICAN<br>PROGRAMS', { x: 480, y: -20, z: 80, fs: 140, c: 'y', at: 79.6, k: 'slam', css: 'text-align:center' }),
      ser('fold into', { x: 0, y: -110, z: 0, fs: 80, c: 'm', at: 79.0, k: 'blur' }),
    ], shake: [79.65] },
  { at: 80.9, tin: 'whip', cam: { from: { z: -300, rx: 18, ry: 10 }, to: { z: 160, rx: 6, ry: -6 } },
    items: [
      paper({ pw: 1000, x: -180, y: 40, z: -150, rz: -3, hd: 'SENATE INTELLIGENCE AUTHORIZATION ACT · FY2027', body: `<div class="ti">SEC. 618. INTELLIGENCE SHARING WITH ISRAEL.</div>${bars(8)}` }),
      big('SEC. 618', { x: 400, y: -150, z: 60, fs: 190, c: 'y', at: 81.6, k: 'slam' }),
      lab("FROM THE SENATE'S INTELLIGENCE BILL", { x: 400, y: 0, z: 60, fs: 44, at: 82.6, k: 'up' }),
    ], shake: [81.65] },
  { at: 84.7, tin: 'zoom', cam: { from: { z: -100 }, to: { z: 140 } },
    items: [
      ...[1, 2, 3, 4].map(i => T(`<div style="width:${i * 300}px;height:${i * 300}px;border-radius:50%;border:2px solid rgba(242,128,74,${.55 - i * .1})"></div>`, { x: 0, y: -10, z: -i * 120, at: 84.75 + i * .15, k: 'pop' })),
      svgline('M0 0 L560 -420', 85.0, { col: 'rgba(242,128,74,.5)', sw: 2, dd: 1.5 }),
      pill('REQUIRED BY LAW', { x: 0, y: -280, z: 60, at: 85.0, k: 'up' }),
      big('EXPAND', { x: 0, y: -80, z: 80, fs: 200, c: 'y', at: 86.15, k: 'slam' }),
      big('INTELLIGENCE SHARING', { x: 0, y: 90, z: 80, fs: 120, at: 86.6, k: 'up' }),
      lab('WITH ISRAEL', { x: 0, y: 200, z: 80, fs: 50, c: 'm', at: 88.3, k: 'up' }),
    ], shake: [86.2] },
  { at: 89.8, tin: 'whip', cam: { from: { z: -260, rx: 10 }, to: { z: 200, rx: 2 } },
    items: [
      paper({ pw: 1380, x: 0, y: 10, z: 0, hd: 'SEC. 618 · KEY LANGUAGE',
        body: `<div class="ti" style="font-size:48px;line-height:1.5">“...that sharing <span class="hl" data-hl="90.0" data-hd="1.2">shall not be suspended,</span> <span class="hl" data-hl="91.55" data-hd=".5">reduced,</span> or <span class="hl" data-hl="92.5" data-hd="1.2">otherwise materially limited.</span>”</div>${bars(3)}` }),
    ] },

  // ===== 03 THE CASE FOR IT =====
  chapter(94.4, '03', 'THE CASE FOR IT', 'who backed it'),
  { at: 95.6, credit: 'Images: TRT World (Rogers); official portraits, public domain', tin: 'whip', bg: { src: PH('capitol'), treat: 'dark', blur: 10, kb: [1.2, 0, 0, 1.3, 0, 0] },
    cam: { from: { z: -180, ry: 6 }, to: { z: 100, ry: -6 } },
    items: [
      pill('SUPPORTERS', { x: 0, y: -330, z: 60, at: 95.7, k: 'up' }),
      print(PH('rogers'), { pw: 330, ph: 410, x: -560, y: -60, z: -60, rz: -4, at: 96.9, k: 'up' }),
      tag('REP. MIKE ROGERS', 'R-AL · CHAIR, ARMED SERVICES', { fs: 40, x: -560, y: 225, z: -60, at: 97.1, k: 'up' }),
      print(PH('budd'), { pw: 330, ph: 410, x: 0, y: -60, z: 30, rz: 3, at: 98.2, k: 'up' }),
      tag('SEN. TED BUDD', 'R-NORTH CAROLINA', { fs: 40, x: 0, y: 225, z: 30, at: 98.4, k: 'up' }),
      print(PH('jackson'), { pw: 330, ph: 410, x: 560, y: -60, z: -60, rz: -2, at: 99.3, k: 'up' }),
      tag('REP. RONNY JACKSON', 'R-TEXAS', { fs: 40, x: 560, y: 225, z: -60, at: 99.6, k: 'up' }),
    ] },
  { at: 100.8, tin: 'push', bg: { src: PH('drone'), treat: 'cold', kb: [1.1, 30, 0, 1.25, -30, 0] }, cam: { from: { z: -120 }, to: { z: 140 } },
    items: [
      ser('the natural', { x: -200, y: -210, z: 0, fs: 100, c: 'm', at: 101.7, k: 'blur' }),
      big('NEXT STEP', { x: 0, y: -60, z: 60, fs: 240, c: 'y', at: 102.15, k: 'slam' }),
      lab("FOR ONE OF AMERICA'S CLOSEST MILITARY PARTNERSHIPS", { x: 0, y: 120, z: 60, fs: 50, at: 103.1, k: 'up' }),
    ], shake: [102.2] },
  { at: 106.0, tin: 'whip', bg: { src: PH('netanyahu'), treat: 'dark', blur: 14, kb: [1.2, 0, 0, 1.3, 0, 0] },
    cam: { from: { z: -150, ry: 8 }, to: { z: 120, ry: -4 } },
    items: [
      tag('BENJAMIN NETANYAHU', 'PRIME MINISTER OF ISRAEL', { x: -440, y: 270, z: 40, at: 106.9, k: 'up' }),
      ser('openly pushed', { x: 360, y: -150, z: 60, fs: 100, c: 'y', at: 108.2, k: 'blur' }),
      big('TO CHANGE THE<br>RELATIONSHIP', { x: 360, y: 20, z: 60, fs: 110, at: 109.2, k: 'up', css: 'text-align:center' }),
    ] },
  { at: 110.9, tin: 'glitch', cam: { from: { z: -100 }, to: { z: 120 } }, shake: [112.3],
    items: [
      T(`<div class="serif y" style="font-size:300px;line-height:1">“</div>`, { x: -700, y: -180, z: -100 }),
      big('<span data-strike="111.9">AID</span>', { x: -560, y: -20, z: 0, fs: 220, at: 111.4, k: 'up' }),
      svgline('M-400 -20 L-240 -20 M-280 -60 L-240 -20 L-280 20', 111.9, { sw: 8, dd: .3 }),
      big('PARTNERSHIP', { x: 180, y: -20, z: 60, fs: 180, c: 'y', at: 112.25, k: 'slam' }),
      lab('— NETANYAHU, IN HIS OWN WORDS', { x: 300, y: 140, z: 60, fs: 44, c: 'm', at: 112.6, k: 'up' }),
    ] },
  { at: 113.3, tin: 'zoom', cam: { from: { z: -300, rx: 16 }, to: { z: 120, rx: 4 } },
    items: [
      paper({ pw: 1000, x: 0, y: 30, z: 0, rz: 1.5, hd: 'FY2027 NDAA · DRAFT', body: `<div class="ti">§219 · §1217 · §618</div>${bars(10)}` }),
      ser('that partnership,', { x: 0, y: -330, z: 160, fs: 90, c: 'y', at: 113.6, k: 'blur' }),
      stamp('WRITTEN INTO LAW', { x: 0, y: 40, z: 180, fs: 120, at: 114.75, rz: -7 }),
    ], shake: [114.8] },

  // ===== 04 THE BACKLASH =====
  chapter(116.3, '04', 'THE BACKLASH', 'what worried the critics'),
  { at: 119.0, tin: 'whip', cam: { from: { z: -250, ry: 14 }, to: { z: 120, ry: 2 } },
    items: [
      paper({ pw: 860, x: -360, y: 20, z: -100, rz: -3, hd: 'NOVEMBER 10, 2026 · LETTER TO CONGRESSIONAL LEADERSHIP',
        body: `<div class="ti" style="font-size:30px">RE: FY2027 NDAA</div>${bars(4)}<div class="ti" style="font-size:32px"><span class="hl" data-hl="122.1" data-hd="1.4">Exclude Sections 1217, 219 and 618 from the final conference report.</span></div>${bars(4)}` }),
      big('<span data-count="12" data-at="120.0" data-dur=".6">0</span>', { x: 520, y: -120, z: 120, fs: 340, c: 'y', at: 119.95, k: 'pop' }),
      lab('SENATORS', { x: 520, y: 90, z: 120, fs: 80, at: 120.3, k: 'up' }),
    ] },
  { at: 124.6, credit: 'Photo: official Senate portrait, public domain', tin: 'push', bg: { src: PH('vanhollen'), treat: 'dark', blur: 14, kb: [1.2, 0, 0, 1.3, 0, 0] }, cam: { from: { z: -150, ry: -6 }, to: { z: 110, ry: 4 } },
    items: [
      print(PH('vanhollen'), { pw: 440, ph: 540, x: 380, y: -40, z: 0, rz: 3, at: 124.65, k: 'up' }),
      tag('SEN. CHRIS VAN HOLLEN', 'D-MARYLAND', { x: 380, y: 270, z: 40, at: 125.6, k: 'up' }),
      ser('led the senate letter', { x: -380, y: -60, z: 60, fs: 96, c: 'y', at: 125.2, k: 'blur' }),
    ] },
  { at: 127.4, tin: 'whip', bg: { src: PH('khanna'), treat: 'dark', blur: 14, kb: [1.2, 0, 0, 1.3, 0, 0] }, cam: { from: { z: -150, ry: 6 }, to: { z: 110, ry: -4 } },
    items: [
      pill('TWO WEEKS LATER · NOV 24, 2026', { x: 0, y: -330, z: 60, at: 127.5, k: 'up' }),
      big('<span data-count="47" data-at="130.35" data-dur=".8">0</span>', { x: 400, y: -110, z: 120, fs: 320, c: 'y', at: 130.3, k: 'pop' }),
      lab('COLLEAGUES SIGN ON', { x: 400, y: 80, z: 120, fs: 64, at: 130.9, k: 'up' }),
      pill('A SECOND LETTER', { x: 400, y: 170, z: 120, at: 131.85, k: 'pop' }),
    ] },
  { at: 132.8, tin: 'zoom', cam: { from: { z: -100 }, to: { z: 120 } },
    items: [
      ser('their case came down to', { x: 0, y: -300, z: 0, fs: 84, c: 'm', at: 132.9, k: 'blur' }),
      big('THREE THINGS', { x: 0, y: -150, z: 80, fs: 180, c: 'y', at: 133.95, k: 'slam' }),
      node('SUPPLY CHAIN', { x: -480, y: 90, z: 0, at: 134.3, k: 'up' }),
      node('OVERSIGHT', { x: 0, y: 90, z: 0, at: 134.45, k: 'up' }),
      node('SECURITY', { x: 480, y: 90, z: 0, at: 134.6, k: 'up' }),
    ], shake: [134.0] },
  chapter(135.1, '1', 'SUPPLY CHAIN', 'concern one', { tin: 'push', shake: [] }),
  { at: 137.3, tin: 'whip', cam: { from: { z: -320, rx: 30, y: 60 }, to: { z: 60, rx: 12, y: -10 } }, dof: .007,
    items: [
      lab("AMERICA'S DEFENSE INDUSTRIAL BASE", { x: 0, y: -330, z: 0, fs: 54, at: 139.7, k: 'up' }),
      ...Array.from({ length: 24 }, (_, i) => { const cx = (i % 8) - 3.5, cy = Math.floor(i / 8) - 1; const il = [2, 5, 9, 12, 14, 19, 21].includes(i);
        return T(`<div style="width:170px;height:120px;border:2px solid ${il ? 'var(--y)' : 'rgba(255,255,255,.3)'};background:${il ? 'rgba(242,128,74,.85)' : 'rgba(20,28,46,.85)'};display:flex;align-items:center;justify-content:center;font-family:Bebas;font-size:34px;letter-spacing:3px;color:${il ? '#111' : 'rgba(255,255,255,.55)'}">${il ? 'IL TECH' : ['RADAR', 'C2', 'SENSOR', 'CHIP', 'UAS', 'SW'][i % 6]}</div>`,
          { x: cx * 200, y: cy * 150, z: 0, at: il ? 137.6 + [2, 5, 9, 12, 14, 19, 21].indexOf(i) * .2 : 137.3 + i * .01, k: il ? 'slam' : 'fade', d: il ? .4 : .3 }); }),
    ] },
  { at: 142.0, tin: 'push', cam: { from: { z: -150, ry: -10 }, to: { z: 130, ry: 8 } },
    items: [
      ser('they argued', { x: -380, y: -280, z: -40, fs: 80, c: 'm' }),
      big('LONG-TERM', { x: -180, y: -140, z: 0, fs: 170, at: 142.4, k: 'up' }),
      big('DEPENDENCIES', { x: 100, y: 10, z: 60, fs: 170, c: 'y', at: 142.95, k: 'slam' }),
      lab('+ FOREIGN LEVERAGE OVER', { x: -330, y: 170, z: 100, fs: 60, at: 144.6, k: 'up' }),
      big('U.S. WEAPONS', { x: 330, y: 170, z: 100, fs: 110, c: 'r', at: 146.1, k: 'slam' }),
    ], shake: [143.0, 146.15] },
  { at: 147.7, tin: 'whip', bg: { src: PH('irondome'), treat: 'sepia', kb: [1.08, 0, 0, 1.25, 0, -30] }, leak: true,
    cam: { from: { z: -120 }, to: { z: 120 } },
    items: [
      pill("THE SENATORS' CLAIM", { x: -520, y: -330, z: 0, at: 147.85, k: 'up' }),
      ser('an existing missile-defense deal', { x: -260, y: -200, z: 0, fs: 72, at: 149.7, k: 'blur' }),
      big('IRON DOME', { x: -200, y: -40, z: 60, fs: 200, c: 'y', at: 151.85, k: 'slam' }),
      big('<span data-strike="153.1">→ UKRAINE</span>', { x: 250, y: 120, z: 60, fs: 130, at: 152.9, k: 'up' }),
    ], shake: [151.9] },
  chapter(154.1, '2', 'OVERSIGHT', 'concern two', { tin: 'push', shake: [] }),
  { at: 156.2, tin: 'whip', cam: { from: { z: -200, ry: 14, x: -120 }, to: { z: 120, ry: -10, x: 120 } },
    items: [
      box('MILITARY AID &<br>ARMS SALES', 'TRACKED · REPORTED · REVIEWED', { bw: 560, fs: 62, x: -500, y: -20, z: -80, at: 157.7, k: 'up' }),
      svgline('M-200 -20 L200 -20 M150 -65 L200 -20 L150 25', 159.3, { sw: 8, dd: .6 }),
      box('PENTAGON ACQUISITION<br>PROGRAMS', 'BURIED IN PROGRAMS OF RECORD', { bw: 600, fs: 62, col: 'var(--y)', x: 500, y: -20, z: 80, at: 160.2, k: 'slam', css: 'border:3px solid var(--y)' }),
      lab('MOVING COOPERATION OUT OF ONE BUCKET — AND INTO ANOTHER', { x: 0, y: -280, z: 0, fs: 44, c: 'm', at: 156.4, k: 'up' }),
    ], shake: [160.25] },
  { at: 162.5, tin: 'zoom', cam: { from: { z: -100 }, to: { z: 140 } },
    items: [
      lab('OVERSIGHT', { x: -420, y: -250, z: 0, fs: 50, c: 'm', at: 162.55, k: 'fade' }),
      T(`<div style="width:840px;height:22px;background:rgba(255,255,255,.12)"><div style="height:100%;width:100%;background:var(--y);transform-origin:left;"></div></div>`, { x: 0, y: -200, z: 0, at: 162.55, k: 'fade' }),
      T(`<div style="width:840px;height:22px;background:#0A0C11;transform-origin:right"></div>`, { x: 0, y: -200, z: 1, at: 162.8, k: 'wipe', d: 2.8 }),
      big('HARDER TO TRACK', { x: 0, y: -40, z: 40, fs: 160, at: 163.15, k: 'up' }),
      big('MUCH HARDER TO SCALE BACK', { x: 0, y: 120, z: 80, fs: 120, c: 'r', at: 164.5, k: 'slam' }),
    ], shake: [164.55] },
  chapter(166.9, '3', 'SECURITY', 'concern three', { tin: 'push', shake: [] }),
  { at: 169.1, tin: 'whip', bg: { src: PH('capitol'), treat: 'dark', blur: 4, kb: [1.15, 0, 0, 1.3, 0, 30] }, cam: { from: { z: -150, rx: 8 }, to: { z: 130, rx: -4 } },
    items: [
      pill('THE INTELLIGENCE MANDATE · §618', { x: 0, y: -330, z: 0, at: 169.3, k: 'up' }),
      big("TIE THE PRESIDENT'S", { x: 0, y: -160, z: 40, fs: 150, at: 170.45, k: 'up' }),
      big('HANDS', { x: 0, y: 0, z: 100, fs: 220, c: 'y', at: 171.3, k: 'slam' }),
      svgline('M-700 -40 C -300 60, 300 -120, 700 -20', 171.3, { col: 'rgba(230,57,70,.85)', sw: 10, dd: .5 }),
      svgline('M-700 30 C -300 -70, 300 110, 700 40', 171.4, { col: 'rgba(230,57,70,.85)', sw: 10, dd: .5 }),
      ser('even when limiting what’s shared might be necessary', { x: 0, y: 150, z: 60, fs: 64, at: 172.3, k: 'blur' }),
    ], shake: [171.35] },
  { at: 175.0, tin: 'glitch', nobug: true, focusFixed: true, cam: { from: { z: 300 }, to: { z: 0 }, e: 'expo', d: .8 },
    items: [ ser("and here's the thing", { x: 0, y: -20, z: 0, fs: 170, c: 'y' }) ] },
  { at: 176.2, tin: 'whip', cam: { from: { z: -100 }, to: { z: 120 } },
    items: [
      T(`<div style="width:2600px;height:1500px;background:linear-gradient(90deg,rgba(40,80,200,.32),rgba(10,12,17,0) 45%,rgba(10,12,17,0) 55%,rgba(210,40,50,.32))"></div>`, { x: 0, y: 0, z: -300, s: 1.8, dof: false, at: 176.2, k: 'fade' }),
      svgline('M0 -460 L0 460', 176.3, { col: 'rgba(255,255,255,.5)', sw: 3, dd: .6 }),
      big('NOT A', { x: 0, y: -170, z: 0, fs: 140, at: 176.45, k: 'up' }),
      big('<span data-strike="178.2">PARTY-LINE</span>', { x: 0, y: -10, z: 60, fs: 200, c: 'y', at: 176.8, k: 'up' }),
      big('FIGHT', { x: 0, y: 150, z: 0, fs: 140, at: 177.3, k: 'up' }),
    ] },
  { at: 179.2, credit: 'Photos: official portraits, public domain', tin: 'push', bg: { src: PH('capitol'), treat: 'dark', blur: 12, kb: [1.2, 0, 0, 1.3, 0, 0] }, cam: { from: { z: -160, ry: 8 }, to: { z: 110, ry: -8 } },
    items: [
      print(PH('sanders'), { pw: 300, ph: 380, x: -640, y: -70, z: -40, rz: -4, at: 179.25, k: 'up' }),
      tag('SEN. BERNIE SANDERS', 'I-VERMONT', { fs: 28, x: -640, y: 180, z: -40, at: 179.5, k: 'up' }),
      print(PH('warren'), { pw: 300, ph: 380, x: -280, y: -70, z: 0, rz: 3, at: 179.95, k: 'up' }),
      tag('SEN. ELIZABETH WARREN', 'D-MASSACHUSETTS', { fs: 28, x: -280, y: 180, z: 0, at: 180.2, k: 'up' }),
      big('SAME<br>SIDE', { x: 130, y: -60, z: 120, fs: 130, c: 'y', at: 181.35, k: 'slam', css: 'text-align:center' }),
      print(PH('massie'), { pw: 300, ph: 380, x: 560, y: -70, z: -20, rz: -2, at: 182.05, k: 'up' }),
      tag('REP. THOMAS MASSIE', 'R-KENTUCKY', { fs: 28, x: 560, y: 180, z: -20, at: 182.3, k: 'up' }),
    ], shake: [181.4] },
  { at: 183.8, tin: 'whip', bg: { src: PH('bannon'), treat: 'dark', blur: 16, kb: [1.2, 0, 0, 1.3, 0, 0] }, cam: { from: { z: -150, ry: -6 }, to: { z: 120, ry: 4 } },
    credit: 'Photo: Gage Skidmore, CC BY-SA 3.0',
    items: [
      print(PH('bannon'), { pw: 420, ph: 520, x: -480, y: -40, z: 0, rz: -3, at: 183.85, k: 'up' }),
      tag('STEVE BANNON', 'FORMER TRUMP WHITE HOUSE STRATEGIST', { x: -480, y: 260, z: 40, at: 184.3, k: 'up' }),
      lab('ON SECTION 219:', { x: 330, y: -230, z: 60, fs: 50, c: 'm', at: 185.0, k: 'up' }),
      big('“ABSOLUTELY AN', { x: 330, y: -100, z: 60, fs: 120, at: 185.6, k: 'up' }),
      big('ABOMINATION.”', { x: 330, y: 40, z: 140, fs: 150, c: 'y', at: 186.95, k: 'slam' }),
    ], shake: [187.0] },

  // ===== 05 OUTSIDE GAME =====
  chapter(188.2, '05', 'THE OUTSIDE GAME', 'behind the letters'),
  { at: 190.6, tin: 'whip', bg: { src: PH('capitol'), treat: 'cold', kb: [1.05, 0, 0, 1.2, 0, 0] }, cam: { from: { z: -100 }, to: { z: 120 } },
    items: [
      ...Array.from({ length: 18 }, (_, i) => env({ x: (rnd(i + 40) - .5) * 1600, y: (rnd(i + 60) - .5) * 600 - 60, z: -500 - rnd(i + 80) * 600, rz: (rnd(i + 90) - .5) * 40, at: 191.7 + i * .16, k: 'fly', d: .9, o: .95 })),
      big('DOZENS OF GROUPS', { x: 0, y: -230, z: 60, fs: 150, c: 'y', at: 191.75, k: 'up' }),
      lab('CIVIL RIGHTS & ADVOCACY ORGANIZATIONS', { x: 0, y: -110, z: 60, css: 'background:rgba(10,12,17,.8);padding:6px 16px 2px', fs: 54, at: 192.3, k: 'up' }),
      pill('SEPTEMBER 2026 · LETTERS TO CONGRESS', { x: 0, y: 220, z: 60, css: 'background:rgba(10,12,17,.85)', at: 194.1, k: 'pop' }),
    ] },
  { at: 196.7, tin: 'push', cam: { from: { z: -120 }, to: { z: 120 } },
    items: [
      lab('ACTIVISTS', { x: 0, y: -300, z: 0, fs: 60, c: 'm', at: 196.9, k: 'up' }),
      T(`<div style="width:1300px;height:26px;background:linear-gradient(90deg,#2f5bd3,#a855f7,#E63946)"></div>`, { x: 0, y: -190, z: 0, at: 197.4, k: 'wipe', d: .9 }),
      lab('ACROSS THE SPECTRUM', { x: 0, y: -130, z: 0, fs: 50, at: 198.1, k: 'up' }),
      big('PRESSURE', { x: 0, y: 30, z: 120, fs: 250, c: 'y', at: 199.9, k: 'slam' }),
      ser('all fall', { x: 300, y: 170, z: 160, fs: 110, at: 200.3, k: 'blur' }),
    ], shake: [199.95] },
  { at: 201.6, tin: 'zoom', cam: { from: { z: -260, rx: 10, ry: 6 }, to: { z: 140, rx: 2, ry: -4 } },
    items: [
      pill('REPORTED THIS WEEK · DEC 8, 2026', { x: -360, y: -330, z: 60, at: 201.8, k: 'up' }),
      T(`<div class="card" style="position:relative;width:1400px;padding:46px 56px;border-left:10px solid var(--y)"><div class="mono" style="font-size:24px;color:var(--mute);letter-spacing:2px">CAPITOL HILL · DEFENSE BILL NEGOTIATIONS</div><div class="anton" style="font-size:60px;line-height:1.1;margin-top:18px;text-transform:uppercase"><span data-type="202.4" data-cps="30">Negotiators poised to drop U.S.–Israel defense integration provisions from final NDAA</span></div></div>`, { x: 0, y: -40, z: 0 }),
      big('<span data-strike="205.0">§219</span>&nbsp; <span data-strike="205.2">§1217</span>&nbsp; <span data-strike="205.4">§618</span>', { x: 0, y: 220, z: 120, fs: 110, c: 'y', at: 204.8, k: 'up' }),
    ] },
  { at: 207.5, tin: 'whip', cam: { from: { z: -120 }, to: { z: 100 } }, shake: [211.35],
    items: [
      lab('JOSH PAUL', { x: 0, y: -340, z: 0, fs: 70, at: 207.6, k: 'up' }),
      lab('A NEW POLICY · FORMER STATE DEPARTMENT OFFICIAL', { x: 0, y: -278, z: 0, fs: 38, c: 'm', at: 208.6, k: 'up' }),
      ser('put it bluntly', { x: 0, y: -175, z: 0, fs: 90, c: 'm', at: 210.1, k: 'blur' }),
      big('“WE WON.”', { x: 0, y: 80, z: 60, fs: 300, c: 'y', at: 211.25, k: 'slam' }),
    ] },

  // ===== 06 NOT OVER =====
  chapter(212.7, '06', 'NOT OVER YET', 'what happens next'),
  { at: 214.2, tin: 'whip', cam: { from: { z: -200, ry: 14 }, to: { z: 100, ry: -8 } },
    items: [
      ...['FINAL TEXT', 'HOUSE VOTE', 'SENATE VOTE', 'SIGNED INTO LAW'].flatMap((s, i) => [
        T(`<div style="width:36px;height:36px;border-radius:50%;border:4px solid ${i === 0 ? 'var(--y)' : 'rgba(255,255,255,.4)'};background:${i === 0 ? 'var(--y)' : 'transparent'};box-shadow:${i === 0 ? '0 0 30px var(--y)' : 'none'}"></div>`, { x: -600 + i * 400, y: -60, z: 0, at: 214.3 + i * .35, k: 'pop' }),
        lab(s, { x: -600 + i * 400, y: 20, z: 0, fs: 46, c: i === 0 ? 'y' : '', at: 214.4 + i * .35, k: 'up' }),
      ]),
      svgline('M-570 -60 L570 -60', 214.3, { col: 'rgba(255,255,255,.3)', sw: 3, dd: 1.2 }),
      ser('pieces can still move', { x: 0, y: 170, z: 80, fs: 100, c: 'y', at: 216.35, k: 'blur' }),
      lab('YOU ARE HERE', { x: -600, y: -130, z: 0, fs: 32, c: 'y', at: 214.5, k: 'down' }),
    ] },
  { at: 218.3, tin: 'push', cam: { from: { z: -120, ry: -8 }, to: { z: 120, ry: 6 } },
    items: [
      T(`<div style="width:380px;background:#ECE5D4;box-shadow:0 40px 80px rgba(0,0,0,.6);text-align:center"><div class="bebas" style="background:var(--red);color:#fff;font-size:60px;padding:16px 0 8px;letter-spacing:6px">DECEMBER</div><div class="anton" style="color:#111;font-size:240px;line-height:1.1">11</div></div>`, { x: -380, y: -20, z: 0, rz: -4, at: 220.3, k: 'slam' }),
      lab('GOVERNMENT FUNDING DEADLINE', { x: 350, y: -80, z: 80, fs: 66, c: 'y', at: 218.9, k: 'up' }),
      ser('the clock is running', { x: 350, y: 20, z: 80, fs: 80, at: 219.6, k: 'blur' }),
    ], shake: [220.35] },
  { at: 221.4, tin: 'whip', bg: { src: PH('drone'), treat: 'cold', kb: [1.1, -30, 0, 1.25, 30, 0] }, cam: { from: { z: -160, ry: 8 }, to: { z: 130, ry: -6 } },
    items: [
      lab('THE FINAL BILL REPORTEDLY KEEPS', { x: 0, y: -330, z: 0, fs: 50, c: 'm', at: 221.5, k: 'up' }),
      big('EXISTING U.S.–ISRAEL PROGRAMS', { x: 0, y: -230, z: 0, fs: 90, at: 222.9, k: 'up' }),
      pill('UP TO', { x: -480, y: -120, z: 100, at: 225.6, k: 'pop' }),
      big('<span data-count="100" data-at="226.0" data-dur="1" data-pre="$" data-suf="M">$0M</span>', { x: 0, y: 10, z: 100, fs: 300, c: 'y', at: 225.95, k: 'pop' }),
      node('COUNTER-DRONE', { x: -230, y: 210, z: 80, at: 227.95, k: 'up' }),
      node('TUNNEL WARFARE', { x: 230, y: 210, z: 80, at: 228.95, k: 'up' }),
    ] },
  { at: 231.4, tin: 'zoom', cam: { from: { z: -220, rx: 12 }, to: { z: 110, rx: 2 } },
    items: [
      ser('the same ideas', { x: 0, y: -330, z: 0, fs: 80, c: 'm', at: 231.9, k: 'blur' }),
      big('COULD RETURN', { x: 0, y: -210, z: 40, fs: 150, c: 'y', at: 233.0, k: 'slam' }),
      svgline('M0 -120 L-470 30', 234.0, { sw: 3, dd: .5, col: 'rgba(255,255,255,.4)' }),
      svgline('M0 -120 L0 30', 234.2, { sw: 3, dd: .5, col: 'rgba(255,255,255,.4)' }),
      svgline('M0 -120 L470 30', 234.4, { sw: 3, dd: .5, col: 'rgba(255,255,255,.4)' }),
      box('A FUTURE BILL', 'NEXT YEAR’S NDAA OR STANDALONE', { bw: 420, fs: 52, x: -470, y: 120, z: 0, at: 234.6, k: 'up' }),
      box('EXECUTIVE TALKS', 'PENTAGON & WHITE HOUSE', { bw: 420, fs: 52, x: 0, y: 120, z: 40, at: 235.4, k: 'up' }),
      box('A NEW MOU', 'MEMORANDUM OF UNDERSTANDING', { bw: 420, fs: 52, x: 470, y: 120, z: 0, at: 237.4, k: 'up', col: 'var(--y)' }),
    ], shake: [233.05] },
  { at: 239.0, tin: 'push', cam: { from: { z: -140, x: -150 }, to: { z: 120, x: 150 } },
    items: [
      lab('U.S. MILITARY AID TO ISRAEL', { x: 0, y: -300, z: 0, fs: 60, at: 239.6, k: 'up' }),
      svgline('M-760 0 L760 0', 239.7, { col: 'rgba(255,255,255,.4)', sw: 4, dd: 1.6 }),
      ...[['2026', -600], ['2027', -300], ['2028', 0], ['2029+', 400]].flatMap(([y, x], i) => [
        T(`<div style="width:${i === 2 ? 30 : 18}px;height:${i === 2 ? 30 : 18}px;border-radius:50%;background:${i === 2 ? 'var(--y)' : '#fff'}"></div>`, { x, y: 0, z: 0, at: 239.8 + i * .3, k: 'pop' }),
        lab(y, { x, y: 60, z: 0, fs: 50, c: i === 2 ? 'y' : 'm', at: 239.9 + i * .3, k: 'up' }),
      ]),
      big('AFTER 2028', { x: 400, y: -130, z: 100, fs: 130, c: 'y', at: 242.75, k: 'slam' }),
      pill('TERMS UNDER NEGOTIATION', { x: 400, y: 170, z: 80, at: 241.0, k: 'up' }),
    ], shake: [242.8] },

  // ===== OUTRO =====
  { at: 244.8, tin: 'glitch', cam: { from: { z: -100 }, to: { z: 120 } },
    items: [
      ser("isn't just", { x: 0, y: -260, z: 0, fs: 100, c: 'm', at: 245.8, k: 'blur' }),
      big('TWO DELETED SECTIONS', { x: 0, y: -110, z: 40, fs: 140, at: 246.5, k: 'up' }),
      big('<span data-strike="246.9">§219</span> &nbsp; <span data-strike="247.1">§1217</span>', { x: 0, y: 70, z: 80, fs: 160, c: 'y', at: 246.55, k: 'up' }),
    ] },
  { at: 248.6, tin: 'whip', bg: { src: PH('capitol'), treat: 'sepia', kb: [1.25, 0, -20, 1.05, 0, 20] }, leak: true,
    cam: { from: { z: -180, ry: 6 }, to: { z: 120, ry: -4 } },
    items: [
      big('A SHIFT', { x: 0, y: -240, z: 80, fs: 200, c: 'y', at: 249.25, k: 'slam' }),
      lab('IN HOW CONGRESS VIEWS', { x: 0, y: -100, z: 40, fs: 64, at: 249.85, k: 'up' }),
      big('FOREIGN ALLIANCES', { x: 0, y: 20, z: 40, fs: 150, at: 250.95, k: 'up' }),
      ser('— now showing up in the text of a defense bill', { x: 0, y: 160, z: 60, fs: 66, c: 'y', at: 252.9, k: 'blur' }),
    ], shake: [249.3] },
  { at: 255.9, tin: 'zoom', cam: { from: { z: -250 }, to: { z: 160 } },
    items: [
      ser('the question is', { x: 0, y: -220, z: 0, fs: 100, c: 'm', at: 256.0, k: 'blur' }),
      big('WILL IT LAST?', { x: 0, y: -20, z: 40, fs: 250, c: 'y', at: 256.85, k: 'slam' }),
    ], shake: [256.9] },
  { at: 258.7, tin: 'fade', nobug: true, cam: { from: { z: -120 }, to: { z: 80 }, drift: .5 },
    items: [
      T(`<div style="display:flex;align-items:center;gap:18px;font-family:Mont;font-weight:800;letter-spacing:.16em;font-size:34px;white-space:nowrap"><span style="font-weight:900;font-size:38px;letter-spacing:0;background:var(--grad);padding:8px 12px 6px;line-height:1">PL</span>POLITICAL&nbsp;<span style="color:var(--y)">LENS</span><span style="width:3px;height:34px;background:rgba(255,255,255,.5)"></span>BRANDON&nbsp;<span style="color:var(--y)">MACE</span></div>`, { x: 0, y: -250, z: 0, at: 258.8, k: 'up' }),
      big('WHAT DO YOU THINK?', { x: 0, y: -100, z: 40, fs: 150, at: 258.9, k: 'up' }),
      T(`<div class="anton" style="background:var(--grad);color:#fff;font-size:52px;padding:16px 46px 14px;text-shadow:none">SUBSCRIBE</div>`, { x: -240, y: 90, z: 60, at: 260.8, k: 'pop' }),
      T(`<div class="anton" style="border:4px solid #fff;font-size:52px;padding:12px 42px 10px">COMMENT</div>`, { x: 240, y: 90, z: 60, at: 259.85, k: 'pop' }),
      mono('SOURCES: Sen. Van Hollen et al. letter (Nov 10, 2026) · Rep. Khanna et al. letter (Nov 24, 2026) · Washington Post reporting via CDM (Dec 8, 2026)', { x: 0, y: 290, z: 0, fs: 15, c: 'm', at: 259.2, k: 'fade' }),
      mono('Footage: DVIDS / U.S. DoD (public domain) · Pexels · PBS NewsHour · TRT World · Democracy Now! · Drop Site News · Forbes Breaking News', { x: 0, y: 318, z: 0, fs: 15, c: 'm', at: 259.4, k: 'fade' }),
      mono('Photos: official congressional portraits (public domain) · Gage Skidmore, CC BY-SA 3.0', { x: 0, y: 346, z: 0, fs: 15, c: 'm', at: 259.4, k: 'fade' }),
    ] },
];
window.NOCAP = [[263.6, 999]];
