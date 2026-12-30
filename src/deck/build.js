// Builds Go-live-playbook.pptx. Run from the repo root: node src/deck/build.js
const pptxgen = require('pptxgenjs'), JSZip = require('jszip'), fs = require('fs');
const OUT = 'Go-live-playbook.pptx';
const THEME = { name: 'Go-live playbook', dk1: '141A26', lt1: 'FFFFFF', dk2: '566072', lt2: 'F2F4F8',
  accent1: '0B5563', accent2: 'E8590C', accent3: '2F3A4F', accent4: 'A3ADBD', accent5: 'E2F0F3', accent6: 'FDEADF', hlink: '0B5563', folHlink: '566072' };
const p = new pptxgen(); p.layout = 'LAYOUT_WIDE'; p.title = 'The go-live playbook'; p.author = 'Seyhun Akyürek'; p.company = ''; p.theme = { headFontFace: 'Arial', bodyFontFace: 'Arial' };
const C = p.SchemeColor, INK = C.text1, MUT = C.text2, BG = C.background1, SOFT = C.background2;
const AG = C.accent1, HU = C.accent2, SL = C.accent3, GR = C.accent4, AGS = C.accent5, HUS = C.accent6, S = p.shapes;

p.defineSlideMaster({ title: 'Cover', background: { color: AG }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: .7, y: 1.5, w: 6.2, h: 2.6, fontSize: 38, bold: true, color: BG, align: 'left', valign: 'bottom', margin: 0 }, text: '' } },
  { placeholder: { options: { name: 'body', type: 'body', x: .7, y: 4.4, w: 5.4, h: 1.2, fontSize: 20, color: BG, align: 'left', valign: 'top', margin: 0 }, text: '' } }] });
p.defineSlideMaster({ title: 'Content', background: { color: BG }, slideNumber: { x: 12.13, y: 6.98, w: .6, h: .3, fontSize: 11, color: MUT, align: 'right' }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: .6, y: .45, w: 12.13, h: 1, fontSize: 30, bold: true, color: INK, align: 'left', valign: 'top', margin: 0 }, text: '' } },
  { text: { text: 'The go-live playbook', options: { x: .6, y: 6.98, w: 5, h: .3, fontSize: 11, color: MUT, margin: 0 } } }] });
p.defineSlideMaster({ title: 'Closing', background: { color: AG }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: .7, y: .7, w: 11.9, h: 1.1, fontSize: 36, bold: true, color: BG, align: 'left', valign: 'top', margin: 0 }, text: '' } }] });

let sec = ''; const section = t => { sec = t; p.addSection({ title: t }); };
const slide = (title, notes, m = 'Content') => { const s = p.addSlide({ masterName: m, sectionTitle: sec }); s.addText(title, { placeholder: 'title' }); s.addNotes(notes); return s; };
const T = (s, t, x, y, w, h, o = {}) => s.addText(t, { isTextBox: true, x, y, w, h, fontSize: 16, color: INK, margin: 0, valign: 'top', align: 'left', ...o });
const box = (s, t, x, y, w, h, fill, line, o = {}) => s.addText(t, { shape: S.ROUNDED_RECTANGLE, rectRadius: .06, x, y, w, h, fill: { color: fill }, line: { color: line, width: 1.25 }, fontSize: 13, color: INK, align: 'center', valign: 'middle', margin: 4, ...o });
const seg = (s, x1, y1, x2, y2, arrow = true, color = MUT) => { // straight connector with the arrow at (x2, y2)
  const back = x2 < x1 || y2 < y1;
  s.addShape(S.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1), line: { color, width: 1.5, ...(arrow ? (back ? { beginArrowType: 'triangle' } : { endArrowType: 'triangle' }) : {}) } }); };
