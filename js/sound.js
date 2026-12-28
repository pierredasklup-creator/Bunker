/* All sound is synthesised, and off until the visitor turns it on. */
const Sound = (() => {
  let ac, out, on = false, buf;
  function init() {
    ac = new (window.AudioContext || window.webkitAudioContext)(); out = ac.createGain(); out.gain.value = 0; out.connect(ac.destination);
    buf = ac.createBuffer(1, ac.sampleRate * 3, ac.sampleRate); const d = buf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    const hum = (f, g) => { const o = ac.createOscillator(), a = ac.createGain(); o.frequency.value = f; a.gain.value = g; o.connect(a).connect(out); o.start(); };
    hum(49, .10); hum(98.4, .035); hum(147, .012);
    const n = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain(); n.buffer = buf; n.loop = true; f.type = 'lowpass'; f.frequency.value = 210; g.gain.value = .16; n.connect(f).connect(g).connect(out); n.start();
  }
  function noise(t, len, f0, f1, g0, q = 1, type = 'lowpass') {
    const n = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain(), s = ac.currentTime + t; n.buffer = buf; n.loop = true; f.type = type; f.Q.value = q;
    f.frequency.setValueAtTime(f0, s); f.frequency.exponentialRampToValueAtTime(f1, s + len); g.gain.setValueAtTime(.0001, s); g.gain.linearRampToValueAtTime(g0, s + Math.min(.02, len / 4)); g.gain.exponentialRampToValueAtTime(.0001, s + len);
    n.connect(f).connect(g).connect(out); n.start(s, Math.random()); n.stop(s + len + .05);
  }
  function clang(t, f, g0, len = 1.2) {
    for (const [m, a] of [[1,1],[2.76,.45],[5.4,.22],[8.9,.1]]) { const o = ac.createOscillator(), g = ac.createGain(), s = ac.currentTime + t; o.frequency.value = f * m; g.gain.setValueAtTime(g0 * a, s); g.gain.exponentialRampToValueAtTime(.0001, s + len / Math.sqrt(m)); o.connect(g).connect(out); o.start(s); o.stop(s + len); }
  }
  const go = f => (...a) => { if (on && ac) f(...a); };
  return {
    toggle() { if (!ac) init(); on = !on; ac.resume(); out.gain.linearRampToValueAtTime(on ? .8 : 0, ac.currentTime + .4); return on; },
    vault: go(() => { for (let i = 0; i < 9; i++) noise(.25 + i * .16, .05, 2600, 900, .16, 6, 'bandpass'); noise(1.1, .7, 500, 120, .5); clang(1.75, 92, .3); noise(1.9, .5, 3000, 300, .2, 1, 'bandpass'); noise(2.2, 3, 260, 70, .9, 3); clang(5, 58, .35, 2.4); noise(5, .5, 400, 60, .8); }),
    slam: go(() => { noise(0, .34, 900, 200, .3); clang(.32, 74, .42, 1.5); noise(.32, .4, 600, 50, 1); noise(.8, .6, 300, 90, .5, 3); }),
    tick: go(() => { noise(0, .05, 2400, 700, .18, 5, 'bandpass'); })
  };
})();
