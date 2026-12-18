from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import CheckConstraint, UniqueConstraint
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.orm import Session

from app.core.db import Base, engine
from app.modules.auth.models import OtpCode, RefreshToken
from app.modules.users.models import BuyerProfile, FarmerProfile, User

EXPECTED_TABLES = {
    "users",
    "farmer_profiles",
    "buyer_profiles",
    "otp_codes",
    "refresh_tokens",
}

_ = (User, FarmerProfile, BuyerProfile, OtpCode, RefreshToken)


def _unique_column_sets(table_name: str) -> set[tuple[str, ...]]:
    table = Base.metadata.tables[table_name]
    uniques: set[tuple[str, ...]] = set()
    for constraint in table.constraints:
        if isinstance(constraint, UniqueConstraint):
            uniques.add(tuple(col.name for col in constraint.columns))
    for col in table.columns:
        if col.unique:
            uniques.add((col.name,))
    return uniques


def _make_user(phone: str = "+910000009001", role: str = "farmer") -> User:
    return User(
        phone=phone,
        name="Test User",
        role=role,
        state="Maharashtra",
        district="Nashik",
        locality="Niphad",
    )


def _open_rollback_session() -> Session:
    try:
        conn = engine.connect()
    except OperationalError:
        pytest.skip("PostgreSQL not reachable for live constraint test")
    trans = conn.begin()
    session = Session(bind=conn, join_transaction_mode="create_savepoint")
    session.info["_test_conn"] = conn
    session.info["_test_trans"] = trans
    return session


def _close_rollback_session(session: Session) -> None:
    trans = session.info.pop("_test_trans")
    conn = session.info.pop("_test_conn")
    session.close()
    trans.rollback()
    conn.close()


def test_only_phase_2_task_1_tables_exist_in_metadata() -> None:
    """Verify exactly the 5 required tables and base columns are declared."""
    assert set(Base.metadata.tables.keys()) == EXPECTED_TABLES
    for table_name in EXPECTED_TABLES:
        cols = Base.metadata.tables[table_name].columns
        assert {"id", "created_at", "updated_at"}.issubset(cols.keys())


def test_constraints_and_indexes_declared_in_metadata() -> None:
    """Verify unique, check, foreign key, and index definitions match DATABASE.md."""
    users = Base.metadata.tables["users"]
    assert ("phone",) in _unique_column_sets("users")
    checks = [c.name for c in users.constraints if isinstance(c, CheckConstraint)]
    assert "ck_users_role" in checks

    assert ("user_id",) in _unique_column_sets("farmer_profiles")
    assert ("user_id",) in _unique_column_sets("buyer_profiles")
    assert ("token_hash",) in _unique_column_sets("refresh_tokens")

    otp_indexes = {
        idx.name: [col.name for col in idx.columns]
        for idx in Base.metadata.tables["otp_codes"].indexes
    }
    assert otp_indexes["ix_otp_codes_phone_created_at"] == ["phone", "created_at"]


def test_duplicate_phone_raises_integrity_error() -> None:
    """Database rejects two users with the same phone number."""
    session = _open_rollback_session()
    try:
        session.add(_make_user(phone="+910000009010"))
        session.flush()
        session.add(_make_user(phone="+910000009010"))
        with pytest.raises(IntegrityError):
            session.flush()
    finally:
        _close_rollback_session(session)


def test_invalid_role_raises_integrity_error() -> None:
    """Database rejects user roles outside farmer/buyer/transporter."""
    session = _open_rollback_session()
    try:
        session.add(_make_user(phone="+910000009011", role="admin"))
        with pytest.raises(IntegrityError):
            session.flush()
    finally:
        _close_rollback_session(session)


def test_duplicate_farmer_profile_user_id_raises_integrity_error() -> None:
    """Database enforces 1-to-1 farmer_profiles per user."""
    session = _open_rollback_session()
    try:
        user = _make_user(phone="+910000009012", role="farmer")
        session.add(user)
        session.flush()
        session.add(FarmerProfile(user_id=user.id, farm_name="A"))
        session.flush()
        session.add(FarmerProfile(user_id=user.id, farm_name="B"))
        with pytest.raises(IntegrityError):
            session.flush()
    finally:
        _close_rollback_session(session)


def test_duplicate_refresh_token_hash_raises_integrity_error() -> None:
    """Database enforces unique refresh_tokens.token_hash."""
    session = _open_rollback_session()
    try:
        user = _make_user(phone="+910000009013", role="buyer")
        session.add(user)
        session.flush()
        expires = datetime.now(UTC) + timedelta(days=7)
        session.add(
            RefreshToken(user_id=user.id, token_hash="dup-hash-1", expires_at=expires)
        )
        session.flush()
        session.add(
            RefreshToken(user_id=user.id, token_hash="dup-hash-1", expires_at=expires)
        )
        with pytest.raises(IntegrityError):
            session.flush()
    finally:
        _close_rollback_session(session)
