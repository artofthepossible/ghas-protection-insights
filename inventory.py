"""Read-only GitHub alert inventory; persist only allowlisted metadata."""
import json
import subprocess
from core import connect

def alerts(enterprise, org):
    raw = subprocess.check_output([
        "gh", "api", "--method", "GET", "--paginate", "--slurp",
        f"/orgs/{org}/secret-scanning/alerts",
        "-F", "hide_secret=true", "-F", "per_page=100"
    ], text=True)
    rows = []
    for page in json.loads(raw):
        for a in page:
            repo = a.get("repository") or {}
            rows.append((enterprise, org, repo.get("full_name"), a["number"],
                         a.get("state"), a.get("validity"), a.get("secret_type"),
                         a.get("created_at"), a.get("resolved_at"),
                         a.get("resolution"), a.get("push_protection_bypassed")))
    with connect() as db:
        schema(db)
        db.execute("DELETE FROM alerts WHERE enterprise=? AND org=?", (enterprise, org))
        db.executemany("INSERT INTO alerts VALUES (?,?,?,?,?,?,?,?,?,?,?)", rows)
    return len(rows)

def schema(db):
    db.execute("""CREATE TABLE IF NOT EXISTS alerts (
        enterprise TEXT, org TEXT, repo TEXT, number INTEGER,
        state TEXT, validity TEXT, secret_type TEXT, created_at TEXT,
        resolved_at TEXT, resolution TEXT, bypassed INTEGER
    )""")
