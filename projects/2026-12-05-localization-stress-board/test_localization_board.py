import json
import tempfile
import unittest
from pathlib import Path

from localization_board import Entry, classify, expand_text, load_entries, pseudo_rtl, render, review_entry


class LocalizationBoardTests(unittest.TestCase):
    def test_expansion_is_deterministic(self):
        self.assertEqual(len(expand_text("Save", 1.5)), 6)

    def test_empty_expansion_stays_empty(self):
        self.assertEqual(expand_text(""), "")

    def test_rtl_uses_isolates(self):
        value = pseudo_rtl("Save")
        self.assertTrue(value.startswith("\u2067"))
        self.assertTrue(value.endswith("\u2069"))

    def test_pressure_thresholds(self):
        self.assertEqual(classify(10, 10)[1], "Within contract")
        self.assertEqual(classify(13, 10)[1], "Review wrapping")
        self.assertEqual(classify(14, 10)[1], "High pressure")

    def test_review_preserves_source(self):
        entry = Entry("Button", "Continue", 20)
        self.assertEqual(review_entry(entry).entry, entry)

    def test_loader_rejects_duplicate_components(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data.json"
            path.write_text(json.dumps([
                {"component": "Button", "text": "Save", "max_chars": 10},
                {"component": "Button", "text": "Cancel", "max_chars": 10},
            ]), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                load_entries(path)

    def test_loader_rejects_boolean_budget(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data.json"
            path.write_text(json.dumps([{"component": "Button", "text": "Save", "max_chars": True}]), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "max_chars"):
                load_entries(path)

    def test_render_escapes_copy_and_labels_status(self):
        report = render([review_entry(Entry("<Button>", "Save & close", 5))])
        self.assertIn("&lt;Button&gt;", report)
        self.assertIn("Save &amp; close", report)
        self.assertIn("High pressure", report)


if __name__ == "__main__":
    unittest.main()
