{
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const C = window.BUNKER, calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const wait = ms => new Promise(r => setTimeout(r, ms));
const el = (t, props = {}, ...kids) => { const e = Object.assign(document.createElement(t), props); e.append(...kids); return e; };
const val = v => v ? el('span', { className:'ok', textContent:v }) : el('span', { className:'pend', textContent:'Pending' });

/* ---------- moving through the bunker */
const body = document.body, secs = $$('.room'), idx = id => secs.findIndex(s => s.id === id);
let trip = 0;                                                     // any new trip, or a hand on the scroll, cancels the last
const cancel = () => { trip++; Stage.auto = false; };
for (const ev of ['wheel', 'touchstart', 'keydown']) addEventListener(ev, e => { if (ev === 'keydown' && !['ArrowDown','ArrowUp','PageDown','PageUp','Home','End',' '].includes(e.key) || e.target.closest?.('button,input,summary,#tour')) return; if (Stage.auto) cancel(); if (Tour.on && !Tour.busy) Tour.stop(); }, { passive:true });
function glide(to, ms) {                                          // drive the scroll like a dolly
  const me = ++trip, from = scrollY, t0 = performance.now(); if (calm) { Stage.jump(to); return Promise.resolve(true); }
  Stage.auto = true; Stage.y = from;
  return new Promise(done => { const step = now => { if (me !== trip) return done(false); const x = Math.min(1, (now - t0) / ms), e = x < .5 ? 2 * x * x : 1 - (2 - 2 * x) ** 2 / 2, k = .35 * e + .65 * (x * x * (3 - 2 * x)); scrollTo({ top:from + (to - from) * k, behavior:'instant' }); if (x < 1) requestAnimationFrame(step); else { Stage.auto = false; done(true); } }; requestAnimationFrame(step); });
}
const rest = i => i ? Math.max(Stage.start(i) + innerHeight * .45, secs[i].offsetTop - innerHeight * .1) : 0;
async function film(i, a, b, ms) {                                // play a walk in place, without scrolling
  if (!await Stage.ready(i)) return false; const t0 = performance.now(); Stage.film = { i, p:a };
  await new Promise(done => { const s = now => { const x = Math.min(1, (now - t0) / ms); if (Stage.film) Stage.film.p = a + (b - a) * x; x < 1 && Stage.film ? requestAnimationFrame(s) : done(); }; requestAnimationFrame(s); }); return true;
}
async function dim(to, ms) { const a = Stage.dim, t0 = performance.now(); await new Promise(d => { const s = n => { const x = Math.min(1, (n - t0) / ms); Stage.dim = a + (to - a) * x; Stage.kick?.(); x < 1 ? requestAnimationFrame(s) : d(); }; requestAnimationFrame(s); }); }
let flying = false;
async function go(id, plain) {
  if (flying) return; const plan = id === 'plan', i = idx(plan ? 'airlock' : id); if (i < 0) return; cancel();
  const y = plan ? $('#plan .plate').getBoundingClientRect().top + scrollY - 76 : rest(i);
  history.replaceState(null, '', '#' + id); if (calm || !Stage.kick) return Stage.jump(y);
  flying = true; body.classList.add('flying'); Sound.slam(); const door = i ? i - 1 : -1; if (door >= 0) Stage.ready(door, 100);
  await dim(0, 320); Stage.jump(y); 
  if (door >= 0 && !plain) { const c = TRAVEL[door].cut || 0, ok = await Stage.ready(door); if (ok) { Stage.film = { i:door, p:c }; await wait(60); dim(1, 350); Sound.tick(); await film(door, c, 1, door === 1 ? 6500 : 2300); } }
  Stage.film = null; dim(1, 300); body.classList.remove('flying'); flying = false;
}
document.addEventListener('click', e => { const a = e.target.closest('a[href^="#"]'); if (!a) return; e.preventDefault(); if (Tour.on) Tour.stop(); go(a.getAttribute('href').slice(1)); if (a.className === 'skip') $('#map button').focus({ preventScroll:true }); });
const rail = $('#rail'); ROOMS.forEach(r => rail.append(el('a', { href:'#' + r.id, textContent:r.name })));

/* content breathes in and out as you arrive and leave */
const fades = secs.map(s => [s, [...s.querySelectorAll('.wrap,.cta,.shade')]]); let cur = -1;
Stage.onframe = at => {
  const h = innerHeight, now = at.room ?? (at.p > .5 ? at.travel + 1 : at.travel); if (now !== cur) { cur = now; rail.querySelectorAll('a').forEach(a => a.hash === '#' + secs[cur].id ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current')); }
  if (calm) return; for (const [s, ks] of fades) { const r = s.getBoundingClientRect(); if (r.top > h * 1.2 || r.bottom < -h * .2) continue; const o = Math.min(1, Math.max(0, (h * .9 - r.top) / (h * .35)), Math.max(0, (r.bottom - h * .42) / (h * .3))); for (const k of ks) k.style.opacity = o.toFixed(3); }
};
$('#enterBunker').onclick = () => { Sound.slam(); glide(Stage.start(1) + 4, 8000); };
$('#open').onclick = async () => { Stage.jump(Stage.end(1) - 2); Sound.vault(); if (await glide(Stage.start(2) + 4, 7500)) glide(rest(2), 1600); };
$('#replay').onclick = async () => { if (flying || calm) return; flying = true; body.classList.add('flying'); await dim(0, 300); if (await Stage.ready(1)) { Stage.film = { i:1, p:0 }; await wait(80); dim(1, 400); Sound.vault(); await film(1, 0, 1, 7500); } Stage.film = null; dim(1, 200); body.classList.remove('flying'); flying = false; };

/* ---------- floor plan */
const map = $('#map'), info = $('#info'); let picked = null;
function pick(r) {
  if (picked !== r) Sound.tick(); picked = r;
  map.style.setProperty('--clip', `inset(${r.y}% ${100 - r.x - r.w}% ${100 - r.y - r.h}% ${r.x}%)`);
  map.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.id === r.id));
  info.querySelector('h3').textContent = r.name; info.querySelector('p').textContent = r.info; $('#enter').textContent = 'Enter ' + r.name;
}
ROOMS.forEach(r => { const b = el('button', { type:'button' }, el('span', { textContent:r.name })); b.dataset.id = r.id; b.style.cssText = `left:${r.x}%;top:${r.y}%;width:${r.w}%;height:${r.h}%`; b.onclick = () => picked === r && b.dataset.seen ? go(r.id) : (pick(r), b.dataset.seen = 1); b.onpointerenter = e => { if (e.pointerType === 'mouse') { pick(r); b.dataset.seen = 1; } }; map.append(b); });
pick(ROOMS[1]); $('#enter').onclick = () => go(picked.id);

/* ---------- reward basket: rendered turntables, 32 angles in an 8x4 sheet */
ASSETS.forEach((a, i) => {
  const spin = el('div', { className:'spin', tabIndex:0, role:'slider', ariaLabel:`Rotate ${a.name}` }); spin.style.backgroundImage = `url(assets/${a.id}.webp?v=2)`;
  spin.setAttribute('aria-valuemin', 0); spin.setAttribute('aria-valuemax', 31);
  const card = el('article', { className:'card ' + a.id }, spin, el('h3', { textContent:a.name }), el('p', { textContent:a.line }), el('div', { className:'alloc' }, 'Allocation', val(C.allocation[a.id])));
  $('#cards').append(card);
  let f = i * 3 + 3, v = .05, drag = null, seen = false;
  const draw = () => { const k = ((Math.round(f) % 32) + 32) % 32; spin.style.backgroundPosition = `${(k % 8) / 7 * 100}% ${(k >> 3) / 3 * 100}%`; spin.setAttribute('aria-valuenow', k); }; draw();
  let run = false;
  const tick = () => { if (!seen) { run = false; return; } if (!drag) { v += ((calm ? 0 : .06) - v) * .04; f += v; draw(); } requestAnimationFrame(tick); };
  const io = new IntersectionObserver(e => { seen = e[0].isIntersecting; if (seen && !run) { run = true; requestAnimationFrame(tick); } }); io.observe(card);
  spin.onpointerdown = e => { drag = { x:e.clientX, f }; v = 0; spin.setPointerCapture(e.pointerId); Sound.tick(); };
  spin.onpointermove = e => { if (!drag) return; const n = drag.f + (e.clientX - drag.x) / 9; v = Math.max(-1.2, Math.min(1.2, n - f)); f = n; draw(); };
  spin.onpointerup = spin.onpointercancel = () => { drag = null; };
  spin.onkeydown = e => { const d = { ArrowRight:1, ArrowLeft:-1 }[e.key]; if (d) { e.preventDefault(); f = Math.round(f) + d; v = 0; draw(); } };
});
const rows = (box, list) => list.forEach(([k, v]) => box.append(el('div', {}, el('dt', { textContent:k }), el('dd', {}, typeof v === 'object' && v ? v : val(v)))));
rows($('#manifest'), [['Distribution schedule', C.schedule], ['Metal reward format', C.format], ['Who qualifies', C.eligibility]]);

/* ---------- concept lab: choosing a specimen moves the camera */
function spec(a, quiet) {
  $$('#specs button').forEach(b => { const on = b.dataset.id === a.id; b.setAttribute('aria-selected', on); b.tabIndex = on ? 0 : -1; });
  $('#spec').className = a.id; $('#spec').replaceChildren(el('p', { textContent:a.why }), el('p', { className:'risk' }, el('b', { textContent:'Risk: ' }), a.risk));
  if (!quiet) { Stage.focus = a.focus; Stage.fz = a.id === 'usdt' ? .6 : .55; Stage.kick?.(); Sound.tick(); }
}
ASSETS.forEach((a, i) => { const b = el('button', { type:'button', textContent:a.name, className:a.id }); b.setAttribute('role', 'tab'); b.dataset.id = a.id; b.onclick = () => spec(a); b.onkeydown = e => { const d = { ArrowRight:1, ArrowLeft:2 }[e.key]; if (d) { const n = (i + d) % 3; spec(ASSETS[n]); $$('#specs button')[n].focus(); } }; $('#specs').append(b); });
spec(ASSETS[0], true);

/* ---------- launch desk */
$('#ca').append(C.mint ? el('span', { textContent:C.mint }) : val(null)); $('#copy').disabled = !C.mint;
$('#explorer').href = C.mint ? `https://explorer.solana.com/address/${encodeURIComponent(C.mint)}` : 'https://explorer.solana.com/';
$('#caNote').textContent = C.mint ? 'Always compare the full address before you trade.' : 'No address has been published. The Explorer button opens the Solana Explorer home page until one is.';
$('#copy').onclick = async e => { try { await navigator.clipboard.writeText(C.mint); e.target.textContent = 'Copied'; } catch { getSelection().selectAllChildren($('#ca')); e.target.textContent = 'Press Ctrl+C'; } setTimeout(() => e.target.textContent = 'Copy address', 1800); };
rows($('#readout'), [['Ticker', '$BUNKER'], ['Network', 'Solana'], ['Total supply', C.supply], ['Decimals', C.decimals], ['Launch date', C.launch], ['Trading venue', C.venue]]);
const done = [['Reward concept: gold, silver and USDT', true], ['Contract address published', C.mint], ['Reward allocations confirmed', Object.values(C.allocation).every(Boolean)], ['Launch date confirmed', C.launch], ['Distribution schedule confirmed', C.schedule]];
done.forEach(([t, ok]) => $('#steps').append(el('li', { className:ok ? 'done' : '' }, el('i'), el('span', { textContent:t }), el('em', { textContent:ok ? 'Set' : 'Pending' }))));

/* ---------- records terminal */
const B58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz';
function b58len(s) { const by = [0]; for (const c of s) { let k = B58.indexOf(c); if (k < 0) return -1; for (let i = 0; i < by.length; i++) { k += by[i] * 58; by[i] = k & 255; k >>= 8; } while (k) { by.push(k & 255); k >>= 8; } } let z = 0; while (z < s.length && s[z] === '1') z++; return (by.length === 1 && !by[0] ? 0 : by.length) + z; }
let job = 0; const log = $('#log');
async function type(lines) { const me = ++job; log.textContent = ''; if (calm) { log.textContent = lines.join('\n'); return true; } for (const l of lines) { for (let i = 0; i < l.length; i += 3) { if (me !== job) return false; log.textContent += l.slice(i, i + 3); await wait(12); } log.textContent += '\n'; await wait(90); } return me === job; }
async function holdings(owner) { const r = await fetch('/api/holdings?owner=' + encodeURIComponent(owner)); if (!r.ok) throw 0; return (await r.json()).amount; }
$('#check').onsubmit = async e => {
  e.preventDefault(); const box = $('#wallet'), w = box.value.trim(); Sound.tick(); box.removeAttribute('aria-invalid');
  const bad = m => { box.setAttribute('aria-invalid', 'true'); return type(m); };
  if (!w) return bad(['Paste a public Solana address first.']);
  if (w.split(/[\s,]+/).length >= 8 || b58len(w) === 64 || /^\[[\d,\s]+\]?$/.test(w)) { box.value = ''; return bad(['STOP. That looks like a seed phrase or private key.', 'It was cleared from this page and not sent anywhere.', 'If you have typed it on another site, move your funds to a new wallet.']); }
  if (b58len(w) !== 32) return bad(['Not a valid Solana address.', 'Addresses are 32 to 44 characters long and never contain 0, O, I or l.']);
  const head = [`Address   ${w.slice(0, 6)}...${w.slice(-6)}`, 'Format    Valid Solana public key'];
  if (!C.mint) return type([...head, 'Holdings  Pending: the token has not launched', 'Rewards   Pending: no distributions exist yet', '', 'Nothing to claim. Ignore anyone who says otherwise.']);
  if (!await type([...head, 'Holdings  Reading the ledger...'])) return; const me = job;
  let h; try { h = (await holdings(w)).toLocaleString('en-US') + ' $BUNKER'; } catch { h = 'Could not reach the Solana network. Try again shortly.'; }
  if (me === job) type([...head, 'Holdings  ' + h, 'Rewards   Pending: reward records are not published yet']);
};

/* ---------- field manual */
FAQ.forEach(([q, a], i) => { const d = el('details', { open:i === 0 }, el('summary', { textContent:q }), el('p', { textContent:a })); $('#faq').append(d); });

/* ---------- guided tour: the same walk, with someone else holding the camera */
const tourBox = $('#tour'), bar = tourBox.querySelector('.bar i');
const Tour = { on:false, i:0, paused:false, run:0, busy:false,
  async at(i, first) {
    const me = ++this.run, r = ROOMS[i], n = i + 1; this.i = i; this.busy = true; bar.style.transform = 'scaleX(0)'; Stage.boost = 0;
    tourBox.querySelector('strong').textContent = r.name; tourBox.querySelector('p').textContent = r.tour; tourBox.querySelector('[data-t=prev]').disabled = !i; tourBox.querySelector('[data-t=next]').textContent = i === ROOMS.length - 1 ? 'Finish' : 'Next room';
    const here = first || Stage.at?.room === i || (Stage.at?.travel ?? -1) === i;
    if (here) { if (first) Stage.jump(0); else if (Stage.at.travel == null) Stage.jump(Stage.end(i)); if (i === 1) Sound.vault(); else Sound.slam(); await glide(Stage.start(n) + innerHeight * .4, i === 0 ? 8000 : i === 1 ? 7500 : 5500); }
    else { cancel(); await dim(0, 300); Stage.jump(Stage.start(n) + innerHeight * .4); await dim(1, 400); }
    if (me !== this.run || !this.on) return; this.busy = false; Stage.boost = 1; let t = 0, last = performance.now();
    const tick = now => { if (me !== this.run || !this.on) return; if (!this.paused && !calm) t += Math.min(100, now - last); last = now; bar.style.transform = `scaleX(${Math.min(1, t / 7500)})`; t > 7500 ? this.next() : requestAnimationFrame(tick); }; requestAnimationFrame(tick);
  },
  start() { if (flying) return; this.on = true; this.paused = false; tourBox.querySelector('[data-t=pause]').textContent = 'Pause'; tourBox.hidden = false; body.classList.add('touring'); $('#tourBtn').textContent = 'Leave tour'; this.at(0, true); tourBox.querySelector('[data-t=next]').focus({ preventScroll:true }); },
  stop() { this.on = false; this.run++; this.busy = false; cancel(); Stage.dim = 1; tourBox.hidden = true; body.classList.remove('touring'); $('#tourBtn').textContent = 'Guided tour'; Stage.boost = 0; },
  next() { if (this.i === ROOMS.length - 1) this.stop(); else this.at(this.i + 1); }
};
$('#tourBtn').onclick = $('#tour1').onclick = () => Tour.on ? Tour.stop() : Tour.start();
tourBox.onclick = e => { const k = e.target.dataset?.t; if (k === 'prev') Tour.i && Tour.at(Tour.i - 1); if (k === 'next') Tour.next(); if (k === 'exit') Tour.stop(); if (k === 'pause') { Tour.paused = !Tour.paused; e.target.textContent = Tour.paused ? 'Resume' : 'Pause'; } };
addEventListener('keydown', e => { if (e.key === 'Escape' && Tour.on) Tour.stop(); });
if (location.hash.length > 1 && document.getElementById(location.hash.slice(1))) { history.scrollRestoration = 'manual'; addEventListener('load', () => go(location.hash.slice(1), true)); }

$('#snd').onclick = e => { const on = Sound.toggle(); e.target.textContent = on ? 'Sound on' : 'Sound off'; e.target.setAttribute('aria-pressed', on); };
}
