"""Rebuild butterfly tables from the two frozen automated readers and image scores."""

import csv
from collections import Counter
from pathlib import Path
from statistics import mean

from src.evaluation import transitions


DATA = Path(__file__).resolve().parents[1] / "results" / "butterfly"
ARMS = ("base", "f15574", "f15574_150",
        *(f"{m}{p}" for m in ("bio", "top", "drop") for p in (25, 50, 75, 100)),
        "mixed")


def read(name):
    with (DATA / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def save(out, name, rows):
    with (out / name).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def discovery():
    # Each row is one trait at one dose. Do not pool signs, doses or traits.
    maxima = {r["feature_id"]: 0 for r in read("features.csv")}
    for r in read("discovery_votes.csv"):
        counts = Counter(r[str(s)] for s in range(812401, 812405))
        key = r["feature_id"]
        maxima[key] = max(maxima[key], counts["1"], counts["-1"])
    hist = Counter(maxima.values())
    return [dict(n_features=hist[n], max_same_direction=n) for n in range(5)]


def paired_wings():
    rows = read("wing_grades.csv")
    data = {(int(r["seed"]), r["arm"]): r for r in rows}
    seeds = range(862001, 862017)
    if len(data) != len(rows) or len(data) != len(seeds) * len(ARMS):
        raise ValueError("Expected exactly one image per formal seed and condition.")
    pairs, summary = [], []
    for arm in ARMS:
        group = []
        for seed in seeds:
            base, edit = data[seed, "base"], data[seed, arm]
            da = float(edit["score_a"]) - float(base["score_a"])
            db = float(edit["score_b"]) - float(base["score_b"])
            scores = transitions(base, edit)
            group.append(dict(arm=arm, seed=seed, delta_a=da, delta_b=db,
                              b_rising=int(db > 0), **scores))
        pairs.extend(group)
        summary.append(dict(arm=arm, n=len(group),
                            mean_delta_a=mean(r["delta_a"] for r in group),
                            mean_delta_b=mean(r["delta_b"] for r in group),
                            b_rising=sum(r["b_rising"] for r in group),
                            **{k: None if arm == "mixed" else sum(r[k] for r in group)
                               for k in scores}))
    return pairs, summary


def same_side(data, seed, arms, metrics):
    """Match the anatomical side across arms AND readers before averaging grades."""
    for side in ("left", "right"):
        vals = {(arm, m): [data[seed, arm, reader, side][m] for reader in ("a", "b")]
                for arm in arms for m in metrics}
        if all(None not in pair for pair in vals.values()):
            return {k: mean(v) for k, v in vals.items()}
    return None


def two_feature(prompt, dose, data):
    seeds = range(710001, 710033)
    eye, both = "eye_" + dose, "both_" + dose
    hits = []
    for seed in seeds:
        pair = same_side(data, seed, ("base", both), ("eye", "blue"))
        if pair is not None:
            hits.append(pair[both, "eye"] > pair["base", "eye"] and
                        pair[both, "blue"] < pair["base", "blue"])
    result = dict(prompt=prompt, dose=dose, n=len(seeds), joint_comparable=len(hits),
                  joint_hits=sum(hits))
    # Four-arm contrasts require common visibility for one metric at a time.
    arms = ("base", "blue", eye, both)
    for metric in ("eye", "blue"):
        matched = [same_side(data, seed, arms, (metric,)) for seed in seeds]
        comparisons = [r for r in matched if r is not None]
        result[metric + "_n"] = len(comparisons)
        for label, arm in (("eye_only", eye), ("blue_only", "blue"), ("both", both)):
            result[f"{label}_{metric}"] = mean(
                row[arm, metric] - row["base", metric] for row in comparisons
            )
        result["interaction_" + metric] = (result["both_" + metric]
                                           - result["eye_only_" + metric]
                                           - result["blue_only_" + metric])
    return result


def contrasts():
    records = {"original": {}, "dorsal": {}}
    for row in read("wing_measurements.csv"):
        group = records[row["prompt"]]
        key = int(row["seed"]), row["arm"], row["reader"], row["side"]
        if key in group:
            raise ValueError(f"Duplicate side measurement {key}")
        group[key] = {
            "eye": int(row["eye"]) if row["eye"] else None,
            "blue": (100 * int(row["total_blue_px"]) / int(row["total_area_px"])
                     if row["total_area_px"] else None),
        }
    return [two_feature(prompt, dose, data) for prompt, data in records.items()
            for dose in ("m", "2m")]


def run(out: Path):
    pairs, summary = paired_wings()
    save(out, "butterfly_pairs.csv", pairs)
    save(out, "butterfly.csv", summary)
    save(out, "discovery.csv", discovery())
    save(out, "two_feature.csv", contrasts())
    probe = read("negative_probe.csv")
    for row in probe:
        row["blue_percent"] = 100 * int(row["blue_pixels"]) / int(row["wing_pixels"])
    save(out, "negative_probe.csv", probe)
