// The open notebook: the TECH channel's weekly deep dive (1920 x 1080), drawn by code from the first picture to the
// last. A spiral notebook lies open on a cutting mat. Every scene's diagram (the templates of engine.html, or code
// written for this film) is on a sheet of graph paper that is taped onto the left page; on the right page the scene's
// key fact is written by hand while the voice says it, so each page ends as a complete note. Pages turn from chapter
// to chapter, tabs on top show how far the film is, Bit stands on the right page and reacts. The film opens with the
// closed notebook and ends with everything ticked off on one page.
//
// render.py loads this after engine.html: bookSetup(fonts) once, bookOpen(film) once, then for each part of the film
// bookPrepare(n), bookSheet(i) for each scene it names, and bookFrame(t): any moment t of the film can be drawn on its own.
// film: {title, kicker, channel, ending, start, end, total, pages: [{heading, scenes: [i, ...]}],
//        scenes: [{spec, at, sec, note, icon}]}   (all times in seconds of the film)
const BW = 1920, BH = 1080, SPINE = 960, PAGE = { y: 76, w: 886, h: 974 }, LX = 66, RX = 968, SHARP = 1.34;
const PRE = 0.62, POST = 0.34, OPEN = [-1.0, 0.25];   // a page turns from PRE seconds before its first word to POST after it; the cover likewise
const SHEET = { x: 509, y: 590, w: 864, h: 784, k: 0.8 }, TABS = ['#f4b942', '#7cc6a4', '#8fb6ee', '#f19a8b', '#c5a7ea', '#e9d27a', '#8fd0d8', '#f2b0cf'];
const HAND = 'Hand, Explainer, Spare, sans-serif', MARKER = 'Marker, Explainer, Spare, sans-serif';
let BK = null, LAYER = {};

async function bookSetup(o) {
  for (const [name, url] of [['Hand', o.hand], ['Marker', o.marker]]) { const f = new FontFace(name, `url("${url}")`); await f.load(); document.fonts.add(f); }
  F = MARKER; FINE = 1.25; P = { ...P, bg: ['#fefbf3', P.bg[1]] }; c.width = BW; c.height = BH; return true;
}
function layer(w, h, k, paint) {                // a picture drawn once and used in many frames
  const cv = document.createElement('canvas'); cv.width = Math.ceil(w * k); cv.height = Math.ceil(h * k);
  const keep = g; g = cv.getContext('2d'); g.scale(k, k); try { paint(); } finally { g = keep; } return cv;
}
const put = (im, x, y, w, h) => g.drawImage(im, x, y, w, h);
const hand = (size, font = HAND) => { g.font = `${size}px ${font}`; };

