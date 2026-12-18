import sys
from pathlib import Path

# Allow running directly as `python scripts/check_db.py` from `backend/`.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy.exc import SQLAlchemyError

from app.core.db import check_db_connection


def main() -> int:
    """Attempt a PostgreSQL connection and report only status or exception type."""
    try:
        check_db_connection()
    except (SQLAlchemyError, OSError, ValueError) as exc:
        orig_type = type(getattr(exc, "orig", None)).__name__
        if orig_type and orig_type != "NoneType":
            print(f"DB connection failed: {type(exc).__name__} ({orig_type})")
        else:
            print(f"DB connection failed: {type(exc).__name__}")
        return 1

    print("DB connection OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