const gate = (s, t, cx, cy, r = .27) => { s.addShape(S.DIAMOND, { x: cx - r, y: cy - r, w: 2 * r, h: 2 * r, fill: { color: HU }, line: { color: HU, width: .5 } }); T(s, t, cx - .4, cy - .15, .8, .3, { fontSize: 12, bold: true, color: BG, align: 'center', valign: 'middle' }); };
const src = (s, t) => T(s, t, .6, 6.5, 12.1, .36, { fontSize: 11, color: MUT, valign: 'bottom' });
const table = (s, rows, x, y, w, colW, o = {}) => {
  const { rowH = .5, fs: f = 14, right = false } = o, n = { type: 'none' };
  s.addTable(rows.map((r, i) => r.map((c, j) => { const cell = typeof c === 'object' ? c : { text: c };
    return { text: cell.text, options: { bold: i === 0 || j === 0, fontSize: f, color: INK, valign: 'middle', align: right && j ? 'right' : 'left', margin: [3, 8, 3, 0].map(v => v / 72),
      border: [n, n, { type: 'solid', pt: i === 0 ? 1.5 : .75, color: i === 0 ? THEME.dk1 : 'D5DAE3' }, n], ...cell.options } }; })), { x, y, w, colW, rowH }); };
const axis = { catAxisLabelFontFace: '+mn-lt', valAxisLabelFontFace: '+mn-lt', dataLabelFontFace: '+mn-lt', legendFontFace: '+mn-lt', catAxisLabelFontSize: 14, valAxisLabelFontSize: 12, dataLabelFontSize: 13,
  catAxisLabelColor: INK, valAxisLabelColor: MUT, dataLabelColor: INK, legendColor: INK, legendFontSize: 13, catGridLine: { style: 'none' }, valGridLine: { color: 'E3E7EE', size: .75 }, valAxisLineShow: false };
const bullets = (s, items, x, y, w, h, o = {}) => T(s, items.map((t, i) => ({ text: t, options: { bullet: { indent: 14 }, breakLine: i < items.length - 1, paraSpaceAfter: 7 } })), x, y, w, h, o);
const head = (s, t, x, y, w = 5) => T(s, t, x, y, w, .4, { fontSize: 18, bold: true });

// ---------------------------------------------------------------- shared diagrams and charts
const A = JSON.parse(fs.readFileSync('src/content/controls.json', 'utf8')), K = 12.13 / 674;
const KIND = { q: [SOFT, GR], p: [BG, GR], m: [BG, INK], r: [AGS, AG], d: [HUS, HU], s: [AG, AG, BG], a: [SL, SL, BG] };
const rich = t => t.split(/(<b>.*?<\/b>|<br>)/).filter(Boolean).reduce((o, v) => { if (v === '<br>') o.at(-1).options.breakLine = true; else o.push({ text: v.replace(/<\/?b>/g, ''), options: { bold: v.startsWith('<b>') } }); return o; }, []);
const route = (s, pts, x0, y0, k, color, width, arrow, both) => pts.slice(1).forEach(([x2, y2], i) => { const [x1, y1] = pts[i], back = x2 < x1 || y2 < y1, end = arrow && i === pts.length - 2, start = both && i === 0;
  s.addShape(S.LINE, { x: x0 + Math.min(x1, x2) * k, y: y0 + Math.min(y1, y2) * k, w: Math.abs(x2 - x1) * k, h: Math.abs(y2 - y1) * k, line: { color, width, ...((back ? end : start) ? { beginArrowType: 'triangle' } : {}), ...((back ? start : end) ? { endArrowType: 'triangle' } : {}) } }); });
const diagram = (s, a, y0) => {
  a.nodes.filter(n => n[4] === 'g').forEach(([x, y, w, h]) => s.addShape(S.ROUNDED_RECTANGLE, { rectRadius: .08, x: .6 + x * K, y: y0 + y * K, w: w * K, h: h * K, fill: { color: BG }, line: { color: GR, width: 1.25, dashType: 'dash' } }));
  a.edges.forEach(e => { const both = typeof e.at(-1) === 'string'; route(s, both ? e.slice(0, -1) : e, .6, y0, K, MUT, 1.5, true, both); });
  a.nodes.filter(n => n[4] !== 'g').forEach(([x, y, w, h, k, t]) => { const [f, l, c = INK] = KIND[k]; box(s, rich(t), .6 + x * K, y0 + y * K, w * K, h * K, f, l, { fontSize: 14, color: c }); });
  a.labels.forEach(([x, y, t]) => T(s, t, .6 + x * K, y0 + (y - 12) * K, t.length * .098 + .15, .28, { fontSize: 13, color: MUT, valign: 'middle' })); };
