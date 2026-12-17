// Shot list: "Trump vetoed the Epstein Files Transparency Act II" (Political Lens).
// Times are seconds on the final timeline (timeline.json). `foot` starts a new footage clip at the shot's start;
// tools/edl.js turns those into footage/edl.json for tools/build_footage.py.
window.TOTAL_DUR = 267.722;

// ---------- footage ----------
const CRD = {
  forbes_house: 'Forbes Breaking News', forbes_schumer: 'Forbes Breaking News', reuters_trump: 'Reuters', reuters_senate: 'Reuters',
  nbc_senate: 'NBC News', nbc_blanche: 'NBC News', spectrum_massie: 'Spectrum News', wthr_survivors: 'WTHR', bloomberg: 'Bloomberg',
  newsnation: 'NewsNation', cspan_veto: 'C-SPAN', fox5_floor: 'FOX 5 DC', pbs_johnson: 'PBS NewsHour',
};
const NW = (f, sin, o = {}) => ['footage/news/n_' + f + '.mp4', sin, Object.assign({ cr: 'Source: ' + CRD[f] }, o)];
const PX = (f, sin, o = {}) => ['../video_ndaa/footage/raw/p_' + f + '.mp4', sin, Object.assign({ cr: 'Footage: Pexels' }, o)];
const BLACK = ['black', 0, {}];
const SPEC = [0.2, 0, 0.8, 0.8];            // Spectrum News: drop the bug, bottom left
const PBSC = [0.13, 0, 0.87, 0.87];         // PBS: drop the bug, bottom left
const FHC = [0.104, 0, 0.782, 0.782];       // Forbes House tally: drop the lower third
const NBCG = [0.15, 0, 0.85, 0.85];         // NBC graphic: drop the logo
const NBCP = [0.12, 0.02, 0.8, 0.8];        // NBC presser: drop the chyron and the "earlier" tag
// host angles: A = wide (4K), B = second camera (Happy Wan edit, 4K), C = punch-in of the wide
const HOSTF = (k, ang) => ang === 'B' ? ['host/angles/' + k + '_b4k.mp4', 0, { hseg: k }]
  : ang === 'C' ? ['host/4k/' + k + '_4k.mp4', 0, { hseg: k, crop: [0.30, 0.0, 0.56, 0.56] }]
  : ['host/4k/' + k + '_4k.mp4', 0, { hseg: k }];

// ---------- item helpers ----------
const T = (h, o = {}) => Object.assign({ h }, o);
const LEFT = 'transform:translateX(50%)', RIGHT = 'transform:translateX(-50%)';
const big = (txt, o = {}) => T(`<div class="anton nowrap ${o.c || ''}" style="font-size:${(o.fs || 160) * .7}px;${o.css || ''}">${txt}</div>`, o);
const lab = (txt, o = {}) => T(`<div class="bebas nowrap ${o.c || ''}" style="font-size:${(o.fs || 40) * .6}px;${o.css || ''}">${txt}</div>`, o);
const ser = (txt, o = {}) => T(`<div class="serif nowrap ${o.c || ''}" style="font-size:${o.fs || 110}px;${o.css || ''}">${txt}</div>`, o);
const mono = (txt, o = {}) => T(`<div class="mono nowrap ${o.c || ''}" style="font-size:${o.fs || 26}px;${o.css || ''}">${txt}</div>`, o);
const pill = (txt, o = {}) => T(`<div class="pill nowrap" style="${o.css || ''}">${txt}</div>`, o);
const outline = (txt, o = {}) => T(`<div class="anton nowrap" style="font-size:${(o.fs || 520) * .7}px;color:transparent;-webkit-text-stroke:${o.sw || 3}px ${o.col || 'rgba(242,128,74,.55)'}">${txt}</div>`, Object.assign({ dof: true }, o));
const tag = (name, sub, o = {}) => T(`<div class="tag" style="position:relative;${o.css || ''}"><span class="t1">${name}</span>${sub ? `<span class="t2">${sub}</span>` : ''}</div>`, o);
const stamp = (txt, o = {}) => T(`<div class="stamp" style="position:relative;font-size:${(o.fs || 96) * .7}px;${o.css || ''}">${txt}</div>`, Object.assign({ k: 'stamp', d: .35 }, o));
const lt = (name, sub, o = {}) => T(`<div class="lt" style="${o.css || ''}"><div class="b"></div><div><div class="n">${name}</div><div class="s">${sub}</div></div></div>`, o);
const node = (txt, o = {}) => T(`<div class="node" style="${o.css || ''}">${txt}</div>`, o);
const quote = (html, o = {}) => T(`<div class="quote ${o.c || ''}" style="font-size:${o.fs || 110}px;width:${o.qw || 1500}px;${o.css || ''}">${html}</div>`, o);
const attr = (txt, o = {}) => T(`<div class="attr nowrap" style="${o.css || ''}">${txt}</div>`, o);
const qmark = (o = {}) => T(`<div class="qmark">&ldquo;</div>`, Object.assign({ k: 'pop', d: .4 }, o));
const bars = (n, wmin = 55, seed = 0, red = false) => Array.from({ length: n }, (_, i) => `<div class="bar ${red && rnd(i * 7.7 + seed) > .5 ? 'k' : ''}" style="width:${wmin + rnd(i * 3.3 + n + seed) * (100 - wmin)}%"></div>`).join('');
const paper = (o) => T(`<div class="paper" style="position:relative;width:${o.pw || 1000}px;${o.css || ''}"><div class="hd">${o.hd || ''}</div>${o.body || ''}</div>`, o);
const numcard = (n, title, sub, o = {}) => T(`<div class="card" style="position:relative;width:${o.bw || 560}px;padding:40px 44px;border-top:6px solid #F2804A"><div class="anton" style="font-size:96px;line-height:1;color:transparent;-webkit-text-stroke:2px #F2804A">${n}</div><div class="anton" style="font-size:${o.fs || 52}px;line-height:1.05;margin-top:22px">${title}</div>${sub ? `<div class="mono" style="font-size:22px;color:var(--mute);margin-top:16px;white-space:normal">${sub}</div>` : ''}</div>`, o);
// marker box / fill drawn on the footage (fov layer, 1920x1080 px)
const box = (x, y, w, h, at, d = .45) => `<div class="mk" data-box="${at}" data-bd="${d}" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px"></div>`;
const mfill = (x, y, w, h, at, d = .5) => `<div class="mkf" data-box="${at}" data-bd="${d}" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px"></div>`;
const STILL = { from: { z: 0 }, to: { z: 0 }, drift: 0 };

function chapter(at, num, title, sub, o = {}) {
  return Object.assign({
    at, tin: o.tin || 'zoom', nobug: true, focusFixed: true, foot: o.foot || BLACK,
    cam: { from: { z: 700 }, to: { z: 0 }, e: 'expo', d: 1.2 },
    items: [
      outline(num, { x: 420, y: -20, z: -700, fs: 640 }),
      T(`<div style="width:120px;height:8px;background:var(--grad)"></div>`, { x: -560, y: -205, z: 0, at: at + .05, k: 'wipe' }),
      lab('PART ' + num, { x: -620, y: -150, z: 0, fs: 44, c: 'y', at: at + .1, k: 'right', css: LEFT }),
      big(title, { x: -620, y: -40, z: 0, fs: 150, at: at + .15, k: 'up', css: LEFT }),
      sub ? ser(sub, { x: -620, y: 90, z: 60, fs: 74, c: 'y', at: at + .35, k: 'up', css: LEFT }) : null,
    ].filter(Boolean),
  }, o);
}

