"""Offline checks for the private runner. This module never invokes a provider."""

import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory


class ReadinessError(RuntimeError):
    pass


def read_api_key(path):
    """Read a mounted secret without placing its value in diagnostics."""
    try:
        with Path(path).open(encoding="utf-8") as secret:
            contents = secret.read(4097)
    except (OSError, UnicodeError):
        raise ReadinessError("Cannot read the API-key secret file") from None
    key = contents.strip()
    if not key or len(contents) > 4096 or any(character.isspace() for character in key):
        raise ReadinessError("API-key secret must contain one nonempty value")
    return key


def check_readiness(secret_file, data_dir):
    read_api_key(secret_file)
    # Check SQLite creation/commit on the intended filesystem without touching a run.
    try:
        with TemporaryDirectory(prefix="readiness-", dir=data_dir) as directory:
            with closing(sqlite3.connect(Path(directory) / "probe.sqlite")) as connection:
                with connection:
                    connection.execute("CREATE TABLE probe(value INTEGER)")
                    connection.execute("INSERT INTO probe VALUES (1)")
    except (OSError, sqlite3.Error):
        raise ReadinessError("Data directory must exist and support SQLite writes") from None
    return {"check": "offline_ready", "secret_file_readable": True,
            "storage_writable": True, "network_requests": 0,
            "key_validated_with_provider": False}


def main():
    parser = argparse.ArgumentParser(description="Check mounted secret and storage without network calls")
    parser.add_argument("--secret-file", default="/run/secrets/openrouter_api_key")
    parser.add_argument("--data-dir", default="/data")
    args = parser.parse_args()
    try:
        result = check_readiness(args.secret_file, args.data_dir)
    except ReadinessError as error:
        parser.exit(1, f"Readiness check failed: {error}\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