const hex = { on: THEME.accent1, off: THEME.accent4 };
const barChart = (s, c, x, y, w, h, o = {}) => { const two = c.series.length > 1;
  s.addChart(p.charts.BAR, c.series.map((n, i) => ({ name: n, labels: c.labels, values: c.values[i] })), { x, y, w, h, barDir: 'bar', barGapWidthPct: 45, ...axis, chartColors: two ? [GR, AG] : c.labels.map((_, i) => c.hi.includes(i) ? hex.on : hex.off), catAxisOrientation: 'maxMin', valAxisHidden: true, valGridLine: { style: 'none' }, valAxisMinVal: 0, valAxisMaxVal: c.max, showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: `0.0"${c.unit}"`, showLegend: two, legendPos: 't', altText: c.title, ...o }); };

const LV = [['0. Shadow', 'Works beside the team, and nobody uses its answers', 'q'], ['1. Assisted', 'Prepares each case, and a person checks every one', 'd'], ['2. Tiered', 'Finishes easy cases, and a person takes the rest', 'p'], ['3. Sampled', 'Acts within set limits, and a person checks a sample', 'p']];

// ---------------------------------------------------------------- cover
section('Summary');
{ const s = slide('The go-live playbook', 'An agent runs beside your team for 300 cases and makes two errors. That is 0.7 percent, and your limit is 1 percent. It is not ready yet: on that evidence the true error rate could still be about 2.1 percent. This deck is about deciding how much an agent may do alone. The nine small diagrams are the nine controls. Orange marks a decision by a person. The companion PDF has pseudocode, evidence, failure tables, a worked example and sources.', 'Cover');
  s.addText('Four levels of freedom for an AI agent, and nine controls that decide when it moves up or down', { placeholder: 'body' });
  A.forEach((a, i) => { const k = 1.62 / 674, x0 = 7.15 + i % 3 * 1.95, y0 = 1.55 + Math.floor(i / 3) * 1.6, dy = (.5 - a.h * k) / 2;
    a.edges.forEach(e => route(s, e, x0, y0 + dy, k, BG, 1, false));
    a.nodes.forEach(([x, y, w, h, t]) => { const c = t === 'd' ? HU : 'ra'.includes(t) ? BG : AG; s.addShape(S.ROUNDED_RECTANGLE, { rectRadius: .02, x: x0 + x * k, y: y0 + dy + y * k, w: w * k, h: h * k, fill: { color: c }, line: { color: t === 'd' ? HU : BG, width: 1.25 } }); });
    T(s, a.name, x0, y0 + .6, 1.9, .3, { fontSize: 12, bold: true, color: BG }); });
  T(s, 'December 2026', .7, 6.65, 4, .3, { fontSize: 14, color: BG }); }

{ const s = slide('Going live is four levels, not one switch', 'Live is not one state. At the first two levels a person still sees every case. At the last two, some cases go ahead unseen. The agent moves up one level at a time, and any new version or too many errors sends it back down. If an action cannot be undone and a mistake would hurt somebody, the top level is Assisted, however good the results are.');
  LV.forEach(([t, b, k], i) => { const x = .6 + i * 3.11, y = 3.1 - i * .5, W = 2.8; box(s, [{ text: t, options: { bold: true, fontSize: 18, breakLine: true } }, { text: b, options: { fontSize: 14 } }], x, y, W, 1.45, KIND[k][0], KIND[k][1]);
    if (i < 3) { seg(s, x + W, y + .4, x + W + .155, y + .4, false); s.addShape(S.LINE, { x: x + W + .155, y: y + .15, w: 0, h: .25, line: { color: MUT, width: 1.5 } }); seg(s, x + W + .155, y + .15, x + 3.11, y + .15); } });
  seg(s, 11.33, 3.05, 11.33, 5.0, false, HU); seg(s, 11.33, 5.0, 2, 5.0, false, HU); seg(s, 2, 5.0, 2, 4.55, true, HU); T(s, 'Too many errors, or anything new: back down', 4.1, 4.83, 5.1, .34, { fontSize: 14, bold: true, align: 'center', valign: 'middle', fill: { color: BG } });
  T(s, 'If an action cannot be undone, the top level is Assisted, however good the results are.', .6, 5.6, 12.1, .4, { fontSize: 18, bold: true }); 
  src(s, 'The levels are this playbook’s recommendation.'); }