// ---------- host (white studio) ----------
// zones of white space per angle, in px from the frame centre (left edges for LEFT-anchored text)
const ZONE = {
  A: { L: [-880, -330], R: [430, -330] },
  C: { L: [-900, -400], R: [450, -400] },
  B: { L: [-880, -330], R: [430, -330] },
};
// one camera cut of a host segment: words are [text, at, kind, opts]
function hostCut(k, at, ang, side, words, o = {}) {
  const [x0, y0] = ZONE[ang][side];
  let y = y0;
  const items = words.map(([txt, t, kind, w = {}]) => {
    const fs = w.fs || (kind === 'big' ? 120 : kind === 'ser' ? 100 : 42);
    const yy = y + (w.dy || 0);
    y += (kind === 'big' ? fs * .72 : kind === 'ser' ? fs * .95 : fs * .9) + (w.gap ?? 14);
    const base = { x: x0 + (w.dx || 0), y: yy, at: t, k: w.k || (kind === 'big' ? 'up' : 'right'), css: LEFT + ';' + (w.css || ''), dof: false, d: w.d };
    if (kind === 'big') return big(txt, Object.assign(base, { fs, c: w.c || 'dk' }));
    if (kind === 'ser') return ser(txt, Object.assign(base, { fs, c: w.c || 'y' }));
    return lab(txt, Object.assign(base, { fs, c: w.c || 'dkm' }));
  });
  return Object.assign({ at, tin: o.tin || 'cut', host: true, foot: HOSTF(k, ang), cam: STILL, focusFixed: true, dof: 0, items: items.concat(o.extra || []) }, o.shot || {});
}

const papers = Array.from({ length: 18 }, (_, i) => paper({
  pw: 520, hd: 'RECORD ' + String(1000000 + Math.floor(rnd(i) * 1999999)), body: bars(9, 45, i, true),
  x: (rnd(i + 1) - .5) * 1600, y: (rnd(i + 2) - .5) * 820, z: -i * 240 - 200, rz: (rnd(i + 3) - .5) * 26, s: .9,
}));
const tiles = ['1', '2', '3', '4', 'S', '5', '6', '7', '8', '9', 'S', '10'].map((d, i) => d === 'S'
  ? `<span class="tile" data-wd="${(136.7 + i * .06).toFixed(2)}"><span data-strike="138.1">SUN</span><small>—</small></span>`
  : `<span class="tile on" data-wd="${(136.7 + i * .06).toFixed(2)}">${d}<small>DAY</small></span>`).join('');

