// Two real NFL wide receivers, anonymized: no names, teams, seasons, or draft slots on screen.
// Measurables: nflverse combine release (CC BY 4.0). Deep targets (20+ air yards) and QB baselines:
// nflverse play-by-play, 2016-2026 regular seasons (CC BY 4.0). Measurables are rounded on screen. Exploratory.
(function (global) {
  "use strict";

  global.ClassData = {
    attribution: "Combine and play-by-play: nflverse, CC BY 4.0",
    span: "2016–2026",
    pool: 114,
    colors: { A: "#ffd84d", B: "#e7b6ff" },
    measurables: [
      ["40-YARD DASH", "4.5 s", "4.5 s", "="],
      ["HEIGHT", "6'2\"", "6'3\"", "≈"],
      ["WEIGHT", "200 lb", "195 lb", "≈"],
      ["BROAD JUMP", "10'4\"", "10'4\"", "="],
      ["VERTICAL", "34.5\"", "37\"", "<"],
    ],
    question: [
      "\u201cUncover non-obvious linkages between",
      "Combine sensor tracking and regular-season",
      "NFL game performance.\u201d",
    ],
    questionSource: "NFL Big Data Bowl 2027 overview on Kaggle",
    players: {
      A: { label: "PLAYER A", forty: 4.5, made: 79, deep: 153, rate: 52, qbRate: 37, range: "44–59%" },
      B: { label: "PLAYER B", forty: 4.52, made: 23, deep: 63, rate: 37, qbRate: 36, range: "26–49%" },
    },
  };
})(window);
