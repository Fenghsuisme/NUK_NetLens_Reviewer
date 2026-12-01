import datetime as dt
import unittest
from unittest import mock

from notify import reminders


class ReminderWindowTest(unittest.TestCase):
    def test_window_is_two_hours_wide(self):
        now = dt.datetime(2026, 12, 1, 19, 0, tzinfo=reminders.TAIPEI)
        with mock.patch.dict("os.environ", {"REMINDER_HOURS_BEFORE": "20"}):
            start, end = reminders.reminder_window(now)
        self.assertEquals(start, "2026-12-02 14:00")
        self.assertEquals(end, "2026-12-02 16:00")

    def test_template_has_queue_number(self):
        self.assertIn("{queue_no}", reminders.TEMPLATE)


if __name__ == "__main__":
    unittest.main()
