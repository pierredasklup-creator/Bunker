/* The stage: path-traced stills + depth maps, relit and re-projected live in one WebGL canvas.
   Each section acts as a window onto its own room, so scrolling feels like descending through floors. */
const Stage = (() => {
  const cv = document.getElementById('stage');
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const gl = cv.getContext('webgl', { alpha:true, antialias:false, powerPreference:'high-performance' });
  const secs = [...document.querySelectorAll('.room')];
  const FX = { airlock:.655, reward:.5, lab:.5, desk:.5, records:.5, manual:.5, surface:.5 };
  const FOG = { airlock:.55, reward:.3, lab:.55, desk:.45, records:.5, manual:.4, surface:.9 };
  const S = { live:1, boost:0, focus:[0,.02], fz:.34 };        // live 0 = locked to camera (film hand-over)
  if (!gl) { document.documentElement.classList.add('nogl'); secs.forEach(s => s.style.backgroundImage = `url(assets/${s.dataset.room}.webp)`); return S; }

  const VS = 'attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0,1);}';
  const FS = `precision highp float;varying vec2 v;
uniform sampler2D A,B,D;uniform vec2 R,M,F,G;uniform float T,Z,FX,FG,AL,IN,LV,PW,SF;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){return n(p)*.55+n(p*2.1+7.)*.28+n(p*4.3+3.)*.17;}
float dust(vec2 u,float s,float k){vec2 g=u*s+vec2(T*.05*k,-T*.035*k*(SF>.5?-9.:1.));vec2 i=floor(g),f=fract(g)-.5;float r=h(i+k*17.);vec2 o=vec2(h(i+1.3),h(i+8.7))-.5;float d=length(f-o*.7);return smoothstep(.05+.05*r,.0,d)*step(.72,r)*(.55+.45*sin(T*.7+r*40.));}
void main(){
  float ar=R.x/R.y,ia=16./9.;vec2 u=v-.5;
  if(ar>ia)u.y*=ia/ar;else u.x*=ar/ia;
  float room=(1.-min(ar/ia,1.))*.5;u.x+=clamp(FX-.5,-room,room);
  vec2 s=u*(1.-.05*LV);
  vec2 q=s;vec2 off=M*vec2(.018,.012)*LV;
  for(int i=0;i<5;i++){float d=texture2D(D,vec2(q.x,q.y)+.5).r;float k=1./(1.+Z*(.25+d*1.1));q=F+(s-G)*k-off*(d-.45);}
  q=clamp(q,-.499,.499);vec2 t=q+.5;float d=texture2D(D,t).r;
  vec3 a=pow(texture2D(A,t).rgb,vec3(2.2)),b=pow(texture2D(B,t).rgb,vec3(2.2));
  float fl=1.-.16*LV*step(.965,n(vec2(T*7.,FX*9.)))*step(.5,n(vec2(T*31.,2.)));
  a*=fl*PW;
  float al=.35+.65*pow(max(0.,sin(T*1.9+t.x*1.6)),2.);
  vec3 c=a+b*AL*mix(.8,al,LV);
  vec2 m=v-(M*.5+.5);m.x*=ar;float torch=exp(-dot(m,m)*5.);
  c*=1.+.55*torch*LV*(.4+.6*d);
  float f=fbm(vec2(q.x*3.*ia,q.y*3.)*(1.3-d*.6)+vec2(T*.03,T*.012));f*=f;
  vec3 fc=SF>.5?vec3(.13,.095,.045):vec3(.035,.045,.03);
  c+=fc*f*FG*(1.15-d)*2.2*LV+fc*torch*f*1.2*LV;
  vec2 w=vec2(v.x*ar,v.y)+M*.02;
  float du=dust(w+M*.02,9.,1.)+dust(w+M*.05,5.,2.)*.8+dust(w,15.,3.)*.6;c+=du*vec3(.36,.33,.24)*(.25+torch+SF*.5)*LV;
  float vg=smoothstep(1.25,.35,length((v-.5)*vec2(1.25,1.1)));c*=mix(1.,.58+.5*vg,LV*.9+.1);
  c=pow(c,vec3(1./2.2));c+=(h(gl_FragCoord.xy+fract(T)*91.)-.5)*.028*LV;
  gl_FragColor=vec4(c*IN,1.);}`;
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(o)); return o; };
  const P = gl.createProgram(); gl.attachShader(P, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(P, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(P); gl.useProgram(P);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1,3,-1,-1,3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.bindAttribLocation(P, 0, 'p'); gl.vertexAttribPointer(gl.getAttribLocation(P, 'p'), 2, gl.FLOAT, false, 0, 0);
  const U = {}; for (const k of ['A','B','D','R','M','F','G','T','Z','FX','FG','AL','IN','LV','PW','SF']) U[k] = gl.getUniformLocation(P, k);
  gl.uniform1i(U.A, 0); gl.uniform1i(U.B, 1); gl.uniform1i(U.D, 2);
  const black = tex(null);
  function tex(img) {
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
    if (img) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img); else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, 1, 1, 0, gl.RGB, gl.UNSIGNED_BYTE, new Uint8Array(3));
    for (const [a, b] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, a, b);
    return t;
  }
  const load = src => new Promise(r => { const i = new Image(); i.onload = () => r(tex(i)); i.onerror = () => r(black); i.src = src; });
  const rooms = {};
  function need(k) {
    if (rooms[k]) return rooms[k];
    const o = rooms[k] = { a:null, in:0 };
    const al = k !== 'reward' && k !== 'surface';
    Promise.all([load(`assets/${k}.webp`), load(`assets/${k}_d.webp`), al ? load(`assets/${k}_a.webp`) : black]).then(([a, d, b]) => { o.d = d; o.b = b; o.a = a; kick(); });
    return o;
  }
  const mouse = [0,0], m = [0,0], foc = [0,0,0]; let live = 1, dpr = 1;
  addEventListener('pointermove', e => { if (e.pointerType === 'touch') return; mouse[0] = e.clientX / innerWidth * 2 - 1; mouse[1] = 1 - e.clientY / innerHeight * 2; }, { passive:true });
  let slow = 0;
  function size() { const w = Math.round(cv.clientWidth * dpr), h = Math.round(cv.clientHeight * dpr); if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; } }
  dpr = Math.min(devicePixelRatio || 1, innerWidth < 800 ? 1.25 : 1.5);
  let last = 0, req = 0;
  function frame(now) {
    req = 0; if (document.hidden) return;
    const dt = Math.min(100, now - last); last = now;
    if (!calm && dt > 34) { if (++slow > 40 && dpr > .6) { dpr *= .8; slow = 0; } } else slow = Math.max(0, slow - 1);
    size();
    const T = calm ? 3 : now / 1000, e = 1 - Math.exp(-dt / 260), H = cv.clientHeight;
    const idle = matchMedia('(hover:none)').matches;
    const tx = idle ? Math.sin(T * .35) * .7 : mouse[0], ty = idle ? Math.cos(T * .27) * .5 : mouse[1];
    m[0] += ((calm ? 0 : tx) - m[0]) * e; m[1] += ((calm ? 0 : ty) - m[1]) * e;
    live += (S.live - live) * (1 - Math.exp(-dt / 110));
    foc[0] += (S.focus[0] - foc[0]) * e; foc[1] += (S.focus[1] - foc[1]) * e; foc[2] += (S.fz - foc[2]) * e;
    gl.disable(gl.SCISSOR_TEST); gl.viewport(0, 0, cv.width, cv.height); gl.clearColor(0,0,0,0); gl.clear(gl.COLOR_BUFFER_BIT); gl.enable(gl.SCISSOR_TEST);
    for (const s of secs) {
      const r = s.getBoundingClientRect(); if (r.bottom < -H || r.top > 2 * H) continue;
      const k = s.dataset.room, o = need(k);
      if (r.bottom <= 0 || r.top >= H || !o.a) continue;
      o.in = calm ? 1 : Math.min(1, o.in + dt / 900);
      const y0 = Math.max(0, r.top), y1 = Math.min(H, r.bottom), pr = Math.min(1.2, Math.max(-1, -r.top / Math.max(H, r.height)));
      gl.scissor(0, Math.floor((H - y1) * dpr), cv.width, Math.ceil((y1 - y0) * dpr) + 1);
      [o.a, o.b, o.d].forEach((t, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); });
      const lv = k === 'airlock' ? live : 1, lab = k === 'lab';
      gl.uniform2f(U.R, cv.width, cv.height); gl.uniform2f(U.M, m[0], m[1]); gl.uniform1f(U.T, T % 1000);
      gl.uniform2f(U.F, lab ? foc[0] : (FX[k] - .5) * .6, lab ? foc[1] : 0);
      const port = cv.width < cv.height && lab, fx = lab ? foc[0] : (FX[k] - .5) * .6;
      gl.uniform2f(U.G, port ? fx : fx * (lab ? .65 : 1), lab ? foc[1] + foc[2] * (port ? .38 : .33) : 0);
      gl.uniform1f(U.Z, calm ? 0 : lv * (Math.max(0, pr) * .14 + S.boost * .22 + (lab ? foc[2] : 0)));
      gl.uniform1f(U.FX, port ? .5 + foc[0] : FX[k]); gl.uniform1f(U.FG, FOG[k]); gl.uniform1f(U.AL, k === 'airlock' ? .95 : .7);
      gl.uniform1f(U.IN, o.in); gl.uniform1f(U.LV, lv); gl.uniform1f(U.PW, 1); gl.uniform1f(U.SF, k === 'surface' ? 1 : 0);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
    if (!calm) kick();
  }
  function kick() { if (!req) req = requestAnimationFrame(frame); }
  document.addEventListener('visibilitychange', kick); addEventListener('scroll', kick, { passive:true }); addEventListener('resize', kick);
  S.kick = kick; kick();
  return S;
})();
