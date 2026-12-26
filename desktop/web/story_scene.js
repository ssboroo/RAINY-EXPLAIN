/* Full-bleed cinematic parallax illustrations. Deterministic in the 30 fps clock. */
window.StoryScene = (() => {
  const tau = Math.PI * 2;
  const clamp = t => Math.max(0, Math.min(1, t));
  function supports(recipe) { return recipe === 'story-parallax' || recipe === 'parallax-world'; }
  function hasTerm(line, term) {
    const escaped = term.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    return new RegExp('(^|[^\\p{L}\\p{N}])' + escaped + '($|[^\\p{L}\\p{N}])', 'iu').test(line);
  }
  function subjectOf(text) {
    const line = String(text || '');
    if (['цаасан онгоц', 'онгоц', 'нис', 'нислээ', 'нисэв', 'ниснэ'].some(term => hasTerm(line, term))) return 'plane';
    if (['пуужин', 'сансар', 'гараг', 'од'].some(term => hasTerm(line, term))) return 'rocket';
    if (['бөмбөлөг', 'шувуу'].some(term => hasTerm(line, term))) return 'balloon';
    if (['гэр', 'морь', 'монгол', 'тал'].some(term => hasTerm(line, term))) return 'ger';
    if (['хот', 'улаанбаатар', 'барилга', 'гэрэл'].some(term => hasTerm(line, term))) return 'city';
    if (['далай', 'нуур', 'долгион'].some(term => hasTerm(line, term))) return 'sea';
    return 'plane';
  }
  function ridge(g, w, base, amp, seed, color) {
    g.beginPath();
    g.moveTo(0, hSafe(g));
    for (let x = 0; x <= w; x += 8) {
      const y = base + Math.sin(x * 0.006 + seed) * amp + Math.sin(x * 0.017 + seed * 1.7) * amp * 0.35;
      g.lineTo(x, y);
    }
    g.lineTo(w, hSafe(g));
    g.closePath();
    g.fillStyle = color;
    g.fill();
  }
  function hSafe(g) { return g.canvas.height; }
  function pines(g, w, base, scale, color, drift) {
    g.fillStyle = color;
    for (let i = 0; i < 18; i++) {
      const x = ((i * 97 + drift) % (w + 80)) - 40;
      const h = (38 + (i * 13) % 46) * scale;
      g.beginPath();
      g.moveTo(x, base);
      g.lineTo(x - 16 * scale, base);
      g.lineTo(x, base - h);
      g.lineTo(x + 16 * scale, base);
      g.closePath();
      g.fill();
    }
  }
  function moon(g, x, y, r) {
    for (const [k, a] of [[2.4, 0.08], [1.7, 0.14], [1.25, 0.22]]) {
      g.beginPath();
      g.arc(x, y, r * k, 0, tau);
      g.fillStyle = 'rgba(255, 236, 176,' + a + ')';
      g.fill();
    }
    const glow = g.createRadialGradient(x - r * 0.2, y - r * 0.2, r * 0.1, x, y, r);
    glow.addColorStop(0, '#fff8dc');
    glow.addColorStop(1, '#f0d48a');
    g.beginPath();
    g.arc(x, y, r, 0, tau);
    g.fillStyle = glow;
    g.fill();
  }
  function plane(g, x, y, tilt, scale) {
    g.save();
    g.translate(x, y);
    g.rotate(tilt);
    g.scale(scale, scale);
    g.beginPath();
    g.moveTo(46, 0);
    g.lineTo(-28, -16);
    g.lineTo(-8, 0);
    g.lineTo(-28, 16);
    g.closePath();
    g.fillStyle = '#f7fbff';
    g.fill();
    g.beginPath();
    g.moveTo(46, 0);
    g.lineTo(-8, 0);
    g.lineTo(-28, 16);
    g.closePath();
    g.fillStyle = '#c5d7ea';
    g.fill();
    g.beginPath();
    g.moveTo(10, 0);
    g.lineTo(-18, -34);
    g.lineTo(-4, 0);
    g.closePath();
    g.fillStyle = '#e7f1fb';
    g.fill();
    g.restore();
  }
  function rocket(g, x, y, t) {
    g.save();
    g.translate(x, y);
    g.rotate(-0.7);
    g.fillStyle = '#f4f7ff';
    g.fillRect(-10, -36, 20, 62);
    g.beginPath();
    g.moveTo(0, -58);
    g.lineTo(-10, -36);
    g.lineTo(10, -36);
    g.closePath();
    g.fillStyle = '#ff8d6a';
    g.fill();
    g.fillStyle = '#ffb15a';
    g.beginPath();
    g.moveTo(-7, 26);
    g.lineTo(0, 48 + Math.sin(t * 20) * 6);
    g.lineTo(7, 26);
    g.fill();
    g.restore();
  }
  function balloon(g, x, y, color) {
    g.beginPath();
    g.ellipse(x, y, 28, 36, 0, 0, tau);
    g.fillStyle = color;
    g.fill();
    g.fillStyle = '#f3e2c4';
    g.fillRect(x - 8, y + 40, 16, 12);
    g.strokeStyle = '#f7efe2';
    g.beginPath();
    g.moveTo(x - 10, y + 28);
    g.lineTo(x - 8, y + 40);
    g.moveTo(x + 10, y + 28);
    g.lineTo(x + 8, y + 40);
    g.stroke();
  }
  function ger(g, x, y) {
    g.fillStyle = '#f4efe4';
    g.beginPath();
    g.moveTo(x - 54, y);
    g.lineTo(x - 40, y - 28);
    g.lineTo(x + 40, y - 28);
    g.lineTo(x + 54, y);
    g.closePath();
    g.fill();
    g.fillStyle = '#d7c4a4';
    g.fillRect(x - 8, y - 18, 16, 18);
    g.strokeStyle = 'rgba(230,230,230,.7)';
    g.beginPath();
    g.moveTo(x + 18, y - 28);
    g.quadraticCurveTo(x + 28, y - 70, x + 16, y - 108);
    g.stroke();
  }
  function paint(canvas, movie, frame) {
    const g = canvas.getContext('2d', {alpha: false});
    const w = canvas.width, h = canvas.height;
    let start = 0, index = 0;
    for (let i = 0; i < movie.scenes.length; i++) {
      if (frame < start + movie.scenes[i].frames) { index = i; break; }
      start += movie.scenes[i].frames;
      index = i;
    }
    const scene = movie.scenes[index];
    const t = clamp((frame - start) / Math.max(1, scene.frames - 1));
    const drift = t * 46;
    const sky = g.createLinearGradient(0, 0, 0, h);
    sky.addColorStop(0, '#07162c');
    sky.addColorStop(0.42, '#16365c');
    sky.addColorStop(0.72, '#c98462');
    sky.addColorStop(1, '#f0c48a');
    g.fillStyle = sky;
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 70; i++) {
      const sx = (i * 97) % w;
      const sy = (i * 53) % (h * 0.46);
      g.globalAlpha = 0.35 + 0.45 * Math.sin(t * 6 + i);
      g.fillStyle = '#fff6dc';
      g.fillRect(sx, sy, i % 5 ? 1.4 : 2.2, i % 5 ? 1.4 : 2.2);
    }
    g.globalAlpha = 1;
    moon(g, w * 0.72, h * 0.24, Math.min(w, h) * 0.075);
    const kind = subjectOf(scene.subtitle + ' ' + (scene.title || ''));
    ridge(g, w, h * 0.50, h * 0.07, 0.4, '#6f8eae');
    ridge(g, w, h * 0.58, h * 0.08, 1.3, '#3f6d78');
    ridge(g, w, h * 0.66, h * 0.07, 2.1, '#24545c');
    pines(g, w, h * 0.74, 0.85, '#16343a', drift * 0.4);
    ridge(g, w, h * 0.78, h * 0.05, 3.2, '#10262c');
    pines(g, w, h * 0.90, 1.25, '#071418', drift);
    if (kind === 'sea') {
      g.fillStyle = 'rgba(18, 58, 78, .72)';
      g.fillRect(0, h * 0.7, w, h * 0.3);
    }
    if (kind === 'city') {
      g.fillStyle = '#0b1422';
      for (let i = 0; i < 16; i++) {
        const bw = 28 + (i * 11) % 36;
        const bh = 50 + (i * 19) % 120;
        const x = i * (w / 15) - 10;
        g.fillRect(x, h * 0.78 - bh, bw, bh);
        g.fillStyle = i % 2 ? '#f0c36a' : '#0b1422';
        for (let wy = h * 0.78 - bh + 8; wy < h * 0.76; wy += 14) g.fillRect(x + 6, wy, 6, 6);
        g.fillStyle = '#0b1422';
      }
    }
    if (kind === 'ger') ger(g, w * 0.28, h * 0.78);
    if (kind === 'balloon') {
      balloon(g, w * (0.3 + t * 0.2), h * (0.34 - t * 0.04), '#f0a36a');
      balloon(g, w * (0.55 + t * 0.12), h * (0.28 - t * 0.03), '#7ec8c0');
    }
    if (kind === 'rocket') rocket(g, w * (0.28 + t * 0.4), h * (0.62 - t * 0.34), t);
    if (kind === 'plane') {
      const x = w * (0.12 + t * 0.7);
      const y = h * (0.40 + Math.sin(t * Math.PI) * -0.08);
      g.strokeStyle = 'rgba(255,255,255,.28)';
      g.beginPath();
      g.moveTo(x - 70, y + 10);
      g.quadraticCurveTo(x - 30, y + 4, x - 8, y);
      g.stroke();
      plane(g, x, y, -0.18 + Math.sin(t * Math.PI) * 0.12, Math.min(w, h) / 420);
    }
    const fog = g.createLinearGradient(0, h * 0.62, 0, h);
    fog.addColorStop(0, 'rgba(180, 210, 220, 0)');
    fog.addColorStop(1, 'rgba(8, 16, 24, .28)');
    g.fillStyle = fog;
    g.fillRect(0, h * 0.62, w, h * 0.38);
    if (movie.captions && scene.subtitle) {
      const shade = g.createLinearGradient(0, h * 0.72, 0, h);
      shade.addColorStop(0, 'rgba(4, 8, 14, 0)');
      shade.addColorStop(1, 'rgba(4, 8, 14, .72)');
      g.fillStyle = shade;
      g.fillRect(0, h * 0.72, w, h * 0.28);
      g.fillStyle = '#f7f4ee';
      g.font = '600 ' + Math.round(Math.min(w, h) * 0.038) + 'px "Noto Sans","Segoe UI",Arial,sans-serif';
      g.textAlign = 'center';
      g.textBaseline = 'middle';
      g.fillText(scene.subtitle, w * 0.5, h * 0.88, w * 0.86);
    }
    return index;
  }
  return {supports, paint, subjectOf};
})();