window.SHOTLIST = [
  // ================= 01 HOOK =================
  { at: 0, tin: 'cut', foot: NW('forbes_house', 300, { crop: FHC, pan: false, dim: .42 }), fz: [1.0, 1.07, 50, 70],
    cam: { from: { z: 380 }, to: { z: -40 }, e: 'out' }, focusFixed: true, shake: [.12],
    items: [
      mono('H.R. 185 · FINAL TALLY · DEC 1', { y: -300, z: -300, c: 'm', fs: 30, at: .3, k: 'fade' }),
      big('<span class="y"><span data-count="419" data-at=".05" data-dur=".8">0</span></span><span data-wd="1.13">&thinsp;–&thinsp;4</span>', { y: -30, fs: 450, at: .02, k: 'slam', d: .35 }),
      lab('IN THE HOUSE', { y: 200, fs: 70, at: 1.8, k: 'up' }),
    ] },
  { at: 2.62, tin: 'glitch', foot: NW('reuters_senate', 7.4, { dim: .5 }), shake: [3.95],
    cam: { from: { z: -80 }, to: { z: 120 } },
    items: [
      lab('IN THE SENATE', { y: -170, fs: 60, at: 2.8, k: 'up' }),
      big('<span class="y">0</span> OBJECTIONS', { y: 0, fs: 230, at: 3.85, k: 'slam' }),
      mono('NOT A SINGLE ONE', { y: 150, c: 'm', fs: 30, at: 4.3, k: 'fade' }),
    ] },
  { at: 5.2, tin: 'whip', foot: PX('cap_night', 2, { dim: .5 }), leak: true,
    cam: { from: { z: -60 }, to: { z: 160 } },
    items: [
      lab('AND THEN, WITH', { y: -270, fs: 50, at: 5.5, k: 'up' }),
      big('<span class="y">&lt; 20 MINUTES</span> LEFT', { y: -150, fs: 160, at: 6.36, k: 'pop' }),
      T('<div class="mono" style="font-size:150px;letter-spacing:-.02em;color:#fff"><span data-clock="5.3,6,1199,1193">00:19:59</span></div>', { y: 40, at: 5.4, k: 'fade', d: .3 }),
      lab('BEFORE IT BECOMES <span class="y">LAW</span> ON ITS OWN', { y: 220, fs: 50, at: 8.4, k: 'up' }),
    ] },
  { at: 10.3, tin: 'cut', foot: NW('reuters_trump', 25.4, { dim: .55 }), shake: [11.1], gl: [11.06],
    cam: { from: { z: 0 }, to: { z: 140 } },
    items: [
      lab('PRESIDENT TRUMP', { x: -860, y: -120, fs: 60, at: 10.5, k: 'right', css: LEFT }),
      stamp('VETOED', { x: -400, y: 20, rz: -7, fs: 230, at: 11.06 }),
      lab('IT.', { x: -860, y: 160, fs: 60, at: 11.58, k: 'up', css: LEFT, c: 'm' }),
    ] },
  { at: 12.25, tin: 'zoom', foot: NW('reuters_trump', 30.0, { dim: .6 }),
    cam: { from: { z: -60 }, to: { z: 120 } },
    items: [
      lab('THE EPSTEIN FILES', { x: -880, y: -170, fs: 64, at: 12.45, k: 'right', css: LEFT }),
      big('TRANSPARENCY', { x: -880, y: -70, fs: 128, at: 13.2, k: 'up', css: LEFT }),
      big('ACT <span class="y">II</span>', { x: -880, y: 90, fs: 250, at: 13.7, k: 'slam', css: LEFT }),
    ] },
  { at: 15.25, tin: 'push', foot: NW('spectrum_massie', 42.2, { crop: SPEC, dim: .2, g: 'cold', spd: .52 }), dof: .006,
    cam: { keys: [[15.25, { z: -300 }], [17.3, { z: 1300 }], [18.5, { z: 1400 }], [19.4, { z: 2600 }], [20.7, { z: 2700 }]] },
    items: [
      ...papers,
      lab('A BILL TO FORCE OUT', { y: -150, z: -1300, fs: 56, at: 15.5, k: 'up' }),
      big("WHAT'S STILL", { y: -50, z: -1300, fs: 150, at: 16.4, k: 'up' }),
      big('<span class="y">LOCKED AWAY</span>', { y: 100, z: -1300, fs: 200, at: 16.95, k: 'slam' }),
      mono('REPORTEDLY · AROUND', { y: -210, z: -2650, fs: 32, c: 'm', at: 18.1, k: 'fade' }),
      big('<span class="y"><span data-count="3000000" data-at="19.1" data-dur=".9">0</span></span>', { y: -40, z: -2650, fs: 300, at: 19.05, k: 'pop' }),
      lab('PAGES', { y: 150, z: -2650, fs: 96, at: 19.8, k: 'up' }),
    ] },
  { at: 20.7, tin: 'glitch', foot: NW('spectrum_massie', 12.6, { crop: SPEC, dim: .36 }), dof: .009,
    cam: { keys: [[20.7, { z: -150 }], [21.95, { z: 0 }], [22.35, { z: 1150 }], [23.35, { z: 1180 }], [23.75, { z: 2300 }], [24.95, { z: 2380 }]] },
    items: [
      big('WHAT WAS <span class="y">IN IT?</span>', { y: 0, z: 0, fs: 180, at: 20.85, k: 'blur' }),
      big('WHY DID HE <span class="y">STOP IT?</span>', { y: 0, z: -1170, fs: 180, at: 22.15, k: 'blur' }),
      big('WHAT HAPPENS <span class="y">NOW?</span>', { y: 0, z: -2340, fs: 180, at: 23.5, k: 'blur' }),
    ] },
  { at: 24.95, tin: 'leak', foot: BLACK, nobug: true, focusFixed: true,
    cam: { from: { z: 260 }, to: { z: 0 }, e: 'out' },
    items: [
      T('<span class="lg" style="font-size:30px">POLITICAL<span class="l">LENS</span></span>', { y: -250, at: 25.0, k: 'fade' }),
      big('THE <span class="y">VETO</span>', { y: -70, fs: 330, at: 25.18, k: 'slam' }),
      ser('and the Epstein files', { y: 110, fs: 100, at: 25.47, k: 'up' }),
      lab('A BREAKDOWN', { y: 230, fs: 44, c: 'm', at: 25.76, k: 'up' }),
    ] },

  // ================= 02 HOST 1 =================
  hostCut('h1', 26.47, 'A', 'L', [
    ['THINK ABOUT', 26.87], ['HOW <span class="y">RARE</span>', 27.37, 'big', { fs: 150 }], ['THAT IS.', 27.81, 'big', { fs: 150 }],
  ], { tin: 'flash' }),
  hostCut('h1', 28.62, 'C', 'L', [
    ['THIS CONGRESS AGREES ON', 29.05], ['ALMOST', 30.33, 'big', { fs: 130 }], ['nothing.', 30.71, 'ser', { fs: 120 }],
  ]),
  hostCut('h1', 31.8, 'B', 'L', [
    ['ON THIS, IT WAS', 32.2], ['CLOSE TO', 33.43, 'big', { fs: 120 }], ['<span class="y">UNANIMOUS</span>', 33.89, 'big', { fs: 110, k: 'pop' }],
  ]),
  hostCut('h1', 35.1, 'C', 'R', [
    ['AND THE PRESIDENT', 35.5], ['STILL SAID', 35.97, 'big', { fs: 120 }], ['<span class="r">NO.</span>', 36.95, 'big', { fs: 260, k: 'slam' }],
  ]),
  hostCut('h1', 38.25, 'A', 'L', [
    ["SO LET'S LOOK AT", 38.5], ['WHAT HE', 39.33, 'big', { fs: 140 }], ['actually stopped.', 39.65, 'ser', { fs: 82 }],
  ]),

  // ================= 03 THE FIRST LAW =================
  chapter(41.15, '01', 'THE FIRST LAW', 'November 2025', { tin: 'zoom' }),
  { at: 43.5, tin: 'whip', foot: NW('wthr_survivors', 24.5, { dim: .55 }),
    items: [
      tag('NOV 2025', 'THE ORIGINAL EPSTEIN FILES TRANSPARENCY ACT', { x: -880, y: -330, at: 43.7, k: 'right', css: LEFT }),
      lab('CONGRESS PASSED', { x: -880, y: 250, fs: 54, at: 43.75, k: 'up', css: LEFT }),
      big('THE <span class="y">FIRST</span> ONE', { x: -880, y: 340, fs: 150, at: 44.44, k: 'up', css: LEFT }),
    ] },
  { at: 46.95, tin: 'glitch', foot: NW('wthr_survivors', 87.6, { dim: .45 }), shake: [49.78],
    cam: { from: { z: -60 }, to: { z: 120 } },
    items: [
      lab('HOUSE VOTE', { y: -280, fs: 50, at: 47.1, k: 'up' }),
      big('<span class="y"><span data-count="427" data-at="47.2" data-dur=".9">0</span></span><span data-wd="48.45">&thinsp;–&thinsp;1</span>', { y: -90, fs: 360, at: 47.15, k: 'pop' }),
      stamp('SIGNED', { y: 170, rz: -6, fs: 170, at: 49.72 }),
    ] },
  { at: 50.6, tin: 'cut', foot: NW('spectrum_massie', 54.7, { crop: SPEC, dim: .5 }),
    items: [
      lab('IT ORDERED', { x: -880, y: -170, fs: 54, at: 51.12, k: 'right', css: LEFT }),
      big('THE JUSTICE DEPARTMENT', { x: -880, y: -70, fs: 130, at: 51.56, k: 'up', css: LEFT }),
      big('TO <span class="y">RELEASE</span> ITS RECORDS', { x: -880, y: 60, fs: 130, at: 52.51, k: 'up', css: LEFT }),
    ] },
  { at: 54.25, tin: 'zoom', foot: NW('nbc_blanche', 74, { pan: false, dim: .85 }), fz: [1.0, 1.06, 40, 85],
    fov: box(640, 846, 610, 72, 55.38), cam: STILL,
    items: [
      pill('THE DEPARTMENT RELEASED', { x: -560, y: -330, at: 54.5, k: 'right' }),
    ] },
  { at: 57.15, tin: 'whip', foot: BLACK,
    cam: { from: { z: -80 }, to: { z: 80 } },
    items: [
      mono('ACCORDING TO CNBC', { y: -390, c: 'm', fs: 28, at: 57.39, k: 'fade' }),
      T('<div style="width:2px;height:560px;background:rgba(255,255,255,.18)"></div>', { y: 20, at: 57.2, k: 'fade' }),
      lab('RELEASED', { x: -440, y: -260, fs: 60, at: 57.3, k: 'up' }),
      big('~3M', { x: -440, y: -120, fs: 280, at: 57.3, k: 'up' }),
      paper({ pw: 380, hd: 'RELEASED', body: bars(6, 50, 3), x: -440, y: 190, rz: -4, s: .8, at: 57.4, k: 'up' }),
      lab('WITHHELD', { x: 440, y: -260, fs: 60, c: 'y', at: 59.06, k: 'up' }),
      big('<span class="y">~3M</span>', { x: 440, y: -120, fs: 280, at: 59.38, k: 'pop' }),
      paper({ pw: 380, hd: 'WITHHELD', body: bars(6, 70, 9, true) + bars(3, 70, 4, true), x: 440, y: 190, rz: 4, s: .8, at: 59.5, k: 'up', css: 'filter:brightness(.55)' }),
      mono('"OR SO"', { x: 440, y: 20, c: 'm', fs: 24, at: 60.4, k: 'fade' }),
    ] },
  { at: 61.15, tin: 'glitch', foot: NW('spectrum_massie', 66.0, { crop: SPEC, dim: .62 }),
    items: [
      tag('REP. THOMAS MASSIE', "R-KY · THE BILL'S SPONSOR", { x: 250, y: 280, at: 61.8, k: 'right', css: LEFT }),
    ] },
  { at: 64.2, tin: 'push', foot: NW('spectrum_massie', 59.3, { crop: SPEC, dim: .3, g: 'cold' }), dof: .008,
    cam: { keys: [[64.2, { x: -760, z: -200 }], [64.9, { x: -760, z: 0 }], [68.3, { x: -760, z: 40 }], [68.9, { x: 0, z: 0 }], [70.2, { x: 0, z: 40 }], [70.75, { x: 760, z: 0 }], [72.65, { x: 760, z: 60 }]] },
    items: [
      lab('MASSIE SAYS THE DEPARTMENT', { x: -760, y: -330, fs: 44, c: 'm', at: 64.25, k: 'fade' }),
      numcard('01', 'HELD BACK INTERNAL RECORDS', 'on how investigators made their decisions', { x: -760, y: 40, at: 64.62, k: 'up' }),
      lab('MASSIE SAYS THE DEPARTMENT', { x: 0, y: -330, fs: 44, c: 'm', at: 68.7, k: 'fade' }),
      numcard('02', 'SKIPPED FOREIGN-LANGUAGE DOCUMENTS', '', { x: 0, y: 40, at: 68.59, k: 'up' }),
      lab('MASSIE SAYS THE DEPARTMENT', { x: 760, y: -330, fs: 44, c: 'm', at: 70.6, k: 'fade' }),
      numcard('03', 'OVER-REDACTED', 'what it did release', { x: 760, y: 40, at: 70.52, k: 'up' }),
    ] },
  { at: 68.55, tin: 'cut', foot: PX('typedark', 1, { dim: .3, g: 'cold' }), dof: .008,
    cam: { keys: [[64.2, { x: -760, z: -200 }], [64.9, { x: -760, z: 0 }], [68.3, { x: -760, z: 40 }], [68.9, { x: 0, z: 0 }], [70.2, { x: 0, z: 40 }], [70.75, { x: 760, z: 0 }], [72.65, { x: 760, z: 60 }]] },
    items: [
      numcard('01', 'HELD BACK INTERNAL RECORDS', 'on how investigators made their decisions', { x: -760, y: 40 }),
      lab('MASSIE SAYS THE DEPARTMENT', { x: 0, y: -330, fs: 44, c: 'm', at: 68.7, k: 'fade' }),
      numcard('02', 'SKIPPED FOREIGN-LANGUAGE DOCUMENTS', '', { x: 0, y: 40, at: 68.59, k: 'up' }),
      lab('MASSIE SAYS THE DEPARTMENT', { x: 760, y: -330, fs: 44, c: 'm', at: 70.6, k: 'fade' }),
      numcard('03', 'OVER-REDACTED', 'what it did release', { x: 760, y: 40, at: 70.52, k: 'up' }),
    ] },
  { at: 72.65, tin: 'zoom', foot: NW('nbc_senate', 35.0, { crop: NBCP, dim: .55 }),
    items: [
      ser('So he wrote a', { x: -300, y: -90, fs: 130, at: 72.87, k: 'up' }),
      big('<span class="y">SEQUEL.</span>', { x: 120, y: 70, fs: 300, at: 73.6, k: 'slam' }),
    ] },

  // ================= 04 WHAT ACT II DOES =================
  chapter(74.45, '02', 'WHAT ACT II DOES', 'closing the gaps', { tin: 'glitch' }),
  { at: 77.05, tin: 'whip', foot: BLACK, focusFixed: true,
    cam: { from: { z: 300 }, to: { z: 0 }, e: 'out', d: 1 },
    items: [
      outline('01', { x: 560, y: 0, z: -600, fs: 720 }),
      lab('FIRST', { x: -820, y: -190, fs: 56, c: 'y', at: 77.27, k: 'right', css: LEFT }),
      big('NO MORE HIDING', { x: -820, y: -70, fs: 180, at: 77.77, k: 'up', css: LEFT }),
      big('BEHIND <span class="y">PRIVILEGE</span>', { x: -820, y: 80, fs: 180, at: 78.52, k: 'up', css: LEFT }),
    ] },
  { at: 79.75, tin: 'fade', foot: PX('corridor', 2, { dim: .28, g: 'cold' }),
    cam: { from: { z: -100 }, to: { z: 100 } },
    items: [
      lab('THE BILL BARRED THE JUSTICE DEPARTMENT FROM INVOKING', { y: -300, fs: 44, at: 80.22, k: 'up' }),
      big('<span class="y">LEGAL PRIVILEGES</span>', { y: -190, fs: 160, at: 82.28, k: 'pop' }),
      big('<span data-strike="84.35">DELIBERATIVE PROCESS</span>', { y: -20, fs: 125, at: 83.61, k: 'up' }),
      big('<span data-strike="85.45">ATTORNEY-CLIENT</span>', { y: 115, fs: 125, at: 84.84, k: 'up' }),
      lab('TO WITHHOLD OR <span class="hl" data-hl="86.82" data-hd=".4">BLACK OUT</span> RECORDS', { y: 270, fs: 56, at: 86.07, k: 'up' }),
    ] },
  { at: 88.15, tin: 'zoom', foot: NW('nbc_senate', 90.0, { crop: NBCG, pan: false, dim: .9 }), fz: [1.0, 1.07, 62, 58],
    fov: box(456, 574, 1300, 160, 89.75, .6), cam: STILL,
    items: [
      pill('02 · SECOND', { x: -680, y: 420, at: 88.37, k: 'right' }),
    ] },
  { at: 92.65, tin: 'whip', foot: BLACK, shake: [94.3],
    cam: { from: { z: -100 }, to: { z: 120 } },
    items: [
      big('NOT A <span data-strike="93.6">BLANKET EXCUSE</span>', { y: -90, fs: 150, at: 92.84, k: 'up' }),
      big('<span class="y">EACH ONE.</span>', { y: 100, fs: 270, at: 94.24, k: 'slam' }),
    ] },
  { at: 95.08, tin: 'glitch', foot: BLACK, focusFixed: true, gl: [96.52],
    cam: { from: { z: 300 }, to: { z: 0 }, e: 'out', d: 1 },
    items: [
      outline('03', { x: -560, y: 0, z: -600, fs: 720 }),
      lab('THIRD', { x: -120, y: -190, fs: 56, c: 'y', at: 95.34, k: 'right', css: LEFT }),
      big('THE PART WITH', { x: -120, y: -80, fs: 140, at: 96.04, k: 'up', css: LEFT }),
      big('<span class="y">REAL TEETH</span>', { x: -120, y: 80, fs: 230, at: 96.52, k: 'slam', css: LEFT }),
    ] },
  { at: 97.55, tin: 'zoom', foot: NW('nbc_senate', 96.0, { crop: NBCG, pan: false, dim: .9 }), fz: [1.0, 1.06, 62, 25],
    fov: box(460, 200, 1350, 166, 97.75, .9), cam: STILL,
    items: [
      pill('03 · THIRD', { x: -680, y: 420, at: 97.6, k: 'right' }),
    ] },
  { at: 100.85, tin: 'whip', foot: NW('nbc_senate', 44.0, { crop: NBCP, dim: .32 }),
    cam: { from: { z: -60 }, to: { z: 90 } },
    items: [
      node('SURVIVORS', { x: -560, y: -230, at: 100.9, k: 'right' }),
      node('MEMBERS OF CONGRESS', { x: -560, y: 0, at: 101.0, k: 'right' }),
      node('STATE PROSECUTORS', { x: -560, y: 230, at: 101.1, k: 'right' }),
      T(`<svg width="10" height="10"><path data-draw="101.25" data-dd=".7" d="M-330 -230 C -60 -230, 60 0, 250 0 M-260 0 L 250 0 M-330 230 C -60 230, 60 0, 250 0" fill="none" stroke="#F2804A" stroke-width="4" stroke-linecap="round"/></svg>`, { x: 0, y: 0, dof: false }),
      T('<div class="card" style="position:relative;padding:34px 48px;border:3px solid #F2804A;text-align:center"><div class="anton" style="font-size:84px;line-height:1">FEDERAL<br>COURT</div></div>', { x: 470, y: 0, at: 101.94, k: 'pop' }),
      lab('OVER UNLAWFUL WITHHOLDING', { x: 470, y: 175, fs: 40, c: 'y', at: 103.15, k: 'up' }),
    ] },
  { at: 104.55, tin: 'glitch', foot: NW('spectrum_massie', 59.25, { crop: SPEC, dim: .26, g: 'cold', spd: .85 }), gl: [105.39, 105.85, 106.6],
    cam: { from: { z: -60 }, to: { z: 100 } },
    items: [
      lab('OFFICIALS WHO', { x: -860, y: -300, fs: 50, at: 104.75, k: 'right', css: LEFT }),
      big('HID,', { x: -860, y: -190, fs: 170, at: 105.39, k: 'slam', css: LEFT }),
      big('DESTROYED,', { x: -860, y: -55, fs: 170, at: 105.85, k: 'slam', css: LEFT }),
      big('<span class="y">FALSIFIED</span>', { x: -860, y: 80, fs: 170, at: 106.6, k: 'slam', css: LEFT }),
      lab('RECORDS COULD FACE EXISTING', { x: -860, y: 210, fs: 46, c: 'm', at: 107.6, k: 'up', css: LEFT }),
      big('FEDERAL CRIMINAL PENALTIES', { x: -860, y: 290, fs: 104, at: 108.87, k: 'up', css: LEFT }),
    ] },

  // ================= 05 HOST 2 =================
  hostCut('h2', 110.76, 'A', 'L', [
    ["HERE'S WHY", 111.16, 'big', { fs: 140 }], ['THAT MATTERS', 111.5, 'big', { fs: 140, c: 'y' }],
  ], { tin: 'flash' }),
  hostCut('h2', 112.75, 'C', 'L', [
    ['RIGHT NOW, THE DEPARTMENT', 113.0], ['DECIDES', 114.69, 'big', { fs: 140 }], ['for itself', 115.2, 'ser', { fs: 100 }], ['WHAT STAYS <span class="y">SEALED</span>', 116.25, 'big', { fs: 92 }],
  ]),
  hostCut('h2', 117.85, 'B', 'L', [
    ['THIS BILL WOULD HAVE LET', 118.13], ['SURVIVORS', 119.07, 'big', { fs: 100 }], ['PROSECUTORS', 120.25, 'big', { fs: 100 }], ['LAWMAKERS', 121.11, 'big', { fs: 100 }],
  ]),
  hostCut('h2', 121.5, 'C', 'R', [
    ['MAKE', 121.63], ['A <span class="y">FEDERAL</span>', 122.53, 'big', { fs: 100 }], ['<span class="y">JUDGE</span>', 122.75, 'big', { fs: 100 }], ['decide instead.', 123.17, 'ser', { fs: 66, c: 'dk' }],
  ]),

  // ================= 06 THE CLOCK =================
  chapter(124.55, '03', 'THE CLOCK', 'ten days to decide', { tin: 'zoom' }),
  { at: 126.75, tin: 'whip', foot: NW('forbes_house', 300, { crop: FHC, pan: false, dim: .85 }), fz: [1.0, 1.06, 55, 85],
    fov: box(850, 965, 340, 98, 128.95), cam: STILL,
    items: [
      tag('DEC 1', 'THE HOUSE PASSES ACT II', { x: -860, y: -300, at: 126.85, k: 'right', css: LEFT }),
    ] },
  { at: 130.85, tin: 'glitch', foot: NW('reuters_senate', 2.0, { pan: false, dim: .85 }), fz: [1.0, 1.05, 30, 72],
    fov: box(428, 740, 470, 58, 132.98), cam: STILL,
    items: [
      tag('DEC 2', 'THE SENATE, BY UNANIMOUS CONSENT', { x: 280, y: -330, at: 131.0, k: 'right', css: LEFT }),
    ] },
  { at: 134.35, tin: 'whip', foot: NW('reuters_trump', 1.0, { dim: .5 }),
    items: [
      lab('THEN IT WENT TO', { x: -880, y: -300, fs: 54, at: 134.51, k: 'right', css: LEFT }),
      big('THE <span class="y">PRESIDENT</span>', { x: -880, y: -190, fs: 160, at: 135.29, k: 'up', css: LEFT }),
    ] },
  { at: 136.05, tin: 'push', foot: BLACK,
    cam: { from: { z: -60 }, to: { z: 80 } },
    items: [
      lab('HE HAD', { y: -330, fs: 50, at: 136.21, k: 'up' }),
      big('<span class="y"><span data-count="10" data-at="136.6" data-dur=".5">0</span> DAYS</span>', { y: -200, fs: 220, at: 136.55, k: 'pop' }),
      T(`<div style="display:flex">${tiles}</div>`, { y: 20, at: 136.6, k: 'fade', d: .01 }),
      mono('NOT COUNTING SUNDAYS', { y: 140, c: 'm', fs: 28, at: 137.46, k: 'fade' }),
      pill('SIGN IT', { x: -220, y: 280, at: 138.98, k: 'pop', css: 'font-size:34px' }),
      lab('OR', { x: 0, y: 280, fs: 40, c: 'm', at: 139.4, k: 'fade' }),
      pill('<span class="r">VETO IT</span>', { x: 220, y: 280, at: 139.84, k: 'pop', css: 'font-size:34px;border-color:#F93F3D' }),
    ] },
  { at: 140.95, tin: 'zoom', foot: BLACK,
    cam: { from: { z: -80 }, to: { z: 100 } },
    items: [
      big('DO NOTHING', { y: -170, fs: 210, at: 141.09, k: 'slam' }),
      big('=', { y: -10, fs: 150, c: 'm', at: 142.0, k: 'pop' }),
      big('<span class="y">IT BECOMES LAW</span>', { y: 140, fs: 200, at: 142.29, k: 'pop' }),
      lab('WITHOUT HIS SIGNATURE', { y: 280, fs: 50, c: 'm', at: 142.98, k: 'up' }),
    ] },
  { at: 144.45, tin: 'fade', foot: PX('cap_night', 9, { dim: .5 }),
    cam: { from: { z: -60 }, to: { z: 80 } },
    items: [
      T(`<svg width="10" height="10"><circle cx="0" cy="0" r="230" fill="rgba(5,5,5,.55)" stroke="#fff" stroke-width="6"/>${Array.from({ length: 12 }, (_, i) => { const a = i * Math.PI / 6; return `<line x1="${Math.sin(a) * 196}" y1="${-Math.cos(a) * 196}" x2="${Math.sin(a) * 216}" y2="${-Math.cos(a) * 216}" stroke="${i === 0 ? '#F2804A' : '#fff'}" stroke-width="${i === 0 ? 10 : 5}"/>`; }).join('')}<g data-rot="144.5,2.2,320,356,out"><line x1="0" y1="0" x2="0" y2="-120" stroke="#fff" stroke-width="12" stroke-linecap="round"/></g><g data-rot="144.5,2.2,180,348,out"><line x1="0" y1="20" x2="0" y2="-190" stroke="#F2804A" stroke-width="7" stroke-linecap="round"/></g><circle r="12" fill="#F2804A"/></svg>`, { x: -420, y: 0, at: 144.5, k: 'pop', dof: false }),
      lab('THE DEADLINE', { x: 0, y: -130, fs: 54, at: 144.76, k: 'right', css: LEFT }),
      big('MIDNIGHT', { x: 0, y: -20, fs: 220, at: 145.35, k: 'up', css: LEFT }),
      ser('Wednesday', { x: 0, y: 125, fs: 120, c: 'y', at: 145.85, k: 'up', css: LEFT }),
    ] },
  { at: 146.85, tin: 'whip', foot: PX('cap_aerialnight', 3, { dim: .45 }),
    cam: { from: { z: -60 }, to: { z: 100 } },
    items: [
      mono('NBC NEWS REPORTS', { y: -320, c: 'm', fs: 30, at: 147.02, k: 'fade' }),
      T('<div class="mono" style="font-size:170px;letter-spacing:-.02em;color:#fff"><span data-clock="147.2,3.1,1199,1196">00:19:59</span></div>', { y: -140, at: 147.1, k: 'fade', d: .3 }),
      big('<span class="y">&lt; 20 MINUTES</span> TO SPARE', { y: 70, fs: 160, at: 148.84, k: 'pop' }),
    ] },
  { at: 150.3, tin: 'glitch', foot: NW('bloomberg', 40.0, { pan: false, dim: .72 }), shake: [150.62], gl: [150.56],
    cam: STILL,
    items: [
      stamp('VETOED', { x: 250, y: 120, rz: -8, fs: 300, at: 150.56 }),
    ] },

  // ================= 07 HIS CASE =================
  chapter(151.6, '04', 'HIS CASE', 'the veto message', { tin: 'zoom' }),
  { at: 153.25, tin: 'whip', foot: NW('cspan_veto', 330.0, { pan: false, dim: .78 }), fz: [1.0, 1.06, 50, 40], shake: [155.65],
    cam: STILL,
    items: [
      lab('READ ON THE HOUSE FLOOR', { x: -880, y: -330, fs: 46, at: 153.3, k: 'right', css: LEFT }),
      stamp('UNCONSTITUTIONAL', { x: 0, y: 150, rz: -5, fs: 150, at: 155.59 }),
    ] },
  { at: 157.05, tin: 'flash', foot: BLACK,
    cam: { from: { z: -80 }, to: { z: 90 } },
    items: [
      qmark({ x: -720, y: -230, at: 157.1 }),
      quote('<span data-wd="157.28">I cannot allow</span> <span data-wd="158.0">for victims</span> <span data-wd="158.7">to become</span><br><span data-wd="159.3"><span class="hl" data-hl="159.45" data-hd=".55">political pawns.</span></span>', { y: -10, fs: 130, at: 157.1, k: 'fade', d: .01 }),
      attr('— PRESIDENT TRUMP · VETO MESSAGE', { y: 220, at: 160.7, k: 'up' }),
    ] },
  { at: 161.25, tin: 'whip', foot: NW('reuters_trump', 40.0, { dim: .5 }),
    cam: { from: { z: -40 }, to: { z: 100 } },
    items: [
      lab('HE SAID THE DEPARTMENT HAD', { x: -880, y: -230, fs: 46, at: 161.41, k: 'right', css: LEFT }),
      big('ALREADY RELEASED', { x: -880, y: -120, fs: 140, at: 162.45, k: 'up', css: LEFT }),
      big('<span class="y">EVERY PERMISSIBLE</span>', { x: -880, y: 0, fs: 140, at: 163.37, k: 'up', css: LEFT }),
      big('DOCUMENT', { x: -880, y: 120, fs: 140, at: 164.26, k: 'up', css: LEFT }),
    ] },
  { at: 165.1, tin: 'fade',
    cam: { from: { z: 0 }, to: { z: 110 } },
    items: [
      lab("AND DISMISSED WHAT'S OUT AS", { x: -880, y: -200, fs: 46, at: 165.41, k: 'right', css: LEFT }),
      big('&ldquo;OLD,&rdquo;', { x: -880, y: -70, fs: 220, at: 166.49, k: 'slam', css: LEFT }),
      big('<span class="y">&ldquo;YESTERDAY&rsquo;S NEWS&rdquo;</span>', { x: -880, y: 100, fs: 150, at: 167.09, k: 'up', css: LEFT }),
    ] },
  { at: 168.75, tin: 'glitch', foot: NW('nbc_blanche', 100.0, { crop: [0.1, 0, 0.74, 0.74], dim: .45 }), shake: [170.0], gl: [169.97],
    cam: { from: { z: -40 }, to: { z: 110 } },
    items: [
      lab('AND WARNED THE BILL WOULD', { y: -230, fs: 50, at: 168.99, k: 'up' }),
      big('<span class="y">CRIPPLE</span>', { y: -60, fs: 320, at: 169.97, k: 'slam' }),
      lab('THE JUSTICE DEPARTMENT', { y: 130, fs: 60, at: 170.43, k: 'up' }),
    ] },
  { at: 171.65, tin: 'zoom', foot: BLACK, dof: .006,
    cam: { keys: [[171.65, { y: -60, z: -300 }], [172.6, { y: -60, z: 0 }], [175.8, { y: -60, z: 60 }], [176.6, { y: 120, z: 40 }], [182.0, { y: 140, z: 120 }]] },
    items: [
      lab('EARLIER, THE JUSTICE DEPARTMENT ITSELF CALLED IT', { y: -330, fs: 44, c: 'm', at: 171.8, k: 'fade' }),
      paper({ pw: 1240, x: 0, y: 60, at: 171.7, k: 'up', hd: 'U.S. DEPARTMENT OF JUSTICE · STATEMENT, AS REPORTED BY CNBC',
        body: `<div class="ti" style="font-size:44px;line-height:1.45">&ldquo;&hellip;<span class="hl" data-hl="173.8" data-hd=".9">deeply flawed legislation</span>&hellip;&rdquo;</div><div class="bar" style="width:70%"></div><div class="ti" style="font-size:44px;line-height:1.45">&ldquo;&hellip;<span class="hl" data-hl="176.64" data-hd="1.0">asks the Department to violate court orders</span> and <span class="hl" data-hl="179.97" data-hd=".9">unredact victims&rsquo; names</span>&hellip;&rdquo;</div>` }),
    ] },
  { at: 182.0, tin: 'whip', foot: NW('reuters_trump', 55.0, { dim: .48 }),
    cam: { from: { z: -40 }, to: { z: 100 } },
    items: [
      lab('HE REPEATED THAT HE WAS', { x: -880, y: -220, fs: 46, at: 182.27, k: 'right', css: LEFT }),
      big('<span class="y">&ldquo;FULLY EXONERATED&rdquo;</span>', { x: -880, y: -110, fs: 140, at: 183.79, k: 'up', css: LEFT }),
      big('AND NEVER A SUBJECT', { x: -880, y: 30, fs: 120, at: 185.73, k: 'up', css: LEFT }),
      lab('OF THE INVESTIGATION', { x: -880, y: 130, fs: 46, c: 'm', at: 186.67, k: 'up', css: LEFT }),
    ] },

  // ================= 08 HOST 3 =================
  hostCut('h3', 188.05, 'A', 'L', [
    ['PROTECTING SURVIVORS', 188.45, 'big', { fs: 92 }], ['is a serious argument.', 189.94, 'ser', { fs: 84 }],
  ], { tin: 'flash' }),
  hostCut('h3', 191.3, 'C', 'R', [
    ['BUT', 191.54], ['SURVIVOR', 192.0, 'big', { fs: 92 }], ['ADVOCATES', 192.3, 'big', { fs: 92 }], ['<span class="y">BACKED</span>', 192.96, 'big', { fs: 92 }], ['<span class="y">THIS BILL</span>', 193.2, 'big', { fs: 92 }],
  ]),
  hostCut('h3', 194.15, 'B', 'L', [
    ['SUPPORTERS SAY IT KEPT', 194.4], ['PROTECTIONS', 196.04, 'big', { fs: 104 }], ["FOR VICTIMS' NAMES", 196.48, 'big', { fs: 78, c: 'y' }],
  ]),
  hostCut('h3', 198.4, 'C', 'L', [
    ['SO IF VICTIMS STAY', 198.66], ['PROTECTED', 199.54, 'big', { fs: 130 }], ['either way...', 199.98, 'ser', { fs: 100 }],
  ]),
  hostCut('h3', 201.05, 'A', 'L', [
    ["WHAT'S IN THOSE PAGES", 201.28, 'big', { fs: 84 }], ['THAT IS', 202.08, 'big', { fs: 84 }], ['<span class="y">WORTH A VETO?</span>', 202.34, 'big', { fs: 120, k: 'pop' }],
  ]),

  // ================= 09 THE BACKLASH =================
  chapter(203.45, '05', 'THE BACKLASH', 'from both sides of the aisle', { tin: 'zoom' }),
  { at: 204.65, tin: 'whip', foot: NW('newsnation', 50.0, { pan: false, dim: .9 }),
    fov: mfill(212, 322, 1400, 70, 204.75, .55), cam: STILL,
    items: [ pill('REPUBLICAN', { x: 180, y: -300, at: 204.7, k: 'pop' }) ] },
  { at: 206.1, tin: 'glitch', foot: NW('forbes_schumer', 20.0, { crop: [0.14, 0, 0.72, 0.72], dim: .62 }),
    items: [ lt('SEN. CHUCK SCHUMER', 'SENATE DEMOCRATIC LEADER', { x: -880, y: 330, at: 206.28, k: 'right', css: LEFT }) ] },
  { at: 208.35, tin: 'zoom', foot: NW('newsnation', 58.0, { pan: false, dim: .9 }), fz: [1.0, 1.05, 40, 35],
    fov: mfill(212, 322, 1300, 68, 208.53, .9) + mfill(212, 392, 545, 64, 209.6, .55), cam: STILL,
    items: [ pill('DEMOCRAT', { x: 180, y: -300, at: 208.4, k: 'pop' }) ] },
  { at: 211.95, tin: 'whip', foot: NW('spectrum_massie', 82.0, { crop: SPEC, dim: .6 }),
    items: [
      lt('REP. THOMAS MASSIE', 'REPUBLICAN · KENTUCKY', { x: 240, y: 330, at: 212.04, k: 'right', css: LEFT }),
      lab('WAS BLUNTER', { x: 240, y: 230, fs: 50, c: 'y', at: 213.18, k: 'up', css: LEFT }),
    ] },
  { at: 214.15, tin: 'flash', foot: BLACK,
    cam: { from: { z: -80 }, to: { z: 90 } },
    items: [
      qmark({ x: -760, y: -230, at: 214.2 }),
      big('THIS IS <span class="y">TERRIBLE</span>', { y: -70, fs: 210, at: 214.25, k: 'up' }),
      big('FOR REPUBLICANS.', { y: 90, fs: 210, at: 214.85, k: 'up' }),
      attr('— REP. THOMAS MASSIE (R-KY)', { y: 240, at: 215.35, k: 'up' }),
    ] },
  { at: 216.25, tin: 'push', foot: BLACK,
    cam: { from: { z: -60 }, to: { z: 80 } },
    items: [
      lab('WHO VOTED FOR THE BILL', { y: -300, fs: 48, c: 'm', at: 216.3, k: 'up' }),
      lab('HOUSE', { x: -880, y: -120, fs: 64, at: 216.34, k: 'right', css: LEFT }),
      T('<div class="vb" style="width:900px"><div class="f g" data-hl="216.55" data-hd="1.0" style="width:99%"></div></div>', { x: -150, y: -120, at: 216.4, k: 'fade' }),
      big('<span class="y"><span data-count="99" data-at="216.55" data-dur="1.0" data-pre="&gt;">0</span>%</span>', { x: 350, y: -120, fs: 150, at: 216.5, k: 'pop', css: LEFT }),
      lab('SENATE', { x: -880, y: 120, fs: 64, at: 218.05, k: 'right', css: LEFT }),
      T('<div class="vb" style="width:900px"><div class="f g" data-hl="218.53" data-hd="1.0" style="width:100%"></div></div>', { x: -150, y: 120, at: 218.1, k: 'fade' }),
      big('<span class="y"><span data-count="100" data-at="218.53" data-dur="1.0">0</span>%</span>', { x: 350, y: 120, fs: 150, at: 218.5, k: 'pop', css: LEFT }),
      mono('— MASSIE, ON X', { y: 300, c: 'm', fs: 26, at: 219.92, k: 'fade' }),
    ] },
  { at: 220.65, tin: 'zoom', foot: NW('reuters_trump', 9.0, { dim: .45 }),
    cam: { from: { z: -40 }, to: { z: 110 } },
    items: [
      lab('VOTED TO KEEP ONE OF', { x: -880, y: -200, fs: 50, at: 220.82, k: 'right', css: LEFT }),
      big("TRUMP'S SIGNATURE", { x: -880, y: -85, fs: 150, at: 221.94, k: 'up', css: LEFT }),
      ser('campaign promises.', { x: -880, y: 60, fs: 140, c: 'y', at: 222.72, k: 'up', css: LEFT }),
    ] },

  // ================= 10 WHAT'S NEXT =================
  chapter(224.35, '06', "WHAT'S NEXT", 'the override vote', { tin: 'zoom' }),
  { at: 226.85, tin: 'whip', foot: NW('pbs_johnson', 88.0, { crop: PBSC, dim: .6 }),
    items: [
      lt('SPEAKER MIKE JOHNSON', 'R-LA', { x: -880, y: 330, at: 227.07, k: 'right', css: LEFT }),
      pill('OVERRIDE VOTE', { x: 560, y: -300, at: 228.32, k: 'right', css: 'font-size:30px' }),
      pill('THURSDAY MORNING', { x: 560, y: -210, at: 229.24, k: 'right', css: 'font-size:30px' }),
      pill('AFTER 1 HOUR OF DEBATE', { x: 560, y: -120, at: 230.53, k: 'right', css: 'font-size:30px' }),
    ] },
  { at: 231.65, tin: 'fade',
    items: [
      lt('SPEAKER MIKE JOHNSON', 'R-LA', { x: -880, y: 330 }),
      quote('&ldquo;Everybody will vote their <span class="y">conscience.</span>&rdquo;', { x: 560, y: -120, fs: 96, qw: 720, at: 231.85, k: 'up', css: 'text-align:left' }),
    ] },
  { at: 234.15, tin: 'push', foot: BLACK,
    cam: { from: { z: -60 }, to: { z: 80 } },
    items: [
      lab('TO OVERRIDE A VETO', { y: -320, fs: 50, c: 'm', at: 234.38, k: 'up' }),
      lab('HOUSE', { x: -880, y: -110, fs: 64, at: 235.4, k: 'right', css: LEFT }),
      T('<div class="vb" style="width:1000px"><div class="f g" data-hl="239.55" data-hd="1.0" style="width:99%"></div><div class="th" style="left:66.7%"></div></div>', { x: 40, y: -110, at: 235.48, k: 'fade' }),
      lab('2/3', { x: 207, y: -185, fs: 46, c: 'y', at: 235.48, k: 'up' }),
      lab('SENATE', { x: -880, y: 130, fs: 64, at: 236.9, k: 'right', css: LEFT }),
      T('<div class="vb" style="width:1000px"><div class="f g" data-hl="239.82" data-hd="1.0" style="width:100%"></div><div class="th" style="left:66.7%"></div></div>', { x: 40, y: 130, at: 237.08, k: 'fade' }),
      lab('2/3', { x: 207, y: 55, fs: 46, c: 'y', at: 237.08, k: 'up' }),
      mono('ORIGINAL VOTE: 419–4', { x: 40, y: -40, fs: 24, c: 'm', at: 239.6, k: 'fade' }),
      mono('ORIGINAL VOTE: UNANIMOUS CONSENT', { x: 40, y: 200, fs: 24, c: 'm', at: 239.9, k: 'fade' }),
      big('<span class="y">CLEARS THE BAR</span>', { y: 320, fs: 130, at: 240.76, k: 'pop' }),
    ] },
  { at: 241.95, tin: 'glitch', foot: NW('fox5_floor', 610.1, { dim: .42, spd: .82 }),
    cam: { from: { z: -60 }, to: { z: 120 } },
    items: [
      lab('BUT', { y: -300, fs: 60, c: 'm', at: 242.0, k: 'up' }),
      big('VOTING FOR A BILL', { x: -470, y: -120, fs: 96, at: 242.08, k: 'up' }),
      big('<span class="y">&ne;</span>', { x: 0, y: -40, fs: 260, at: 245.63, k: 'slam' }),
      big('OVERRIDING A PRESIDENT', { x: 470, y: 40, fs: 82, at: 243.38, k: 'up' }),
      ser('of your own party', { x: 470, y: 130, fs: 90, c: 'y', at: 244.62, k: 'up' }),
      lab('TWO VERY DIFFERENT THINGS', { y: 300, fs: 56, at: 246.1, k: 'up' }),
    ] },

  // ================= 11 HOST 4 =================
  hostCut('h4', 247.83, 'A', 'L', [
    ['<span data-count="419" data-at="248.25" data-dur=".6">0</span> VOTES', 248.23, 'big', { fs: 150 }], ['SAID', 249.35], ['<span class="y">RELEASE THE FILES</span>', 250.01, 'big', { fs: 74 }],
  ], { tin: 'flash' }),
  hostCut('h4', 251.45, 'B', 'L', [
    ['ONE SIGNATURE', 251.69, 'big', { fs: 100 }], ['SAID', 252.33], ['<span class="r">NO.</span>', 253.0, 'big', { fs: 260, k: 'slam', dy: 70 }],
  ]),
  hostCut('h4', 254.2, 'A', 'L', [
    ['WHATEVER HAPPENS NEXT,', 254.47], ['THE FIGHT', 256.11, 'big', { fs: 140 }], ['OVER THOSE PAGES', 256.49, 'big', { fs: 88 }], ['is far from over.', 257.29, 'ser', { fs: 72 }],
  ]),
  hostCut('h4', 259.0, 'C', 'L', [
    ['<span class="y">SUBSCRIBE</span>', 259.33, 'big', { fs: 130, k: 'pop' }], ["AND I'LL KEEP", 260.49], ['BREAKING IT DOWN', 260.77, 'big', { fs: 92 }],
  ]),

  // ================= END CARD =================
  { at: 261.65, tin: 'fade', foot: BLACK, nobug: true,
    cam: { from: { z: 0 }, to: { z: 60 }, drift: .4 },
    items: [
      T('<span class="lg" style="font-size:52px">POLITICAL<span class="l">LENS</span></span>', { y: -380, at: 261.8, k: 'fade' }),
      lab('WATCH NEXT', { x: -430, y: -250, fs: 40, c: 'm', at: 262.0, k: 'up' }),
      lab('MORE BREAKDOWNS', { x: 430, y: -250, fs: 40, c: 'm', at: 262.1, k: 'up' }),
      T('<div style="width:760px;height:428px;border:2px solid rgba(255,255,255,.22);background:rgba(255,255,255,.03)"></div>', { x: -430, y: 20, at: 262.0, k: 'fade' }),
      T('<div style="width:760px;height:428px;border:2px solid rgba(255,255,255,.22);background:rgba(255,255,255,.03)"></div>', { x: 430, y: 20, at: 262.1, k: 'fade' }),
      pill('SUBSCRIBE FOR THE NEXT BREAKDOWN', { y: 320, at: 262.3, k: 'up' }),
      mono('Footage: Reuters · NBC News · Bloomberg · NewsNation · C-SPAN · PBS NewsHour · Forbes Breaking News · Spectrum News · WTHR · FOX 5 DC · Pexels', { y: 455, fs: 15, c: 'm', at: 262.3, k: 'fade' }),
    ] },
];
