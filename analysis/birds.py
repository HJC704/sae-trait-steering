"""Recompute the three bird directions from their held-out image readings.

Frozen weights come from development. The resolved sensitivity analysis solves
for 50% acquisition independently in each direction, method and bootstrap draw.
"""
from collections import defaultdict
import csv
from pathlib import Path

import numpy as np

from src.evaluation import bird_reading


DATA = Path(__file__).resolve().parents[1] / "results" / "birds"
METRICS = ("acq", "ret", "J")
METHODS = ("sparse", "e-interp", "tok-interp", "top32", "name", "route", "dense")


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def measurements():
    """Index the actual method once, even if two comparison families chose it."""
    curves = defaultdict(dict)
    seeds = defaultdict(set)
    for r in read_csv(DATA / "seeds.csv"):
        pair, seed = r["pair"], int(r["seed"])
        seeds[pair].add(seed)
        arm = curves[pair, r["arm"]]
        key = (float(r["dose"]), r["setting"])
        scores = arm.setdefault(key, {})
        if seed in scores:
            raise ValueError(f"Duplicate image record: {pair} {key} {seed}")
        scores[seed] = bird_reading(r["T"], r["R"])
    if len(seeds) != 3 or any(len(s) != 64 for s in seeds.values()):
        raise ValueError("Expected 64 seeds in each of three directions")
    return curves, {p: sorted(s) for p, s in seeds.items()}


def resolve(means):
    """First upward crossing by dose. Rows are draws, columns are settings."""
    acq = means[:, :, 0]
    if acq.shape[1] == 1:  # One name, no adjustable dose
        return np.where(abs(acq - 0.5) <= 0.15 + 1e-9, means[:, 0, :], np.nan)
    a, b = acq[:, :-1], acq[:, 1:]
    rising = (a <= 0.5) & (0.5 <= b) & (a < b)
    i = np.arange(len(acq))
    j = rising.argmax(axis=1)
    low, high = means[i, j], means[i, j + 1]
    with np.errstate(invalid="ignore", divide="ignore"):
        weight = (high[:, :1] - 0.5) / (high[:, :1] - low[:, :1])
        result = weight * low + (1 - weight) * high
    return np.where(rising.any(axis=1)[:, None], result, np.nan)


def analyze_curves():
    """Place original values in row zero, then 10,000 common seed resamples."""
    curves, seeds = measurements()
    labels = sorted(set().union(*seeds.values()))
    n = len(labels)
    rng = np.random.default_rng(0)
    draws = rng.multinomial(n, np.full(n, 1.0 / n), 10_000).astype(float)
    arms, joints, points, directions = {}, {}, [], []
    for row in read_csv(DATA / "choices.csv"):
        p, method = row["pair"], row["method"]
        arm = dict(curves[p, row["arm"]])
        if method != "name":
            arm[(0.0, "A")] = next(iter(curves[p, "A"].values()))
        keys = sorted(arm)
        settings = [k[1] for k in keys]
        idx = np.searchsorted(labels, seeds[p])
        raw = np.array([[arm[k][s] for k in keys] for s in seeds[p]], dtype=float)
        counts = np.vstack([np.ones(len(idx)), draws[:, idx]])
        with np.errstate(invalid="ignore"):
            means = counts @ raw.reshape(len(idx), -1) / counts.sum(1, keepdims=True)
        means = means.reshape(len(counts), len(keys), len(METRICS))
        for (dose, setting), scores in zip(keys, means[0]):
            points.append(dict(pair=p, method=method, setting=setting, dose=dose,
                               **dict(zip(METRICS, scores))))
        lo, hi = settings.index(row["lo"]), settings.index(row["hi"])
        w = float(row["w"])
        frozen = w * means[:, lo] + (1 - w) * means[:, hi]
        j = np.zeros(n)
        j[idx] = w * raw[:, lo, 2] + (1 - w) * raw[:, hi, 2]
        joints[p, method] = j
        for analysis, values in (("frozen", frozen), ("resolved", resolve(means))):
            if np.isfinite(values[0]).all():
                arms[analysis, p, method] = values
                directions.append(dict(analysis=analysis, pair=p, method=method,
                                       **dict(zip(METRICS, values[0]))))
    return arms, joints, points, directions


