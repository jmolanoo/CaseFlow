import os
from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import declarative_base, sessionmaker
from app.config import settings

connect_args = {}
is_sqlite = settings.DATABASE_URL.startswith("sqlite")
if is_sqlite:
    connect_args["check_same_thread"] = False

engine = create_engine(settings.DATABASE_URL, connect_args=connect_args)

if is_sqlite:
    @event.listens_for(engine, "connect")
    def _set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        if ":memory:" not in settings.DATABASE_URL:
            cursor.execute("PRAGMA journal_mode=WAL")
        cursor.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def _ensure_column(conn, table: str, column: str, ddl_type: str) -> None:
    res = conn.execute(text(f"PRAGMA table_info({table})")).fetchall()
    cols = [r[1] for r in res]
    if cols and column not in cols:
        conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} {ddl_type}"))
        conn.commit()


def init_db():
    Base.metadata.create_all(bind=engine)
    try:
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    except OSError:
        pass

    if not is_sqlite:
        return

    try:
        with engine.connect() as conn:
            _ensure_column(
                conn,
                "user_ai_credentials",
                "help_desk_id",
                "INTEGER REFERENCES help_desks(id) ON DELETE CASCADE",
            )
            _ensure_column(conn, "user_ai_credentials", "base_url", "VARCHAR(500)")
            _ensure_column(conn, "user_ai_credentials", "protocol", "VARCHAR(50) DEFAULT 'openai_compat'")
            _ensure_column(conn, "users", "google_id", "VARCHAR(255)")
            _ensure_column(conn, "users", "auth_provider", "VARCHAR(50) DEFAULT 'local'")
            _ensure_column(conn, "users", "is_verified", "BOOLEAN DEFAULT 1")
            _ensure_column(conn, "help_desk_members", "is_active", "BOOLEAN DEFAULT 1")
            _ensure_column(conn, "tickets", "updated_at", "DATETIME")
            _ensure_column(conn, "tickets", "first_response_at", "DATETIME")
            _ensure_column(conn, "tickets", "waiting_started_at", "DATETIME")
            _ensure_column(conn, "tickets", "total_waiting_seconds", "INTEGER DEFAULT 0")
            _ensure_column(conn, "tickets", "csat_rating", "INTEGER")
            _ensure_column(conn, "tickets", "csat_comment", "TEXT")
    except Exception as e:
        print(f"Notice during migration check: {e}")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
