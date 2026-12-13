"""NumPy inference for the ReLU and thresholded BatchTopK dictionaries."""

from dataclasses import dataclass

import numpy as np


@dataclass
class SAE:
    W_enc: np.ndarray  # input dimension x features
    b_enc: np.ndarray
    W_dec: np.ndarray  # one row per feature
    b_dec: np.ndarray
    center: np.ndarray
    scale: float = 1.0
    rule: str = "relu"
    param: float = 0.0  # calibrated threshold for BatchTopK inference

    def __post_init__(self):
        dim, width = self.W_enc.shape
        if self.W_dec.shape != (width, dim) or self.b_enc.shape != (width,):
            raise ValueError("Encoder and decoder dimensions disagree")
        if self.b_dec.shape != (dim,) or self.center.shape != (dim,):
            raise ValueError("Expected one bias and center per input dimension")
        if not np.isfinite(self.scale) or self.scale <= 0:
            raise ValueError("The preprocessing scale must be positive")
        if self.rule not in ("relu", "threshold") or not np.isfinite(self.param):
            raise ValueError("Expected ReLU or a finite BatchTopK threshold")

    @classmethod
    def load(cls, path):
        """Read a numerical export of the model and its preprocessing."""
        with np.load(path, allow_pickle=False) as data:
            return cls(*(data[key] for key in ("W_enc", "b_enc", "W_dec", "b_dec", "center")),
                       float(data["scale"]), str(data["rule"]), float(data["param"]))

    def encode(self, x):
        normalized = (np.asarray(x, dtype=np.float32) - self.center) / self.scale
        h = normalized @ self.W_enc + self.b_enc
        if self.rule == "relu":
            return np.maximum(h, 0)
        return np.where(h > np.float32(self.param), h, np.float32(0))

    def decode(self, z):
        return (z @ self.W_dec + self.b_dec) * self.scale + self.center
