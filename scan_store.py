"""Scan history.

On your own computer, scans are saved in data/scans.db. On Vercel the disk is
read-only and servers are shared, so each visitor's recent scans live in their
own browser cookie instead. Visitors never see each other's scans, and photos
are never stored.
"""
import json
import os
import sqlite3
import time
from contextlib import closing

from flask import current_app, session

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.environ.get("AURA_DATA_DIR", os.path.join(BASE_DIR, "data"))
HOSTED = bool(os.environ.get("VERCEL"))

MAX_SCANS = 25
# Browsers drop cookies over 4 KB, so the hosted history is kept short.
MAX_COOKIE_CHARS = 3600

FIELDS = {
    "disease": ("crop", "condition", "diagnosis", "severity", "affected_pct", "confidence",
                "recommendation", "top_predictions"),
    "pest": ("species_counts", "total", "risk", "leaf_coverage_pct"),
}


def _connect():
    os.makedirs(DATA_DIR, exist_ok=True)
    db = sqlite3.connect(os.path.join(DATA_DIR, "scans.db"))
    db.row_factory = sqlite3.Row
    db.execute(
        "CREATE TABLE IF NOT EXISTS scan_log ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, "
        "ts INTEGER NOT NULL, summary TEXT NOT NULL)"
    )
    return db


def _cookie_size(scans):
    serializer = current_app.session_interface.get_signing_serializer(current_app)
    return len(serializer.dumps({"_permanent": True, "scans": scans}))


def add_scan(kind, result):
    """Save a scan summary and return it with its id and time."""
    summary = {k: result[k] for k in FIELDS[kind] if k in result}
    ts = int(time.time())

    if not HOSTED:
        with closing(_connect()) as db, db:
            cursor = db.execute(
                "INSERT INTO scan_log (kind, ts, summary) VALUES (?, ?, ?)", (kind, ts, json.dumps(summary))
            )
            return {"id": cursor.lastrowid, "kind": kind, "ts": ts, **summary}

    scans = session.get("scans", [])
    scan = {"id": scans[0]["id"] + 1 if scans else 1, "kind": kind, "ts": ts, **summary}
    scans = ([scan] + scans)[:MAX_SCANS]
    while len(scans) > 1 and _cookie_size(scans) > MAX_COOKIE_CHARS:
        scans.pop()
    session["scans"] = scans
    session.permanent = True
    return scan


def list_scans():
    """Newest first."""
    if HOSTED:
        return session.get("scans", [])
    with closing(_connect()) as db:
        rows = db.execute("SELECT * FROM scan_log ORDER BY id DESC LIMIT ?", (MAX_SCANS,)).fetchall()
    return [{"id": r["id"], "kind": r["kind"], "ts": r["ts"], **json.loads(r["summary"])} for r in rows]


def last_scan(kind):
    return next((s for s in list_scans() if s["kind"] == kind), None)
