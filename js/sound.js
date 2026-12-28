/* Sound is off until the visitor turns it on; nothing is downloaded before that.
   Each clip has its own soundtrack, timed to the picture, over a quiet room tone. */
const Sound = (() => {
  let ac, out, on = false, now = null, room = 0, want = null; const buf = {}, layer = {};
  const LEVEL = { ambient:[.16,.42,.38,.4,.36,.36,.34], wind:[.75,.07,0,0,0,0,0], siren:[.03,.045,0,0,0,0,0] };   // per room
  const load = n => buf[n] ||= fetch(`assets/snd/${n}.mp3`).then(r => r.ok ? r.arrayBuffer() : Promise.reject()).then(b => new Promise((y, n) => ac.decodeAudioData(b, y, n))).catch(() => { delete buf[n]; return null; });
  const mix = (s = 1.6) => { for (const k in layer) layer[k].gain.setTargetAtTime(LEVEL[k][room], ac.currentTime, s / 3); };
  function init() {
    ac = new (window.AudioContext || window.webkitAudioContext)(); out = ac.createGain(); out.gain.value = 0; const lim = ac.createDynamicsCompressor(); out.connect(lim).connect(ac.destination);
    for (const k in LEVEL) { const g = layer[k] = ac.createGain(); g.gain.value = 0; g.connect(out); load(k).then(b => { if (!b) return; const s = ac.createBufferSource(); s.buffer = b; s.loop = true; s.loopStart = .06; s.loopEnd = b.duration - .06; s.connect(g); s.start(0, .06); mix(); }); }
  }
  function stop(f = .25) { want = null; if (!now) return; const { s, g } = now; now = null; g.gain.setTargetAtTime(0, ac.currentTime, f / 3); s.stop(ac.currentTime + f * 2); }
  async function clip(k, video) {
    if (!on) return; stop(.1); const me = want = {}; const b = await load(k); if (!b || want !== me || !on || video.paused) return;
    const at = Math.max(0, video.currentTime), s = ac.createBufferSource(), g = ac.createGain(); s.buffer = b; s.connect(g).connect(out); g.gain.setValueAtTime(0, ac.currentTime); g.gain.linearRampToValueAtTime(1, ac.currentTime + .04); s.start(0, Math.min(at, b.duration - .01)); now = { s, g }; s.onended = () => { if (now?.s === s) now = null; };
  }
  function tick() { if (!on) return; const o = ac.createOscillator(), g = ac.createGain(), t = ac.currentTime; o.type = 'square'; o.frequency.setValueAtTime(1500, t); o.frequency.exponentialRampToValueAtTime(420, t + .03); g.gain.setValueAtTime(.05, t); g.gain.exponentialRampToValueAtTime(.0001, t + .05); o.connect(g).connect(out); o.start(t); o.stop(t + .06); }
  document.addEventListener('visibilitychange', () => { if (ac && on) document.hidden ? ac.suspend() : ac.resume(); });
  return {
    toggle() { if (!ac) init(); on = !on; if (on) { ac.resume(); load(room); } else stop(); out.gain.setTargetAtTime(on ? .85 : 0, ac.currentTime, .12); return on; },
    room(i) { room = i; if (ac) { mix(); if (on && i < 6) load(i); } }, clip, stop, tick, get state() { return { on, playing:!!now, loaded:Object.keys(buf) }; }
  };
})();
