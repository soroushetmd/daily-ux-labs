import sqlite3
import tempfile
import unittest
from pathlib import Path

from override_ledger import Review, Suggestion, build_database, fetch_ledger, parse_reviews, parse_suggestions, render_report, validate_review


class OverrideLedgerTests(unittest.TestCase):
    def setUp(self):
        self.suggestion = Suggestion("S-1", "Draft status", "The request is approved.")

    def test_parse_suggestion(self):
        result = parse_suggestions([{"id": "S-1", "task": "Draft", "proposal": "Hello"}])
        self.assertEqual(result[0].proposal, "Hello")

    def test_duplicate_suggestions_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            parse_suggestions([{"id": "S", "task": "A", "proposal": "A"}, {"id": "S", "task": "B", "proposal": "B"}])

    def test_unknown_decision_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "decision"):
            parse_reviews([{"suggestion_id": "S", "decision": "maybe", "reason": "Check", "reviewer": "SE"}])

    def test_accepted_must_preserve_proposal(self):
        with self.assertRaisesRegex(ValueError, "preserve"):
            validate_review(self.suggestion, Review("S-1", "accepted", "Changed", "Verified", "SE"))

    def test_edited_must_change_proposal(self):
        with self.assertRaisesRegex(ValueError, "changed"):
            validate_review(self.suggestion, Review("S-1", "edited", self.suggestion.proposal, "Needs nuance", "SE"))

    def test_rejected_must_not_have_final_text(self):
        with self.assertRaisesRegex(ValueError, "empty"):
            validate_review(self.suggestion, Review("S-1", "rejected", "Still here", "Unsupported", "SE"))

    def test_database_rolls_back_unknown_reference(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ledger.db"
            with self.assertRaisesRegex(ValueError, "unknown"):
                build_database(path, [self.suggestion], [Review("missing", "rejected", "", "No source", "SE")])
            self.assertFalse(path.exists())

    def test_pending_suggestion_is_visible(self):
        with tempfile.TemporaryDirectory() as directory:
            connection = build_database(Path(directory) / "ledger.db", [self.suggestion], [])
            rows = fetch_ledger(connection)
            self.assertEqual(rows[0]["decision"], "pending")
            connection.close()

    def test_report_escapes_content(self):
        connection = sqlite3.connect(":memory:")
        connection.row_factory = sqlite3.Row
        row = connection.execute("SELECT '<Task>' task, 'S-1' suggestion_id, 'A & B' proposal, 'pending' decision, '' final_text, 'Awaiting' reason, 'Unassigned' reviewer").fetchone()
        report = render_report([row])
        self.assertIn("&lt;Task&gt;", report)
        self.assertIn("A &amp; B", report)


if __name__ == "__main__":
    unittest.main()
