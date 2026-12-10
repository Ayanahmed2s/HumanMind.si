import json
import sqlite3
from datetime import datetime, timezone

DB_PATH = "audit.db"

def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row      # rows behave like dicts
    return conn

def init_db():
    conn = _connect()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS audit_log (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            ts           TEXT NOT NULL,
            user         TEXT NOT NULL,
            question     TEXT NOT NULL,
            sources      TEXT,
            depts        TEXT,
            distances    TEXT,
            num_chunks   INTEGER,
            answer       TEXT,
            chunk_size   INTEGER,
            overlap      INTEGER,
            k            INTEGER,
            latency_ms   INTEGER
        )
    """)
    conn.commit()
    conn.close()

def log_query(user, question, metas, dists, answer, size, overlap, k, latency_ms):
    conn = _connect()
    conn.execute(
        """INSERT INTO audit_log
           (ts, user, question, sources, depts, distances, num_chunks,
            answer, chunk_size, overlap, k, latency_ms)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            datetime.now(timezone.utc).isoformat(timespec="seconds"),
            user,
            question,
            json.dumps(sorted({m["source"] for m in metas})),
            json.dumps(sorted({m["dept"] for m in metas})),
            json.dumps([round(d, 3) for d in dists]),
            len(metas),
            answer,
            size, overlap, k, latency_ms,
        ),
    )
    conn.commit()
    conn.close()

def fetch_logs(user=None, limit=200):
    conn = _connect()
    if user:
        rows = conn.execute(
            "SELECT * FROM audit_log WHERE user = ? ORDER BY id DESC LIMIT ?",
            (user, limit),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM audit_log ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]