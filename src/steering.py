"""Recreate a conditioning edit. No generator or model download is needed."""

import hashlib
from pathlib import Path

import numpy as np


def rank_features(z_a, z_b, decoder, *, ranking):
    """Return changed indices by descending score. Lower IDs break ties."""
    if np.shape(z_a) != (len(decoder),) or np.shape(z_b) != (len(decoder),):
        raise ValueError("Expected two codes from the same dictionary")
    dz = np.subtract(z_b, z_a, dtype=np.float32)
    score = np.abs(dz.astype(np.float64))
    if ranking == "butterfly":
        score *= np.linalg.norm(decoder.astype(np.float64), axis=1)
    elif ranking != "s1":
        raise ValueError("Choose 'butterfly' or 's1'")
    active = np.flatnonzero(score > 0)
    return active[np.argsort(-score[active], kind="stable")]


def add_changes(source, rows, changes, *, dose=1.0, scale=1.0):
    """Add selected decoded changes to the *original* vector in raw units."""
    displacement = np.asarray(changes, dtype=np.float64) @ rows.astype(np.float64)
    return (source.astype(np.float64) + dose * scale * displacement).astype(np.float32)


def steer(sae, source, donor, features, *, dose=1.0):
    """Move selected features toward donor values. A dose above one extrapolates."""
    source, donor = np.asarray(source, dtype=np.float32), np.asarray(donor, dtype=np.float32)
    if source.shape != sae.center.shape or donor.shape != source.shape:
        raise ValueError("Supply one source and donor vector from the same site")
    selected = np.asarray(features)
    width = sae.W_dec.shape[0]
    if (selected.ndim != 1 or selected.dtype.kind not in "iu"
            or np.any(selected < 0) or np.any(selected >= width)
            or len(np.unique(selected)) != len(selected)):
        raise ValueError("Provide distinct in-range integer feature IDs")
    a = sae.encode(source).astype(np.float64)
    b = sae.encode(donor).astype(np.float64)
    return add_changes(source, sae.W_dec[selected], (b - a)[selected],
                       dose=dose, scale=sae.scale)


def demo():
    """Reconstruct the exact f15574 conditioning vector for 100% steering."""
    with np.load(Path(__file__).with_name("f15574.npz"), allow_pickle=False) as data:
        source, row = data["x_a"], data["decoder"]
    change = 10.987218856811523 - 2.1940701007843018
    edited = add_changes(source, row[None, :], [change])
    digest = hashlib.sha256(edited.astype("<f4").tobytes()).hexdigest()
    if digest != "abc519df5229a0bfff5130ec63c6f3920de49e0d3a8a5a253d12dd18526a8cd4":
        raise ValueError("The result differs from the original conditioning vector")
    return digest


if __name__ == "__main__":
    print("Matched the recorded 768-value f15574 edit, SHA-256", demo())
