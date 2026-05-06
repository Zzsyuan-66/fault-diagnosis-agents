#!/usr/bin/env python3
"""Database backup and restore tool."""

import os
import shutil
from datetime import datetime
from pathlib import Path
from utils.logger import logger


def backup_database():
    logger.info("=" * 60)
    logger.info("Database Backup")
    logger.info("=" * 60)

    db_path = "data/industrial_fault.db"

    if not os.path.exists(db_path):
        logger.warning(f"Database file not found: {db_path}")
        logger.info("Run the system first to generate data")
        return False

    backup_dir = "backups"
    os.makedirs(backup_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_filename = f"industrial_fault_{timestamp}.db"
    backup_path = os.path.join(backup_dir, backup_filename)

    try:
        logger.info(f"\nBacking up: {db_path}")
        shutil.copy2(db_path, backup_path)

        size = os.path.getsize(backup_path)
        size_mb = size / (1024 * 1024)

        logger.info(f"[OK] Backup successful")
        logger.info(f"File: {backup_path}")
        logger.info(f"Size: {size_mb:.2f} MB")

        backups = sorted(Path(backup_dir).glob("*.db"))
        logger.info(f"\nExisting backups: {len(backups)}")

        for backup_file in backups[-5:]:
            backup_size = os.path.getsize(backup_file) / (1024 * 1024)
            logger.info(f"  - {backup_file.name} ({backup_size:.2f} MB)")

        if len(backups) > 10:
            logger.info(f"\nCleaning old backups...")
            for old_backup in backups[:-10]:
                os.remove(old_backup)
                logger.info(f"  Deleted: {old_backup.name}")

        logger.info("\n" + "=" * 60)
        return True

    except Exception as e:
        logger.error(f"[FAIL] Backup error: {str(e)}")
        return False


def restore_database(backup_file: str):
    logger.info("=" * 60)
    logger.info("Database Restore")
    logger.info("=" * 60)

    if not os.path.exists(backup_file):
        logger.error(f"Backup file not found: {backup_file}")
        return False

    db_path = "data/industrial_fault.db"

    try:
        if os.path.exists(db_path):
            current_backup = f"{db_path}.before_restore"
            shutil.copy2(db_path, current_backup)
            logger.info(f"Current DB backed up to: {current_backup}")

        logger.info(f"\nRestoring from: {backup_file}")
        shutil.copy2(backup_file, db_path)

        logger.info(f"[OK] Restore successful")
        logger.info(f"Database: {db_path}")
        logger.info("\n" + "=" * 60)
        return True

    except Exception as e:
        logger.error(f"[FAIL] Restore error: {str(e)}")
        return False


def list_backups():
    backup_dir = "backups"

    if not os.path.exists(backup_dir):
        logger.info("No backups found")
        return []

    backups = sorted(Path(backup_dir).glob("*.db"), reverse=True)

    if not backups:
        logger.info("No backups found")
        return []

    logger.info("=" * 60)
    logger.info("Available backups:")
    logger.info("=" * 60)

    for i, backup_file in enumerate(backups, 1):
        size = os.path.getsize(backup_file) / (1024 * 1024)
        mtime = datetime.fromtimestamp(os.path.getmtime(backup_file))
        logger.info(f"{i}. {backup_file.name}")
        logger.info(f"   Size: {size:.2f} MB | Date: {mtime.strftime('%Y-%m-%d %H:%M:%S')}")

    logger.info("=" * 60)
    return backups


def main():
    import sys

    print("Database Backup Tool")

    if len(sys.argv) > 1:
        command = sys.argv[1]

        if command == "backup":
            success = backup_database()
            return 0 if success else 1

        elif command == "restore":
            if len(sys.argv) < 3:
                logger.error("Please specify backup file")
                logger.info("Usage: python backup_tool.py restore <backup_file>")
                return 1

            backup_file = sys.argv[2]
            success = restore_database(backup_file)
            return 0 if success else 1

        elif command == "list":
            list_backups()
            return 0

        else:
            logger.error(f"Unknown command: {command}")
            logger.info("Available: backup, restore, list")
            return 1
    else:
        logger.info("Running default: backup\n")
        success = backup_database()

        logger.info("""
Usage:
  python backup_tool.py backup                  # backup database
  python backup_tool.py restore <backup_file>   # restore from backup
  python backup_tool.py list                    # list backups
        """)

        return 0 if success else 1


if __name__ == "__main__":
    import sys
    exit_code = main()
    sys.exit(exit_code)
