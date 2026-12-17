// Derive footage/edl.json from the `foot` fields of the shots in stage/shots.js,
// and stage/words.js (word timings) from timeline.json.
// usage: node tools/edl.js
const fs = require('fs'), path = require('path'), vm = require('vm');
const ROOT = path.resolve(__dirname, '..');
const tl = JSON.parse(fs.readFileSync(path.join(ROOT, 'timeline.json'), 'utf8'));
fs.writeFileSync(path.join(ROOT, 'stage/words.js'), 'window.WORDS = ' + JSON.stringify(tl.words) + ';\nwindow.SEGS = ' + JSON.stringify(tl.segs) + ';\n');
const ctx = { console, Math, JSON };
ctx.window = ctx;
vm.createContext(ctx);
const src = ['stage/engine.js', 'stage/words.js', 'stage/shots.js'].map(f => fs.readFileSync(path.join(ROOT, f), 'utf8')).join('\n;\n');
vm.runInContext(src, ctx);
const shots = ctx.SHOTLIST.slice().sort((a, b) => a.at - b.at);
const edl = [];
for (const s of shots) if (s.foot) { const [file, sin, o] = s.foot; edl.push([+s.at.toFixed(3), file, sin || 0, o || {}]); }
if (!edl.length || edl[0][0] > 0) throw new Error('first shot must define footage at t=0');
fs.writeFileSync(path.join(ROOT, 'footage/edl.json'), JSON.stringify({ edl }, null, 1));
console.log(`${shots.length} shots, ${edl.length} footage entries, total ${ctx.TOTAL_DUR}`);
