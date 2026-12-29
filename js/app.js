{
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const C = window.BUNKER, calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const wait = ms => new Promise(r => setTimeout(r, ms));
const el = (t, props = {}, ...kids) => { const e = Object.assign(document.createElement(t), props); e.append(...kids); return e; };
const val = v => v ? el('span', { className:'ok', textContent:v }) : el('span', { className:'pend', textContent:'Pending' });

/* ---------- moving through the bunker */
const body = document.body, secs = $$('.room'), idx = id => secs.findIndex(s => s.id === id), plan = $('#plan');
const rail = $('#rail'); ROOMS.forEach(r => rail.append(el('a', { href:'#' + r.id, textContent:r.name })));
Stage.onplay = (k, v) => Sound.clip(k, v); Stage.onstop = () => Sound.stop();
Stage.onroom = i => { Sound.room(i); rail.querySelectorAll('a').forEach(a => a.hash === '#' + secs[i].id ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current')); history.replaceState(null, '', i ? '#' + secs[i].id : location.pathname); if (i !== 3) { Stage.focus = [0, 0]; Stage.fz = 0; } };
const to = async (i, how) => { if (i < 0 || i >= secs.length || Stage.busy) return false; Sound.tick(); return Stage.go(i, how); };
function go(id) { if (Tour.on) Tour.stop(); if (id === 'pass') { if (!Stage.busy && !$('#pass').open) openPass(); return; } if (id === 'plan') { if (!plan.open && !Stage.busy) plan.showModal(); return; } plan.close(); const i = idx(id); if (i === Stage.cur) scrollTo({ top:0, behavior:'smooth' }); else to(i); }
document.addEventListener('click', e => { const a = e.target.closest('a[href^="#"]'); if (!a) return; e.preventDefault(); go(a.getAttribute('href').slice(1)); });
$('#planX').onclick = () => plan.close(); plan.onclick = e => { if (e.target === plan) plan.close(); };
$('#enterBunker').onclick = () => to(1); $('#open').onclick = () => to(2);
$('#replay').onclick = () => { if (!Stage.busy) Stage.replay(1); };
secs.forEach((s, i) => { if (i < 2) return; const n = ROOMS[i], b = el('button', { className:n ? 'lever' : 'ghost', textContent:n ? 'Next room: ' + n.name : 'Back to the surface' }); b.onclick = () => to(n ? i + 1 : 0); s.querySelector('.wrap').append(el('div', { className:'onward' }, b)); });

/* Scrolling on at the edge of a room walks through the door. It has to be a fresh push, so momentum never throws you out. */
const free = () => !Stage.busy && !document.querySelector('dialog[open]') && !Tour.on, bottom = () => innerHeight + scrollY >= document.documentElement.scrollHeight - 3, top = () => scrollY <= 2;
const step = d => { if (d > 0 ? Stage.cur < secs.length - 1 : Stage.cur > 0) to(Stage.cur + d); };
let lastWheel = 0, armed = 0, sum = 0;
addEventListener('wheel', e => { const now = performance.now(), d = Math.sign(e.deltaY); if (now - lastWheel > 160) { armed = free() && now - Stage.landed > 500 ? (bottom() ? 1 : 0) | (top() ? 2 : 0) : 0; sum = 0; } lastWheel = now; if (!free() || e.ctrlKey) return; sum += e.deltaY * (e.deltaMode ? 30 : 1); if (d > 0 && armed & 1 && sum > 30 && bottom()) { armed = 0; step(1); } else if (d < 0 && armed & 2 && sum < -30 && top()) { armed = 0; step(-1); } }, { passive:true });
let ty = 0, ta = 0; addEventListener('touchstart', e => { ty = e.touches[0].clientY; ta = free() && e.touches.length === 1 && !e.target.closest('input,#tour') ? (bottom() ? 1 : 0) | (top() ? 2 : 0) : 0; }, { passive:true });
addEventListener('touchmove', e => { const d = ty - e.touches[0].clientY; if (d > 45 && ta & 1) { ta = 0; step(1); } else if (d < -70 && ta & 2) { ta = 0; step(-1); } }, { passive:true });
addEventListener('keydown', e => { if (!free() || e.repeat || e.target.closest?.('button,input,summary,a,[role=slider]')) return; if (['ArrowDown', 'PageDown', ' '].includes(e.key) && !e.shiftKey && bottom()) { e.preventDefault(); step(1); } if (['ArrowUp', 'PageUp'].includes(e.key) && top()) { e.preventDefault(); step(-1); } });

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
function tokenRow(a) {                                            // the reward asset's own address, never the $BUNKER contract
  const m = C.rewardMints[a.id], row = el('div', { className:'alloc mint' }, a.ticker + ' address'); if (!m) { row.append(val(null)); return row; }
  const b = el('button', { type:'button', textContent:'Copy' }); b.setAttribute('aria-label', `Copy ${a.ticker} address`);
  b.onclick = async () => { try { await navigator.clipboard.writeText(m); b.textContent = 'Copied'; } catch { b.textContent = 'Copy failed'; } setTimeout(() => b.textContent = 'Copy', 1800); };
  const link = el('a', { href:'https://explorer.solana.com/address/' + m, target:'_blank', rel:'noopener', textContent:m.slice(0, 5) + '…' + m.slice(-5), title:m });
  row.append(el('span', {}, link, b), el('small', { textContent:a.note + ' This is not the $BUNKER address.' })); return row;
}
ASSETS.forEach((a, i) => {
  const spin = el('div', { className:'spin', tabIndex:0, role:'slider', ariaLabel:`Rotate ${a.name}` }); spin.style.backgroundImage = `url(assets/${a.id}.webp?v=2)`;
  spin.setAttribute('aria-valuemin', 0); spin.setAttribute('aria-valuemax', 31);
  const card = el('article', { className:'card ' + a.id }, spin, el('h3', { textContent:a.name }), el('p', { textContent:a.line }), el('div', { className:'alloc' }, 'Reward token', el('span', { className:'ok', textContent:'$' + a.ticker })), el('div', { className:'alloc' }, 'Allocation', val(C.allocation[a.id])), tokenRow(a));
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
rows($('#manifest'), [['Distribution schedule', C.schedule], ['Metal reward format', C.format], ['Who qualifies', C.eligibility], ['Minimum holding', C.minimum]]);

/* ---------- concept lab: choosing a specimen moves the camera */
function spec(a, quiet) {
  $$('#specs button').forEach(b => { const on = b.dataset.id === a.id; b.setAttribute('aria-selected', on); b.tabIndex = on ? 0 : -1; });
  $('#spec').className = a.id; $('#spec').replaceChildren(el('p', { textContent:a.why }), el('p', { className:'risk' }, el('b', { textContent:'Risk: ' }), a.risk));
  if (!quiet) { Stage.focus = a.focus; Stage.fz = 1; Sound.tick(); }
}
ASSETS.forEach((a, i) => { const b = el('button', { type:'button', textContent:a.name, className:a.id }); b.setAttribute('role', 'tab'); b.dataset.id = a.id; b.onclick = () => spec(a); b.onkeydown = e => { const d = { ArrowRight:1, ArrowLeft:2 }[e.key]; if (d) { const n = (i + d) % 3; spec(ASSETS[n]); $$('#specs button')[n].focus(); } }; $('#specs').append(b); });
spec(ASSETS[0], true);

/* ---------- launch desk */
$('#ca').append(C.mint ? el('span', { textContent:C.mint }) : val(null)); $('#copy').disabled = !C.mint;
$('#explorer').href = C.mint ? `https://explorer.solana.com/address/${encodeURIComponent(C.mint)}` : 'https://explorer.solana.com/';
$('#caNote').textContent = C.mint ? (C.launch ? '' : 'The token is not live yet, so the Explorer may show nothing at this address. ') + 'Always compare the full address before you trade.' : 'No address has been published. The Explorer button opens the Solana Explorer home page until one is.';
/* bar at the top: contract address and X, both straight from config.js */
const short = m => innerWidth < 900 ? m.slice(0, 5) + '…' + m.slice(-5) : m;
$('#topCa').append(C.mint ? el('span', { className:'ok', textContent:short(C.mint), title:C.mint }) : val(null)); if (innerWidth < 600) $('#strip .lab').textContent = 'Contract';
const topCopy = $('#topCopy'); topCopy.hidden = !C.mint; topCopy.onclick = async () => { try { await navigator.clipboard.writeText(C.mint); topCopy.textContent = 'Copied'; setTimeout(() => topCopy.textContent = 'Copy', 1800); } catch { go('desk'); } };
const handle = /^(?:https?:\/\/(?:www\.)?(?:x|twitter)\.com\/|@)?(\w{1,15})\/?$/i.exec((C.x || '').trim())?.[1], glyph = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M18.2 2.3h3.4l-7.4 8.4 8.7 11.5h-6.8l-5.3-7-6.1 7H1.2l7.9-9L.8 2.3h7l4.8 6.4zm-1.2 17.9h1.9L6.9 4.2h-2z"/></svg>';
$('#topX').innerHTML = glyph; if (handle) { const a = el('a', { href:'https://x.com/' + handle, target:'_blank', rel:'noopener' }); a.innerHTML = glyph; a.append('@' + handle); a.setAttribute('aria-label', `$BUNKER on X, @${handle}`); $('#topX').replaceChildren(a); } else { $('#topX').setAttribute('aria-label', 'X account pending'); $('#topX').append(val(null)); }

$('#copy').onclick = async e => { try { await navigator.clipboard.writeText(C.mint); e.target.textContent = 'Copied'; } catch { getSelection().selectAllChildren($('#ca')); e.target.textContent = 'Press Ctrl+C'; } setTimeout(() => e.target.textContent = 'Copy address', 1800); };
rows($('#readout'), [['Ticker', '$BUNKER'], ['Network', 'Solana'], ['Total supply', C.supply], ['Decimals', C.decimals], ['Launch date', C.launch], ['Trading venue', C.venue]]);
const done = [['Reward concept: gold, silver and USDT', true], ['Contract address published', C.mint], ['Reward allocations confirmed', Object.values(C.allocation).every(Boolean)], ['Launch date confirmed', C.launch], ['Distribution schedule confirmed', C.schedule]];
done.forEach(([t, ok]) => $('#steps').append(el('li', { className:ok ? 'done' : '' }, el('i'), el('span', { textContent:t }), el('em', { textContent:ok ? 'Set' : 'Pending' }))));

/* how to buy: the button opens only when both the address and the venue link are set in config.js */
const buy = $('#buy'), canBuy = C.mint && /^https:\/\//.test(C.buy || ''); buy.textContent = canBuy ? 'Buy $BUNKER' : 'Buying opens at launch'; if (canBuy) { buy.href = C.buy; buy.target = '_blank'; buy.rel = 'noopener'; } else buy.setAttribute('aria-disabled', 'true');

/* ---------- records terminal */
const B58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz';
function b58len(s) { const by = [0]; for (const c of s) { let k = B58.indexOf(c); if (k < 0) return -1; for (let i = 0; i < by.length; i++) { k += by[i] * 58; by[i] = k & 255; k >>= 8; } while (k) { by.push(k & 255); k >>= 8; } } let z = 0; while (z < s.length && s[z] === '1') z++; return (by.length === 1 && !by[0] ? 0 : by.length) + z; }
let job = 0; const log = $('#log');
async function type(lines) { const me = ++job; log.textContent = ''; if (calm) { log.textContent = lines.join('\n'); return true; } for (const l of lines) { for (let i = 0; i < l.length; i += 3) { if (me !== job) return false; log.textContent += l.slice(i, i + 3); await wait(12); } if (me !== job) return false; log.textContent += '\n'; await wait(90); } return me === job; }
async function holdings(owner) { const r = await fetch('/api/holdings?owner=' + encodeURIComponent(owner)); if (!r.ok) throw 0; return (await r.json()).amount; }
$('#check').onsubmit = async e => {
  e.preventDefault(); const box = $('#wallet'), w = box.value.trim(); Sound.tick(); box.removeAttribute('aria-invalid');
  const bad = m => { box.setAttribute('aria-invalid', 'true'); return type(m); };
  if (!w) return bad(['Paste a public Solana address first.']);
  if (w.split(/[\s,]+/).length >= 8 || b58len(w) === 64 || /^\[[\d,\s]+\]?$/.test(w)) { box.value = ''; return bad(['STOP. That looks like a seed phrase or private key.', 'It was cleared from this page and not sent anywhere.', 'If you have typed it on another site, move your funds to a new wallet.']); }
  if (b58len(w) !== 32) return bad(['Not a valid Solana address.', 'Addresses are 32 to 44 characters long and never contain 0, O, I or l.']);
  const head = [`Address   ${w.slice(0, 6)}...${w.slice(-6)}`, 'Format    Valid Solana public key'];
  if (!C.mint || !C.launch) return type([...head, 'Holdings  Pending: the token has not launched', 'Rewards   Pending: no distributions exist yet', '', 'Nothing to claim. Ignore anyone who says otherwise.']);
  if (!await type([...head, 'Holdings  Reading the ledger...'])) return; const me = job;
  let h; try { h = (await holdings(w)).toLocaleString('en-US') + ' $BUNKER'; } catch { h = 'Could not reach the Solana network. Try again shortly.'; }
  if (me === job) type([...head, 'Holdings  ' + h, 'Rewards   Pending: reward records are not published yet']);
};

/* ---------- field manual */
FAQ.forEach(([q, a], i) => { const d = el('details', { open:i === 0 }, el('summary', { textContent:q }), el('p', { textContent:a })); $('#faq').append(d); });

/* ---------- guided tour: the same walk, with captions */
const tourBox = $('#tour'), bar = tourBox.querySelector('.bar i');
const Tour = { on:false, i:0, paused:false, run:0,
  async at(i) {
    if (Stage.busy) return; const me = ++this.run, r = ROOMS[i]; this.i = i; bar.style.transform = 'scaleX(0)';
    tourBox.querySelector('strong').textContent = r.name; tourBox.querySelector('p').textContent = r.tour; tourBox.querySelector('[data-t=prev]').disabled = !i; tourBox.querySelector('[data-t=next]').textContent = i === ROOMS.length - 1 ? 'Finish' : 'Next room';
    if (Stage.cur !== i + 1) await to(i + 1, i ? undefined : 'walk');
    if (me !== this.run || !this.on) return; let t = 0, last = performance.now();
    const tick = now => { if (me !== this.run || !this.on) return; if (!this.paused && !calm) t += Math.min(100, now - last); last = now; bar.style.transform = `scaleX(${Math.min(1, t / 6500)})`; t > 6500 ? this.next() : requestAnimationFrame(tick); }; requestAnimationFrame(tick);
  },
  start() { if (Stage.busy) return; this.on = true; this.paused = false; tourBox.querySelector('[data-t=pause]').textContent = 'Pause'; tourBox.hidden = false; body.classList.add('touring'); $('#tourBtn').textContent = 'Leave tour'; this.at(0); tourBox.querySelector('[data-t=next]').focus({ preventScroll:true }); },
  stop() { this.on = false; this.run++; tourBox.hidden = true; body.classList.remove('touring'); $('#tourBtn').textContent = 'Guided tour'; },
  next() { if (Stage.busy) Stage.skip(); else if (this.i === ROOMS.length - 1) this.stop(); else this.at(this.i + 1); }
};
$('#tourBtn').onclick = $('#tour1').onclick = () => Tour.on ? Tour.stop() : Tour.start();
tourBox.onclick = e => { const k = e.target.dataset?.t; if (k === 'prev') Tour.i && Tour.at(Tour.i - 1); if (k === 'next') Tour.next(); if (k === 'exit') Tour.stop(); if (k === 'pause') { Tour.paused = !Tour.paused; e.target.textContent = Tour.paused ? 'Resume' : 'Pause'; } };
addEventListener('keydown', e => { if (e.key === 'Escape' && Tour.on) Tour.stop(); });
history.scrollRestoration = 'manual'; const start = location.hash.slice(1); Stage.show(Math.max(0, idx(start))); if (start === 'plan') plan.showModal(); if (start === 'pass') openPass();

$('#snd').onclick = e => { const on = Sound.toggle(); e.target.textContent = on ? 'Sound on' : 'Sound off'; e.target.setAttribute('aria-pressed', on); };
}
const solid = () => document.documentElement.classList.toggle('scrolled', scrollY > 60); addEventListener('scroll', solid, { passive:true }); solid();
