"""Check executable reference examples and the paths shipped in this skill."""
import csv
import doctest
from collections import Counter
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class SkillTests(unittest.TestCase):
    def test_relative_resources(self):
        docs = list(ROOT.glob("*.md"))
        for folder in ("references", "examples", "tests", "entrypoints", "docs"):
            docs.extend((ROOT / folder).rglob("*.md"))
        for page in docs:
            links = re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8"))
            for link in links:
                if "://" not in link:
                    with self.subTest(page=page.name, link=link):
                        path, _, anchor = link.partition("#")
                        target = (page.parent / path).resolve() if path else page
                        self.assertTrue(target.is_relative_to(ROOT) and target.is_file())
                        if anchor:
                            headings = re.findall(r"^#+\s+(.+)$", target.read_text(encoding="utf-8"),
                                                  flags=re.MULTILINE)
                            slugs = {re.sub(r"[^\w -]", "", h.lower()).strip().replace(" ", "-")
                                     for h in headings}
                            self.assertIn(anchor, slugs)

    def test_trigger_corpus(self):
        with (ROOT / "tests" / "trigger_cases.csv").open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len({r["id"] for r in rows}), len(rows))
        for lang in ("中文", "English"):
            self.assertEqual(len({r[lang] for r in rows}), len(rows))
            for row in rows:
                self.assertTrue(row[lang].strip())
                self.assertNotIn("simulate-microwave-photonic-link", row[lang])
                self.assertNotIn("analyze-microwave-photonics", row[lang])
        for split, n, negatives in (("paired", 2, 8), ("holdout", 1, 2)):
            counts = Counter(r["route"] for r in rows if r["split"] == split)
            routes = ("design", "model", "optisystem", "export", "calibration", "conversion")
            self.assertEqual(counts, {**dict.fromkeys(routes, n), "skip": negatives})

    def test_ad8302_nominal_transfer(self):
        path = ROOT / "references" / "readout-calibration.md"
        result = doctest.testfile(str(path), module_relative=False, encoding="utf-8", verbose=False)
        self.assertGreater(result.attempted, 0)
        self.assertEqual(result.failed, 0)