// ---------------------------------------------------------------- what never changes
const MAT = { x: -60, y: -60, w: 2580, h: 1200 };   // larger than the screen: the closed notebook stands in the middle of the picture
function mat() {                                 // the cutting mat on the desk
  const gr = g.createRadialGradient(900, 260, 80, 1200, 560, 1500); gr.addColorStop(0, '#34796b'); gr.addColorStop(1, '#173f39'); g.fillStyle = gr; g.fillRect(MAT.x, MAT.y, MAT.w, MAT.h);
  g.lineWidth = 2; for (let i = -2; i <= 84; i++) { g.strokeStyle = i % 5 ? 'rgba(205,240,226,0.13)' : 'rgba(205,240,226,0.30)'; g.beginPath(); g.moveTo(i * 30, MAT.y); g.lineTo(i * 30, MAT.y + MAT.h); if (i < 40) { g.moveTo(MAT.x, i * 30); g.lineTo(MAT.x + MAT.w, i * 30); } g.stroke(); }
}
function sticky(x, y, name, colour, turn) {      // a sticky note with one of the film's icons, beside the closed notebook
  g.save(); g.translate(x, y); g.rotate(turn); g.shadowColor = 'rgba(0,0,0,0.35)'; g.shadowBlur = 16; g.shadowOffsetY = 8; g.fillStyle = colour; g.fillRect(-92, -92, 184, 184); g.shadowColor = 'transparent';
  g.fillStyle = 'rgba(255,255,255,0.25)'; g.fillRect(-92, -92, 184, 34); icon(name, 0, 12, 112, INK); g.restore();
}
function half(x, side) {                         // one half of the notebook: the cover's edge, a few sheets below, a blank page on top
  g.save(); g.shadowColor = 'rgba(0,0,0,0.45)'; g.shadowBlur = 34; g.shadowOffsetY = 12; g.fillStyle = '#1d2b4a';
  const r = side < 0 ? [22, 4, 4, 22] : [4, 22, 22, 4]; rrectOf(x - (side < 0 ? 14 : 2), PAGE.y - 12, PAGE.w + 16, PAGE.h + 24, r); g.fill(); g.restore();
  for (let i = 3; i > 0; i--) { g.fillStyle = i % 2 ? '#e4dcc6' : '#f1ead8'; rrectOf(x + side * i * 2.4, PAGE.y + i * 1.6, PAGE.w, PAGE.h, side < 0 ? [14, 3, 3, 14] : [3, 14, 14, 3]); g.fill(); }
  put(LAYER[side < 0 ? 'left' : 'right'], x, PAGE.y, PAGE.w, PAGE.h);
}
function rrectOf(x, y, w, h, r) { g.beginPath(); g.roundRect(x, y, w, h, r); }
function blank(side) {                           // a page of dotted paper; it gets darker towards the rings
  rrectOf(0, 0, PAGE.w, PAGE.h, side < 0 ? [14, 3, 3, 14] : [3, 14, 14, 3]); g.clip();
  const gr = g.createLinearGradient(0, 0, 0, PAGE.h); gr.addColorStop(0, '#fbf7ec'); gr.addColorStop(1, '#f3ecdb'); g.fillStyle = gr; g.fillRect(0, 0, PAGE.w, PAGE.h);
  g.fillStyle = 'rgba(143,130,99,0.42)'; for (let y = 30; y < PAGE.h; y += 42) for (let x = 29; x < PAGE.w; x += 42) { g.beginPath(); g.arc(x, y, 1.9, 0, 7); g.fill(); }
  for (let i = 0; i < 160; i++) { g.globalAlpha = 0.05 + 0.05 * rnd(i + 900 + side); g.fillStyle = i % 2 ? '#5b4a2a' : '#ffffff'; g.beginPath(); g.arc(rnd(i + 11 + side) * PAGE.w, rnd(i + 77) * PAGE.h, 1 + 2 * rnd(i + 300), 0, 7); g.fill(); }
  g.globalAlpha = 1; const s = g.createLinearGradient(side < 0 ? PAGE.w : 0, 0, side < 0 ? PAGE.w - 130 : 130, 0); s.addColorStop(0, 'rgba(70,52,20,0.34)'); s.addColorStop(0.35, 'rgba(70,52,20,0.10)'); s.addColorStop(1, 'rgba(70,52,20,0)'); g.fillStyle = s; g.fillRect(0, 0, PAGE.w, PAGE.h);
}
function wire() {                                // the rings in the middle; a turning page moves below them
  for (let y = PAGE.y + 46; y < PAGE.y + PAGE.h - 20; y += 62) {
    for (const x of [SPINE - 27, SPINE + 27]) { g.fillStyle = '#2a2118'; g.beginPath(); g.arc(x, y, 7.5, 0, 7); g.fill(); }
    for (const o of [0, 11]) { const m = g.createLinearGradient(SPINE - 30, 0, SPINE + 30, 0); m.addColorStop(0, '#6d757e'); m.addColorStop(0.35, '#f4f7f9'); m.addColorStop(0.6, '#aab3bb'); m.addColorStop(1, '#5d656e');
      g.strokeStyle = 'rgba(0,0,0,0.25)'; g.lineWidth = 7; g.lineCap = 'round'; g.beginPath(); g.moveTo(SPINE - 27, y + 3 - o * 0.2); g.bezierCurveTo(SPINE - 22, y - 20 + o, SPINE + 22, y - 20 + o, SPINE + 27, y + 3 - o * 0.2); g.stroke();
      g.strokeStyle = m; g.lineWidth = 5.5; g.beginPath(); g.moveTo(SPINE - 27, y - o * 0.2); g.bezierCurveTo(SPINE - 22, y - 23 + o, SPINE + 22, y - 23 + o, SPINE + 27, y - o * 0.2); g.stroke(); }
  }
}
const PAD = 44;
function graphSheet() {                          // an empty sheet of graph paper with its shadow (the tape comes on top of the drawing)
  g.save(); g.shadowColor = 'rgba(50,38,12,0.42)'; g.shadowBlur = 20; g.shadowOffsetY = 8; g.fillStyle = '#fffdf6'; g.fillRect(PAD, PAD, SHEET.w, SHEET.h); g.restore();
  const gr = g.createLinearGradient(0, PAD, 0, PAD + SHEET.h); gr.addColorStop(0, '#fffefa'); gr.addColorStop(1, '#f8f3e6'); g.fillStyle = gr; g.fillRect(PAD, PAD, SHEET.w, SHEET.h);
  g.strokeStyle = '#8fb1d6'; g.lineWidth = 1.6; for (let i = 0; i * 48 + 24 < SHEET.w; i++) { g.globalAlpha = i % 5 ? 0.22 : 0.40; g.beginPath(); g.moveTo(PAD + 24 + i * 48, PAD); g.lineTo(PAD + 24 + i * 48, PAD + SHEET.h); g.stroke(); }
  for (let i = 0; i * 48 + 8 < SHEET.h; i++) { g.globalAlpha = i % 5 ? 0.22 : 0.40; g.beginPath(); g.moveTo(PAD, PAD + 8 + i * 48); g.lineTo(PAD + SHEET.w, PAD + 8 + i * 48); g.stroke(); }
  g.globalAlpha = 1;
}
function coverFront() {                          // the closed notebook: dark cloth, an elastic band, a label with the film's title
  rrectOf(0, 0, PAGE.w, PAGE.h, [6, 24, 24, 6]); g.clip(); const gr = g.createLinearGradient(0, 0, PAGE.w, PAGE.h); gr.addColorStop(0, '#2b3f6b'); gr.addColorStop(1, '#16213b'); g.fillStyle = gr; g.fillRect(0, 0, PAGE.w, PAGE.h);
  for (let i = 0; i < 1500; i++) { g.globalAlpha = 0.06; g.fillStyle = i % 2 ? '#ffffff' : '#000000'; g.fillRect(rnd(i) * PAGE.w, rnd(i + 5000) * PAGE.h, 7 * rnd(i + 99) + 2, 1.6); } g.globalAlpha = 1;
  g.fillStyle = 'rgba(0,0,0,0.28)'; g.fillRect(0, 0, 26, PAGE.h); g.fillStyle = B; g.fillRect(PAGE.w - 92, 0, 26, PAGE.h); g.fillStyle = 'rgba(255,255,255,0.18)'; g.fillRect(PAGE.w - 92, 0, 7, PAGE.h);
  const x = 96, w = 650, y = 120, h = 480; g.save(); g.shadowColor = 'rgba(0,0,0,0.4)'; g.shadowBlur = 18; g.shadowOffsetY = 6; g.fillStyle = '#fbf6e9'; rrectOf(x, y, w, h, 18); g.fill(); g.restore();
  g.strokeStyle = INK; g.lineWidth = 5; rrectOf(x + 14, y + 14, w - 28, h - 28, 10); g.stroke(); g.strokeStyle = B; g.lineWidth = 3; rrectOf(x + 24, y + 24, w - 48, h - 48, 6); g.stroke();
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = B; hand(40); g.fillText(BK.kicker, x + w / 2, y + 72);
  const t = evenRows(BK.title, MARKER, 84, w - 96, 4, h - 190); g.fillStyle = INK; hand(t.size, MARKER); t.rows.forEach((r, i) => g.fillText(r, x + w / 2, y + 252 + (i - (t.rows.length - 1) / 2) * t.size * 1.14));
  g.fillStyle = DIM; hand(36); g.fillText(BK.channel, x + w / 2, y + h - 52);
  g.save(); g.translate(430, 790); g.rotate(-0.07); g.fillStyle = '#ffffff'; g.beginPath(); g.arc(0, 0, 148, 0, 7); g.fill(); g.fillStyle = '#ffe3b8'; g.beginPath(); g.arc(0, 0, 134, 0, 7); g.fill(); bitAt(0, 8, 1.35, 'happy', true, 0.35); g.restore();   // a sticker of Bit
}
function fitRows(s, font, size, maxW, most, maxH = 1e9) {   // the largest letters with which a text fits into `most` rows
  const words = S(s).split(/\s+/), wide = r => g.measureText(r).width, set = lim => { const rows = ['']; for (const w of words) { const t = (rows[rows.length - 1] + ' ' + w).trim(); if (wide(t) > lim && rows[rows.length - 1]) rows.push(w); else rows[rows.length - 1] = t; } return rows; }; let rows = [];
  for (; size > 22; size -= 2) { hand(size, font); rows = set(maxW); if (rows.length <= most && rows.length * size * 1.14 <= maxH && rows.every(r => wide(r) <= maxW)) break; }
  for (let lim = maxW - 12; rows.length > 1 && lim > maxW * 0.4; lim -= 12) { const t = set(lim); if (t.length > rows.length || t.some(r => wide(r) > lim)) break; rows = t; }   // rows of about the same length: never one word alone
  return { size, rows };
}
function evenRows(s, font, size, maxW, most, maxH) {   // the same with rows of about equal length: slightly smaller letters are better than one word alone in a row
  const full = fitRows(s, font, size, maxW, most, maxH), W = S(s).split(/\s+/), n = W.length; if (full.rows.length < 2 || n > 18) return full;
  hand(100, font); const wide = W.map((_, a) => W.map((_, b) => b < a ? 0 : g.measureText(W.slice(a, b + 1).join(' ')).width / 100)); let best = full, top = 0;
  (function go(a, rows, lo, hi) {                 // every way to cut it: the size it allows, how even it is, and a little for a cut after a comma
    if (a === n) { const z = Math.floor(Math.min(full.size, maxW / hi, maxH / rows.length / 1.14)), v = z / full.size * (0.6 + 0.4 * Math.min(1, lo / hi / 0.65)) + 0.01 * rows.filter(r => /[,;:.]$/.test(r)).length; if (v > top) { top = v; best = { size: z, rows }; } return; }
    if (rows.length < most) for (let b = a; b < n && wide[a][b] * full.size * 0.8 <= maxW; b++) go(b + 1, [...rows, W.slice(a, b + 1).join(' ')], Math.min(lo, wide[a][b]), Math.max(hi, wide[a][b]));
  })(0, [], 1e9, 0);
  return best;
}