{ const s = slide('Nine controls answer four questions', 'You need an answer to all four questions before any case goes ahead without a person. If you can only do three, take the written pass mark, the hard limits and a rollback you have tried.');
  [['Is it good enough?', 'Before launch', [1, 2, 3]], ['How much can go wrong?', 'At launch', [4, 5]], ['Would you notice?', 'While it runs', [6, 7]], ['Can you go back?', 'When something changes', [8, 9]]].forEach(([q, b, L], i) => { const x = .6 + i * 3.11, W = 2.8;
    if (i < 3) seg(s, x + W, 2.1, x + 3.11, 2.1);
    box(s, [{ text: q, options: { bold: true, fontSize: 17, breakLine: true } }, { text: b, options: { fontSize: 14 } }], x, 1.6, W, 1, AG, AG, { color: BG });
    L.forEach((n, j) => box(s, `${n}. ${A[n - 1].name}`, x, 2.9 + j * .8, W, .62, BG, GR, { fontSize: 15 })); });
  T(s, 'In the diagrams', .6, 6.08, 1.8, .34, { fontSize: 14, bold: true, valign: 'middle' });
  [['Your AI agent', 'm'], ['Ordinary code', 'p'], ['A person decides', 'd'], ['Rules and evidence', 'r']].forEach(([t, k], i) => { const x = 2.7 + i * 2.35; s.addShape(S.ROUNDED_RECTANGLE, { rectRadius: .04, x, y: 6.15, w: .3, h: .2, fill: { color: KIND[k][0] }, line: { color: KIND[k][1], width: 1.25 } }); T(s, t, x + .42, 6.08, 1.9, .34, { fontSize: 14, valign: 'middle' }); }); }

// ---------------------------------------------------------------- choose
section('Choose');
{ const s = slide('Start from what people say in the meeting', 'Each sentence in the left column hides a missing control. The right column is a question that brings it into the open without an argument.');
  table(s, [['What people say', 'Start with', 'What to ask'], ['“The results look good”', '1. Written pass mark', 'Good compared with what, and who wrote it down?'], ['“It scored 98% on the test set”', '2. Shadow run', 'How does it do on this month’s cases?'], ['“The error rate is under 1%”', '3. Case types', 'For which type is it worst?'], ['“Let’s switch it on on Monday”', '4. Small first release', 'For how many cases, and who picks them?'], ['“It would never do that”', '5. Hard limits', 'What stops it if it does?'], ['“Nobody has complained”', '6. Random sample', 'Who checked the cases that seemed fine?'], ['“It was just a bad week”', '7. Stop rule', 'How many errors would make us stop?'], ['“We can always go back”', '8. Rollback', 'When did we last try?'], ['“It’s only a newer model”', '9. Change control', 'Which cases used to work and now fail?']], .6, 1.4, 12.13, [4.1, 2.9, 5.13], { rowH: .51, fs: 16 }); }

// ---------------------------------------------------------------- the nine
section('The nine controls');
A.forEach(a => { const s = slide(a.title, a.notes);
  T(s, `${a.n} of 9  ·  ${a.where}`, .6, .16, 6, .26, { fontSize: 12, bold: true, color: AG });
  diagram(s, a, 1.35 + (3.35 - a.h * K) / 2);
  head(s, 'Use it when', .6, 4.95, 4); bullets(s, a.use, .6, 5.36, 4.05, 1.1, { fontSize: 14 });
  head(s, 'Be careful when', 4.75, 4.95, 4); bullets(s, a.avoid, 4.75, 5.36, 3.85, 1.1, { fontSize: 14 });
  T(s, a.stat, 8.75, 4.86, 4, .55, { fontSize: 28, bold: true, color: AG, valign: 'middle' }); T(s, a.statText, 8.75, 5.45, 3.98, .95, { fontSize: 14 });
  src(s, (a.short.startsWith('Calculated') ? '' : 'Source: ') + a.short); });

