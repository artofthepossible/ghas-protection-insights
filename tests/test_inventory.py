import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import core
import inventory

class TestInventory(unittest.TestCase):
    def test_snapshot_and_redaction(self):
        payload = [[{"number": 1, "repository": {"full_name": "org/repo"},
                     "state": "open", "validity": "active", "secret": "synthetic-not-stored"}]]
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(core, "DB", Path(directory) / "test.db"):
                with patch("inventory.subprocess.check_output", return_value=json.dumps(payload)):
                    inventory.alerts("ent", "org")
                    inventory.alerts("ent", "org")
                with core.connect() as db:
                    rows = db.execute("SELECT * FROM alerts").fetchall()
                    self.assertEqual(len(rows), 1)
                    self.assertNotIn("synthetic-not-stored", str(rows))