// ---------------------------------------------------------------- the film
const kindOf = s => /^\s*myth\b/i.test(s) ? 'myth' : /^\s*(truth|fact|really|in fact|reality)\b/i.test(s) ? 'truth' : /\?\s*$/.test(s) ? 'ask' : '';
async function bookOpen(film) {
  BK = film; BK.done = {}; const n = BK.scenes.length;
  BK.scenes.forEach((s, i) => { s.page = BK.pages.findIndex(p => p.scenes.includes(i)); s.nth = BK.pages[s.page].scenes.indexOf(i); s.next = i + 1 < n ? BK.scenes[i + 1].at : BK.end; s.turn = (rnd(i * 3.3 + 2) - 0.5) * 0.030; s.kind = kindOf(s.note); s.close = s.nth % 2 === 1; });
  BK.pages.forEach((p, i) => { p.at = BK.scenes[p.scenes[0]].at; p.colour = TABS[i % TABS.length]; });
  BK.pages.push({ heading: BK.recap || 'All on one page', scenes: [], at: BK.end, colour: TABS[BK.pages.length % TABS.length], last: true });
  await prepare({ icons: [...BK.scenes.map(s => s.icon), 'lightbulb'] });
  LAYER = { mat: layer(MAT.w, MAT.h, 1, () => { g.translate(-MAT.x, -MAT.y); mat(); const near = BK.scenes.map(s => s.icon).filter((n, i, a) => n && a.indexOf(n) === i); sticky(776, 250, near[0] || 'lightbulb', TABS[0], -0.07); sticky(736, 520, near[1] || 'lightbulb', TABS[2], 0.05); sticky(2020, 820, near[2] || 'lightbulb', TABS[1], 0.06); g.save(); g.translate(2020, 210); g.rotate(-0.55); pencil(0, 0, 1); g.restore(); }), left: layer(PAGE.w, PAGE.h, SHARP, () => blank(-1)), right: layer(PAGE.w, PAGE.h, SHARP, () => blank(1)) };
  LAYER.desk = layer(BW, BH, SHARP, () => { mat(); half(LX, -1); half(RX, 1); }); LAYER.shut = layer(BW, BH, SHARP, () => half(RX, 1));
  LAYER.wire = layer(BW, BH, SHARP, wire); LAYER.sheet = layer(SHEET.w + 2 * PAD, SHEET.h + 2 * PAD, SHARP, graphSheet); LAYER.cover = layer(PAGE.w, PAGE.h, SHARP, coverFront);
  BK.pages.forEach(layNotes); camera(); return true;
}
const UNIT = /^(percent|miles?|km|minutes?|hours?|seconds?|days?|years?|million|billion|thousand|watts?|volts?|amps?|hertz|bits?|bytes?|channels?|times|degrees?|meters?|GB|MB|TB|GHz|MHz|nm|mm|cm)\b/i;
const NUMBER = /^(one-(third|quarter|half)|(half|twice|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|(twen|thir|for|fif|six|seven|eigh|nine)ty|dozens?|hundreds?|thousands?|millions?|billions?|trillions?)(-(one|two|three|four|five|six|seven|eight|nine|half|thirds|quarters))?|thirds|quarters)[.,;:!?]*$/i;
function words(s) {                              // a note as words with their look: a label ("Myth:") in colour, numbers marked
  const t = S(s).trim(), m = t.match(/^([^:]{2,22}):\s+(.+)$/), k = kindOf(t), col = k === 'myth' ? RED : k === 'truth' ? GREEN : tint(m && m[1], A), out = [];
  if (m) m[1].split(/\s+/).forEach((w, i, a) => out.push({ t: w + (i === a.length - 1 ? ':' : ''), font: MARKER, col, big: 0.86 }));
  const W = (m ? m[2] : t).split(/\s+/).flatMap(w => w.match(/.{1,26}/gu) || []), said = w => NUMBER.test(w), some = W.some(said);   // (numbers written as words too: "half", "two of three"; "a third of", but not "the third layer")
  const num = W.map((w, i) => /\d/.test(w) || said(w) || (/^(third|quarter)$/i.test(w) && /^of$/i.test(S(W[i + 1]))) || (some && /^one[.,;:!?]*$/i.test(w)));
  W.forEach((w, i) => out.push({ t: w, font: HAND, col: INK, big: 1, mark: num[i] || (num[i - 1] && (UNIT.test(w) || (/^of$/i.test(w) && !!num[i + 1]))) }));
  return out;
}
function layNotes(p) {                           // where every word of a page's notes stands
  const list = p.scenes.filter(i => S(BK.scenes[i].note).trim()), x0 = RX + 150, maxW = RX + PAGE.w - 44 - x0; let size = [0, 100, 82, 70, 62][list.length] || 56, y = 0;
  const set = (ws, size, limit) => { let x = 0, row = 0, far = 0; const ink = []; for (const w of ws) { const fs = size * w.big; hand(fs, w.font); const wide = g.measureText(w.t).width; if (x > 0 && x + wide > limit) { x = 0; row++; } ink.push({ ...w, x, wide, size: fs, row }); far = Math.max(far, x + wide); x += wide + size * 0.24; } return { ink, rows: row + 1, far }; };
  for (; size > 30; size -= 2) { y = PAGE.y + 88; for (const i of list) { const s = BK.scenes[i], ws = words(s.note); let r = set(ws, size, maxW);
      for (let limit = maxW - 24; limit > maxW * 0.55; limit -= 24) { const t = set(ws, size, limit); if (t.rows > r.rows || t.far > limit) break; r = t; }   // rows of about the same length: never one word alone
      s.ink = r.ink.map(w => ({ ...w, x: x0 + w.x, y: y + w.row * size * 1.08 })); s.top = y; s.size = size; s.far = r.far; y += r.rows * size * 1.08 + size * 0.72; }
    if (y < 800 && list.every(i => BK.scenes[i].far <= maxW)) break; }
  p.free = PAGE.y + PAGE.h - y;
  for (const i of list) { const s = BK.scenes[i], len = s.ink.reduce((a, w) => a + w.wide, 0), stay = s.next - s.at - (i === p.scenes[p.scenes.length - 1] ? PRE : 0);   // the page's last scene: it turns before the next one speaks
    s.write = s.at + Math.max(0.6, s.close ? Math.min(stay - 2.2, Math.max(2.4, stay * 0.46)) + 0.45 : s.nth ? 0.9 : 1.25); s.speed = Math.max(640, len / Math.max(0.8, Math.min(2.4, s.at + stay - s.write - 2))); s.len = len; s.done = s.write + len / s.speed; }
}
function camera() {                              // wide for every new page; every second sheet is looked at closely before its note is written
  const wide = [960, 540, 1], near = [536, 596, 1.30]; BK.moves = [{ at: BK.start + OPEN[0] - 0.1, dur: 1.2, to: wide }]; BK.cam0 = [RX + PAGE.w / 2, 560, 1.0];
  BK.scenes.forEach(s => { if (s.close) { BK.moves.push({ at: s.at - 0.10, dur: 0.85, to: near }); BK.moves.push({ at: s.note ? s.write - 0.75 : s.next - 0.9, dur: 0.9, to: wide }); } });
}
function look(t) {
  let v = BK.cam0; for (const m of BK.moves) if (t > m.at) { const p = ease((t - m.at) / m.dur); v = v.map((a, i) => lerp(a, m.to[i], p)); }
  const z = v[2] * (1.008 + 0.008 * Math.sin(t * 0.33)), cx = clamp(v[0], BW / 2 / z, (t < BK.start + 0.4 ? MAT.x + MAT.w : BW) - BW / 2 / z), cy = clamp(v[1], BH / 2 / z, BH - BH / 2 / z); g.setTransform(z, 0, 0, z, BW / 2 - cx * z, BH / 2 - cy * z);
}
// a scene's diagram in the coordinates of engine.html: the usual 1080 x 980 area (y 330 to 1310) fills the sheet
function diagram(s, t) {
  const lag = s.nth ? 0.3 : 0.5, d = Math.max(1, s.sec - lag), u = clamp(t - s.at - lag, 0, d), type = s.spec.type, own = type === 'custom', badge = type === 'words' && s.spec.icon, z = { top: badge ? 330 : 352, bottom: 1290, cy: type === 'layers' ? 809 : 821, right: 1020 }; if (t < s.at + lag) return;
  const beat = s.close && s.write && !own ? Math.min(d, Math.max(2.8, 2 * (s.write - s.at - lag - 1.55))) : d;   // a close-up: everything is drawn before the camera goes back
  g.save(); g.beginPath(); g.rect(0, 330, 1080, 980); g.clip(); const grid = type === 'grid', zoom = (1 + 0.02 * clamp(u / d)) * (grid ? 0.87 : own ? 0.95 : 1); g.translate(540, grid ? 792 : badge ? 982 : 820);   // (words below an icon: both together stand in the middle)
  g.scale(zoom, zoom); g.translate(-540, own ? -831 : -820);
  try { (SCENES[type] || SCENES.words)(s.spec, u, beat, t, z); } catch (e) { console.log('scene error: ' + e); } g.restore();
}
async function bookPrepare(n, fps) {             // which finished sheets lie below this part's own one: all the older ones of that page
  const q = BK.scenes[n - 1], older = q ? BK.pages[q.page].scenes.filter(i => i < n) : []; BK.part = n; BK.fps = fps || 30; BK.under = null; BK.done = {};
  for (const i of [...older, n]) if (BK.scenes[i]) await prepare(BK.scenes[i].spec); return older;
}
function bookSheet(i) {                          // one of them, as in its last picture (not at its very end: that moment was never tried)
  const q = BK.scenes[i], t = Math.max(q.at, (Math.ceil(q.next * BK.fps - 0.5) - 1) / BK.fps); fresh(); if (q.spec.type === 'custom') compileCustom(q.spec); NOW = t;
  BK.done[i] = layer(1080, 980, SHARP * SHEET.k, () => { g.translate(0, -330); diagram(q, t); }); return true;
}
function bookUnder() {                           // all of them as one picture: a page looks the same before and after a new sheet
  const older = Object.keys(BK.done).map(Number).sort((a, b) => a - b); fresh(); if (!older.length) return true;
  BK.under = layer(PAGE.w + 100, PAGE.h, SHARP, () => { g.translate(50 - LX, -PAGE.y); older.forEach(i => sheet(i, BK.end)); }); BK.under.page = BK.scenes[older[0]].page; return true;
}
function sheet(i, t) {                           // a taped sheet with its diagram; the newest one slides in
  const s = BK.scenes[i], from = s.at + (s.nth ? -0.05 : POST - 0.04), p = out(seg(t, from, from + 0.5)); if (p <= 0) return;
  g.save(); g.translate(lerp(SHEET.x - 260, SHEET.x, p), lerp(SHEET.y + 980, SHEET.y, p)); g.rotate(s.turn + (1 - p) * -0.24); const k = 1 + 0.05 * (1 - p); g.scale(k, k);
  put(LAYER.sheet, -SHEET.w / 2 - PAD, -SHEET.h / 2 - PAD, SHEET.w + 2 * PAD, SHEET.h + 2 * PAD); g.translate(-SHEET.w / 2, -SHEET.h / 2);
  if (BK.done[i]) put(BK.done[i], 0, 0, SHEET.w, SHEET.h); else { g.save(); g.scale(SHEET.k, SHEET.k); g.translate(0, -330); diagram(s, t); g.restore(); }
  g.save(); g.globalAlpha = 0.80; g.translate(SHEET.w / 2 + 205 + 70 * (rnd(i + 40) - 0.5), -4); g.rotate((rnd(i + 8) - 0.5) * 0.12); g.fillStyle = BK.pages[s.page].colour; g.fillRect(-88, -23, 176, 46); g.globalAlpha = 0.35; g.fillStyle = '#ffffff'; for (let x = -80; x < 80; x += 26) { g.beginPath(); g.moveTo(x, 23); g.lineTo(x + 18, -23); g.lineTo(x + 27, -23); g.lineTo(x + 9, 23); g.fill(); } g.restore();
  g.restore();
}
function swash(x, y, w, k, col, h = 20) {         // a stroke of the marker
  if (k <= 0) return; g.save(); g.globalAlpha *= 0.42; g.strokeStyle = col; g.lineWidth = h; g.lineCap = 'round'; g.beginPath(); g.moveTo(x, y + 2); g.quadraticCurveTo(x + w * k / 2, y - 5, x + w * k, y + 1); g.stroke(); g.restore();
}
function leftPage(p, t) {
  const q = BK.pages[p], k = out(seg(t, q.at + POST, q.at + POST + 0.5)); g.save(); const f = fitRows(q.heading, MARKER, 62, PAGE.w - 120, 1); swash(LX + 52, PAGE.y + 92, Math.min(PAGE.w - 130, widthOf(f, MARKER) + 14), out(seg(t, q.at + POST + 0.3, q.at + POST + 0.8)), B);
  g.beginPath(); g.rect(LX, PAGE.y, 40 + (PAGE.w - 60) * k, 130); g.clip(); hand(f.size, MARKER); g.fillStyle = INK; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(f.rows[0], LX + 56, PAGE.y + 64); g.restore();
  if (q.last) { recap(t, q); return; }
  let now = -1; for (const i of q.scenes) if (t >= BK.scenes[i].at + (BK.scenes[i].nth ? 0.15 : 0.5)) now = i;   // (below the sheets: a new one slides over it)
  if (now >= 0) { hand(34); g.fillStyle = DIM; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText('Fig. ' + (now + 1), LX + 34, PAGE.y + PAGE.h - 26); }
  if (BK.under && BK.under.page === p) put(BK.under, LX - 50, PAGE.y, PAGE.w + 100, PAGE.h);
  for (const i of q.scenes) if (i >= BK.part && t >= BK.scenes[i].at - 0.05) sheet(i, t);
}
const widthOf = (f, font) => { hand(f.size, font); return Math.max(...f.rows.map(r => g.measureText(r).width)); };
function rightPage(p, t) {
  const q = BK.pages[p]; if (q.last) { remember(t, q); return; }
  for (const i of q.scenes) { const s = BK.scenes[i]; if (!s.ink || t < s.write - 0.3) continue;
    icon(s.icon, RX + 84, s.top, s.size * 1.25, s.kind === 'myth' ? RED : s.kind === 'truth' ? GREEN : B, out(seg(t, s.write - 0.3, s.write + 0.1)), 0.06 * Math.sin(t * 1.4 + i));
    let left = (t - s.write) * s.speed, tip = null; const m = out(seg(t, s.done + 0.15, s.done + 0.55));
    for (const w of s.ink) if (w.mark && m > 0) { g.save(); g.globalAlpha = 0.55 * m; g.fillStyle = '#ffd95e'; g.fillRect(w.x - 7, w.y - w.size * 0.40, (w.wide + (s.ink.some(v => v.mark && v.row === w.row && v.x > w.x && v.x - w.x - w.wide < w.size * 0.3) ? w.size * 0.24 : 14)) * m, w.size * 0.84); g.restore(); }
    for (const w of s.ink) { if (left <= 0) break; const k = clamp(left / w.wide); g.save(); if (k < 1) { g.beginPath(); g.rect(w.x - 6, w.y - w.size, w.wide * k + 6, w.size * 2); g.clip(); tip = [w.x + w.wide * k, w.y + w.size * 0.24]; }
      hand(w.size, w.font); g.fillStyle = w.col; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(w.t, w.x, w.y); g.restore(); left -= w.wide; if (left > 0) tip = [w.x + w.wide, w.y + w.size * 0.24]; }
    if (t < s.done + 0.45 && tip) { const away = ease(seg(t, s.done, s.done + 0.45)); pencil(tip[0] + 260 * away, tip[1] + (away ? 120 * away : Math.sin(t * 31) * 5), 1 - away); }
  }
  const at = BK.scenes.findIndex(s => t >= s.at && t < s.next), s = BK.scenes[at]; if (HOST && s && s.page === p) reader(s, t, at);
  hand(30); g.globalAlpha = opened(t); g.fillStyle = DIM; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(BK.channel, RX + 62, PAGE.y + PAGE.h - 26); g.globalAlpha = 1;
}
const opened = t => out(seg(t, BK.start + OPEN[1], BK.start + OPEN[1] + 0.45));   // 0..1 just after the notebook lies open
function pencil(x, y, alpha) {
  if (alpha <= 0) return; g.save(); g.globalAlpha *= alpha; g.translate(x, y); g.rotate(-0.78); g.shadowColor = 'rgba(60,40,10,0.35)'; g.shadowBlur = 12; g.shadowOffsetX = 10; g.shadowOffsetY = 12;
  g.fillStyle = B; g.fillRect(34, -13, 190, 26); g.shadowColor = 'transparent'; g.fillStyle = 'rgba(255,255,255,0.28)'; g.fillRect(34, -13, 190, 8); g.fillStyle = '#c9ced3'; g.fillRect(224, -13, 18, 26); g.fillStyle = '#ef8f8f'; g.fillRect(242, -12, 24, 24);
  g.fillStyle = '#eccb9c'; g.beginPath(); g.moveTo(34, -13); g.lineTo(0, 0); g.lineTo(34, 13); g.fill(); g.fillStyle = INK; g.beginPath(); g.moveTo(11, -4.4); g.lineTo(0, 0); g.lineTo(11, 4.4); g.fill(); g.restore();
}
function reader(s, t, i) {                       // Bit on the right page: he watches the drawing, jumps when a fact is on paper, and thinks aloud in signs
  const hi = i === 0, bye = i === BK.scenes.length - 1, mood = s.kind === 'myth' ? 'worry' : s.kind === 'truth' || hi || bye ? 'happy' : moodOf(s.spec), jump = s.done ? Math.sin(Math.PI * seg(t, s.done, s.done + 0.45)) * 34 : 0, big = clamp((BK.pages[s.page].free || 300) / 230, 1.5, 2.3), x = RX + PAGE.w - 28 - 60 * big, y = PAGE.y + PAGE.h - 24 - 84 * big + Math.sin(t * 1.8) * 4 - jump, come = s.nth ? 1 : back(hi ? seg(t, BK.start + OPEN[1], BK.start + OPEN[1] + 0.45) : seg(t, s.at - 0.1, s.at + 0.3));
  bitAt(x, y, big * come, mood, (hi && t < s.at + 2.4) || (bye && t > s.next - 2.6), t, true);
  const sign = s.kind === 'ask' ? '?' : s.kind === 'myth' ? '?!' : s.kind === 'truth' ? '!' : '', k = back(seg(t, s.at + 1.0, s.at + 1.35)) * (1 - seg(t, s.next - 0.35, s.next - 0.1)); if (!sign || k <= 0) return;
  g.save(); g.translate(x - 86 * big, y - 86 * big); g.scale(k * big / 1.5, k * big / 1.5); g.rotate(-0.05 + 0.03 * Math.sin(t * 2)); g.fillStyle = '#ffffff'; g.strokeStyle = INK; g.lineWidth = 5; g.lineJoin = 'round';
  g.beginPath(); g.moveTo(16, 40); g.lineTo(62, 66); g.lineTo(46, 22); g.closePath(); g.fill(); g.stroke(); g.beginPath(); g.ellipse(0, 0, 62, 48, 0, 0, 7); g.fill(); g.stroke(); g.lineWidth = 9; g.strokeStyle = '#ffffff'; g.beginPath(); g.moveTo(22, 38); g.lineTo(43, 25); g.stroke();
  hand(68, MARKER); g.fillStyle = s.kind === 'myth' ? RED : s.kind === 'truth' ? GREEN : B; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(sign, 0, 5); g.restore();
}
function recap(t, q) {                           // the last spread, left: every chapter ticked off
  const P0 = BK.pages.filter(p => !p.last), n = P0.length, step = Math.min(112, 800 / n), y0 = PAGE.y + 190;
  P0.forEach((p, i) => { const a = q.at + 0.55 + i * 0.16, k = out(seg(t, a, a + 0.35)), y = y0 + i * step; if (k <= 0) return; g.save(); g.globalAlpha *= k; rrect(LX + 60, y - 27, 54, 54, 8); g.fillStyle = '#ffffff'; g.fill(); g.lineWidth = 5; g.strokeStyle = INK; g.stroke();
    const f = fitRows(p.recap || p.heading, HAND, 62, PAGE.w - 230, 1); hand(f.size); g.fillStyle = INK; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(f.rows[0], LX + 146 + 30 * (1 - k), y + 2); g.restore();
    const v = seg(t, a + 0.35, a + 0.6); if (v > 0) { g.save(); g.strokeStyle = GREEN; g.lineWidth = 11; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(LX + 70, y - 4); g.lineTo(lerp(LX + 70, LX + 86, clamp(v * 2)), lerp(y - 4, y + 14, clamp(v * 2))); if (v > 0.5) g.lineTo(lerp(LX + 86, LX + 124, v * 2 - 1), lerp(y + 14, y - 34, v * 2 - 1)); g.stroke(); g.restore(); } });
}
function remember(t, q) {                        // the last spread, right: the one sentence to take home
  const a = q.at + 0.5, k = out(seg(t, a, a + 0.5)), f = q.say = q.say || evenRows(BK.ending, MARKER, 92, PAGE.w - 240, 5, 390), h = f.rows.length * f.size * 1.16, x = RX + 78, y = PAGE.y + 150, w = PAGE.w - 136;
  g.save(); g.globalAlpha *= k; icon('lightbulb', x + 34, PAGE.y + 78, 76, B, 1, 0.08 * Math.sin(t * 2)); hand(56); g.fillStyle = B; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText('Remember', x + 86, PAGE.y + 80); g.restore();
  g.save(); g.strokeStyle = A; g.lineWidth = 7; g.lineCap = 'round'; const b = seg(t, a + 0.1, a + 0.9) * 4; g.beginPath(); [[x, y, x + w, y], [x + w, y, x + w, y + h + 84], [x + w, y + h + 84, x, y + h + 84], [x, y + h + 84, x, y]].forEach((l, i) => { const p = clamp(b - i); if (p > 0) roughLine(l[0], l[1], lerp(l[0], l[2], p), lerp(l[1], l[3], p)); }); g.stroke(); g.restore();
  let left = (t - a - 0.3) * 1500; f.rows.forEach((r, i) => { hand(f.size, MARKER); const wide = g.measureText(r).width, p = clamp(left / wide), yy = y + 42 + f.size * 0.58 + i * f.size * 1.16; if (p > 0) { g.save(); g.beginPath(); g.rect(x + 20, yy - f.size, 30 + wide * p, f.size * 2); g.clip(); g.fillStyle = INK; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(r, x + 44, yy); g.restore(); } left -= wide; });
  g.save(); g.globalAlpha *= out(seg(t, a + 1.2, a + 1.7)); hand(48); g.fillStyle = INK; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(BK.channel, x + 4, PAGE.y + PAGE.h - 150); hand(36); g.fillStyle = DIM; g.fillText(BK.outro || '', x + 4, PAGE.y + PAGE.h - 98); g.restore();
  if (HOST) bitAt(RX + PAGE.w - 138, PAGE.y + PAGE.h - 168 + Math.sin(t * 1.8) * 5, 1.75 * back(seg(t, q.at + POST, q.at + POST + 0.4)), 'happy', true, t);
}
function tabs(t, cur) {                          // one tab for every chapter, behind the pages: how far the film is
  const n = BK.pages.length, w = Math.min(250, (2 * PAGE.w - 40) / n), x0 = LX + 20, foot = PAGE.y - 12, first = BK.start + OPEN[1];
  BK.pages.forEach((p, i) => { const on = i === cur, x = x0 + i * w, up = back(seg(t, first + i * 0.05, first + i * 0.05 + 0.35)), y = (on ? 8 : 22) + 60 * (1 - up); if (y >= foot) return; g.save(); g.beginPath(); g.rect(x, 0, w, foot); g.clip(); g.globalAlpha = i > cur ? 0.72 : 1; g.fillStyle = p.colour; g.beginPath(); g.roundRect(x + 3, y, w - 6, 80, [13, 13, 0, 0]); g.fill();
    g.globalAlpha = 1; hand(p.tab = p.tab || fitRows(p.heading, HAND, 32, w - 26, 1).size); g.fillStyle = on ? INK : 'rgba(28,35,51,0.72)'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(p.tab > 22 ? p.heading : String(i + 1), x + w / 2, y + (on ? 30 : 23)); g.restore(); });
}
// a turning page: narrow strips of it on a curve (front: the page that was read, back: the next left page); the cover is stiff
function leaf(front, rear, p, stiff) {
  const n = stiff ? 150 : 80, dr = PAGE.w / n, th = p * Math.PI, sh = Math.sin(th), bend = stiff ? sh * 0.10 : sh * 1.05, D = 2700, mid = PAGE.y + PAGE.h / 2; let x = 0, z = 0, px = SPINE + 8 * Math.cos(th), f0 = 1;
  const side = th < Math.PI / 2 ? 1 : -1, reach = Math.abs(Math.cos(th)) * PAGE.w + 150 * sh, gr = g.createLinearGradient(SPINE, 0, SPINE + side * reach, 0);      // its shadow on the page below
  gr.addColorStop(0, `rgba(30,20,5,${0.42 * sh})`); gr.addColorStop(0.75, `rgba(30,20,5,${0.20 * sh})`); gr.addColorStop(1, 'rgba(30,20,5,0)'); g.fillStyle = gr; g.fillRect(side > 0 ? SPINE : SPINE - reach, PAGE.y, reach, PAGE.h);
  for (let i = 0; i < n; i++) { const a = clamp(th - bend * (i + 0.5) / n, 0, Math.PI); x += Math.cos(a) * dr; z += Math.sin(a) * dr; const f = D / (D - z), nx = SPINE + 8 * Math.cos(th) + x * f, h0 = PAGE.h * f0, h1 = PAGE.h * f, cv = nx >= px ? front : rear, sw = cv.width / n, over = nx >= px ? 0.9 : -0.9;
    if (Math.abs(nx - px) > 0.05) { const wide = Math.abs(nx - px), l = Math.min(px, nx) - 1, w = wide + 2, h = Math.max(h0, h1), edge = sw / wide; g.save(); g.beginPath(); g.moveTo(px, mid - h0 / 2); g.lineTo(nx + over, mid - h1 / 2); g.lineTo(nx + over, mid + h1 / 2); g.lineTo(px, mid + h0 / 2); g.closePath(); g.clip();
      g.drawImage(cv, (nx >= px ? i * sw : cv.width - (i + 1) * sw) - edge, 0, sw + 2 * edge, cv.height, l, mid - h / 2, w, h);   // (a pixel more on both sides, so that no seam shows and nothing is stretched)
      g.fillStyle = `rgba(40,28,8,${0.36 * (1 - Math.abs(Math.cos(a)))})`; g.fillRect(l, mid - h / 2, w, h); g.restore(); } px = nx; f0 = f; }
}
const FLIPS = {};
function flipImages(from) {                      // both sides of the page that turns after page `from`
  if (FLIPS.from === from) return FLIPS; FLIPS.from = from; FLIPS.rear = LAYER.left;
  FLIPS.front = layer(PAGE.w, PAGE.h, SHARP, () => { put(LAYER.right, 0, 0, PAGE.w, PAGE.h); g.translate(-RX, -PAGE.y); rightPage(from, BK.pages[from + 1].at - PRE); }); return FLIPS;
}
function spread(t) {
  let p = 0; BK.pages.forEach((q, i) => { if (i && t >= q.at - PRE) p = i; }); const q = BK.pages[p], f = p ? seg(t, q.at - PRE, q.at + POST) : seg(t, BK.start + OPEN[0], BK.start + OPEN[1]);
  if (!p && f < 1) {                             // the closed notebook, and how it opens: the left half is the desk until the cover lies there
    put(LAYER.mat, MAT.x, MAT.y, MAT.w, MAT.h); put(LAYER.shut, 0, 0, BW, BH); if (f <= 0) { put(LAYER.cover, RX, PAGE.y, PAGE.w, PAGE.h); g.globalAlpha = 1; } else leaf(LAYER.cover, LAYER.left, ease(f), true); put(LAYER.wire, 0, 0, BW, BH); return;
  }
  put(LAYER.desk, 0, 0, BW, BH); tabs(t, p);
  if (f >= 1) { leftPage(p, t); rightPage(p, t); } else { const im = flipImages(p - 1); leftPage(p - 1, t); if (!BK.pages[p].last) rightPage(p, t); leaf(im.front, im.rear, ease(f)); }
  put(LAYER.wire, 0, 0, BW, BH);
}
function focus(t) {                              // (the camera looks closely: what is beside the sheet gets darker)
  const k = clamp((g.getTransform().a - 1.06) / 0.22); g.setTransform(1, 0, 0, 1, 0, 0); if (k <= 0) return; const gr = g.createLinearGradient(1180, 0, BW, 0); gr.addColorStop(0, 'rgba(24,17,5,0)'); gr.addColorStop(1, `rgba(24,17,5,${0.55 * k})`); g.fillStyle = gr; g.fillRect(1180, 0, BW - 1180, BH);
}
function bookFrame(t) {
  fresh(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.shadowBlur = 0; NOW = t; look(t); spread(t); focus(t);
}
// The cover picture (what people click on): the words on strips of paper, the film's best drawing on a tilted sheet, Bit
function bookCover(o) {                           // (after prepare() of that drawing)
  const i = o.scene || 0, s0 = BK.scenes[i], s = s0.spec.effect === 'scan' ? { ...s0, spec: { ...s0.spec, effect: 'pulse' } } : s0, t = s.at + s.sec * 0.82, T = SHEET; fresh(); NOW = t; const art = layer(1080, 980, 1.3, () => { g.translate(0, -330); diagram(s, t); }); g.reset(); DIRTY = false;
  g.save(); g.translate(-300, 0); mat(); g.restore(); const v = g.createRadialGradient(1150, 520, 300, 960, 540, 1200); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,0.55)'); g.fillStyle = v; g.fillRect(0, 0, BW, BH);
  g.save(); g.translate(1368, 556); g.rotate(0.045); const k = 1.16; g.scale(k, k); put(LAYER.sheet, -T.w / 2 - PAD, -T.h / 2 - PAD, T.w + 2 * PAD, T.h + 2 * PAD); g.drawImage(art, -T.w / 2, -T.h / 2, T.w, T.h); g.globalAlpha = 0.85; g.translate(232, -T.h / 2 - 2); g.rotate(-0.05); g.fillStyle = TABS[0]; g.fillRect(-105, -26, 210, 52); g.restore();
  const say = S(o.words).toUpperCase(); let f = fitRows(say, MARKER, 230, 810, 2, 640); for (const r of [3, 4]) { const more = f.size < (r < 4 ? 165 : 110) && fitRows(say, MARKER, r < 4 ? 230 : 140, 810, r, 640); if (more && more.size > f.size * 1.1) f = more; }
  const h = f.size * 1.22, y0 = (HOST ? 400 : 540) - (f.rows.length - 1) * h * 0.53; hand(f.size, MARKER);
  f.rows.forEach((r, j) => { const w = g.measureText(r).width + f.size * 0.42, last = j === f.rows.length - 1; g.save(); g.translate(64 + w / 2, y0 + j * h * 1.06); g.rotate((j % 2 ? 1 : -1) * 0.018); g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = 24; g.shadowOffsetY = 10; g.fillStyle = last ? '#ffd23f' : '#fffdf6'; g.fillRect(-w / 2, -h / 2, w, h); g.shadowColor = 'transparent'; g.fillStyle = last ? '#b3260d' : INK; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(r, 0, f.size * 0.04); g.restore(); });
  if (HOST) { g.save(); g.fillStyle = '#ffe3b8'; g.beginPath(); g.arc(232, 888, 160, 0, 7); g.fill(); g.lineWidth = 12; g.strokeStyle = '#ffffff'; g.stroke(); bitAt(232, 896, 1.48, 'wow', false, 1, true); g.restore(); }
  return c.toDataURL('image/jpeg', 0.92).split(',')[1];
}
function bookSpec(i, spec) { BK.scenes[i].spec = spec; return true; }   // another drawing for scene i (its first one did not work)
function bookShot(t, q) { bookFrame(t); return c.toDataURL('image/jpeg', q || 0.93).split(',')[1]; }
