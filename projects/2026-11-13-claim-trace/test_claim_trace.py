import unittest
from datetime import date

from claim_trace import Claim, Evidence, audit_claims, load_model, render_report


class ClaimTraceTests(unittest.TestCase):
    def setUp(self):
        self.now = date(2026, 11, 13)
        self.support = Evidence("E1", "Current observation", date(2026, 11, 1), "supports", "Observed in a synthetic test.")
        self.old = Evidence("E2", "Old observation", date(2026, 1, 1), "supports", "Historical synthetic note.")
        self.contra = Evidence("E3", "Counter-example", date(2026, 11, 2), "contradicts", "Synthetic counter-example.")

    def status(self, evidence, refs):
        claim = Claim("C1", "A test claim", tuple(refs))
        return audit_claims(tuple(evidence), (claim,), self.now, 90)[0].status

    def test_current_support_is_supported(self):
        self.assertEqual(self.status([self.support], ["E1"]), "supported")

    def test_no_evidence_is_unsupported(self):
        self.assertEqual(self.status([], []), "unsupported")

    def test_old_support_is_stale(self):
        self.assertEqual(self.status([self.old], ["E2"]), "stale")

    def test_support_and_contradiction_are_conflicting(self):
        self.assertEqual(self.status([self.support, self.contra], ["E1", "E3"]), "conflicting")

    def test_contradiction_only_is_contradicted(self):
        self.assertEqual(self.status([self.contra], ["E3"]), "contradicted")

    def test_unknown_reference_is_rejected(self):
        payload = {"title": "x", "evidence": [], "claims": [{"id": "C1", "text": "x", "evidence_ids": ["missing"]}]}
        with self.assertRaisesRegex(ValueError, "unknown evidence"):
            load_model(payload)

    def test_report_escapes_content_and_uses_semantic_tables(self):
        claim = Claim("C1", "A <risky> & claim", ("E1",))
        finding = audit_claims((self.support,), (claim,), self.now, 90)
        report = render_report("AI & review", 90, (self.support,), finding, self.now)
        self.assertIn("AI &amp; review", report)
        self.assertIn("A &lt;risky&gt; &amp; claim", report)
        self.assertIn("<caption>", report)
        self.assertIn('scope="col"', report)
        self.assertIn("Soroush Etemadfar", report)


if __name__ == "__main__":
    unittest.main()
