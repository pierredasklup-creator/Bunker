/* The stage: one camera, from the wasteland to the last room.
   Standing in a room  -> a path-traced still + depth map, relit and re-projected live.
   Walking between two -> rendered frames scrubbed by the scroll position.
   Both share a camera pose where they meet, so the hand-over is invisible. */
const Stage = (() => {
  const cv = document.getElementById('stage'), calm = matchMedia('(prefers-reduced-motion: reduce)').matches, touch = matchMedia('(hover:none)').matches;
  const secs = [...document.querySelectorAll('.room')], gaps = [...document.querySelectorAll('.travel')];
  const FX = { airlock:.655 }, FOG = { surface:.7, airlock:.5, reward:.3, lab:.5, desk:.4, records:.45, manual:.4 };
  const S = { boost:0, focus:[0,.04], fz:.26, y:scrollY, film:null, dim:1 };
  const gl = cv.getContext('webgl', { alpha:false, antialias:false, powerPreference:'high-performance' });
  document.documentElement.classList.toggle('calm', calm || !gl);

  /* ----- scroll geometry */
  let map = [], vh = innerHeight;
  function measure() {
    vh = innerHeight; const top = e => e.getBoundingClientRect().top + scrollY;
    map = gaps.map(g => { const t = top(g), h = g.offsetHeight; return [t - vh * .5, Math.max(t - vh * .5 + 1, t + h - vh * .8)]; });
  }
  S.start = i => i ? map[i - 1][1] : 0;              // first scroll position of room i
  S.end = i => map[i] ? map[i][0] : document.documentElement.scrollHeight - vh;
  S.where = y => { for (let i = 0; i < map.length; i++) { if (y < map[i][0]) return { room:i }; if (y <= map[i][1]) return { travel:i, p:(y - map[i][0]) / (map[i][1] - map[i][0]) }; } return { room:map.length }; };
  S.jump = y => { scrollTo({ top:y, behavior:'instant' }); S.y = y; };
  S.measure = measure;
  if (!gl) { document.documentElement.classList.add('nogl'); secs.forEach(s => s.style.backgroundImage = `url(assets/${s.dataset.room}.webp?v=2)`); measure(); addEventListener('resize', measure); S.ready = async () => false; return S; }

  /* ----- shader */
  const VS = 'attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0,1);}';
  const FS = `precision highp float;varying vec2 v;
uniform sampler2D A,B,D;uniform vec2 R,M,F,G;uniform float T,Z,FX,FG,LV,SQ,MX,OP,SF,DM;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){return n(p)*.55+n(p*2.1+7.)*.28+n(p*4.3+3.)*.17;}
float dust(vec2 u,float s,float k){vec2 g=u*s+vec2(T*.05*k,-T*.035*k*mix(1.,-7.,SF));vec2 i=floor(g),f=fract(g)-.5;float r=h(i+k*17.);vec2 o=vec2(h(i+1.3),h(i+8.7))-.5;float d=length(f-o*.7);return smoothstep(.045+.05*r,.0,d)*step(.74,r)*(.55+.45*sin(T*.7+r*40.));}
void main(){
  float ar=R.x/R.y,ia=16./9.;vec2 u=v-.5;
  if(ar>ia)u.y*=ia/ar;else u.x*=ar/ia;
  float room=(1.-min(ar/ia,1.))*.5;u.x+=clamp(FX-.5,-room,room);
  vec2 s=u*(1.-.045*LV),q=s,off=M*vec2(.018,.012)*LV;float d=.4;vec3 c;
  vec2 m=v-(M*.5+.5);m.x*=ar;float torch=exp(-dot(m,m)*5.)*LV;
  if(SQ>.5){vec2 t=vec2(s.x+.5,.5-s.y);c=pow(mix(texture2D(A,t).rgb,texture2D(B,t).rgb,MX),vec3(2.2));}
  else{
    for(int i=0;i<5;i++){d=texture2D(D,q+.5).r;float k=1./(1.+Z*(.6+d*.45));q=F+(s-G)*k-off*(d-.45);}
    q=clamp(q,-.499,.499);vec2 t=q+.5;d=texture2D(D,t).r;
    vec3 a=pow(texture2D(A,t).rgb,vec3(2.2)),b=pow(texture2D(B,t).rgb,vec3(2.2));
    float fl=1.-.16*LV*step(.965,n(vec2(T*7.,9.)))*step(.5,n(vec2(T*31.,2.)));
    float al=.3+.6*pow(max(0.,sin(T*1.9+t.x*1.6)),2.);
    c=a*fl+b*mix(.5,al,LV);
    c*=1.+.5*torch*(.4+.6*d);
  }
  float f=fbm(vec2(q.x*3.*ia,q.y*3.)*(1.3-d*.6)+vec2(T*.03,T*.012));f*=f;
  vec3 fc=mix(vec3(.035,.045,.03),vec3(.12,.09,.045),SF);
  c+=fc*f*FG*(1.15-mix(.4,d,LV))*2.+fc*torch*f*1.2;
  vec2 w=vec2(v.x*ar,v.y)+M*.02;
  float du=dust(w+M*.02,9.,1.)+dust(w+M*.05,5.,2.)*.8+dust(w,15.,3.)*.6;c+=du*vec3(.36,.33,.24)*(.22+torch+SF*.45);
  float vg=smoothstep(1.25,.35,length((v-.5)*vec2(1.25,1.1)));c*=.6+.45*vg;
  c=pow(c*DM,vec3(1./2.2));c+=(h(gl_FragCoord.xy+fract(T)*91.)-.5)*.026;
  gl_FragColor=vec4(c,OP);}`;
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(o)); return o; };
  const P = gl.createProgram(); gl.attachShader(P, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(P, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(P); gl.useProgram(P);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1,3,-1,-1,3]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(P, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  const U = {}; for (const k of ['A','B','D','R','M','F','G','T','Z','FX','FG','LV','SQ','MX','OP','SF','DM']) U[k] = gl.getUniformLocation(P, k);
  gl.uniform1i(U.A, 0); gl.uniform1i(U.B, 1); gl.uniform1i(U.D, 2); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.enable(gl.BLEND);
  function tex(img, flip) {
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, !!flip);
    if (img) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img); else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, 1, 1, 0, gl.RGB, gl.UNSIGNED_BYTE, new Uint8Array(3));
    for (const [a, b] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, a, b);
    return t;
  }
  const bind = (...ts) => ts.forEach((t, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); });
  const black = tex(null);

  /* ----- room stills */
  const load = src => new Promise(r => { const i = new Image(); i.onload = () => { gl.activeTexture(gl.TEXTURE3); r(tex(i, true)); }; i.onerror = () => r(black); i.src = src; });
  const rooms = {};
  function need(i) {
    const k = secs[i]?.dataset.room; if (!k) return; if (rooms[k]) return rooms[k];
    const o = rooms[k] = { k, a:null, born:0 }, al = k !== 'reward' && k !== 'surface';
    Promise.all([load(`assets/${k}.webp?v=2`), load(`assets/${k}_d.webp?v=2`), al ? load(`assets/${k}_a.webp?v=2`) : black]).then(([a, d, b]) => { Object.assign(o, { a, d, b, born:calm ? -1e4 : performance.now() }); kick(); });
    return o;
  }

  /* ----- walking frames: fetched coarse-to-fine, decoded in a small window around the playhead */
  const lite = innerWidth < 700 || navigator.connection?.saveData, reel = TRAVEL.map(t => ({ blob:[], bmp:new Map(), busy:new Set(), order:null, got:0 }));
  let inflight = 0; const wanted = [];
  function want(i, front) {
    const r = reel[i]; if (!r || r.order || calm) return; const n = TRAVEL[i].n, seen = new Set(); r.order = [];
    for (const st of [16, 8, 4, 2, 1]) { if (st === 1 && lite) break; for (let f = 0; f < n; f += st) if (!seen.has(f)) { seen.add(f); r.order.push(f); } if (!seen.has(n - 1)) { seen.add(n - 1); r.order.push(n - 1); } }
    r.total = r.order.length; const jobs = r.order.map(f => [i, f]); front ? wanted.unshift(...jobs) : wanted.push(...jobs); pump();
  }
  function pump() { while (inflight < 8 && wanted.length) { const [i, f] = wanted.shift(); inflight++; fetch(`assets/walk/${i}/${String(f).padStart(3, '0')}.webp`).then(r => r.ok ? r.blob() : Promise.reject()).then(b => { reel[i].blob[f] = b; }).catch(() => {}).finally(() => { reel[i].got++; inflight--; pump(); kick(); }); } }
  S.ready = async (i, ms = 2500) => { want(i, true); const t = performance.now(); while (reel[i].got < Math.min(reel[i].total || 0, TRAVEL[i].n / 2) && performance.now() - t < ms) await new Promise(r => setTimeout(r, 60)); return reel[i].got > 4 && !calm; };
  function decode(i, f, dir) {
    const r = reel[i];
    for (const o of [0, 1, -1, 2, 3, 4, 5, 6, 8, 10]) { const g = f + o * dir; if (r.bmp.has(g) || r.busy.has(g) || !r.blob[g] || r.busy.size > 5) continue; r.busy.add(g); createImageBitmap(r.blob[g]).then(b => { r.bmp.set(g, b); }).catch(() => { r.blob[g] = null; }).finally(() => { r.busy.delete(g); kick(); }); }
    if (r.bmp.size > 28) for (const [g, b] of r.bmp) if (Math.abs(g - f) > 13) { b.close?.(); r.bmp.delete(g); }
  }
  const slot = [{ t:tex(null), k:'' }, { t:tex(null), k:'' }];
  function put(j, i, g) { const k = i + ':' + g; if (slot[j].k === k) return; if (slot[1 - j].k === k) { slot.reverse(); return put(j, i, g); } gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, slot[j].t); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, reel[i].bmp.get(g)); slot[j].k = k; }

  /* ----- frame loop */
  const mouse = [0,0], m = [0,0], foc = [0,.04,.26]; let settle = 0, dpr = Math.min(devicePixelRatio || 1, innerWidth < 800 ? 1.25 : 1.5), slow = 0, last = 0, req = 0, lastF = 0, T = 0;
  addEventListener('pointermove', e => { if (e.pointerType === 'touch') return; mouse[0] = e.clientX / innerWidth * 2 - 1; mouse[1] = 1 - e.clientY / innerHeight * 2; }, { passive:true });
  const wide = () => cv.width > cv.height;
  function common(fx, fog, lv, op, sf) { gl.uniform2f(U.R, cv.width, cv.height); gl.uniform2f(U.M, m[0], m[1]); gl.uniform1f(U.T, T % 1000); gl.uniform1f(U.FX, fx); gl.uniform1f(U.FG, fog); gl.uniform1f(U.LV, lv); gl.uniform1f(U.OP, op); gl.uniform1f(U.SF, sf); gl.uniform1f(U.DM, S.dim); }
  function still(i, lv, op) {
    const o = need(i); if (!o?.a || op <= 0) return; const k = o.k, lab = k === 'lab', f = lab ? foc.map(x => x * lv) : [0, 0, 0];
    bind(o.a, o.b, o.d); common(lab && !wide() ? .5 + f[0] : FX[k] || .5, FOG[k], lv, op * Math.min(1, (performance.now() - o.born) / 700), k === 'surface' ? 1 : 0);
    gl.uniform1f(U.SQ, 0); gl.uniform2f(U.F, f[0], f[1]); gl.uniform2f(U.G, f[0] * (wide() ? .65 : 1), f[1] + f[2] * (wide() ? .33 : .4));
    gl.uniform1f(U.Z, lv * (.035 + .03 * Math.sin(T * .22) + S.boost * .14) + f[2]); gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  function walk(i, p, op) {
    const r = reel[i], n = TRAVEL[i].n, at = TRAVEL[i].at; let a0 = 0, a1 = n - 1; while (a1 - a0 > 1) { const c = a0 + a1 >> 1; at[c] <= p ? a0 = c : a1 = c; }
    const x = a0 + Math.min(1, Math.max(0, (p - at[a0]) / (at[a1] - at[a0]))), dir = x >= lastF ? 1 : -1; lastF = x; want(i, true);
    const near = Math.round(x); let lo = -1, hi = -1; decode(i, near, dir);
    for (let g = Math.floor(x); g >= 0 && g > x - 20; g--) if (r.bmp.has(g)) { lo = g; break; }
    for (let g = Math.floor(x) + 1; g < n && g < x + 20; g++) if (r.bmp.has(g)) { hi = g; break; }
    if (lo < 0 && hi < 0) return false; if (lo < 0) lo = hi; if (hi < 0) hi = lo;
    let mx = hi > lo ? (x - lo) / (hi - lo) : 0; const near1 = mx > .5 ? 1 : 0; if (hi - lo > 2) mx = near1; else { mx = ease(.2, .8, mx); mx += (near1 - mx) * settle; }      // far apart or standing still: one sharp frame, no ghost
    put(0, i, lo); put(1, i, hi); const a = slot.find(s => s.k === i + ':' + lo).t, b = slot.find(s => s.k === i + ':' + hi).t;
    bind(a, b, black); const c = TRAVEL[i], sf = i ? 0 : 1 - ease(c.cut - .2, c.cut, p);
    common(c.fx(p), .4 + .2 * sf, 0, op, sf); gl.uniform1f(U.SQ, 1); gl.uniform1f(U.MX, mx); gl.uniform1f(U.Z, 0); gl.uniform2f(U.F, 0, 0); gl.uniform2f(U.G, 0, 0); gl.drawArrays(gl.TRIANGLES, 0, 3); return true;
  }
  function paint(at) {
    if (at.travel != null) {
      const { travel:i, p } = at, edge = Math.min(p, 1 - p), op = ease(0, .035, edge), cut = TRAVEL[i].cut || .5;
      if (calm || op < 1) still(p < .5 ? i : i + 1, 0, 1);
      if (calm) { still(i, 0, 1); still(i + 1, 0, ease(.3, .7, p)); } else if (!walk(i, p, op)) { still(i, 0, 1); still(i + 1, 0, ease(cut - .1, cut + .1, p)); }
    } else {
      const i = at.room, y = S.y, a = i ? y - map[i - 1][1] : 1e4, b = map[i] ? map[i][0] - y : 1e4; still(i, S.film ? 0 : ease(0, vh * .4, Math.min(a, b)) * (calm ? 0 : 1), 1);
    }
  }
  function frame(now) {
    req = 0; if (document.hidden) { last = now; return; }
    const dt = Math.min(100, now - last); last = now; T = calm ? 3 : now / 1000;
    if (dt > 36) { if (++slow > 45 && dpr > .6) { dpr *= .8; slow = 0; } } else slow = Math.max(0, slow - 1);
    const w = Math.round(cv.clientWidth * dpr), h = Math.round(cv.clientHeight * dpr); if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; } gl.viewport(0, 0, w, h);
    const e = 1 - Math.exp(-dt / 260), tx = touch ? Math.sin(T * .35) * .7 : mouse[0], ty = touch ? Math.cos(T * .27) * .5 : mouse[1];
    if (!calm) { m[0] += (tx - m[0]) * e; m[1] += (ty - m[1]) * e; }
    foc[0] += (S.focus[0] - foc[0]) * e; foc[1] += (S.focus[1] - foc[1]) * e; foc[2] += (S.fz - foc[2]) * e;
    S.y += (scrollY - S.y) * (calm || S.auto ? 1 : 1 - Math.exp(-dt / 130)); if (Math.abs(scrollY - S.y) < .3) S.y = scrollY;
    settle += ((S.film || S.auto || Math.abs(scrollY - S.y) > 3 ? 0 : 1) - settle) * (1 - Math.exp(-dt / 120));
    const at = S.film ? { travel:S.film.i, p:S.film.p } : S.where(S.y); S.at = at;
    gl.clearColor(.02, .03, .02, 1); gl.clear(gl.COLOR_BUFFER_BIT); paint(at);
    const here = at.travel ?? at.room; if (rooms[secs[at.room ?? here]?.dataset.room]?.a || at.travel != null) { need(here + 1); need(here - 1); want(here); if (!lite && reel[here]?.got === reel[here]?.total) want(here + 1); }
    S.onframe?.(at); if (!calm) kick();
  }
  function kick() { if (!req) req = requestAnimationFrame(frame); }
  S.kick = kick; measure(); addEventListener('resize', () => { measure(); kick(); }); addEventListener('load', measure); new ResizeObserver(() => { measure(); kick(); }).observe(document.querySelector('main'));
  document.addEventListener('visibilitychange', kick); addEventListener('scroll', kick, { passive:true }); kick();
  return S;
})();
