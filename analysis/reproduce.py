"""Rebuild the project tables and figures from the archived observations."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__" and not __package__:
    sys.path.insert(0, str(ROOT))
for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(name, "1")

from analysis import birds, butterfly
from src.steering import demo

RESTORE_INPUTS = (
    "To recover the optional inputs, run this command from the root of a full Git clone: "
    "git restore --source=a3b9b52101f8870660ccc875df43d88ccd80b3ea --worktree -- results"
)


def check_inputs():
    manifest = json.loads((ROOT / "results/manifest.json").read_text(encoding="utf-8"))
    for rel, sha in manifest["sha256"].items():
        if hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() != sha:
            raise ValueError(f"Input differs from the published data: {rel}")
    with (ROOT / "results/examples/index.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            p = ROOT / "results/examples" / row["file"]
            if hashlib.sha256(p.read_bytes()).hexdigest() != row["sha256"]:
                raise ValueError(f"Example does not match its original render: {p.name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog=RESTORE_INPUTS)
    parser.add_argument("--tables-only", action="store_true", help="Skip figure rendering")
    parser.add_argument("--out", type=Path, default=ROOT, help="Parent folder of figures/ and tables/")
    args = parser.parse_args()
    if not (ROOT / "results").is_dir():
        parser.error(RESTORE_INPUTS)
    check_inputs()
    print("Verified the input tables, example renders and conditioning vector", demo()[:12])
    tables = args.out / "tables"
    tables.mkdir(parents=True, exist_ok=True)
    butterfly.run(tables)
    birds.run(tables)
    wings = next(r for r in birds.read_csv(tables / "butterfly.csv") if r["arm"] == "f15574")
    print(f"White band in {wings['band_hit']}/16 edits, also blue in {wings['cooccurrence']}/16, "
          f"strict joint hits {wings['joint_hit']}/16.")
    for r in birds.read_csv(tables / "bird_summary.csv"):
        if r["method"] == "sparse":
            print(f"Birds ({r['analysis']}): acquisition {float(r['acq']):.1%}, "
                  f"retention {float(r['ret']):.1%}, joint {float(r['J']):.1%}.")
    if not args.tables_only:
        from analysis import figures
        figures.run(tables, args.out / "figures")
        print("Wrote all figures and tables.")
    else:
        print("Wrote all tables.")


if __name__ == "__main__":
    main()
