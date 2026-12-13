"""Guard against drift between the blog, exported tables and CPU analysis."""
import csv
from pathlib import Path
import re
import unittest

from pypdf import PdfReader

from analysis.reproduce import check_inputs
from src.evaluation import bird_reading

ROOT = Path(__file__).resolve().parents[1]


def rows(name):
    with (ROOT / "tables" / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def report_rows():
    body = (ROOT / "report/blog.md").read_text(encoding="utf-8")
    return [[cell.strip().replace("**", "").replace("−", "-") for cell in line.strip("|").split("|")]
            for line in body.splitlines() if line.startswith("| ")]


class ReportChecks(unittest.TestCase):
    def test_source_integrity(self):
        check_inputs()
        self.assertEqual(bird_reading("1", "?"), (True, False, False))
        with self.assertRaises(ValueError):
            bird_reading("", "0")

    def test_table_one(self):
        table = report_rows()
        names = {"mixed":"Name mixing","bio50":"BioCLIP 50%", "top50":"Top 32 at 50%",
                 "drop50":"Remove 15574", "f15574":"15574 at 100%", "f15574_150":"15574 at 150%"}
        for r in rows("butterfly"):
            if r["arm"] in names:
                deltas = [f"{float(r[key]):+.4f}" for key in ("mean_delta_a", "mean_delta_b")]
                counts = [r[key]+"/16" if r[key] else "—"
                          for key in ("band_hit", "cooccurrence", "joint_hit")]
                self.assertIn([names[r["arm"]], *deltas, *counts], table)

    def test_table_two(self):
        table = report_rows()
        r = next(row for row in rows("two_feature") if (row["prompt"], row["dose"])==("dorsal","m"))
        for key,name in (("eye_only","Raise 2978"),("blue_only","Zero 7016"),("both","Both edits")):
            self.assertIn([name, f"{float(r[key+'_eye']):+.2f}",
                           f"{float(r[key+'_blue']):+.2f} points"], table)

    def test_table_three(self):
        table = report_rows()
        names = {"sparse":"SAE Top 3", "top32":"SAE Top 32", "e-interp":"BioCLIP interpolation",
                 "tok-interp":"Token interpolation","route":"Token routing","dense":"Best dense alternative"}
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

    def test_pdf(self):
        pdf = PdfReader(ROOT / "report/blog.pdf")
        self.assertEqual(len(pdf.pages),8)
        body = " ".join(p.extract_text() for p in pdf.pages)
        self.assertNotIn("\ufffd",body)
        for text in ("Jiacheng Hou","93.28%","54.6%","25.9%","0.041","53.7%","33.1%"):
            self.assertIn(text,body)
        self.assertGreaterEqual(sum(len(p.get("/Annots",[])) for p in pdf.pages),6)
