"""The team cards share grid rows through subgrid, so the row counts in the CSS
must match the number of children in each card. Otherwise the last ones overlap."""

import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VOID_TAGS = {"br", "hr", "img", "input", "link", "meta", "source", "wbr"}


class PersonCards(HTMLParser):
    """Counts the direct children of every <li class="person">."""

    def __init__(self):
        super().__init__()
        self.counts = []
        self.depth = 0  # 0 = outside a card, 1 = directly inside one

    def handle_starttag(self, tag, attrs):
        if self.depth == 0:
            if tag == "li" and "person" in (dict(attrs).get("class") or "").split():
                self.counts.append(0)
                self.depth = 1
            return
        if self.depth == 1:
            self.counts[-1] += 1
        if tag not in VOID_TAGS:
            self.depth += 1

    def handle_startendtag(self, tag, attrs):
        if self.depth == 1:
            self.counts[-1] += 1

    def handle_endtag(self, tag):
        if self.depth and tag not in VOID_TAGS:
            self.depth -= 1


class TeamGridTest(unittest.TestCase):
    def test_grid_rows_match_card_children(self):
        cards = PersonCards()
        cards.feed((ROOT / "index.html").read_text(encoding="utf-8"))
        self.assertTrue(cards.counts, "no .person cards found in index.html")

        css = (ROOT / "assets/css/styles.css").read_text(encoding="utf-8")
        rows = re.search(r"\.team\s*{\s*grid-template-rows:\s*repeat\((\d+),", css)
        span = re.search(r"\.person\s*{[^}]*grid-row:\s*span (\d+)", css)
        self.assertTrue(rows and span, ".team / .person subgrid rules not found in styles.css")

        self.assertEqual(
            {int(rows[1]), int(span[1])},
            set(cards.counts),
            "row counts under .team in styles.css must equal the children of every .person",
        )


if __name__ == "__main__":
    unittest.main()
