# Can we edit one trait without losing another?

**[Read the blog · Sparse Auto Encoder for TaxaAdaptor](https://hjc704.github.io/blog/sae/)**

[Eight-page report (PDF)](report/blog.pdf) · [Report source (Markdown)](report/blog.md) · [Experiment guide](results/README.md)

Jiacheng Hou · Boston University · CS 599, Deep Visual Generative Models · Fall 2026

![Three TaxaAdapter renders with the same initial noise. The central butterfly has one coefficient edited.](figures/butterfly_steering.png)

Can a butterfly gain a moth’s white wing band and keep its own blue patch? The edit in the middle changes one feature of a sparse autoencoder. Look back at the original before deciding whether the blue was preserved.

## What survived the edit?

- **Butterflies.** Raising feature 15574 to the donor value increased donor similarity in 15 of 16 seeds. Two automated readers confirmed a new white band in four. Only three source images had both the blue patch and the absence of a clear band needed to test preservation. None of those three confirmed both outcomes.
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

Dots follow the measured doses in order. Large symbols mark development-selected settings. The vertical line marks 50% acquisition. A separate test-set rematching analysis is exploratory. About 35% of paired resamples could not reach that target across directions. See [recorded estimates and intervals](tables/bird_summary.csv) and the [statistical protocol](results/birds/README.md).

## Reproduce on a laptop

Use Python 3.12 from the repository root. The analysis works offline after dependency installation. No model downloads, external file paths, cluster access or GPU are needed.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python analysis/reproduce.py
python report/build.py
python -m unittest discover -s tests
```

On Windows, activate the environment with `.venv\Scripts\activate`. To rebuild only the numbers, run `python analysis/reproduce.py --tables-only`. To compare outputs without replacing the checked-in figures and tables, use `--out /path/to/empty-directory`. The PDF builder uses the figures in this repository and the Markdown file as its text source.

The reproduction checks input hashes, rebuilds the actual 768-number edit for the butterfly, scores the archived readings, reruns paired bootstraps and sign-flip tests, and redraws all figures. It does not regenerate the images or rerun automatic readers. A [source guide](src/README.md) explains how to train the butterfly SAE with external embeddings and optional PyTorch.

## A 5 KB edit you can run

```bash
python -m src.steering
```

The demo adds the change (10.9872 − 2.1941) times the learned direction to the original butterfly embedding. The resulting vector must match the SHA-256 recorded at image generation. Try the [side-by-side alternatives](figures/all_methods.png) or inspect the [per-seed transitions](tables/butterfly_pairs.csv).

## Repository map

| Location | Contents |
|---|---|
| [report](report/) | English blog, PDF and typesetting code |
| [src](src/) | SAE inference, example training loop, steering demo and scoring rules |
| [analysis](analysis/) | CPU reproduction, paired statistics and figures |
| [results](results/) | Compact reader outputs, frozen settings, provenance and 32 example renders |
| [tables](tables/) · [figures](figures/) | Reproduced numbers, contact sheets and vector plots |
| [Acknowledgments](ACKNOWLEDGMENTS.md) | Upstream projects, related work and AI assistance |
