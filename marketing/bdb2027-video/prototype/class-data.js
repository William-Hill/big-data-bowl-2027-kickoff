// Real 2025 NFL Combine 40-yard times by position, with no names: nflverse combine release, CC BY 4.0.
//   https://github.com/nflverse/nflverse-data/releases/tag/combine  (season 2025, rows with a 40 time)
// Players A and B are two real 2025 rookie edge rushers, anonymized: no names, teams, dates, or draft slots.
// Their 40 times are from the same combine file. Sacks, QB hits, and plays are from nflverse play-by-play 2025 (CC BY 4.0).
(function (global) {
  "use strict";

  global.ClassData = {
    attribution: "40 times and plays: nflverse, CC BY 4.0",
    season: 2025,
    count: 201,
    rows: [
      ["WR", [4.29, 4.3, 4.34, 4.34, 4.36, 4.37, 4.37, 4.37, 4.39, 4.39, 4.4, 4.4, 4.4, 4.41, 4.41, 4.42, 4.43, 4.43, 4.44, 4.44, 4.46, 4.46, 4.46, 4.47, 4.48, 4.49, 4.5, 4.51, 4.51, 4.54, 4.56, 4.57, 4.57, 4.57, 4.58, 4.59, 4.61, 4.61, 4.7]],
      ["CB", [4.28, 4.3, 4.33, 4.35, 4.36, 4.39, 4.39, 4.4, 4.41, 4.43, 4.43, 4.44, 4.45, 4.45, 4.48, 4.48, 4.49, 4.5, 4.5, 4.53, 4.53, 4.56, 4.56, 4.59]],
      ["RB", [4.32, 4.38, 4.39, 4.4, 4.41, 4.42, 4.43, 4.43, 4.44, 4.44, 4.45, 4.46, 4.46, 4.48, 4.51, 4.52, 4.54, 4.55, 4.57, 4.57, 4.58, 4.6, 4.61, 4.62]],
      ["SAF", [4.37, 4.38, 4.41, 4.42, 4.45, 4.45, 4.48, 4.49, 4.49, 4.5, 4.5, 4.55, 4.57, 4.57, 4.59]],
      ["LB", [4.46, 4.48, 4.52, 4.52, 4.53, 4.58, 4.58, 4.58, 4.6, 4.6, 4.63, 4.63, 4.63, 4.69, 4.73, 4.82]],
      ["QB", [4.59, 4.63, 4.76]],
      ["EDGE", [4.47, 4.56, 4.57, 4.59, 4.6, 4.62, 4.67, 4.68, 4.68, 4.69, 4.69, 4.69, 4.72, 4.73, 4.77, 4.78, 4.78, 4.88]],
      ["TE", [4.63, 4.65, 4.69, 4.7, 4.7, 4.71, 4.74, 4.74, 4.75, 4.81, 4.82, 4.84, 4.88, 4.91]],
      ["C", [4.84, 5.02, 5.05, 5.11, 5.45]],
      ["DT", [4.83, 4.86, 4.86, 4.94, 4.95, 4.95, 4.95, 5.03, 5.09, 5.09, 5.11, 5.14, 5.14, 5.15, 5.15, 5.16, 5.17, 5.37, 5.39]],
      ["G", [4.97, 5.01, 5.04, 5.1, 5.11, 5.17, 5.2, 5.24, 5.24, 5.38]],
      ["OT", [4.91, 4.95, 4.98, 5.01, 5.05, 5.12, 5.14, 5.16, 5.18, 5.21, 5.26, 5.27, 5.29, 5.33]],
    ],
    question: [
      "\u201cUncover non-obvious linkages between",
      "Combine sensor tracking and regular-season",
      "NFL game performance.\u201d",
    ],
    questionSource: "NFL Big Data Bowl 2027 overview on Kaggle",
    players: {
      A: { label: "PLAYER A", position: "EDGE", forty: 4.59, sacks: "1", hits: "4", situation: "2ND & 9", result: "SACK  -6 YDS", firstDown: 9, yardsToGoal: 70 },
      B: { label: "PLAYER B", position: "EDGE", forty: 4.78, sacks: "2", hits: "5", situation: "3RD & 5", result: "SPLIT SACK  -10 YDS", firstDown: 5, yardsToGoal: 24 },
    },
  };
})(window);
