"""9.0 condition-hub checklist. Pink eye, sinus, strep, ear must match UTI-grade signals."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "facts/practice.json"


def _without_approved_insurance(rel: str, html: str) -> str:
    """Chris 2026-12-07 9:15 PM ET approved 'No insurance needed, $59 flat' + one FAQ on the main money pages
    (facts/practice.json banned_word_allowed_phrases_by_page). Drop only those exact spots and the
    /no-insurance/ hub URL; any other use of the word still fails this test."""
    by_page = json.loads(LEDGER.read_text(encoding="utf-8")).get("banned_word_allowed_phrases_by_page", {})
    for phrase in by_page.get(rel, []):
        html = html.replace(phrase, " ")
    return html.replace("https://npcwoods.com/no-insurance/", " ")


PAGES = {
    "pink-eye": ROOT / "landing-pages/pink-eye-treatment/index.html",
    "sinus": ROOT / "landing-pages/sinus-infection-treatment/index.html",
    "strep": ROOT / "landing-pages/strep-throat-treatment/index.html",
    "ear": ROOT / "landing-pages/ear-infection-treatment/index.html",
}


class ConditionNineChecklistTests(unittest.TestCase):
    def test_each_money_condition_has_uti_grade_signals(self):
        for name, path in PAGES.items():
            html = path.read_text(encoding="utf-8")
            with self.subTest(page=name):
                self.assertIn("$59", html)
                self.assertIn("sms:4806394722", html)
                self.assertIn("1285125468", html)
                self.assertIn("Last reviewed", html)
                self.assertIn("MedicalWebPage", html)
                self.assertIn("FAQPage", html)
                self.assertIn("not a chatbot", html.lower())
                self.assertIn("911", html)
                self.assertRegex(html, r"(?i)(er if|emergency|in-person)")
                rel = path.relative_to(ROOT).as_posix()
                self.assertNotRegex(_without_approved_insurance(rel, html), r"(?i)\binsurance\b")
                self.assertNotIn('"@type": "Physician"', html)
                self.assertNotIn('"@type":"Physician"', html)
                self.assertIn("how-it-works", html)


if __name__ == "__main__":
    unittest.main()
