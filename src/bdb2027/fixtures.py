"""Synthetic Big Data Bowl 2027 fixture files.

The fixture files copy the column layout of the competition files, but every player, game, and measurement is fictional.
They let attendees test code before they download the licensed competition data.
"""

ROOKIE_A = "50001"
ROOKIE_B = "50002"
ROOKIE_C = "50003"
ROOKIE_D = "50004"
ROOKIE_E = "50005"
VETERAN = "40009"
GAME_2023 = "2023091000"
GAME_2024 = "2024090800"
FIRST_PLAY = "55"
SECOND_PLAY = "77"
PASS_RUSH_DRILL = "PASS_RUSH_DRILL"

PLAYERS_CSV = (
    '"nfl_id","display_name","draft_year","nfl_position","birth_date","college_name","college_conference",'
    '"draft_round","draft_pick_within_round","draft_overall_pick"\n'
    f'{ROOKIE_A},"Test Rookie A",2023,"EDGE","2001-01-01","Test U","Test Conference",1,3,3\n'
    f'{ROOKIE_B},"Test Rookie B",2024,"WR","2002-02-02","Test U","Test Conference",NA,NA,NA\n'
    f'{ROOKIE_C},"Test Rookie C",2023,"EDGE","2001-03-03","Test U","Test Conference",2,8,40\n'
    f'{ROOKIE_D},"Test Rookie D",2023,"DT","2001-04-04","Test U","Test Conference",3,9,73\n'
    f'{ROOKIE_E},"Test Rookie E",2023,"EDGE","2001-05-05","Test U","Test Conference",NA,NA,NA\n'
)
COMBINE_RESULTS_CSV = (
    '"draft_year","nfl_id","combine_position","forty","vertical"\n'
    f'2023,{ROOKIE_A},"DL",4.78,32.5\n'
    f'2024,{ROOKIE_B},"WR",NA,35\n'
    f'2023,{ROOKIE_C},"DL",4.91,30.0\n'
    f'2023,{ROOKIE_D},"DL",5.08,28.5\n'
    f'2023,{ROOKIE_E},"DL",4.84,31.0\n'
)
GAMES_CSV = (
    '"game_id","game_key","season","season_type","week","home_team_abbr","visitor_team_abbr"\n'
    f'{GAME_2023},1,2023,"REG",1,"KC","DET"\n'
    f'{GAME_2024},2,2024,"REG",1,"BUF","MIA"\n'
)
CAREER_CSV = (
    '"nfl_id","career_offensive_snaps","career_defensive_snaps","career_games_started"\n'
    f'{ROOKIE_A},0,900,20\n'
    f'{ROOKIE_B},1200,0,15\n'
    f'{ROOKIE_C},0,700,9\n'
    f'{ROOKIE_D},0,820,12\n'
    f'{ROOKIE_E},0,410,2\n'
)
PLAYER_PLAY_CSV = (
    '"game_id","play_id","team_abbr","nfl_id","possession_team","team_coverage_man_zone","team_coverage_type",'
    '"coverage_assignment","coverage_assignment_at_snap","pass_result","play_nullified_by_penalty",'
    '"separation_at_pass_forward","player_get_off"\n'
    f'{GAME_2023},{FIRST_PLAY},"DET",{ROOKIE_A},"KC","MAN_COVERAGE","COVER_1_MAN","MAN","MAN","C","N",NA,0.82\n'
    f'{GAME_2023},{FIRST_PLAY},"KC",{VETERAN},"KC","MAN_COVERAGE","COVER_1_MAN",NA,NA,"C","N",2.1,NA\n'
    f'{GAME_2024},{SECOND_PLAY},"BUF",{ROOKIE_B},"BUF",NA,NA,NA,NA,NA,"N",2.4,NA\n'
    f'{GAME_2024},{SECOND_PLAY},"MIA",{ROOKIE_C},"BUF",NA,NA,NA,NA,"C","N",NA,0.88\n'
    f'{GAME_2024},{SECOND_PLAY},"MIA",{ROOKIE_D},"BUF",NA,NA,NA,NA,"C","N",NA,0.74\n'
    f'{GAME_2024},{SECOND_PLAY},"MIA",{ROOKIE_E},"BUF",NA,NA,NA,NA,"C","N",NA,0.80\n'
)


