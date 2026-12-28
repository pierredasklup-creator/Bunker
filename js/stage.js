/* The stage. Every room is a plain picture behind the page; every walk between two rooms is a short video
   that starts on the first picture and ends on the second. If a video cannot play, the pictures cross-fade. */
const Stage = (() => {
  const box = document.getElementById('stage'), root = document.body, secs = [...document.querySelectorAll('.room')], keys = secs.map(s => s.dataset.room);
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, touch = matchMedia('(hover:none)').matches, saver = navigator.connection?.saveData;
  const tall = () => innerWidth / innerHeight <= .75, wait = ms => new Promise(r => setTimeout(r, ms));
  const S = { cur:0, busy:false, landed:0, focus:[0,0], fz:0 };

  /* pictures */
  const bgs = keys.map(k => { const d = document.createElement('div'); d.className = 'bg'; d.style.backgroundImage = `url(data:image/webp;base64,${TINY[k]})`; d.style.backgroundPosition = 'center'; box.prepend(d); return d; });
  function pic(i) {
    const d = bgs[i]; if (!d) return Promise.resolve(); if (d.ready) return d.ready; const k = keys[i];
    const add = (src, cls) => new Promise(r => { const m = new Image(); m.alt = ''; m.className = cls; m.onload = () => { m.classList.add('in'); r(); }; m.onerror = () => { m.remove(); r(); }; m.src = src; d.append(m); });
    d.ready = add(`assets/${k}.webp?v=2`, 'base'); if (i && k !== 'reward') d.ready.then(() => add(`assets/${k}_a.webp?v=2`, 'al').then(() => { d.al = d.querySelector('.al'); if (d.al) d.al.style.opacity = .72; }));
    return d.ready;
  }

  /* clips: only the one for the next door is loaded ahead */
  const clips = {};
  function clip(k) {
    if (calm || !CUT[k] && CUT[k] !== 0) return null; const src = `assets/film/${k}${tall() ? 'm' : ''}.mp4`; if (clips[k]?.src0 === src) return clips[k]; clips[k]?.remove();
    const v = document.createElement('video'); v.muted = v.defaultMuted = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.preload = 'auto'; v.src0 = v.src = src; v.onerror = () => { v.dead = true; }; box.append(v); return clips[k] = v;
  }
  const drop = keep => { for (const k in clips) if (!keep.includes(+k)) { const v = clips[k]; delete clips[k]; v.removeAttribute('src'); v.load(); v.remove(); } };
  const once = (v, ev, ms) => new Promise(r => { const t = setTimeout(() => r(false), ms); v.addEventListener(ev, () => { clearTimeout(t); r(true); }, { once:true }); });
  let skip = null; S.skip = () => skip?.();
  async function play(k, from, under) {
    const v = clip(k); if (!v || v.dead) return false; let gone = false; const hint = setTimeout(() => root.classList.add('loading'), 500);
    const stop = () => { gone = true; }; skip = stop; let ok = false;
    try {
      if (v.networkState === 0) v.load();
      for (let i = 0; i < 90 && v.readyState < 1 && !gone && !v.dead; i++) await wait(40);
      if (gone || v.dead || v.readyState < 1) throw 0; if (Math.abs(v.currentTime - from) > .05) { const t = once(v, 'seeked', 5000); v.currentTime = from; await t; }
      const p = v.play(); await Promise.race([p, wait(3500).then(() => { throw 0; })]);
      for (let i = 0; i < 60 && !(v.readyState >= 2 && v.currentTime > from + .02) && !gone; i++) await wait(40);
      ok = v.readyState >= 2 && !gone;
    } catch { ok = false; }
    clearTimeout(hint); root.classList.remove('loading');
    if (ok) {
      v.classList.add('on'); root.classList.add('playing'); S.onplay?.(k, v); await wait(260); under();
      let at = v.currentTime, still = performance.now();
      while (!gone && !v.ended && v.currentTime < v.duration - .04) { await wait(50); if (v.currentTime !== at) { at = v.currentTime; still = performance.now(); } else if (performance.now() - still > 1800) break; }
      root.classList.remove('playing');
    }
    if (gone) S.onstop?.(); skip = null; return ok ? v : false;
  }
  const hideClip = async v => { if (!v) return; v.classList.remove('on'); await wait(260); v.pause(); };

  function show(i) {
    S.cur = i; pic(i); bgs.forEach((b, j) => b.classList.toggle('on', j === i)); secs.forEach((s, j) => { s.hidden = j !== i; }); scrollTo({ top:0, behavior:'instant' }); S.onroom?.(i);
    pic(i).then(() => { pic(i + 1); if (!saver) clip(i); });
  }
  S.show = show;
  S.go = async (i, how) => {
    if (S.busy || i === S.cur) return false; S.busy = true; S.focus = [0,0]; S.fz = 0; root.classList.add('flying'); const from = S.cur, next = i === from + 1; let v = false;
    pic(i); if (i) clip(i - 1); await wait(calm ? 0 : 380);
    const under = () => show(i);
    if (i > from || how) { if (next) v = await play(i - 1, 0, under); else v = await play(i - 1, CUT[i - 1], under); }      // further away: start at that room's own door
    if (S.cur !== i) { await Promise.race([pic(i), wait(2500)]); show(i); }
    await hideClip(v); drop([i]); clip(i); root.classList.remove('flying'); S.busy = false; S.landed = performance.now(); return true;
  };
  S.replay = async k => { if (S.busy) return; S.busy = true; root.classList.add('flying'); await wait(300); await hideClip(await play(k, 0, () => {})); drop([S.cur]); root.classList.remove('flying'); S.busy = false; S.landed = performance.now(); };
  document.getElementById('skipClip').onclick = () => S.skip();

  /* life in the picture: slow drift, pointer parallax, alarm pulse, dust. The page works the same without it. */
  const dc = document.getElementById('dust'), g = dc.getContext('2d'), motes = Array.from({ length:44 }, () => [Math.random(), Math.random(), .3 + Math.random(), Math.random() * 6]);
  const m = [0,0], pt = [0,0], f = [0,0,0]; let amp = 0, last = 0;
  if (!touch) addEventListener('pointermove', e => { pt[0] = e.clientX / innerWidth * 2 - 1; pt[1] = e.clientY / innerHeight * 2 - 1; }, { passive:true });
  const fx = () => { const w = Math.min(1, innerWidth / innerHeight / (16 / 9)); return (keys[S.cur] === 'airlock' && tall() ? .655 : .5) + (w < .999 ? (f[0] * f[2]) : 0); };
  function frame(now) {
    const dt = Math.min(80, now - last), e = 1 - Math.exp(-dt / 240), T = now / 1000; last = now; const hold = !S.busy; amp += ((hold ? 1 : 0) - amp) * (hold ? 1 - Math.exp(-dt / 900) : 1 - Math.exp(-dt / 110));
    for (const i of [0, 1]) { m[i] += (pt[i] - m[i]) * e; f[i] += (S.focus[i] - f[i]) * e; } f[2] += (S.fz - f[2]) * e;
    const w = Math.min(1, innerWidth / innerHeight / (16 / 9)), b = bgs[S.cur], base = b.querySelector('.base'), al = b.al, z = 1 + amp * (.03 + .015 * Math.sin(T * .2)) + f[2] * .3, lim = (z - 1) / (2 * z) * 100, cl = x => Math.max(-lim, Math.min(lim, x));
    b.style.transform = calm ? '' : `scale(${z.toFixed(4)}) translate(${cl(-f[0] * f[2] * (w > .99 ? 60 : 0) - m[0] * amp * 1.1).toFixed(3)}%,${cl(-m[1] * amp * .8).toFixed(3)}%)`;
    const op = w < .999 ? Math.max(0, Math.min(1, (fx() - w / 2) / (1 - w))) * 100 + '% 50%' : '50% 50%'; if (base && base.style.objectPosition !== op) { base.style.objectPosition = op; if (al) al.style.objectPosition = op; b.style.backgroundPosition = op; }
    if (al && !calm) al.style.opacity = (.72 + amp * .26 * Math.sin(T * 1.9)).toFixed(3);
    if (!calm) { const W = dc.width = Math.round(innerWidth / 1.5), H = dc.height = Math.round(innerHeight / 1.5); g.fillStyle = '#efe3bd'; for (const p of motes) { const x = ((p[0] + T * .006 * p[2] + m[0] * .01 * p[2]) % 1 + 1) % 1, y = ((p[1] - T * .008 * p[2]) % 1 + 1) % 1; g.globalAlpha = .1 + .22 * Math.abs(Math.sin(T * .5 + p[3])); g.beginPath(); g.arc(x * W, y * H, .5 + p[2] * .9, 0, 7); g.fill(); } }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
  return S;
})();
