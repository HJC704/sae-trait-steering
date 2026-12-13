# Sparse Auto Encoder for TaxaAdaptor

**[Read the blog](https://hjc704.github.io/blog/sae/)**

Jiacheng Hou · Boston University · CS 599, Deep Visual Generative Models · Fall 2026

![Three TaxaAdapter renders with the same initial noise. The central butterfly has one coefficient edited.](figures/butterfly_steering.png)

Can a butterfly gain a moth’s white wing band and keep its own blue patch? The edit in the middle changes one feature of a sparse autoencoder. Look back at the original before deciding whether the blue was preserved.

## What survived the edit?

- **Butterflies.** Raising feature 15574 to the donor value increased donor similarity in 15 of 16 seeds. Only four edits met the criterion for a new white band. Only three source images had both the blue patch and the absence of a clear band needed to test preservation. None of those three confirmed both outcomes.
- **Birds.** On held-out seeds in three editing directions, the three-feature method retained the source trait more often than Top 32 at similar target acquisition. The planned test of joint success did not establish superiority over the interpolation methods.
- **Transfer.** A single fixed three-feature setting reached 50% target acquisition in three of 14 additional directions. The best approach depended on the direction and availability of trait labels.

| Frozen settings on new seeds | Target acquired | Source retained | Both in one image |
|---|---:|---:|---:|
| SAE Top 3 | 43.0% | **54.6%** | 25.9% |
| BioCLIP interpolation | 39.1% | 48.3% | 20.0% |
| Token interpolation | 50.4% | 39.5% | 21.3% |
| SAE Top 32 | 41.3% | 46.1% | 20.5% |
| Token routing | 44.8% | 59.9% | 30.7% |
| Best dense alternative per direction | 52.7% | 61.5% | **35.4%** |

The main comparison used 24 development seeds and 64 eligible test seeds per direction. The dense row uses late routing for one direction and supervised trait directions for two. Sparse minus dense joint success was −9.5 percentage points (95% interval −16.3 to −2.7, Holm-adjusted p = 0.041). All bird scores come from Qwen3-VL-8B. These findings concern generated images of two species pairs.

![Measured acquisition and retention at successively stronger doses.](figures/acquisition_retention.png)

Dots follow the measured doses in order. Large symbols mark development-selected settings. The vertical line marks 50% acquisition. A separate test-set rematching analysis is exploratory. About 35% of paired resamples could not reach that target across directions. See the [estimates and intervals](tables/bird_summary.csv).

## Run the steering demo

The demo reproduces the butterfly edit on a CPU with the included 5 KB example. It needs no model downloads.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.steering
python -m unittest discover -s tests
```

The demo adds the change (10.9872 − 2.1941) times the learned direction to the original butterfly embedding. The resulting vector must match the SHA-256 recorded at image generation. Try the [side-by-side alternatives](figures/all_methods.png) or inspect the [per-seed transitions](tables/butterfly_pairs.csv).

The [source guide](src/README.md) covers SAE training and editing. The statistical analysis requires archived inputs, which are optional and excluded from this checkout. Tests that need them are skipped by default. Run `python analysis/reproduce.py --help` for recovery instructions.

## Repository map

| Location | Contents |
|---|---|
| [src](src/) | SAE inference, example training loop, steering demo and scoring rules |
| [analysis](analysis/) | Paired statistics and plotting code |
| [tables](tables/) · [figures](figures/) | Reproduced numbers, contact sheets and vector plots |
| [Acknowledgments](ACKNOWLEDGMENTS.md) | Upstream projects, related work and AI assistance |
