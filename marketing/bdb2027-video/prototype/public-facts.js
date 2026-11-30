// Public facts for the feature cut. Values come from nflverse releases (CC BY 4.0), not from Big Data Bowl competition files.
//   combine.csv:            https://github.com/nflverse/nflverse-data/releases/tag/combine
//   play_by_play_2025.csv:  https://github.com/nflverse/nflverse-data/releases/tag/pbp
(function (global) {
  "use strict";

  global.PublicFacts = {
    attribution: "Combine and play facts: nflverse, CC BY 4.0",
    question: [
      "\u201cUncover non-obvious linkages between",
      "Combine sensor tracking and regular-season",
      "NFL game performance.\u201d",
    ],
    questionSource: "NFL Big Data Bowl 2027 overview on Kaggle",
    player: {
      name: "JAMES PEARCE JR.",
      shortName: "J. PEARCE JR.",
      jersey: "27",
      position: "EDGE",
      school: "TENNESSEE",
      draft: "R1 · PICK 26 · ATL",
      combineYear: 2025,
      forty: 4.47,
      vertical: "31 in",
      broadJump: "10' 3\"",
      heightWeight: "6' 5\" · 245",
    },
    play: {
      label: "2025 · WEEK 10 · ATL at IND",
      clock: "Q3 10:28",
      situation: "3RD & 13 · ATL 23",
      yardsToGoal: 23,
      firstDown: 13,
      sackYards: -12,
      fumbleTouchedYards: -18,
      recoveryYards: -21,
      epa: -3.97,
      recoveredBy: "11",
    },
    season: { label: "2025 REGULAR SEASON", sacks: "10.5", source: "nflverse play-by-play" },
  };
})(window);
