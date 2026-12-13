"""Collect recruiting candidates without treating name matches as verified identities."""
import argparse
import json
import re
import shlex
import sys
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path
from urllib.request import urlopen

from bdb2027.files import PLAYERS_RELATIVE_PATH
from bdb2027.study_runner import PROJECT_ROOT, _digest, _json_digest, study_manifest
from bdb2027.tables import load_players

SOURCE = "https://github.com/sportsdataverse/sportsdataverse-data/releases/download/cfb_recruits"
PILOT = PROJECT_ROOT / "docs/pedigree-pilot.json"
COLUMNS = ["season", "recruit_id", "player_name", "stars", "grade", "position", "team"]


def _name(value):
    return re.sub(r"[^a-z0-9]", "", value.casefold())


def audit_pedigree(root, sources, pilot_path=PILOT):
    """Return local match candidates and source conflicts without NFL outcome data."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    pilot = json.loads(Path(pilot_path).read_text())
    manifest = study_manifest(root, pilot, pilot_path, input_files=(PLAYERS_RELATIVE_PATH,))
    manifest.update(method="Candidate identity and source checks; no NFL outcomes.", pyarrow_version=pa.__version__)
    players = load_players(root, columns=["display_name", "draft_year", "college_name", "college_conference"])
    profiles = {(row["name"], str(row["draft_year"])): row for row in pilot["profiles"]}
    if len(profiles) != len(pilot["profiles"]):
        raise ValueError("Pilot identities must be unique.")
    wanted = defaultdict(set)
    for key, player in players.items():
        if not key or not player["display_name"]:
            raise ValueError("Player identifiers and names must be present.")
        profile = profiles.get((player["display_name"], player["draft_year"]))
        for name in [player["display_name"], *(profile["aliases"] if profile else [])]:
            wanted[_name(name)].add(key)
    files = sorted(Path(sources).glob("cfb_recruits_*.parquet"))
    if not files:
        raise ValueError("No recruiting source files exist.")
    candidates, counts, candidate_users = defaultdict(list), Counter(), defaultdict(set)
    hashes = {path.name: _digest(path) for path in files}
    for path in files:
        file_year = int(path.stem.rsplit("_", 1)[1])
        seen = set()
        for batch in pq.ParquetFile(path).iter_batches(batch_size=1024, columns=COLUMNS):
            for row in batch.to_pylist():
                counts["source_rows"] += 1
                if row["season"] != file_year:
                    raise ValueError("The source season differs from its filename.")
                if not row["player_name"] or not row["recruit_id"]:
                    counts["missing_source_identity"] += 1
                    continue
                signature = json.dumps(row, sort_keys=True, allow_nan=False)
                if signature in seen:
                    counts["duplicate_source_rows"] += 1
                    continue
                seen.add(signature)
                counts["missing_star_rows"] += int(row["stars"] is None)
                for key in wanted.get(_name(row["player_name"]), ()):
                    if file_year >= int(players[key]["draft_year"]):
                        counts["candidate_not_before_draft"] += 1
                        continue
                    candidates[key].append({**row, "source_file": path.name})
                    candidate_users[(row["season"], str(row["recruit_id"]))].add(key)
    records, summary = [], Counter()
    for key, player in sorted(players.items()):
        matches = candidates[key]
        profile = profiles.get((player["display_name"], player["draft_year"]))
        issues = []
        if any(len(candidate_users[(row["season"], str(row["recruit_id"]))]) > 1 for row in matches):
            issues.append("source_identity_matches_multiple_nfl_players")
            summary["players_with_shared_candidates"] += 1
        if profile:
            expected = [row for row in matches if str(row["recruit_id"]) == profile["recruit_id"]
                        and row["season"] == profile["recruit_class"]]
            if not expected:
                issues.append("pilot_record_not_found")
            for row in expected:
                if row["stars"] != profile["stars"]:
                    issues.append("pilot_star_conflict_or_missing")
                if row["grade"] is None or abs(row["grade"] / 100 - profile["rating"]) > 0.0001:
                    issues.append("pilot_grade_conflict_or_missing")
            summary["source_checked_profiles"] += 1
            summary["profiles_with_source_conflicts"] += bool(issues)
        status = "unmatched" if not matches else "single_candidate" if len(matches) == 1 else "multiple_candidates"
        summary[status] += 1
        summary["with_school"] += bool(player["college_name"])
        summary["with_conference"] += bool(player["college_conference"])
        records.append({
            **player, "nfl_id": key, "status": status, "candidates": matches,
            "source_checked_profile": profile, "issues": issues, "ready_for_model": False,
        })
    after = study_manifest(root, pilot, pilot_path, input_files=(PLAYERS_RELATIVE_PATH,))
    for key in ("input_sha256", "source_sha256", "plan_file_sha256", "git_revision"):
        if manifest[key] != after[key]:
            raise ValueError("The player data, source, or pilot changed during the audit.")
    if any(hashes[path.name] != _digest(path) for path in files):
        raise ValueError("A recruiting source changed during the audit.")
    return {
        "purpose": "Identity and source audit only. No NFL performance outcome enters this report.",
        "summary": {"players": len(players), **dict(summary), **dict(counts)},
        "records": records, "source_sha256": hashes,
        "manifest": manifest,
        "source_url": SOURCE, "publisher_license": "CC-BY-4.0",
        "recruit_type": "Not present in the bulk schema; do not assume HighSchool.",
        "name_rule": "Ignore case and punctuation. Apply only the explicitly sourced aliases. Preserve all candidates.",
        "source_years": [int(path.stem.rsplit("_", 1)[1]) for path in files],
        "human_review": "pending",
    }


def _download(directory):
    directory.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for year in range(2010, 2023):
        name = f"cfb_recruits_{year}.parquet"
        path = directory / name
        if not path.exists():
            with urlopen(f"{SOURCE}/{name}", timeout=60) as response:
                content = response.read()
            path.write_bytes(content)
        manifest[name] = {"url": f"{SOURCE}/{name}", "sha256": _digest(path)}
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", required=True)
    parser.add_argument("--output", default=str(PROJECT_ROOT / "outputs/pedigree"))
    parser.add_argument("--download", action="store_true")
    arguments = parser.parse_args()
    destination = Path(arguments.output)
    sources = destination / "inputs"
    if arguments.download:
        downloads = _download(sources)
        (destination / "downloads.json").write_text(json.dumps(downloads, indent=2) + "\n")
    report = audit_pedigree(arguments.data_root, sources)
    run_id = _json_digest(report)[:16]
    report["audited_at"] = datetime.now(UTC).isoformat()
    report["command"] = f"PYTHONPATH={shlex.quote(str(PROJECT_ROOT / 'src'))} " + shlex.join([
        sys.executable, "-m", "bdb2027.pedigree", "--data-root", str(Path(arguments.data_root).resolve()),
        "--output", str(destination.resolve()),
    ] + (["--download"] if arguments.download else []))
    run_folder = destination / run_id
    run_folder.mkdir(parents=True, exist_ok=True)
    (run_folder / "audit.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(json.dumps({"folder": str(run_folder), **report["summary"]}, indent=2))
