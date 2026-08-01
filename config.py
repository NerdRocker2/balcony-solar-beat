import tempfile
import unittest
from pathlib import Path

import fetch_intel
from config import JURISDICTIONS


class DatasetTests(unittest.TestCase):
    def test_scope_has_56_unique_jurisdictions(self):
        self.assertEqual(len(JURISDICTIONS), 56)
        self.assertEqual(len({item["code"] for item in JURISDICTIONS}), 56)
        self.assertEqual(
            {item["code"] for item in JURISDICTIONS if item["kind"] == "territory"},
            {"PR", "VI", "GU", "MP", "AS"},
        )

    def test_legal_status_requires_primary_source_and_date(self):
        previous = fetch_intel.blank_jurisdiction(
            {"code": "CA", "name": "California", "kind": "state"}
        )
        candidate = {
            "status": "legal",
            "status_summary": "A secondary article claims authorization.",
            "legalized_date": "2026-01-01",
            "sources": [
                {
                    "title": "News",
                    "url": "https://example.com/story",
                    "source_type": "secondary",
                }
            ],
        }
        normalized = fetch_intel.normalize_jurisdiction(candidate, previous)
        self.assertEqual(normalized["status"], "unknown")
        self.assertTrue(normalized["needs_review"])

    def test_under_consideration_requires_introduction_date(self):
        previous = fetch_intel.blank_jurisdiction(
            {"code": "MD", "name": "Maryland", "kind": "state"}
        )
        candidate = {
            "status": "under_consideration",
            "status_summary": "A bill is active.",
            "active_measure": {"identifier": "HB 1", "introduced_date": None},
            "sources": [
                {
                    "title": "Official bill",
                    "url": "https://mgaleg.maryland.gov/example",
                    "source_type": "primary",
                }
            ],
        }
        normalized = fetch_intel.normalize_jurisdiction(candidate, previous)
        self.assertEqual(normalized["status"], "unknown")

    def test_legislation_merge_preserves_status_history(self):
        old = {
            "jurisdiction_code": "UT",
            "identifier": "HB 10",
            "status": "introduced",
            "history": [],
        }
        updated = {
            "jurisdiction_code": "UT",
            "identifier": "HB 10",
            "title": "Plug-in solar",
            "status": "in_committee",
        }
        result = fetch_intel.merge_measures([old], [updated])
        self.assertEqual(result[0]["status"], "in_committee")
        self.assertEqual(result[0]["history"][0]["from"], "introduced")

    def test_write_json_is_valid_and_atomic(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.json"
            fetch_intel.write_json(path, {"ok": True})
            self.assertIn('"ok": true', path.read_text(encoding="utf-8"))
            self.assertFalse(path.with_suffix(".json.tmp").exists())


if __name__ == "__main__":
    unittest.main()