def sign_flip(values, draws=1_000_000):
    """Two-sided test with a shared sign for every occurrence of a seed label."""
    v = values[values != 0]
    cutoff = abs(v.sum()) - 1e-10 * abs(v).sum()
    if len(v) <= 16:
        bits = (np.arange(2 ** len(v))[:, None] >> np.arange(len(v))) & 1
        return (abs((1 - 2 * bits) @ v) >= cutoff).mean()
    rng = np.random.default_rng(0)
    chunk = 2_000_000 // len(v)
    hits = 0
    for start in range(0, draws, chunk):
        signs = 2 * rng.integers(0, 2, (min(draws - start, chunk), len(v))) - 1
        # Avoid invoking a threaded BLAS kernel for every small batch.
        hits += np.count_nonzero(abs(np.einsum("ij,j->i", signs, v)) >= cutoff)
    return (hits + 1) / (draws + 1)


def adjust(joints):
    """Holm correction for the six frozen comparisons of joint success."""
    pairs = sorted({p for p, _ in joints})
    pv = {}
    for method in METHODS[1:]:
        if all((p, method) in joints for p in pairs):
            pv[method] = sign_flip(sum(joints[p, "sparse"] - joints[p, method] for p in pairs))
        else:
            pv[method] = 1.0  # missing name comparison still counts in the family
    adjusted = {}
    prev = 0
    for rank, method in enumerate(sorted(pv, key=pv.get)):
        prev = max(prev, min(1.0, (len(pv) - rank) * pv[method]))
        adjusted[method] = prev
    return adjusted


def pooled(arms, adjusted):
    rows = []
    for analysis in ("frozen", "resolved"):
        for method in METHODS:
            pairs = sorted(p for mode, p, m in arms if mode == analysis and m == method)
            if not pairs:
                continue
            obs = np.mean([arms[analysis, p, method] for p in pairs], axis=0)
            diffs = np.mean([arms[analysis, p, "sparse"] - arms[analysis, p, method]
                             for p in pairs], axis=0)
            valid = np.isfinite(diffs[1:]).all(axis=1)
            row = dict(analysis=analysis, method=method, directions=len(pairs),
                       **dict(zip(METRICS, obs[0])))
            for i, metric in enumerate(METRICS[1:], 1):
                ci = np.quantile(diffs[1:, i][valid], [0.025, 0.975])
                row[f"delta_{metric}"] = diffs[0, i] if method != "sparse" else ""
                row[f"lo_{metric}"] = ci[0] if method != "sparse" else ""
                row[f"hi_{metric}"] = ci[1] if method != "sparse" else ""
            row["dropped_share"] = 1 - valid.mean()
            row["p_holm"] = (adjusted[method] if analysis == "frozen" and
                             len(pairs) == 3 and method != "sparse" else "")
            rows.append(row)
    return rows


def transfer():
    """Apply one global dose mixture to 14 new directions (descriptive only)."""
    groups = defaultdict(list)
    for row in read_csv(DATA / "transfer_counts.csv"):
        groups[row["pair"], row["method"]].append(row)
    results = []
    for (pair, method), rows in groups.items():
        first = rows[0]
        weights = np.array([float(r["weight"]) for r in rows])
        if not np.isclose(weights.sum(), 1):
            raise ValueError(f"Incomplete transfer data: {pair} {method}")
        rates = np.array([[int(r[k]) / int(r["n"]) for k in ("acquired", "retained", "both")]
                          for r in rows])
        results.append(dict(pair=pair, direction=first["direction"], traits=first["traits"],
                            method=method, **dict(zip(METRICS, weights @ rates)),
                            max_acq=rates[:, 0].max() if method == "sparse" else ""))
    return results


def run(out: Path):
    arms, joints, curves, directions = analyze_curves()
    summary = pooled(arms, adjust(joints))
    write_csv(out / "bird_curves.csv", curves)
    write_csv(out / "bird_directions.csv", directions)
    write_csv(out / "bird_summary.csv", summary)
    write_csv(out / "bird_transfer.csv", transfer())
