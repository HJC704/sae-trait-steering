"""Trait endpoints for the two study phases. Each function scores one image or pair."""


def bird_reading(target, retained):
    """Preselected sources have T absent and R present. Unreadable counts as unconfirmed."""
    if {target, retained} - {"1", "0", "?"}:
        raise ValueError("Unknown trait reading")
    t, r = target == "1", retained == "1"
    return t, r, t and r


def transitions(base, edit):
    """First compare within a reader and seed, then check agreement across readers."""
    bands, joints = [], []
    for rater in ("a", "b"):
        before, after = base["band_" + rater], edit["band_" + rater]
        blue0, blue1 = base["blue_" + rater], edit["blue_" + rater]
        band = None if "" in (before, after) else before in ("0", "1") and after == "2"
        joint = (None if band is None or "" in (blue0, blue1)
                 else band and blue0 == blue1 == "2")
        bands.append(band)
        joints.append(joint)

    def blue(row):
        return row["blue_a"] == row["blue_b"] == "2"

    eligible = blue(base) and all(base[k] in ("0", "1") for k in ("band_a", "band_b"))
    metrics = dict(base_eligible=int(eligible), base_blue=int(blue(base)),
                   blue_retained=int(blue(base) and blue(edit)),
                   cooccurrence=int(all(bands) and blue(edit)))
    for label, votes in (("band", bands), ("joint", joints)):
        metrics[label + "_hit"] = int(all(votes))
        metrics[label + "_unreadable"] = int(None in votes)
        metrics[label + "_disagree"] = int(None not in votes and votes[0] != votes[1])
    # Name mixing never underwent local scoring. Missing is distinct from an abstention.
    if edit["arm"] == "mixed":
        return dict.fromkeys(metrics)
    return metrics
