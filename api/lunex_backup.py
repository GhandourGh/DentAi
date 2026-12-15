"""Operator-only SQLite snapshots. Run with python -m api.lunex_backup."""

import argparse
import os
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path

from api.lunex import DB


def verify(connection):
    tables = {row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    if not {"businesses", "owners", "sessions", "conversations", "leads", "appointments"} <= tables:
        raise ValueError("This is not a Lunex database.")
    if connection.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
        raise ValueError("The database failed its integrity check.")
    if connection.execute("PRAGMA foreign_key_check").fetchone():
        raise ValueError("The database contains broken references.")
    return tables


def copy_database(source: Path, destination: Path, *, restoring: bool):
    source = source.expanduser().resolve(strict=True)
    destination = destination.expanduser().absolute()
    for suffix in ("", "-wal", "-shm", "-journal"):
        if os.path.lexists(str(destination) + suffix):
            raise FileExistsError("Choose a new destination with no existing database or sidecar files.")
    with tempfile.TemporaryDirectory(prefix=".lunex-copy-", dir=destination.parent) as directory:
        temporary = Path(directory) / "snapshot.sqlite3"
        # Exclusive creation sets restrictive permissions before SQLite writes any customer data.
        with os.fdopen(os.open(temporary, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb"):
            pass
        with closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True, timeout=5)) as original:
            with closing(sqlite3.connect(temporary, timeout=5)) as snapshot:
                # The SQLite backup API copies a consistent snapshot, including committed WAL changes.
                original.backup(snapshot)
                tables = verify(snapshot)
                with snapshot:
                    if "rate_limit_hits" in tables:
                        snapshot.execute("DELETE FROM rate_limit_hits")
                    if restoring:
                        for table in ("sessions", "team_invites", "password_resets"):
                            if table in tables:
                                snapshot.execute(f"DELETE FROM {table}")
                        snapshot.execute("UPDATE conversations SET busy=0")
                snapshot.execute("PRAGMA journal_mode=DELETE").fetchone()
                verify(snapshot)
        with temporary.open("rb") as file:
            os.fsync(file.fileno())
        # Publishing the checked file with a hard link is atomic and never replaces an existing path.
        os.link(temporary, destination)
    return destination


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest="command", required=True)
    backup = subcommands.add_parser("backup", help="Snapshot the active Lunex database to a new file.")
    backup.add_argument("destination", type=Path)
    backup.add_argument("--source", type=Path, default=DB)
    restore = subcommands.add_parser("restore", help="Restore a snapshot to a new database file.")
    restore.add_argument("source", type=Path)
    restore.add_argument("destination", type=Path)
    options = parser.parse_args(argv)
    try:
        path = copy_database(options.source, options.destination, restoring=options.command == "restore")
    except (OSError, sqlite3.Error, ValueError) as error:
        parser.exit(1, f"Lunex database copy failed: {error}\n")
    print(path)


if __name__ == "__main__":
    main()
