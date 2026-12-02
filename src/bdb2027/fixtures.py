"""Synthetic Big Data Bowl 2027 fixture files.

The fixture files copy the column layout of the competition files, but every player, game, and measurement is fictional.
They let attendees test code and practice reading sample size, confidence intervals, and the 40-yard-dash baseline
before downloading the licensed competition data.

Synthetic effect model (seeded, deterministic):
- 60 fictional players (`Test Player 001` .. `Test Player 060`) across DL, WR, TE, DB, and OL (12 each), drafted in
  2023-2025.
- Each player has a latent `turn_burst` trait and a partially independent `straight_speed` trait.
- Combine drill tracking gives each player a sharp turn whose post-turn speed gain scales with `turn_burst`.
- In `player_play.csv`, pass-rush `player_get_off` decreases with `turn_burst` plus noise (negative r, faster get-off),
  and route-runner `separation_at_pass_forward` increases with `turn_burst` plus noise (positive r, more separation).
"""
import random
from datetime import datetime, timedelta
from pathlib import Path

DEFAULT_SEED = 2027
PLAYER_COUNT = 60
PLAYERS_PER_GROUP = 12

ROOKIE_A = "50001"
ROOKIE_B = "50002"
ROOKIE_C = "50003"
ROOKIE_D = "50004"
ROOKIE_E = "50005"
VETERAN = "40009"
GAME_2023 = "2023091000"
GAME_2024 = "2024090800"
GAME_2025 = "2025090700"
FIRST_PLAY = "55"
SECOND_PLAY = "77"
PASS_RUSH_DRILL = "PASS_RUSH_DRILL"
WR_GAUNTLET_DRILL = "WR_GAUNTLET"
DB_W_DRILL = "DB_W_DRILL"
DB_TRANSITION_DRILL = "BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION"
OL_MIRROR_DRILL = "OL_MIRROR_DRILL"

GAMES = (
    (GAME_2023, 1, 2023, "REG", 1, "KC", "DET"),
    ("2023091700", 2, 2023, "REG", 2, "PHI", "MIN"),
    (GAME_2024, 3, 2024, "REG", 1, "BUF", "MIA"),
    ("2024091500", 4, 2024, "REG", 2, "BAL", "LV"),
    (GAME_2025, 5, 2025, "REG", 1, "SF", "LAR"),
    ("2025091400", 6, 2025, "REG", 2, "DAL", "NYG"),
)

GROUP_SPECS = {
    "DL": {"positions": ("EDGE", "DT"), "forty_mean": 4.82, "forty_sd": 0.14, "vert_mean": 31.5},
    "WR": {"positions": ("WR",), "forty_mean": 4.46, "forty_sd": 0.10, "vert_mean": 36.0},
    "TE": {"positions": ("TE",), "forty_mean": 4.68, "forty_sd": 0.12, "vert_mean": 34.0},
    "DB": {"positions": ("CB", "S"), "forty_mean": 4.47, "forty_sd": 0.10, "vert_mean": 36.5},
    "OL": {"positions": ("OT", "OG", "C"), "forty_mean": 5.18, "forty_sd": 0.14, "vert_mean": 28.0},
}

GROUP_ORDER = ("DL", "WR", "TE", "DB", "OL")
GAME_TRACKING_HEADER = '"game_id","play_id","nfl_id","time","x","y","s","a","dis","o","dir","event"\n'