// ---------------------------------------------------------------- decide
section('Decide and run');
{ const s = slide('Every control has an owner and a usual way to fail', 'The first three tell you whether to start. The next two limit what a mistake can cost. The last four keep the agent honest once it runs. The entries are this playbook’s judgment, not measurements.');
  table(s, [['', 'When', 'Who owns it', 'What it stops', 'How it usually fails'], ...A.map(a => [`${a.n}. ${a.name}`, a.when, a.owner, a.stops, a.weak])], .6, 1.4, 12.13, [2.75, 2.2, 2.3, 2.48, 2.4], { rowH: .51, fs: 13 });
  src(s, 'Typical cases, judged by this playbook. Not measurements.'); }

{ const s = slide('Moving up needs proof, moving down needs only a reason', 'Hold is the answer people forget. A result that is not good enough to promote is not proof of a bad agent. It often means that you have too few cases. A new version goes back to Assisted even with good results, because the past results belong to the old version.');
  table(s, [['Decision', 'When', 'What happens next'], ['Promote', 'Enough random cases meet the limit, with no serious error', 'One level up, for this type only'], ['Hold', 'The evidence is not enough either way, or the type is at its top level', 'Collect the missing cases'], ['Roll back', 'A serious error, too many errors, or a new version', 'Down, the same day']], .6, 1.5, 12.13, [1.8, 6.73, 3.6], { rowH: .68, fs: 16 });
  head(s, 'Not a reason to move up', .6, 4.6, 6); bullets(s, ['The date: a deadline adds no checked cases', 'The backlog: start with an easier type instead', 'Silence: customers often do not report errors'], .6, 5.05, 5.8, 1.35);
  head(s, 'Goes down, even with good results', 6.9, 4.6, 6); bullets(s, ['A new model, prompt, tool or policy', 'Two missed weekly samples', 'Nobody left who can take over'], 6.9, 5.05, 5.8, 1.35); }

{ const s = slide('A small clean sample proves less than it seems', 'To show that the error rate is below 1 percent you need 299 random cases with no errors, or 473 with one. An agent with half the allowed errors passes the 299 case test only 22 percent of the time, so plan for more cases and allow a few errors. Fix the number first. An agent exactly at the limit passes one test at most 5 percent of the time, but 14 percent of the time if you look after every 100 cases, 20 times.');
  head(s, 'Random cases you need, by errors found', .6, 1.45, 7);
  table(s, [['Your limit', 'None', '1 error', '2 errors', '3 errors'], ['5%', '59', '93', '124', '153'], ['2%', '149', '236', '313', '386'], ['1%', '299', '473', '628', '773'], ['0.5%', '598', '947', '1,258', '1,549']], .6, 1.95, 7.3, [1.9, 1.3, 1.3, 1.4, 1.4], { rowH: .56, fs: 16, right: true });
  T(s, '2 errors in 300', 8.4, 1.5, 4.4, .7, { fontSize: 32, bold: true, color: AG }); T(s, 'is 0.7%, but the true error rate could still be about 2.1%', 8.4, 2.25, 4.3, .8, { color: MUT });
  head(s, 'Plan for a few errors', 8.4, 3.35, 4.3); T(s, 'An agent with half the allowed errors passes the 299-case test only 22% of the time', 8.4, 3.8, 4.3, .8, { color: MUT });
  head(s, 'Decide once', .6, 5.1, 7); T(s, 'An agent exactly at the limit passes one test at most 5% of the time. Look after every 100 cases, 20 times, and it gets through 14% of the time.', .6, 5.55, 7.3, .8, { color: MUT });
  src(s, 'Calculated by this playbook. 95% confidence, one-sided, exact binomial. Cases must be picked at random.'); }

