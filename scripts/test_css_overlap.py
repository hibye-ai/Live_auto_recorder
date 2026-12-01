"""Exercise grouping, nested contexts and source order in the CSS inventory."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from report_css_overlap import inventory


class CssInventoryTest(unittest.TestCase):
    def test_selector_groups_context_layers_and_order(self):
        with TemporaryDirectory() as directory:
            first, second = Path(directory) / "a.css", Path(directory) / "b.css"
            first.write_text("@layer alpha, beta; :is(.a,.b), .control { color:red; } @media (max-width: 700px) { .control { color:blue !important; } }")
            second.write_text("@layer alpha { .control { color:green; } } .control { color:red; }")
            result = inventory([first, second])
            records = result["overlaps"][".control"]
            self.assertEqual([item["context"] for item in records], [[], ["@media (max-width: 700px)"], ["@layer alpha"], []])
            self.assertEqual([item["order"] for item in records], [2, 4, 6, 7])
            self.assertEqual([item["declarations"][0]["value"] for item in records], ["red", "blue", "green", "red"])
            self.assertTrue(records[1]["declarations"][0]["important"])
            self.assertEqual(result["directives"][0]["directive"], "@layer alpha, beta")
            self.assertEqual(result["directives"][0]["order"], 1)
            self.assertNotIn(".b)", result["overlaps"])

    def test_invalid_css_is_reported(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "broken.css"
            path.write_text(".item { color red; }")
            with self.assertRaises(ValueError):
                inventory([path])


if __name__ == "__main__":
    unittest.main()