def pass_rush_attempt_rows(nfl_id, event_id, base_speed, speed_step):
    """Return one synthetic pass-rush attempt with a sharp turn and a controlled speed gain."""
    from datetime import datetime, timedelta

    start = datetime(2023, 3, 2, 18, 0, 0)
    lines = []
    for index in range(30):
        direction = 0 if index < 10 else 90 if index >= 15 else (index - 9) * 18
        speed = base_speed + index * speed_step
        instant = (start + timedelta(seconds=index / 10)).isoformat(timespec="milliseconds")
        x_position = 10.0 + index * 0.1
        lines.append(
            f"2023,{event_id},{nfl_id},PLAYER,{instant},SKILL_DRILLS_DL,{PASS_RUSH_DRILL},1,"
            f"{x_position:.1f},20.0,{speed:.2f},0.5,{speed / 10:.2f},{direction:.1f}\n"
        )
    return "".join(lines)


COMBINE_TRACKING_CSV = (
    "draft_year,event_id,nfl_id,entity_type,time,drill_type,drill_name,attempt,x,y,s,a,dis,dir\n"
    + f"2023,E1,{ROOKIE_A},PLAYER,2023-03-02T18:00:00.000,SKILL_DRILLS_DB,DB_W_DRILL,1,10.0,20.0,1.5,0.5,0.15,90.0\n"
    + f"2023,E1,{ROOKIE_A},PLAYER,2023-03-02T18:00:00.100,SKILL_DRILLS_DB,DB_W_DRILL,1,10.1,20.0,1.6,0.4,0.16,91.0\n"
    + pass_rush_attempt_rows(ROOKIE_A, "E10", 2.0, 0.05)
    + pass_rush_attempt_rows(ROOKIE_C, "E11", 1.8, 0.04)
    + pass_rush_attempt_rows(ROOKIE_D, "E12", 1.7, 0.07)
    + pass_rush_attempt_rows(ROOKIE_E, "E13", 1.9, 0.06)
    + f"2024,E2,{ROOKIE_B},PLAYER,2024-03-01T18:00:00.000,FORTY,FORTY_YARD_DASH,2,0.0,26.0,0.0,0.0,0.0,0.0\n"
    + f"2024,E3,{ROOKIE_B},BALL,2024-03-01T19:00:00.000,SKILL_DRILLS_WR,WR_GAUNTLET,1,12.0,22.0,8.0,1.0,0.8,90.0\n"
)
GAME_TRACKING_HEADER = '"game_id","play_id","nfl_id","time","x","y","s","a","dis","o","dir","event"\n'
GAME_TRACKING_2023_CSV = GAME_TRACKING_HEADER + (
    f'{GAME_2023},{FIRST_PLAY},{ROOKIE_A},"2023-09-10T17:00:00.000",30.0,20.0,0,0,0,90,180,"ball_snap"\n'
    f'{GAME_2023},{FIRST_PLAY},{ROOKIE_A},"2023-09-10T17:00:00.100",30.1,20.0,1.0,0.5,0.1,90,180,NA\n'
    f'{GAME_2023},{SECOND_PLAY},{VETERAN},"2023-09-10T17:05:00.000",50.0,25.0,0,0,0,270,0,NA\n'
)
GAME_TRACKING_2024_CSV = GAME_TRACKING_HEADER + (
    f'{GAME_2024},{SECOND_PLAY},{ROOKIE_B},"2024-09-08T17:00:00.000",60.0,30.0,2.0,1.0,0.2,0,90,NA\n'
)
GAME_TRACKING_2025_CSV = GAME_TRACKING_HEADER
SYNTHETIC_FILES = {
    "players.csv": PLAYERS_CSV,
    "combine_results.csv": COMBINE_RESULTS_CSV,
    "games.csv": GAMES_CSV,
    "player_career_successes.csv": CAREER_CSV,
    "player_play.csv": PLAYER_PLAY_CSV,
    "combine_tracking.csv": COMBINE_TRACKING_CSV,
    "game_tracking_2023.csv": GAME_TRACKING_2023_CSV,
    "game_tracking_2024.csv": GAME_TRACKING_2024_CSV,
    "game_tracking_2025.csv": GAME_TRACKING_2025_CSV,
}


def write_fixture_root(root):
    """Write the nine synthetic files under root/raw/bdb2027 and return root."""
    from pathlib import Path

    root = Path(root)
    directory = root / "raw" / "bdb2027"
    directory.mkdir(parents=True, exist_ok=True)
    for name, text in SYNTHETIC_FILES.items():
        (directory / name).write_text(text, encoding="utf-8")
    return root