{ const s = slide('The average said launch, and one type of six was ready', 'This is a real program in the repository, and it runs offline with Python. The shop and its cases are invented. Across all types there are 11 errors in 1,690 random cases, or 0.65 percent. Type by type, one moves up, two stay and three move down. Invoice copy was clean in 340 cases, but with the old version. Cancellation has a clean random sample and one serious error found elsewhere.');
  table(s, [['Case type', 'Errors', 'Limit', 'Decision', 'Reason'], ['Order status', '0 of 320', '1%', 'Promote', 'At most about 0.9%'], ['Address change', '2 of 300', '1%', 'Hold', 'It could still be 2.1%'], ['Invoice copy', '0 of 60', '1%', 'Roll back', 'New version, too few cases'], ['Small refund', '9 of 200', '2%', 'Roll back', 'At least 2.4%'], ['Cancellation', '0 of 160', '2%', 'Roll back', 'One serious error'], ['Large refund', '0 of 310', '1%', 'Hold', 'At its top level']].map((r, i) => i ? r.map((c, j) => j === 3 ? { text: c, options: { bold: true } } : c) : r), .6, 1.5, 8.1, [1.85, 1.2, .8, 1.35, 2.9], { rowH: .58, fs: 14 });
  T(s, '0.65%', 9.2, 1.5, 3.5, .7, { fontSize: 38, bold: true, color: AG }); T(s, 'errors overall: 11 in 1,690 random cases, comfortably under a 1% limit', 9.2, 2.25, 3.5, 1.05, { color: MUT });
  head(s, 'Try it', 9.2, 3.6, 3.5); T(s, 'It reads a log and answers promote, hold or roll back for each type', 9.2, 4.05, 3.5, .8, { color: MUT });
  T(s, 'python3 src/example/go_live.py', 9.2, 5.05, 3.6, .35, { fontSize: 12, bold: true, fontFace: 'Courier New' });
  src(s, 'Invented shop and cases, written to show how the decision works.'); }

{ const s = slide('Ten weeks, with three decisions along the way', 'The weeks assume about 20 cases of each type a day. With fewer, keep the case numbers and move the dates. Bring one page to each decision: the table of types, the worst five errors and the recommendation. The plan is a recommendation, not a tested method.');
  [['Weeks 1–2', 'Pass mark and tests', 'q'], ['Decision 1', 'Start shadow?', 'd'], ['Weeks 3–5', 'Shadow', 'q'], ['Decision 2', 'Start assisted?', 'd'], ['Weeks 6–8', 'Assisted', 'q'], ['Decision 3', 'Start tiered?', 'd'], ['Weeks 9–10', 'Tiered, 5% first', 'q']].forEach(([t, b, k], i) => { const x = .6 + i * 1.755, W = 1.6; if (i < 6) seg(s, x + W, 2.05, x + 1.755, 2.05); box(s, [{ text: t, options: { bold: true, fontSize: 14, breakLine: true } }, { text: b, options: { fontSize: 12 } }], x, 1.55, W, 1, KIND[k][0], KIND[k][1]); });
  table(s, [['Decision', 'The question', '“No” means'], ['1. Start shadow?', 'Is the pass mark signed, and is the agent unable to act?', 'Fix the test set or the access rights'], ['2. Start assisted?', 'Which types met their limit on live cases?', 'Those types stay in shadow'], ['3. Start tiered?', 'Are limits, sample, stop rule and rollback all working?', 'Stay at Assisted. It is already useful']], .6, 3.15, 12.13, [2.6, 5.4, 4.13], { rowH: .6, fs: 16 });
  src(s, 'This playbook’s recommendation. Ten weeks is a planning figure, not a promise.'); }

