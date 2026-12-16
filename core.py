"""Local persistence, deterministic simulation, and GitHub audit collection."""
import hashlib
import json
import os
import random
import sqlite3
import subprocess
import time
from pathlib import Path

DB = Path(os.getenv("DB_PATH", "data/security.db"))

def connect():
    DB.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id TEXT PRIMARY KEY,
            enterprise TEXT NOT NULL,
            org TEXT NOT NULL,
            repo TEXT,
            ts INTEGER NOT NULL,
            kind TEXT NOT NULL,
            reason TEXT,
            secret_type TEXT,
            source TEXT NOT NULL
        )
    """)
    return conn

def simulate(enterprise, org, count=3000, days=90):
    """Generate fictitious events. Never claim these are native GitHub metrics."""
    rng = random.Random(42)
    now = int(time.time() * 1000)
    with connect() as conn:
        conn.execute(
            "DELETE FROM events WHERE enterprise=? AND org=? AND source='simulation'",
            (enterprise, org),
        )
        records = []
        for idx in range(count):
            kind = rng.choices(["blocked", "bypass"], weights=[94, 6])[0]
            records.append((
                f"sim:{enterprise}:{org}:{idx}",
                enterprise,
                org,
                rng.choice(["payments-api", "identity-service", "cloud-infrastructure"]),
                now - rng.randrange(days * 86400000),
                kind,
                rng.choice(["used_in_tests", "false_positive", "fix_later"])
                    if kind == "bypass" else None,
                rng.choice(["AWS", "GitHub token", "Custom pattern", "Azure"]),
                "simulation",
            ))
        conn.executemany("INSERT INTO events VALUES (?,?,?,?,?,?,?,?,?)", records)
    return count

def collect(enterprise, org):
    """Collect actual *bypass audit events*, not individual secret counts."""
    raw = subprocess.check_output([
        "gh", "api", "--method", "GET", "--paginate", "--slurp",
        f"/orgs/{org}/audit-log",
        "-f", "phrase=action:secret_scanning_push_protection.bypass",
        "-F", "per_page=100",
    ], text=True)
    records = []
    for page in json.loads(raw):
        for event in page:
            timestamp = event.get("@timestamp") or event.get("created_at")
            if isinstance(timestamp, str) and timestamp.isdigit():
                timestamp = int(timestamp)
            if not isinstance(timestamp, (int, float)):
                continue
            # Audit timestamps are generally epoch milliseconds.
            timestamp = int(timestamp * 1000) if timestamp < 1e11 else int(timestamp)
            identifier = event.get("_document_id") or hashlib.sha256(
                json.dumps(event, sort_keys=True).encode()
            ).hexdigest()
            records.append((
                f"audit:{org}:{identifier}",
                enterprise, org, event.get("repo"), timestamp, "bypass",
                event.get("reason"), event.get("secret_type"), "audit",
            ))
    with connect() as conn:
        before = conn.total_changes
        conn.executemany("INSERT OR IGNORE INTO events VALUES (?,?,?,?,?,?,?,?,?)", records)
        return conn.total_changes - before
