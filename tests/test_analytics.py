import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = [p for p in ROOT.rglob("*.html") if ".git" not in p.parts]


class AnalyticsTests(unittest.TestCase):
    def test_no_google_analytics(self):
        for p in PAGES:
            s = p.read_text(encoding="utf-8")
            self.assertNotRegex(s, r"googletagmanager|gtag\(", str(p))

    def test_one_shared_consent_script_per_page(self):
        for p in PAGES:
            s = p.read_text(encoding="utf-8")
            self.assertEqual(len(re.findall(r'<script src="(?:\.\./)*analytics\.js" defer></script>', s)), 1, str(p))
            self.assertNotIn("posthog.init", s, str(p))

    def test_privacy_has_no_placeholders(self):
        for name in ("privacy.html", "pt-br/privacy.html"):
            s = (ROOT / name).read_text(encoding="utf-8")
            self.assertNotIn('class="ph"', s, name)
            self.assertIn("data-consent-reset", s, name)


if __name__ == "__main__":
    unittest.main()
