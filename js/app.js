{
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const C = window.BUNKER, calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const wait = ms => new Promise(r => setTimeout(r, ms));
const el = (t, props = {}, ...kids) => { const e = Object.assign(document.createElement(t), props); e.append(...kids); return e; };
const val = v => v ? el('span', { className:'ok', textContent:v }) : el('span', { className:'pend', textContent:'Pending' });

/* ---------- floor slabs between rooms */
const SLAB = { vault:'Reward Vault', lab:'Concept Lab', desk:'Launch Desk', records:'Records Terminal', manual:'Field Manual', surface:'Surface hatch' };
for (const [id, name] of Object.entries(SLAB)) $('#' + id).prepend(el('div', { className:'slab', ariaHidden:'true' }, el('span', { textContent:name })));

/* ---------- room navigation through the blast doors */
const doors = $('#doors'); let moving = false;
async function go(id, name) {
  const t = document.getElementById(id); if (!t || moving) return;
  const jump = () => { scrollTo({ top: t.getBoundingClientRect().top + scrollY + (t.querySelector('.slab')?.offsetHeight || 0), behavior:'instant' }); history.replaceState(null, '', '#' + id); };
  if (calm) return jump();
  moving = true; doors.querySelector('b').textContent = name || ROOMS.find(r => r.id === id)?.name || (id === 'plan' ? 'Floor plan' : 'Surface');
  Sound.slam(); doors.className = 'shut'; await wait(520); document.body.classList.add('jolt'); jump(); await wait(520); document.body.classList.remove('jolt');
  doors.className = 'open'; await wait(700); doors.className = ''; moving = false;
}
document.addEventListener('click', e => { const a = e.target.closest('a[href^="#"]'); if (!a) return; e.preventDefault(); if (a.className === 'skip') { $('#plan').scrollIntoView(); $('#map button').focus(); return; } if (Tour.on) Tour.stop(); go(a.getAttribute('href').slice(1)); });
const rail = $('#rail'); ROOMS.forEach(r => rail.append(el('a', { href:'#' + r.id, textContent:r.name })));
const spy = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) rail.querySelectorAll('a').forEach(a => a.hash === '#' + e.target.id ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current')); }), { rootMargin:'-50% 0px -50% 0px' });
$$('main section').forEach(s => spy.observe(s));

/* ---------- vault film */
const hero = $('#airlock'), film = $('#film');
const state = s => { hero.dataset.state = s; }; state('closed');
/* the door starts right of centre; keep it framed on narrow screens as the camera moves in */
/* object-position % is relative to the overflow, so convert from a focus point in the frame */
const focusX = f => { const w = hero.clientWidth, h = hero.clientHeight, iw = h * 16 / 9; if (iw <= w) return 50; return Math.min(100, Math.max(0, (f * iw - w / 2) / (iw - w) * 100)); };
function frameFilm() { const t = film.currentTime, u = Math.min(1, Math.max(0, (t - 2.4) / 2.6)), e = u * u * (3 - 2 * u); film.style.objectPosition = `${focusX(.655 - .155 * e)}% 50%`; if (hero.dataset.state === 'playing') requestAnimationFrame(frameFilm); }
addEventListener('resize', () => frameFilm());
async function openVault() {
  if (hero.dataset.state === 'playing') return;
  film.pause(); film.currentTime = 0; state('ready'); Stage.live = 0; Stage.kick?.();
  if (calm) { film.currentTime = 99; state('open'); return; }
  await wait(420); state('playing'); frameFilm(); Sound.vault();
  try { await film.play(); } catch { state('closed'); Stage.live = 1; }
}
function finish() { if (hero.dataset.state !== 'playing') return; state('open'); Stage.live = 1; frameFilm(); }
film.addEventListener('ended', finish); film.addEventListener('error', () => { if (hero.dataset.state === 'playing') { state('closed'); Stage.live = 1; go('vault'); } });
$('#skipFilm').onclick = () => { film.pause(); film.currentTime = Math.max(0, (film.duration || 7.5) - .05); finish(); };
$('#open').onclick = $('#replay').onclick = openVault;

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
  const spin = el('div', { className:'spin', tabIndex:0, role:'slider', ariaLabel:`Rotate ${a.name}` }); spin.style.backgroundImage = `url(assets/${a.id}.webp)`;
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

/* ---------- guided tour */
const tourBox = $('#tour');
const Tour = { on:false, i:0, t:0, paused:false,
  async at(i) { if (moving) return; this.i = i; this.t = 0; const r = ROOMS[i]; tourBox.querySelector('strong').textContent = r.name; tourBox.querySelector('p').textContent = r.tour; tourBox.querySelector('[data-t=prev]').disabled = !i; tourBox.querySelector('[data-t=next]').textContent = i === ROOMS.length - 1 ? 'Finish' : 'Next room'; Stage.boost = 0; await go(r.id); if (!this.on) return; Stage.boost = 1; if (!i) openVault(); },
  start() { if (moving) return; this.on = true; this.paused = false; tourBox.querySelector('[data-t=pause]').textContent = 'Pause'; tourBox.hidden = false; document.body.classList.add('touring'); this.at(0); this.last = performance.now(); requestAnimationFrame(n => this.tick(n)); tourBox.querySelector('[data-t=next]').focus({ preventScroll:true }); },
  stop() { this.on = false; tourBox.hidden = true; document.body.classList.remove('touring'); Stage.boost = 0; },
  next() { if (moving) return; if (this.i === ROOMS.length - 1) { this.stop(); go('plan'); } else this.at(this.i + 1); },
  tick(n) { if (!this.on) return; const L = this.i ? 9000 : 12000; if (!this.paused && !moving && !calm) this.t += Math.min(100, n - this.last); this.last = n; tourBox.querySelector('.bar i').style.transform = `scaleX(${Math.min(1, this.t / L)})`; if (this.t > L) this.next(); requestAnimationFrame(x => this.tick(x)); }
};
$('#tourBtn').onclick = $('#tour2').onclick = () => Tour.on ? Tour.stop() : Tour.start();
tourBox.onclick = e => { const k = e.target.dataset?.t; if (k === 'prev') Tour.i && Tour.at(Tour.i - 1); if (k === 'next') Tour.next(); if (k === 'exit') Tour.stop(); if (k === 'pause') { Tour.paused = !Tour.paused; e.target.textContent = Tour.paused ? 'Resume' : 'Pause'; } };
addEventListener('keydown', e => { if (e.key === 'Escape' && Tour.on) Tour.stop(); });
/* scrolling by hand ends the tour rather than fighting it */
for (const ev of ['wheel', 'touchmove']) addEventListener(ev, () => { if (Tour.on && !moving) Tour.stop(); }, { passive:true });

$('#snd').onclick = e => { const on = Sound.toggle(); e.target.textContent = on ? 'Sound on' : 'Sound off'; e.target.setAttribute('aria-pressed', on); };
}
