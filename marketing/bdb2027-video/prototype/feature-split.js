// Split-screen beat: the same illustrative deep shot for each anonymized receiver, plus their real deep catch counts.
(function (global) {
  "use strict";

  const D = global.Draw;
  const R = global.Reconstruction;
  const K = global.ClassData;
  const SCALE = 0.5, TOP = 400, CLIP = [560, 1010];
  const PLAY_WINDOW = [10.8, 15.3];
  const COUNT = { A: [12.1, 14.2], B: [15.5, 17.4] };
  const KEYS = ["A", "B"];
  const panelX = (key) => (key === "A" ? 0 : 540);
  const playSecondsAt = (t) => D.clamp((t - PLAY_WINDOW[0]) / (PLAY_WINDOW[1] - PLAY_WINDOW[0])) * R.PLAY_SECONDS;
  const at = (player, s) => global.SyntheticData.positionAt(player, s);
  const colorFor = (p, key) => (p.hero ? K.colors[key] : p.side === "offense" ? D.COLORS.offense : D.COLORS.defense);
  const heroStart = (key) => {
    const p = D.toPixels(at(R[key].hero, 0));
    return { x: panelX(key) + p.x * SCALE, y: TOP + p.y * SCALE };
  };

  function separation(ctx, v, s, color) {
    const show = D.progress(s, R.PLAY_SECONDS * 0.6, v.CATCH) * (1 - D.progress(s, v.CATCH + 0.5, v.CATCH + 0.9));
    if (show <= 0) return;
    const h = D.toPixels(at(v.hero, s)), c = D.toPixels(at(v.cb, s));
    ctx.save();
    ctx.globalAlpha *= show;
    ctx.strokeStyle = color;
    ctx.lineWidth = 4;
    ctx.setLineDash([12, 10]);
    ctx.beginPath();
    ctx.arc(h.x, h.y, Math.hypot(h.x - c.x, h.y - c.y), 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();
  }

  function ball(ctx, v, s) {
    const b = v.ballAt(s), q = D.toPixels(b);
    ctx.fillStyle = "rgba(0, 0, 0, 0.35)";
    ctx.beginPath();
    ctx.ellipse(q.x, q.y, 16, 9, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.save();
    ctx.translate(q.x, q.y - b.h * 70);
    ctx.rotate(-0.9);
    ctx.scale(1 + 0.35 * b.h, 1 + 0.35 * b.h);
    ctx.fillStyle = "#b8743a";
    ctx.strokeStyle = "#fff6e8";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.ellipse(0, 0, 20, 12, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.restore();
  }

  function panel(ctx, t, key, fieldAlpha, dim) {
    const v = R[key];
    const s = playSecondsAt(t);
    ctx.save();
    ctx.beginPath();
    ctx.rect(panelX(key) + 4, CLIP[0], 532, CLIP[1] - CLIP[0]);
    ctx.clip();
    ctx.translate(panelX(key), TOP);
    ctx.scale(SCALE, SCALE);
    D.field(ctx, fieldAlpha, 1, { yardsToGoal: 65, firstDown: 10 });
    const appear = D.progress(t, 10.2, 10.7);
    if (appear > 0) {
      ctx.globalAlpha = dim * appear;
      v.play.forEach((p) => D.trail(ctx, p, s, colorFor(p, key), p.hero));
      separation(ctx, v, s, K.colors[key]);
      v.play.forEach((p, index) => {
        const q = D.toPixels(at(p, s));
        D.dot(ctx, q.x, q.y, { radius: p.hero ? 30 : index === 0 ? 24 : 20, color: colorFor(p, key), label: p.hero ? key : index === 0 ? "QB" : "", ring: p.hero ? 48 : 0 });
      });
      ball(ctx, v, s);
    }
    ctx.restore();
  }

  function overlays(ctx, t, key, alpha) {
    const v = R[key], p = K.players[key], color = K.colors[key];
    const s = playSecondsAt(t);
    const x = panelX(key) + 24;
    ctx.save();
    ctx.globalAlpha = alpha;
    const pop = D.progress(s, v.CATCH, v.CATCH + 0.3);
    if (pop > 0) {
      ctx.globalAlpha = alpha * pop;
      D.pill(ctx, v.result, x, 952, { size: 22, color: v.caught ? color : D.COLORS.defense });
    }
    ctx.restore();
  }

  function counters(ctx, t, key, alpha) {
    const p = K.players[key], color = K.colors[key];
    const [start, end] = COUNT[key];
    const u = D.progress(t, start, end);
    const x = panelX(key) + 24;
    ctx.save();
    ctx.globalAlpha = alpha;
    D.roundedRect(ctx, x - 8, 1030, 508, 300, 22);
    ctx.fillStyle = D.COLORS.panel;
    ctx.fill();
    ctx.strokeStyle = color;
    ctx.lineWidth = 3;
    ctx.stroke();
    D.text(ctx, `${p.label} · WR`, x + 10, 1074, { size: 28, weight: 900, color });
    D.text(ctx, "DEEP TARGETS CAUGHT · 20+ AIR YDS", x + 10, 1110, { size: 20, weight: 800, color: D.COLORS.muted });
    D.text(ctx, u > 0 ? `${Math.round(p.made * u)} / ${Math.round(p.deep * u)}` : "– / –", x + 10, 1184, { size: 58, weight: 900, font: D.MONO });
    const done = D.progress(t, end, end + 0.3);
    D.text(ctx, `${p.rate}%`, x + 10, 1296, { size: 88, weight: 900, color, font: D.MONO, alpha: done });
    D.text(ctx, `n = ${p.deep}`, x + 480, 1292, { size: 26, weight: 800, color: D.COLORS.muted, align: "right", alpha: done });
    ctx.restore();
  }

  function render(ctx, t) {
    const fieldAlpha = D.progress(t, 9.2, 10.2);
    if (fieldAlpha <= 0) return;
    const dim = 1 - 0.55 * D.progress(t, 19.0, 19.5);
    KEYS.forEach((key) => panel(ctx, t, key, fieldAlpha * dim, dim));
    ctx.fillStyle = `rgba(226, 236, 231, ${0.5 * fieldAlpha})`;
    ctx.fillRect(538, CLIP[0], 4, CLIP[1] - CLIP[0]);
    const show = D.progress(t, 10.6, 11.2) * (1 - D.progress(t, 19.0, 19.4));
    if (show <= 0) return;
    KEYS.forEach((key) => {
      overlays(ctx, t, key, show);
      counters(ctx, t, key, show);
    });
    D.text(ctx, "Catch counts are real · dots drawn by hand, not tracking data", 540, 1378, { size: 20, weight: 700, align: "center", alpha: show });
  }

  global.FeatureSplit = { render, heroStart, PLAY_WINDOW };
})(window);
