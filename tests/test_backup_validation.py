"""Contract for validation before any backup restore writes."""
from copy import deepcopy
import unittest

from lar_app.backup_validation import validate_restore_sections


class RestoreSectionValidationTest(unittest.TestCase):
    def test_valid_sections_and_unknown_fields_are_unchanged(self):
        for body in ({}, {"channels": [], "telegram": {}},
                     {"channels": [{"id": "a", "extension": "mkv"}, {"id": " a "}],
                      "telegram": {"telegram_bot_token": ""}, "other": [1]}):
            with self.subTest(body=body):
                original = deepcopy(body)
                self.assertIsNone(validate_restore_sections(body))
                self.assertEqual(body, original)

    def test_invalid_sections_keep_legacy_errors_and_precedence(self):
        cases = [
            ({"channels": None}, "channels: 채널 객체 목록이 필요합니다."),
            ({"channels": [1]}, "channels: 채널 객체 목록이 필요합니다."),
            ({"channels": [{}]}, "Channels require unique, nonempty IDs."),
            ({"channels": [{"id": []}]}, "Channels require unique, nonempty IDs."),
            ({"channels": [{"id": " "}]}, "Channels require unique, nonempty IDs."),
            ({"channels": [{"id": "x"}, {"id": "x"}]}, "Channels require unique, nonempty IDs."),
            ({"telegram": []}, "telegram: JSON 객체가 필요합니다."),
            ({"telegram": {"token": None}}, "telegram: JSON 객체가 필요합니다."),
            ({"channels": [None], "telegram": []}, "channels: 채널 객체 목록이 필요합니다."),
        ]
        for body, expected in cases:
            with self.subTest(body=body):
                original = deepcopy(body)
                self.assertEqual(validate_restore_sections(body), expected)
                self.assertEqual(body, original)


if __name__ == "__main__":
    unittest.main()
