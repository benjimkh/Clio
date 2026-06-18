"""Google Calendar Meet link extraction."""

from __future__ import annotations

import unittest

from src.integrations.google_calendar import extract_meet_url


class GoogleCalendarTests(unittest.TestCase):
    def test_hangout_link(self) -> None:
        url = extract_meet_url({"hangoutLink": "https://meet.google.com/abc-defg-hij"})
        self.assertEqual(url, "https://meet.google.com/abc-defg-hij")

    def test_conference_data(self) -> None:
        event = {
            "conferenceData": {
                "entryPoints": [
                    {"entryPointType": "video", "uri": "https://meet.google.com/xyz-abcd-efg"},
                ]
            }
        }
        self.assertEqual(extract_meet_url(event), "https://meet.google.com/xyz-abcd-efg")

    def test_location_fallback(self) -> None:
        event = {"location": "Join: https://meet.google.com/foo-bar-baz"}
        self.assertEqual(extract_meet_url(event), "https://meet.google.com/foo-bar-baz")

    def test_no_meet_returns_none(self) -> None:
        self.assertIsNone(extract_meet_url({"summary": "Lunch"}))


if __name__ == "__main__":
    unittest.main()
