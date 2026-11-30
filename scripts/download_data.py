#!/usr/bin/env python3
"""Download and extract the nine NFL Big Data Bowl 2027 competition files."""
import argparse
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path, PurePosixPath

from bdb2027.config import data_root, load_dotenv
from bdb2027.data_map import COMPETITION_FILE_NAMES, COMPETITION_SLUG, RAW_DIRECTORY

KAGGLE_USERNAME_VARIABLE = "KAGGLE_USERNAME"
KAGGLE_KEY_VARIABLE = "KAGGLE_KEY"
KAGGLE_API_TOKEN_VARIABLE = "KAGGLE_API_TOKEN"
DOWNLOAD_DIRECTORY = "raw/bdb2027-download"
ZIP_FILE_NAME = f"{COMPETITION_SLUG}.zip"
COPY_CHUNK_BYTES = 1024 * 1024
PARTIAL_SUFFIX = ".partial"


class KaggleDownloadError(RuntimeError):
    """The download or extraction did not produce the expected files."""


def download_environment():
    """Return the Kaggle CLI environment for one explicit credential mode."""
    load_dotenv()
    environment = dict(os.environ)
    if os.environ.get(KAGGLE_API_TOKEN_VARIABLE):
        return environment
    if os.environ.get(KAGGLE_USERNAME_VARIABLE) and os.environ.get(KAGGLE_KEY_VARIABLE):
        return environment
    raise KaggleDownloadError(
        f"Set {KAGGLE_API_TOKEN_VARIABLE}, or set {KAGGLE_USERNAME_VARIABLE} and {KAGGLE_KEY_VARIABLE}, in .env."
    )


def kaggle_executable():
    """Return the Kaggle CLI path."""
    local = Path(sys.executable).with_name("kaggle")
    if local.is_file():
        return str(local)
    found = shutil.which("kaggle")
    if found:
        return found
    fallback = Path.home() / ".local" / "bin" / "kaggle"
    if fallback.is_file():
        return str(fallback)
    raise KaggleDownloadError("Install the Kaggle CLI first: python3 -m pip install kaggle")


def safe_member_name(member_name):
    """Return a safe zip member file name."""
    pure_path = PurePosixPath(member_name)
    if pure_path.is_absolute() or ".." in pure_path.parts:
        raise KaggleDownloadError(f"The zip member {member_name!r} has an unsafe path.")
    return pure_path.name


def expected_members(zip_archive):
    """Return zip members for the expected competition files."""
    members = {}
    for member in zip_archive.infolist():
        name = safe_member_name(member.filename)
        if name in COMPETITION_FILE_NAMES and not member.is_dir():
            members[name] = member
    missing = sorted(set(COMPETITION_FILE_NAMES) - set(members))
    if missing:
        raise KaggleDownloadError(f"The zip has no member for {', '.join(missing)}.")
    return members


def extract_competition_files(zip_path, raw_directory):
    """Extract expected files atomically enough for a workshop download."""
    raw_directory = Path(raw_directory)
    raw_directory.mkdir(parents=True, exist_ok=True)
    written = []
    with zipfile.ZipFile(zip_path) as zip_archive:
        for name, member in sorted(expected_members(zip_archive).items()):
            target = raw_directory / name
            partial = raw_directory / f"{name}{PARTIAL_SUFFIX}"
            try:
                with zip_archive.open(member) as source, partial.open("wb") as destination:
                    shutil.copyfileobj(source, destination, COPY_CHUNK_BYTES)
                os.replace(partial, target)
            except BaseException:
                partial.unlink(missing_ok=True)
                raise
            written.append(target)
    return written


def parse_arguments(argument_list):
    """Return parsed command line arguments."""
    parser = argparse.ArgumentParser(description="Download the Big Data Bowl 2027 competition files.")
    parser.add_argument("--data-root", default=None, help="data root containing raw/bdb2027 (default: BDB2027_DATA_ROOT or data)")
    parser.add_argument("--keep-zip", action="store_true", help="keep the downloaded zip")
    parser.add_argument("--skip-download", action="store_true", help="extract an existing zip")
    return parser.parse_args(argument_list)


def main(argument_list=None):
    """Download, extract, and print file sizes. Return a process exit code."""
    arguments = parse_arguments(argument_list)
    root = data_root(arguments.data_root)
    download_directory = root / DOWNLOAD_DIRECTORY
    download_directory.mkdir(parents=True, exist_ok=True)
    try:
        if not arguments.skip_download:
            command = [kaggle_executable(), "competitions", "download", COMPETITION_SLUG, "-p", str(download_directory)]
            completed = subprocess.run(command, env=download_environment(), check=False)
            if completed.returncode != 0:
                raise KaggleDownloadError(f"The Kaggle download failed with exit code {completed.returncode}.")
        zip_path = download_directory / ZIP_FILE_NAME
        written = extract_competition_files(zip_path, root / RAW_DIRECTORY)
    except (KaggleDownloadError, zipfile.BadZipFile, FileNotFoundError) as error:
        print(f"Download failed: {error}", file=sys.stderr)
        return 1
    for path in written:
        print(f"{path.relative_to(root).as_posix()}: {path.stat().st_size} bytes")
    if not arguments.keep_zip:
        zip_path.unlink(missing_ok=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