{ const s = slide('Three things to do this week', 'None of these needs a new tool. The third one is the most uncomfortable and the most useful: you find out whether anybody can still do the work.', 'Closing');
  [['Write one pass mark', 'Pick one type of case. Write its error limit, its number of cases and its serious errors'], ['Name one person', 'Say who can stop the agent today without a meeting, and who stands in'], ['Switch it off', 'Do it for ten minutes, in a quiet hour, and see who does the work']].forEach(([a, b], i) => { const x = .7 + i * 4.05; s.addShape(S.ROUNDED_RECTANGLE, { rectRadius: .06, x, y: 2.1, w: 3.75, h: 3.1, fill: { color: BG }, line: { color: BG, width: .5 } }); s.addText(String(i + 1), { shape: S.ROUNDED_RECTANGLE, rectRadius: .08, x: x + .3, y: 2.4, w: .55, h: .55, fill: { color: HU }, line: { color: HU, width: .5 }, fontSize: 16, bold: true, color: BG, align: 'center', valign: 'middle', margin: 0 }); T(s, a, x + .3, 3.2, 3.2, .4, { fontSize: 20, bold: true }); T(s, b, x + .3, 3.72, 3.15, 1.3, { fontSize: 16, color: MUT }); });
  T(s, 'Pseudocode, failure tables, checklist and all sources: Go-live-playbook.pdf', .7, 6.15, 11.9, .4, { fontSize: 16, color: BG }); }

{ const s = slide('Sources', 'None of these sources tested how to launch an AI agent. They come from medicine, software, trading and face analysis. They measure different things, so do not compare numbers across slides.');
  const D = 'https://doi.org/', L = [['Kaplan and Irvin, 2015 (goals declared first)', D + '10.1371/journal.pone.0132382'], ['Wong and others, 2021 (sepsis alert)', D + '10.1001/jamainternmed.2021.2626'], ['Buolamwini and Gebru, 2018 (groups)', 'https://proceedings.mlr.press/v81/buolamwini18a.html'], ['Kohavi and others, 2009 (tested ideas)', 'https://ai.stanford.edu/~ronnyk/ExPThinkWeek2009Public.pdf'], ['US SEC, 2013 (trading software)', 'https://www.sec.gov/news/press-release/2013-222'], ['Budzyń and others, 2025 (fading skills)', D + '10.1016/S2468-1253(25)00133-5'], ['Chen and others, 2023 (model versions)', 'https://arxiv.org/abs/2307.09009'], ['Beyer and others, 2016 (outages, PDF only)', 'https://sre.google/sre-book/introduction/']];
  L.forEach(([t, url], i) => T(s, [{ text: t, options: { bold: true, breakLine: true } }, { text: url.replace(/https:\/\/(www\.)?/, ''), options: { hyperlink: { url }, color: AG } }], .6 + Math.floor(i / 4) * 6.2, 1.5 + i % 4 * .95, 5.95, .6, { fontSize: 14 }));
  T(s, [{ text: 'The levels, controls, plan and top levels are this playbook’s recommendations, not findings from these sources.', options: { breakLine: true } }, { text: 'This is an independent project, not affiliated with, sponsored by or endorsed by any organization or project named in it.', options: { bold: true } }], .6, 5.85, 12.1, .7, { fontSize: 13, color: MUT }); }

