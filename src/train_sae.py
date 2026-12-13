"""Standalone PyTorch version of the butterfly ReLU + L1 training loop."""

import argparse
import math
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F


def train(x, *, epochs, width=16_384, batch_size=16_384, seed=42):
    """Train on a matrix of raw, frozen embeddings already placed on the device."""
    if x.ndim != 2 or not x.shape[1] or not 0 < width <= len(x):
        raise ValueError("Provide a matrix with at least one row per SAE feature")
    if epochs < 1 or batch_size < 1:
        raise ValueError("epochs and batch_size must be positive")

    torch.manual_seed(seed)
    n, dim = x.shape
    # Match the experiment's data-based initialization. The encoder and
    # decoder start as transposes and learn independently from the first step.
    sample = x[torch.randperm(n, device=x.device)[:max(65_536, width)]]
    centered = sample[:width] - sample.mean(dim=0)
    noise = nn.init.kaiming_uniform_(torch.empty_like(centered))
    initial = F.normalize(0.8 * centered + 0.2 * noise, dim=1)
    decoder = nn.Parameter(initial)
    encoder = nn.Parameter(initial.T.clone())
    b_enc = nn.Parameter(x.new_zeros(width))
    b_dec = nn.Parameter(x.new_zeros(dim))
    params = [encoder, b_enc, decoder, b_dec]
    optimizer = torch.optim.Adam(params, lr=0.0)
    total = epochs * math.ceil(n / batch_size)
    warmup = min(500, total - 1)
    step = 0
    for _ in range(epochs):
        for batch in torch.randperm(n, device=x.device).split(batch_size):
            with torch.no_grad():
                decoder.copy_(F.normalize(decoder, dim=1))
            inputs = x[batch]
            z = torch.relu(inputs @ encoder + b_enc)
            reconstruction = z @ decoder + b_dec
            loss = F.mse_loss(reconstruction, inputs) + 1e-4 * z.sum(dim=1).mean()
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            # A unit row can only move along a tangent to the unit sphere.
            with torch.no_grad():
                parallel = (decoder.grad * decoder).sum(dim=1, keepdim=True)
                decoder.grad.sub_(parallel * decoder)
            nn.utils.clip_grad_norm_(params, 1.0, error_if_nonfinite=True)
            if step < warmup:
                factor = step / warmup
            else:
                progress = (step - warmup) / (total - warmup)
                factor = (1 + math.cos(math.pi * progress)) / 2
            optimizer.param_groups[0]["lr"] = 4e-4 * factor
            optimizer.step()
            step += 1

    weights = {key: p.detach().cpu().numpy() for key, p in
               zip(("W_enc", "b_enc", "W_dec", "b_dec"), params)}
    return dict(**weights, center=np.zeros(dim, np.float32), scale=1.0, rule="relu", param=0.0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("embeddings", type=Path, help="N x D NumPy .npy matrix")
    parser.add_argument("output", type=Path, help="Dictionary .npz file")
    parser.add_argument("--epochs", type=int, required=True)
    parser.add_argument("--width", type=int, default=16_384)
    parser.add_argument("--batch-size", type=int, default=16_384)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--device", default="cpu")
    args = parser.parse_args()
    x = torch.as_tensor(np.load(args.embeddings, allow_pickle=False),
                        dtype=torch.float32, device=args.device)
    weights = train(x, width=args.width, batch_size=args.batch_size, seed=args.seed,
                    epochs=args.epochs)
    np.savez(args.output, **weights)


if __name__ == "__main__":
    main()
