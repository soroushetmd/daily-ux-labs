import tempfile
import unittest
from pathlib import Path

from trend_narrator import Point, analyse, narrative, read_points, render_html


class ReadPointsTests(unittest.TestCase):
    def write_csv(self, content: str) -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "series.csv"
        path.write_text(content, encoding="utf-8")
        return path

    def test_reads_valid_rows(self):
        points = read_points(self.write_csv("period,value,note\nA,1,start\nB,2,end\n"))
        self.assertEqual(points, [Point("A", 1, "start"), Point("B", 2, "end")])

    def test_requires_headers(self):
        with self.assertRaisesRegex(ValueError, "period and value"):
            read_points(self.write_csv("label,amount\nA,1\nB,2\n"))

    def test_rejects_non_numeric_value(self):
        with self.assertRaisesRegex(ValueError, "numeric"):
            read_points(self.write_csv("period,value\nA,one\nB,2\n"))

    def test_rejects_duplicate_period(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            read_points(self.write_csv("period,value\nA,1\nA,2\n"))


class AnalysisTests(unittest.TestCase):
    def test_counts_movements_and_delta(self):
        result = analyse([Point("A", 4), Point("B", 7), Point("C", 7), Point("D", 5)])
        self.assertEqual((result.rises, result.falls, result.unchanged), (1, 1, 1))
        self.assertEqual(result.delta, 1)
        self.assertEqual(result.direction, "higher")

    def test_finds_extrema(self):
        result = analyse([Point("A", 5), Point("B", 2), Point("C", 8)])
        self.assertEqual(result.minimum.period, "B")
        self.assertEqual(result.maximum.period, "C")

    def test_finds_largest_adjacent_change(self):
        result = analyse([Point("A", 1), Point("B", 2), Point("C", 9)])
        self.assertEqual((result.largest_change_from.period, result.largest_change_to.period), ("B", "C"))

    def test_narrative_is_factual(self):
        result = analyse([Point("A", 10), Point("B", 6)])
        copy = " ".join(narrative(result, "minutes"))
        self.assertIn("4 minutes lower", copy)
        self.assertNotIn("because", copy)


class RenderTests(unittest.TestCase):
    def setUp(self):
        self.points = [Point("<A>", 2, "<script>"), Point("B", 5, "done")]

    def test_escapes_untrusted_content(self):
        report = render_html(self.points, "<Title>", "mins", "input.csv")
        self.assertNotIn("<script>", report)
        self.assertIn("&lt;script&gt;", report)
        self.assertIn("&lt;Title&gt;", report)

    def test_includes_accessible_svg_and_table(self):
        report = render_html(self.points, "Report", "mins", "input.csv")
        self.assertIn('role="img"', report)
        self.assertIn("<title id=\"chart-title\">", report)
        self.assertIn("<desc id=\"chart-description\">", report)
        self.assertEqual(report.count("<tr>"), 3)


if __name__ == "__main__":
    unittest.main()