def _build_players(rng):
    """Build 60 deterministic fictional players with latent movement traits."""
    players = []
    # Assign first 5 ids to preserve legacy test anchors (ROOKIE_A..E).
    anchors = [
        (ROOKIE_A, "DL", "EDGE", 2023, 1, 3, 3),
        (ROOKIE_B, "WR", "WR", 2024, None, None, None),
        (ROOKIE_C, "DL", "EDGE", 2023, 2, 8, 40),
        (ROOKIE_D, "DL", "DT", 2023, 3, 9, 73),
        (ROOKIE_E, "DL", "EDGE", 2023, None, None, None),
    ]
    counts = {group: 0 for group in GROUP_ORDER}
    draft_years = (2023, 2024, 2025)

    for index in range(PLAYER_COUNT):
        nfl_id = str(50001 + index)
        if index < len(anchors):
            _, group, position, draft_year, draft_round, pick_in_round, overall = anchors[index]
        else:
            group = next(g for g in GROUP_ORDER if counts[g] < PLAYERS_PER_GROUP)
            positions = GROUP_SPECS[group]["positions"]
            position = positions[counts[group] % len(positions)]
            draft_year = draft_years[index % len(draft_years)]
            if index % 7 == 0:
                draft_round = pick_in_round = overall = None
            else:
                draft_round = (index % 7) + 1
                pick_in_round = (index % 32) + 1
                overall = (draft_round - 1) * 32 + pick_in_round
        counts[group] += 1

        spec = GROUP_SPECS[group]
        turn_burst = rng.gauss(0.0, 1.0)
        straight_speed = 0.35 * turn_burst + math_sqrt_complement(0.35) * rng.gauss(0.0, 1.0)
        forty = None if nfl_id == ROOKIE_B or index % 15 == 14 else round(
            spec["forty_mean"] - spec["forty_sd"] * straight_speed, 2
        )
        vertical = round(spec["vert_mean"] + 2.2 * turn_burst + rng.gauss(0.0, 1.0), 1)
        players.append({
            "nfl_id": nfl_id,
            "display_name": f"Test Player {index + 1:03d}",
            "group": group,
            "nfl_position": position,
            "draft_year": draft_year,
            "birth_date": f"{draft_year - 22}-{(index % 12) + 1:02d}-{(index % 28) + 1:02d}",
            "draft_round": draft_round,
            "pick_in_round": pick_in_round,
            "overall": overall,
            "forty": forty,
            "vertical": vertical,
            "turn_burst": turn_burst,
            "straight_speed": straight_speed,
        })
    return players


def math_sqrt_complement(rho):
    """Return sqrt(1 - rho^2) for combining correlated standard normals."""
    return (1.0 - rho * rho) ** 0.5


def _na(value):
    return "NA" if value is None else str(value)


def _attempt_frames(draft_year, event_id, nfl_id, drill_type, drill_name, base_speed, post_turn_step):
    """Return one synthetic 10 Hz drill attempt with a sharp turn at frame 10."""
    start = datetime(draft_year, 3, 2, 18, 0, 0)
    lines = []
    for index in range(26):
        direction = 0.0 if index < 10 else 90.0 if index >= 14 else (index - 9) * 22.5
        if index <= 10:
            speed = max(1.2, base_speed + index * 0.14)
        else:
            speed = max(1.2, base_speed + 10 * 0.14 + (index - 10) * post_turn_step)
        instant = (start + timedelta(seconds=index / 10)).isoformat(timespec="milliseconds")
        x_pos = 10.0 + index * 0.12
        lines.append(
            f"{draft_year},{event_id},{nfl_id},PLAYER,{instant},{drill_type},{drill_name},1,"
            f"{x_pos:.2f},20.0,{speed:.2f},0.5,{speed / 10:.2f},{direction:.1f}\n"
        )
    return "".join(lines)


def _drills_for_player(player, group_index):
    """Return list of (drill_type, drill_name) assigned to a fictional player."""
    group = player["group"]
    drills = []
    if group == "DL":
        drills.append(("SKILL_DRILLS_DL", PASS_RUSH_DRILL))
        if group_index < 6:
            drills.append(("SKILL_DRILLS_OL", OL_MIRROR_DRILL))
    elif group == "WR":
        drills.append(("SKILL_DRILLS_WR", WR_GAUNTLET_DRILL))
        if group_index < 6:
            drills.append(("SKILL_DRILLS_DB", DB_W_DRILL))
    elif group == "TE":
        drills.append(("SKILL_DRILLS_WR", WR_GAUNTLET_DRILL))
        if group_index < 6:
            drills.append(("SKILL_DRILLS_DB", DB_TRANSITION_DRILL))
    elif group == "DB":
        drills.append(("SKILL_DRILLS_DB", DB_W_DRILL))
        drills.append(("SKILL_DRILLS_DB", DB_TRANSITION_DRILL))
    elif group == "OL":
        drills.append(("SKILL_DRILLS_OL", OL_MIRROR_DRILL))
        if group_index < 6:
            drills.append(("SKILL_DRILLS_DL", PASS_RUSH_DRILL))
    return drills


