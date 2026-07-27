import shutil
from datetime import datetime
from pathlib import Path

from flask import current_app


def _get_database_path() -> Path:
    """Return the configured SQLite database path."""

    return Path(current_app.config["DATABASE_PATH"])


def _get_backup_directory() -> Path:
    """Return the configured backup directory."""

    backup_directory = Path(
        current_app.config["BACKUP_DIRECTORY"]
    )

    backup_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    return backup_directory


def create_database_backup():
    """Create a timestamped copy of the SQLite database."""

    try:
        database_path = _get_database_path()
        backup_directory = _get_backup_directory()

        if not database_path.exists():
            return (
                False,
                "Database file was not found.",
                None,
            )

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        backup_filename = (
            f"finverse_backup_{timestamp}.db"
        )

        backup_path = (
            backup_directory / backup_filename
        )

        shutil.copy2(
            database_path,
            backup_path,
        )

        return (
            True,
            "Database backup created successfully.",
            backup_filename,
        )

    except Exception as error:
        current_app.logger.exception(
            "Database backup failed."
        )

        return (
            False,
            f"Backup failed: {error}",
            None,
        )


def list_database_backups():
    """Return available database backup files."""

    try:
        backup_directory = _get_backup_directory()

        backups = []

        for backup_path in backup_directory.glob(
            "*.db"
        ):
            file_stats = backup_path.stat()

            backups.append(
                {
                    "filename": backup_path.name,
                    "size": file_stats.st_size,
                    "created_at": datetime.fromtimestamp(
                        file_stats.st_mtime
                    ),
                }
            )

        backups.sort(
            key=lambda item: item["created_at"],
            reverse=True,
        )

        return backups

    except Exception:
        current_app.logger.exception(
            "Unable to list database backups."
        )

        return []


def restore_database_backup(
    filename: str,
):
    """Restore the database from a selected backup."""

    try:
        if not filename:
            return (
                False,
                "No backup file was selected.",
            )

        backup_directory = _get_backup_directory()
        database_path = _get_database_path()

        # Prevent directory traversal.
        safe_filename = Path(filename).name

        backup_path = (
            backup_directory / safe_filename
        )

        if not backup_path.exists():
            return (
                False,
                "Selected backup file does not exist.",
            )

        if backup_path.suffix.lower() != ".db":
            return (
                False,
                "Invalid backup file type.",
            )

        database_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        shutil.copy2(
            backup_path,
            database_path,
        )

        return (
            True,
            "Database restored successfully.",
        )

    except Exception as error:
        current_app.logger.exception(
            "Database restore failed."
        )

        return (
            False,
            f"Restore failed: {error}",
        )