// ---------------------------------------------------------------- write
async function workbook(chartXml) {
  const pts = (x, tag) => [...((x.match(new RegExp(`<c:${tag}>[\\s\\S]*?</c:${tag}>`)) || [''])[0]).matchAll(/<c:pt idx="\d+">\s*<c:v>([^<]*)<\/c:v>/g)].map(m => m[1]);
  const series = chartXml.match(/<c:ser>[\s\S]*?<\/c:ser>/g), cats = pts(series[0], 'cat'), vals = series.map(x => pts(x, 'val'));
  const str = (ref, t) => `<c r="${ref}" t="inlineStr"><is><t>${t}</t></is></c>`, col = i => String.fromCharCode(66 + i);
  const rows = [str('A1', 'Category') + series.map((x, i) => str(col(i) + 1, pts(x, 'tx')[0])).join(''), ...cats.map((c, r) => str('A' + (r + 2), c) + vals.map((v, i) => `<c r="${col(i)}${r + 2}"><v>${v[r]}</v></c>`).join(''))];
  const H = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>', M = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main', R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships', PR = 'http://schemas.openxmlformats.org/package/2006', CT = 'application/vnd.openxmlformats-officedocument.spreadsheetml', o = { createFolders: false }, w = new JSZip();
  w.file('[Content_Types].xml', `${H}<Types xmlns="${PR}/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="${CT}.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="${CT}.worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="${CT}.styles+xml"/></Types>`, o);
  w.file('_rels/.rels', `${H}<Relationships xmlns="${PR}/relationships"><Relationship Id="rId1" Type="${R}/officeDocument" Target="xl/workbook.xml"/></Relationships>`, o);
  w.file('xl/workbook.xml', `${H}<workbook xmlns="${M}" xmlns:r="${R}"><sheets><sheet name="Sheet1" sheetId="1" r:id="rId1"/></sheets></workbook>`, o);
  w.file('xl/_rels/workbook.xml.rels', `${H}<Relationships xmlns="${PR}/relationships"><Relationship Id="rId1" Type="${R}/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="${R}/styles" Target="styles.xml"/></Relationships>`, o);
  w.file('xl/styles.xml', `${H}<styleSheet xmlns="${M}"><fonts count="1"><font><sz val="11"/><name val="Arial"/></font></fonts><fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills><borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="1"><xf xfId="0"/></cellXfs></styleSheet>`, o);
  w.file('xl/worksheets/sheet1.xml', `${H}<worksheet xmlns="${M}"><sheetData>${rows.map((r, i) => `<row r="${i + 1}">${r}</row>`).join('')}</sheetData></worksheet>`, o);
  return w.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' });
}

(async () => {
  await p.writeFile({ fileName: OUT });
  const z = await JSZip.loadAsync(fs.readFileSync(OUT)); // pptxgenjs cannot write theme colors, so set them here
  for (const f of Object.keys(z.files).filter(f => /^ppt\/theme\/theme\d+\.xml$/.test(f))) {
    let x = await z.file(f).async('string'); const { name, ...cols } = THEME;
    x = x.replace(/<a:clrScheme[\s\S]*?<\/a:clrScheme>/, `<a:clrScheme name="${name}">` + ['dk1', 'lt1', 'dk2', 'lt2', 'accent1', 'accent2', 'accent3', 'accent4', 'accent5', 'accent6', 'hlink', 'folHlink'].map(k => `<a:${k}><a:srgbClr val="${cols[k]}"/></a:${k}>`).join('') + '</a:clrScheme>');
    z.file(f, x); }
  const dropFolders = zip => Object.keys(zip.files).filter(f => zip.files[f].dir).forEach(f => { delete zip.files[f]; });
  // pptxgenjs points bar and line charts at a third axis that it never declares
  for (const f of Object.keys(z.files).filter(f => /^ppt\/charts\/chart\d+\.xml$/.test(f))) {
    const x = await z.file(f).async('string'), known = new Set([...x.matchAll(/<c:(?:cat|val|ser|date)Ax>\s*<c:axId val="(\d+)"/g)].map(m => m[1]));
    // Keynote rejects the workbook pptxgenjs embeds and then draws no chart, so write a minimal one from the same data
    const rel = await z.file(f.replace('charts/', 'charts/_rels/') + '.rels').async('string');
    z.file('ppt/embeddings/' + rel.match(/embeddings\/([^"]+\.xlsx)/)[1], await workbook(x));
    z.file(f, x.replace(/<c:axId val="(\d+)"\/>/g, (m, id) => known.has(id) ? m : '')); }
  // pptxgenjs can give two shapes on a slide the same id
  for (const f of Object.keys(z.files).filter(f => /^ppt\/slides\/slide\d+\.xml$/.test(f))) {
    let n = 0; z.file(f, (await z.file(f).async('string')).replace(/(<p:cNvPr id=")\d+"/g, (m, a) => `${a}${++n}"`)); }
  dropFolders(z);
  fs.writeFileSync(OUT, await z.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' })); console.log('wrote', OUT);
})();
