import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from queue_delay_atlas import Event, fmt_minutes, load_events, measure, render, summarize


UTC = datetime.fromisoformat("2026-11-29T14:00:00+00:00")


class QueueDelayAtlasTests(unittest.TestCase):
    def event(self, mode="active", ended="2026-11-29T13:30:00+00:00"):
        return Event("Q-1", "Synthetic item", "Review", mode, datetime.fromisoformat("2026-11-29T13:00:00+00:00"), datetime.fromisoformat(ended) if ended else None, "Fictional note")

    def test_completed_duration_is_measured(self):
        self.assertEqual(measure((self.event(),), UTC)[0].minutes, 30)

    def test_open_event_uses_disclosed_as_of_time(self):
        span = measure((self.event("waiting", ""),), UTC)[0]
        self.assertEqual(span.minutes, 60)
        self.assertTrue(span.ongoing)

    def test_summary_keeps_active_and_waiting_separate(self):
        spans = measure((self.event(), self.event("waiting", "")), UTC)
        self.assertEqual(summarize(spans), {"active": 30, "waiting": 60, "total": 90, "ongoing": 1})

    def test_future_events_are_rejected(self):
        future = Event("Q-2", "Future", "Review", "active", datetime.fromisoformat("2026-11-29T15:00:00+00:00"), None, "Future")
        with self.assertRaisesRegex(ValueError, "starts after"):
            measure((future,), UTC)

    def test_human_duration_format(self):
        self.assertEqual(fmt_minutes(135), "2h 15m")

    def test_report_escapes_content_and_has_table_equivalent(self):
        risky = Event("Q<1", "<script>", "Review", "active", datetime.fromisoformat("2026-11-29T13:00:00+00:00"), datetime.fromisoformat("2026-11-29T13:30:00+00:00"), "A & B")
        report = render(measure((risky,), UTC), UTC)
        self.assertIn("&lt;script&gt;", report)
        self.assertIn("A &amp; B", report)
        self.assertIn("<caption>", report)
        self.assertIn("Soroush Etemadfar", report)

    def test_loader_rejects_invalid_mode(self):
        content = "item_id,label,stage,mode,started_at,ended_at,note\nQ-1,Item,Review,paused,2026-11-29T13:00:00+00:00,,Note\n"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.csv"
            path.write_text(content)
            with self.assertRaisesRegex(ValueError, "active or waiting"):
                load_events(path)


if __name__ == "__main__":
    unittest.main()
