// Split-screen beat: each anonymized player's real sack, redrawn as dots. Player A left, Player B right.
(function (global) {
  "use strict";

  const D = global.Draw;
  const R = global.Reconstruction;
  const K = global.ClassData;
  const SCALE = 0.5, TOP = 350, CLIP = [560, 1300];
  const PLAY_WINDOW = [12.0, 18.0];
  const KEYS = ["A", "B"];
  const panelX = (key) => (key === "A" ? 0 : 540);
  const playSecondsAt = (t) => D.clamp((t - PLAY_WINDOW[0]) / (PLAY_WINDOW[1] - PLAY_WINDOW[0])) * R.PLAY_SECONDS;
  const at = (player, s) => global.SyntheticData.positionAt(player, s);
  const colorFor = (p) => (p.hero ? D.COLORS.hero : p.side === "offense" ? D.COLORS.offense : D.COLORS.defense);
  const radiusFor = (p) => (p.hero ? 30 : p.qb ? 24 : 20);
  const canvasPoint = (key, point) => {
    const p = D.toPixels(point);
    return { x: panelX(key) + p.x * SCALE, y: TOP + p.y * SCALE };
  };
  // Where each of the 44 dots starts on the field, for the morph out of the chart.
  const targets = KEYS.flatMap((key) => R[key].play.map((p) => ({ ...canvasPoint(key, at(p, 0)), color: colorFor(p), radius: radiusFor(p) * SCALE, hero: p.hero, key })));

  function panel(ctx, t, key, fieldAlpha, dim) {
    const v = R[key];
    const s = playSecondsAt(t);
    ctx.save();
    ctx.beginPath();
    ctx.rect(panelX(key) + 4, CLIP[0], 532, CLIP[1] - CLIP[0]);
    ctx.clip();
    ctx.translate(panelX(key), TOP);
    ctx.scale(SCALE, SCALE);
    D.field(ctx, fieldAlpha, 1, { yardsToGoal: K.players[key].yardsToGoal, firstDown: K.players[key].firstDown });
    if (t >= 11.0) {
      ctx.globalAlpha = dim;
      v.play.forEach((p) => D.trail(ctx, p, s, colorFor(p), p.hero));
      v.play.forEach((p) => {
        const q = D.toPixels(at(p, s));
        D.dot(ctx, q.x, q.y, { radius: radiusFor(p), color: colorFor(p), label: p.hero || p.qb ? p.label : "", ring: p.hero ? 48 : 0 });
      });
      const b = D.toPixels(v.ballAt(s));
      const loose = v.loose(s);
      ctx.translate(b.x + (loose ? 0 : 22), b.y - (loose ? 0 : 22));
      ctx.rotate(loose ? s * 9 : -0.6);
      ctx.fillStyle = "#b8743a";
      ctx.strokeStyle = "#fff6e8";
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.ellipse(0, 0, 20, 12, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
    }
    ctx.restore();
  }

  function overlays(ctx, t, key, alpha) {
    if (alpha <= 0) return;
    const v = R[key], p = K.players[key];
    const s = playSecondsAt(t);
    const x = panelX(key) + 24;
    const color = key === "A" ? D.COLORS.hero : D.COLORS.offense;
    ctx.save();
    ctx.globalAlpha = alpha;
    D.roundedRect(ctx, x - 8, 576, 508, 92, 18);
    ctx.fillStyle = "rgba(2, 7, 13, 0.85)";
    ctx.fill();
    D.text(ctx, `${p.label} · ${p.position}`, x + 10, 612, { size: 28, weight: 900, color });
    D.text(ctx, `40 ${p.forty.toFixed(1)} s · ${p.situation}`, x + 10, 650, { size: 24, weight: 800, font: D.MONO });
    const clock = Math.min(s, v.eventTime);
    D.text(ctx, `TIME TO QB  ${clock.toFixed(1)} s`, x + 10, 1250, { size: 28, weight: 900, color: s >= v.eventTime ? color : D.COLORS.ink, font: D.MONO });
    const pop = D.progress(s, v.eventTime, v.eventTime + 0.3);
    if (pop > 0) {
      ctx.globalAlpha = alpha * pop;
      D.pill(ctx, p.result, x, 1196, { size: 24, color });
    }
    ctx.restore();
  }

  function render(ctx, t) {
    const fieldAlpha = D.progress(t, 9.4, 10.6);
    if (fieldAlpha <= 0) return;
    const dim = 1 - 0.55 * D.progress(t, 19.3, 19.9);
    KEYS.forEach((key) => panel(ctx, t, key, fieldAlpha * dim, dim));
    ctx.fillStyle = `rgba(226, 236, 231, ${0.5 * fieldAlpha})`;
    ctx.fillRect(538, CLIP[0], 4, CLIP[1] - CLIP[0]);
    const show = D.progress(t, 10.8, 11.4) * (1 - D.progress(t, 19.3, 19.7));
    KEYS.forEach((key) => overlays(ctx, t, key, show));
    D.text(ctx, "Real play results · dots drawn by hand, not tracking data", 540, 1384, { size: 20, weight: 700, align: "center", alpha: show });
  }

  global.FeatureSplit = { render, targets, PLAY_WINDOW };
})(window);
