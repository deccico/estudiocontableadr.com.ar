"""The Google tag names its measurement ID twice (loader and config).
If they differ, or one goes missing, visits stop being recorded without any error."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MEASUREMENT_ID = "G-2LHV41T2EH"


class AnalyticsTest(unittest.TestCase):
    def test_google_tag_is_in_head_with_one_id(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        head = html.split("</head>")[0]
        loaded = re.findall(r"googletagmanager\.com/gtag/js\?id=([\w-]+)", head)
        configured = re.findall(r'gtag\("config", "([\w-]+)"\)', head)
        self.assertEqual([MEASUREMENT_ID], loaded)
        self.assertEqual([MEASUREMENT_ID], configured)


if __name__ == "__main__":
    unittest.main()