def build_synthetic_files(seed=DEFAULT_SEED):
    """Generate the nine synthetic competition CSVs deterministically."""
    rng = random.Random(seed)
    players = _build_players(rng)

    players_lines = [
        '"nfl_id","display_name","draft_year","nfl_position","birth_date","college_name","college_conference",'
        '"draft_round","draft_pick_within_round","draft_overall_pick"\n'
    ]
    combine_lines = ['"draft_year","nfl_id","combine_position","forty","vertical"\n']
    career_lines = ['"nfl_id","career_offensive_snaps","career_defensive_snaps","career_games_started"\n']

    for p in players:
        players_lines.append(
            f'{p["nfl_id"]},"{p["display_name"]}",{p["draft_year"]},"{p["nfl_position"]}",'
            f'"{p["birth_date"]}","Test U","Test Conference",'
            f'{_na(p["draft_round"])},{_na(p["pick_in_round"])},{_na(p["overall"])}\n'
        )
        combine_lines.append(
            f'{p["draft_year"]},{p["nfl_id"]},"{p["group"]}",{_na(p["forty"])},{p["vertical"]}\n'
        )
        off_snaps = 900 if p["group"] in ("WR", "TE", "OL") else 0
        def_snaps = 900 if p["group"] in ("DL", "DB") else 0
        career_lines.append(f'{p["nfl_id"]},{off_snaps},{def_snaps},12\n')

    games_lines = ['"game_id","game_key","season","season_type","week","home_team_abbr","visitor_team_abbr"\n']
    for game_id, game_key, season, season_type, week, home, visitor in GAMES:
        games_lines.append(f'{game_id},{game_key},{season},"{season_type}",{week},"{home}","{visitor}"\n')

    combine_tracking_lines = ["draft_year,event_id,nfl_id,entity_type,time,drill_type,drill_name,attempt,x,y,s,a,dis,dir\n"]
    group_counters = {group: 0 for group in GROUP_ORDER}
    event_counter = 100
    for p in players:
        g_idx = group_counters[p["group"]]
        group_counters[p["group"]] += 1
        for drill_type, drill_name in _drills_for_player(p, g_idx):
            event_counter += 1
            base_speed = max(1.5, 2.2 + 0.35 * p["straight_speed"] + rng.gauss(0.0, 0.15))
            post_step = max(0.03, 0.14 + 0.055 * p["turn_burst"] + rng.gauss(0.0, 0.015))
            combine_tracking_lines.append(
                _attempt_frames(p["draft_year"], f"E{event_counter}", p["nfl_id"], drill_type, drill_name, base_speed, post_step)
            )
    combine_tracking_lines.append(
        f"2024,E2,{ROOKIE_B},PLAYER,2024-03-01T18:00:00.000,FORTY,FORTY_YARD_DASH,2,0.0,26.0,0.0,0.0,0.0,0.0\n"
    )
    combine_tracking_lines.append(
        f"2024,E3,{ROOKIE_B},BALL,2024-03-01T19:00:00.000,SKILL_DRILLS_WR,{WR_GAUNTLET_DRILL},1,12.0,22.0,8.0,1.0,0.8,90.0\n"
    )

    player_play_lines = [
        '"game_id","play_id","team_abbr","nfl_id","possession_team","team_coverage_man_zone","team_coverage_type",'
        '"coverage_assignment","coverage_assignment_at_snap","pass_result","play_nullified_by_penalty",'
        '"separation_at_pass_forward","player_get_off"\n'
    ]
    # Keep anchor veteran row on GAME_2023 FIRST_PLAY.
    player_play_lines.append(
        f'{GAME_2023},{FIRST_PLAY},"KC",{VETERAN},"KC","MAN_COVERAGE","COVER_1_MAN",NA,NA,"C","N",2.10,NA\n'
    )
    anchor_plays = {
        (ROOKIE_A, GAME_2023): FIRST_PLAY,
        (ROOKIE_B, GAME_2024): SECOND_PLAY,
        (ROOKIE_C, GAME_2025): FIRST_PLAY,
    }
    play_id_counter = 100
    for p in players:
        eligible_games = [g for g in GAMES if g[2] >= p["draft_year"]]
        for game_id, _, _, _, _, home, visitor in eligible_games:
            for rep in range(3):
                play_id_counter += 1
                pid = anchor_plays.get((p["nfl_id"], game_id), str(play_id_counter)) if rep == 0 else str(play_id_counter)
                coverage = "MAN_COVERAGE" if (play_id_counter % 2 == 0) else "ZONE_COVERAGE"
                cov_type = "COVER_1_MAN" if coverage == "MAN_COVERAGE" else "COVER_3_ZONE"
                is_defense = p["group"] in ("DL", "DB")
                team = visitor if is_defense else home
                possession = home
                if p["group"] in ("DL", "OL"):
                    get_off = round(
                        max(0.45, 0.92 - 0.11 * p["turn_burst"] - 0.03 * p["straight_speed"] + rng.gauss(0.0, 0.14)), 3
                    )
                    sep = "NA"
                else:
                    get_off = "NA"
                    sign = 1.0 if p["group"] in ("WR", "TE") else -1.0
                    sep_val = max(0.3, 2.35 + sign * (0.45 * p["turn_burst"] + 0.14 * p["straight_speed"]) + rng.gauss(0.0, 0.65))
                    sep = f"{sep_val:.2f}"
                player_play_lines.append(
                    f'{game_id},{pid},"{team}",{p["nfl_id"]},"{possession}","{coverage}","{cov_type}",'
                    f'NA,NA,"C","N",{sep},{get_off}\n'
                )

    game_tracking_2023 = GAME_TRACKING_HEADER + (
        f'{GAME_2023},{FIRST_PLAY},{ROOKIE_A},"2023-09-10T17:00:00.000",30.0,20.0,0,0,0,90,180,"ball_snap"\n'
        f'{GAME_2023},{FIRST_PLAY},{ROOKIE_A},"2023-09-10T17:00:00.100",30.1,20.0,1.0,0.5,0.1,90,180,NA\n'
        f'{GAME_2023},{SECOND_PLAY},{VETERAN},"2023-09-10T17:05:00.000",50.0,25.0,0,0,0,270,0,NA\n'
    )
    game_tracking_2024 = GAME_TRACKING_HEADER + (
        f'{GAME_2024},{SECOND_PLAY},{ROOKIE_B},"2024-09-08T17:00:00.000",60.0,30.0,2.0,1.0,0.2,0,90,NA\n'
    )
    game_tracking_2025 = GAME_TRACKING_HEADER + (
        f'{GAME_2025},{FIRST_PLAY},{ROOKIE_C},"2025-09-07T17:00:00.000",40.0,22.0,1.5,0.6,0.15,90,180,"ball_snap"\n'
    )

    return {
        "players.csv": "".join(players_lines),
        "combine_results.csv": "".join(combine_lines),
        "games.csv": "".join(games_lines),
        "player_career_successes.csv": "".join(career_lines),
        "player_play.csv": "".join(player_play_lines),
        "combine_tracking.csv": "".join(combine_tracking_lines),
        "game_tracking_2023.csv": game_tracking_2023,
        "game_tracking_2024.csv": game_tracking_2024,
        "game_tracking_2025.csv": game_tracking_2025,
    }


SYNTHETIC_FILES = build_synthetic_files()


def write_fixture_root(root, seed=DEFAULT_SEED):
    """Write the nine synthetic files under root/raw/bdb2027 and return root."""
    files = SYNTHETIC_FILES if seed == DEFAULT_SEED else build_synthetic_files(seed=seed)
    root = Path(root)
    directory = root / "raw" / "bdb2027"
    directory.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (directory / name).write_text(text, encoding="utf-8")
    return root
