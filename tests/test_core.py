import tempfile
import unittest
from pathlib import Path
import core

class TestSimulation(unittest.TestCase):
    def test_simulation_is_idempotent(self):
        with tempfile.TemporaryDirectory() as directory:
            original = core.DB
            core.DB = Path(directory) / "test.db"
            try:
                core.simulate("enterprise", "org", count=100)
                core.simulate("enterprise", "org", count=100)
                with core.connect() as db:
                    count = db.execute("SELECT COUNT(*) FROM events").fetchone()[0]
                    self.assertEqual(count, 100)
            finally:
                core.DB = original
