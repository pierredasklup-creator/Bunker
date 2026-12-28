/* Bunker pass: drawn in the visitor's own browser. The name is never sent anywhere. */
(() => {
  const $ = s => document.querySelector(s), dlg = $('#pass'), cv = $('#card'), g = cv.getContext('2d'), name = $('#pname'), post = $('#ppost'), note = $('#pnote');
  const W = cv.width = 1200, H = cv.height = 675, img = src => new Promise(r => { const i = new Image(); i.onload = () => r(i); i.onerror = () => r(null); i.src = src; });
  let art = null, room = ROOMS[1];
  ROOMS.forEach(r => $('#proom').append(Object.assign(document.createElement('option'), { value:r.id, textContent:r.name }))); $('#proom').value = room.id;
  const pics = {}, pic = k => pics[k] ||= img(`assets/${k}.webp?v=2`);
  const clean = () => name.value.replace(/[\u0000-\u001f\u200b-\u200f\u202a-\u202e]/g, '').trim() || 'Your name';
  const code = s => { let h = 2166136261; for (const c of s) h = Math.imul(h ^ c.codePointAt(0), 16777619) >>> 0; return String(h % 100000).padStart(5, '0'); };
  function fit(t, font, max, size) { do { g.font = `${size}px ${font}`; if (g.measureText(t).width <= max) return size; size -= 4; } while (size > 30); return size; }
  async function draw() {
    const [bg] = await Promise.all([pic(room.key), document.fonts.load('60px Stencil'), document.fonts.load('700 30px Saira'), document.fonts.load('30px Term'), art ||= img('assets/emblem.webp')]), em = await art, n = clean();
    g.globalAlpha = 1; g.textBaseline = 'alphabetic'; g.textAlign = 'left'; g.fillStyle = '#10160e'; g.fillRect(0, 0, W, H); if (bg) g.drawImage(bg, 0, 0, bg.width, bg.height, 0, 0, W, H);
    let l = g.createLinearGradient(0, 0, W, 0); l.addColorStop(0, '#070a06f7'); l.addColorStop(.5, '#070a06b8'); l.addColorStop(1, '#070a0600'); g.fillStyle = l; g.fillRect(0, 0, W, H); l = g.createLinearGradient(0, H * .6, 0, H); l.addColorStop(0, '#070a0600'); l.addColorStop(1, '#070a06e6'); g.fillStyle = l; g.fillRect(0, 0, W, H);
    g.save(); g.beginPath(); g.rect(0, 0, W, 34); g.clip(); g.fillStyle = '#e0a526'; g.fillRect(0, 0, W, 34); g.fillStyle = '#14150f'; for (let x = -40; x < W; x += 68) { g.beginPath(); g.moveTo(x, 34); g.lineTo(x + 34, 0); g.lineTo(x + 68, 0); g.lineTo(x + 34, 34); g.fill(); } g.restore();
    if (em) { g.save(); g.beginPath(); g.arc(188, 262, 120, 0, 7); g.clip(); g.drawImage(em, 68, 142, 240, 240); g.restore(); g.lineWidth = 6; g.strokeStyle = '#e0a526'; g.beginPath(); g.arc(188, 262, 122, 0, 7); g.stroke(); }
    g.fillStyle = '#ece7cf'; g.font = '104px Stencil'; g.fillText('$BUNKER', 350, 238); g.fillStyle = '#e0a526'; g.font = '46px Stencil'; g.fillText('Access pass', 354, 304);
    g.fillStyle = '#b3b59c'; g.font = '500 30px Saira'; g.fillText('Survivor', 68, 446); g.fillStyle = '#ece7cf'; const s = fit(n, 'Stencil, Saira', 780, 84); g.font = `${s}px Stencil, Saira`; g.fillText(n, 66, 524, 780);
    g.fillStyle = '#b3b59c'; g.font = '500 30px Saira'; g.fillText('Station', 68, 578); g.fillText('Pass no.', 420, 578); g.fillStyle = '#ece7cf'; g.font = '700 38px Saira'; g.fillText(room.name, 68, 622); g.font = '34px Term'; g.fillText(code(n + room.id), 420, 621);
    g.textAlign = 'right'; g.fillStyle = '#ece7cf'; g.font = '700 34px Saira'; g.fillText('bunkertoken.xyz', W - 48, 586); g.fillStyle = '#d6d2bb'; g.font = '500 26px Saira'; g.fillText('Fan pass. Not proof of holdings or rewards.', W - 48, 622);
  }
  const blob = () => new Promise(r => cv.toBlob(r, 'image/png')), file = async () => new File([await blob()], 'bunker-pass.png', { type:'image/png' });
  let t = 0; name.oninput = () => { clearTimeout(t); t = setTimeout(draw, 90); note.textContent = ''; }; $('#proom').onchange = e => { room = ROOMS.find(r => r.id === e.target.value); Sound.tick(); draw(); };
  const save = async () => { await draw(); const u = URL.createObjectURL(await blob()), a = Object.assign(document.createElement('a'), { href:u, download:'bunker-pass.png' }); a.click(); setTimeout(() => URL.revokeObjectURL(u), 5000); };
  $('#psave').onclick = async () => { await save(); note.textContent = 'Saved as bunker-pass.png.'; };
  const text = 'I got my $BUNKER access pass. End times are near. @BunkerTokenX';
  const phone = matchMedia('(hover:none)').matches && navigator.canShare?.({ files:[new File([''], 'a.png', { type:'image/png' })] }); if (phone) post.textContent = 'Share pass';
  post.onclick = async () => {
    if (phone) { try { await draw(); await navigator.share({ files:[await file()], text:text + ' https://bunkertoken.xyz' }); } catch (e) { if (e.name !== 'AbortError') note.textContent = 'Sharing did not work here. Use Save picture instead.'; } return; }
    window.open('https://x.com/intent/post?text=' + encodeURIComponent(text) + '&url=' + encodeURIComponent('https://bunkertoken.xyz'), '_blank', 'noopener'); await save(); note.textContent = 'Your pass is saved as bunker-pass.png. Drag it into the post on X.';
  };
  $('#pform').onsubmit = e => { e.preventDefault(); draw(); name.blur(); }; $('#passX').onclick = () => dlg.close(); dlg.onclick = e => { if (e.target === dlg) dlg.close(); };
  window.openPass = () => { draw(); dlg.showModal(); };
})();
