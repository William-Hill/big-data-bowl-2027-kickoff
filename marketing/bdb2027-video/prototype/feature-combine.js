// Combine beats of the feature cut: the 4.47 hook, public measurement cards, and illustrative 10 Hz sprint samples.
(function (global) {
  "use strict";

  const D = global.Draw;
  const P = global.PublicFacts.player;
  const LANE = { left: 110, right: 930, y: 880 };
  const TAU = 0.7;
  // A smooth acceleration model that covers 40 yards in the listed 40 time. It is not his sensor data.
  const TOP_SPEED = 40 / (P.forty - TAU * (1 - Math.exp(-P.forty / TAU)));
  const yardsAt = (s) => TOP_SPEED * (s - TAU * (1 - Math.exp(-s / TAU)));
  const speedAt = (s) => TOP_SPEED * (1 - Math.exp(-s / TAU));
  const laneX = (s) => D.mix(LANE.left, LANE.right, D.clamp(yardsAt(s) / 40));
  const runSeconds = (t) => D.clamp((t - 0.2) * 1.75, 0, P.forty);
  const SAMPLES = Array.from({ length: Math.floor(P.forty * 10) + 1 }, (_, k) => k / 10);

  function lane(ctx, t, alpha) {
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.strokeStyle = "rgba(226, 236, 231, 0.3)";
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(LANE.left, LANE.y);
    ctx.lineTo(LANE.right, LANE.y);
    ctx.stroke();
    ctx.fillStyle = "rgba(226, 236, 231, 0.5)";
    for (let mark = 0; mark <= 4; mark += 1) {
      const x = D.mix(LANE.left, LANE.right, mark / 4);
      ctx.fillRect(x - 2, LANE.y - 16, 4, 32);
      D.text(ctx, `${mark * 10}`, x, LANE.y + 48, { size: 22, weight: 700, color: D.COLORS.muted, align: "center", font: D.MONO });
    }
    const s = runSeconds(t);
    const x = laneX(s);
    ctx.fillStyle = D.COLORS.hero;
    ctx.fillRect(LANE.left, LANE.y - 4, x - LANE.left, 8);
    if (t < 7.2) D.dot(ctx, x, LANE.y, { radius: 16, color: D.COLORS.hero });
    ctx.restore();
  }

  function hook(ctx, t) {
    const fade = 1 - D.progress(t, 9.6, 10.4);
    if (fade <= 0) return;
    ctx.save();
    ctx.globalAlpha = fade;
    D.text(ctx, `40-YARD DASH · ${P.combineYear} NFL COMBINE`, 110, 600, { size: 30, weight: 800, color: D.COLORS.muted });
    const s = runSeconds(t);
    D.text(ctx, s.toFixed(2), 100, 822, { size: 232, weight: 900, color: D.COLORS.hero, font: D.MONO });
    D.text(ctx, "s", 700, 822, { size: 90, weight: 800, color: D.COLORS.muted });
    lane(ctx, t, 1);
    const nameAlpha = D.progress(t, 0.1, 0.5) * (1 - D.progress(t, 6.8, 7.2));
    D.text(ctx, P.name, 110, 1010, { size: 60, weight: 900, alpha: nameAlpha });
    D.text(ctx, `${P.position} · ${P.school} · ${P.draft}`, 110, 1058, { size: 28, weight: 700, color: D.COLORS.offense, alpha: nameAlpha });
    ctx.restore();
  }

  function cards(ctx, t) {
    const alpha = D.progress(t, 3.0, 3.5) * (1 - D.progress(t, 6.8, 7.2));
    if (alpha <= 0) return;
    const items = [["VERTICAL", P.vertical], ["BROAD JUMP", P.broadJump], ["HT · WT", P.heightWeight]];
    items.forEach(([label, value], index) => {
      const arrive = D.progress(t, 3.0 + index * 0.18, 3.5 + index * 0.18);
      const x = 110 + index * 280, y = 1100 + (1 - arrive) * 40;
      ctx.save();
      ctx.globalAlpha = alpha * arrive;
      D.roundedRect(ctx, x, y, 260, 150, 22);
      ctx.fillStyle = D.COLORS.panel;
      ctx.fill();
      ctx.strokeStyle = D.COLORS.line;
      ctx.lineWidth = 3;
      ctx.stroke();
      D.text(ctx, label, x + 24, y + 48, { size: 24, weight: 800, color: D.COLORS.muted });
      D.text(ctx, value, x + 24, y + 112, { size: value.length > 8 ? 36 : 50, weight: 900, font: D.MONO });
      ctx.restore();
    });
    D.text(ctx, global.PublicFacts.attribution, 110, 1300, { size: 24, weight: 600, color: D.COLORS.muted, alpha });
  }

  // Sample k of the sprint as a canvas point, before the morph.
  const samplePoint = (k) => ({ x: laneX(SAMPLES[k]), y: LANE.y });

  function sensor(ctx, t) {
    const alpha = D.progress(t, 7.0, 7.4) * (1 - D.progress(t, 9.8, 10.2));
    if (alpha <= 0) return;
    const top = 1110, bottom = 1290;
    const maxSpeed = TOP_SPEED * 1.1;
    const plotX = (s) => D.mix(LANE.left, LANE.right, s / P.forty);
    const plotY = (v) => D.mix(bottom, top, v / maxSpeed);
    const drawn = D.progress(t, 7.2, 8.8);
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.strokeStyle = D.COLORS.offense;
    ctx.lineWidth = 4;
    ctx.beginPath();
    for (let s = 0; s <= P.forty * drawn; s += 0.05) {
      if (s === 0) ctx.moveTo(plotX(s), plotY(speedAt(s)));
      else ctx.lineTo(plotX(s), plotY(speedAt(s)));
    }
    ctx.stroke();
    D.text(ctx, "speed (model) →", LANE.left, top - 14, { size: 22, weight: 700, color: D.COLORS.muted });
    D.text(ctx, "time →", LANE.right, bottom + 34, { size: 22, weight: 700, color: D.COLORS.muted, align: "right" });
    D.pill(ctx, "ILLUSTRATIVE 10 Hz SAMPLES · NOT HIS SENSOR DATA", LANE.left, 1364, { size: 22, color: D.COLORS.caution });
    ctx.restore();
  }

  // Dots that sit on the lane at 10 Hz, then fly to the players' spots on the field.
  function samples(ctx, t, targetFor) {
    if (t < 7.0 || t > 11.6) return;
    const step = 2;
    for (let k = 0, index = 0; k < SAMPLES.length && index < 22; k += step, index += 1) {
      const appear = D.progress(t, 7.0 + k * 0.03, 7.25 + k * 0.03);
      const fly = D.progress(t, 9.6 + index * 0.04, 11.0 + index * 0.04);
      const from = samplePoint(k);
      const to = targetFor(index);
      D.dot(ctx, D.mix(from.x, to.x, fly), D.mix(from.y, to.y, fly), {
        radius: D.mix(9, to.radius, fly),
        color: fly < 0.5 ? D.COLORS.hero : to.color,
        alpha: appear * (1 - D.progress(t, 11.2, 11.6)),
      });
    }
  }

  global.FeatureCombine = { hook, cards, sensor, samples, LANE };
})(window);
