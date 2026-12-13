"""Guard against drift between the README, exported tables and CPU analysis."""
import csv
from pathlib import Path
import re
import unittest

from analysis import butterfly
from analysis.reproduce import check_inputs
from src.evaluation import bird_reading

ROOT = Path(__file__).resolve().parents[1]


def rows(name):
    with (ROOT / "tables" / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def readme_rows():
    body = (ROOT / "README.md").read_text(encoding="utf-8")
    return [[cell.strip().replace("**", "").replace("−", "-") for cell in line.strip("|").split("|")]
            for line in body.splitlines() if line.startswith("| ")]


@unittest.skipUnless((ROOT / "results").is_dir(), "Requires archived observations")
class ArchivedInputChecks(unittest.TestCase):
    def test_source_integrity(self):
        check_inputs()

    def test_butterfly_table(self):
        _, summary = butterfly.paired_wings()
        self.assertEqual(rows("butterfly"), [
            {k: "" if v is None else str(v) for k, v in row.items()}
            for row in summary
        ])

    def test_two_feature_table(self):
        self.assertEqual(rows("two_feature"), [
            {k: str(v) for k, v in row.items()} for row in butterfly.contrasts()
        ])


class RepositoryChecks(unittest.TestCase):
    def test_bird_reading(self):
        self.assertEqual(bird_reading("1", "?"), (True, False, False))
        with self.assertRaises(ValueError):
            bird_reading("", "0")

    def test_readme_bird_table(self):
        table = readme_rows()
        names = {"sparse":"SAE Top 3", "top32":"SAE Top 32", "e-interp":"BioCLIP interpolation",
                 "tok-interp":"Token interpolation","route":"Token routing","dense":"Best dense alternative per direction"}
        for row in rows("bird_summary"):
            if row["method"] in names and row["analysis"]=="frozen":
                values = [f"{float(row[k]):.1%}" for k in ("acq","ret","J")]
                self.assertIn([names[row["method"]], *values], table)

    def test_local_links(self):
        for doc in ROOT.rglob("*.md"):
            if any(p.startswith(".") for p in doc.relative_to(ROOT).parts):
                continue
            for link in re.findall(r"\]\(([^)]+)\)",doc.read_text(encoding="utf-8")):
                if not link.startswith(("https://","#")):
                    self.assertTrue((doc.parent/link).exists(),f"{doc.name}: {link}")

    def test_blog_link(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        links = re.findall(r"\]\(([^)]+)\)", readme)
        self.assertEqual(links[0], "https://hjc704.github.io/blog/sae/")
