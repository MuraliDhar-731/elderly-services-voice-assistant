"""Optional metadata-only event sink; no caller identifiers or transcripts."""
import os

VALID = {"welcome", "timeout", "end", "handoff", "eligibility", "privacy", "fallback",
         "housing", "food", "transportation", "wellness", "insurance", "employment",
         "caregiving", "protection", "legal"}

def record_event(intent: str):
    dsn = os.environ.get("DATABASE_URL")
    if not dsn:
        return
    if intent not in VALID:
        raise ValueError("Unexpected intent")
    try:
        import psycopg
    except ImportError as exc:
        raise RuntimeError("Install requirements-postgres.txt for PostgreSQL logging") from exc
    # Each call inserts only an allow-listed category and a server-side timestamp.
    with psycopg.connect(dsn, connect_timeout=3) as conn:
        with conn.cursor() as cursor:
            cursor.execute("INSERT INTO assistant_events (intent) VALUES (%s)", (intent,))
