# Sparse Auto Encoder for TaxaAdaptor

**[Read the blog](https://hjc704.github.io/blog/sae/)** · Jiacheng Hou · Boston University · CS 599 · Fall 2026

Can we add a moth’s white wing band while keeping a butterfly’s blue patches? This project tests whether editing a few sparse autoencoder (SAE) features preserves more of the original traits than interpolating between species embeddings.

| Source reference | SAE f15574 | Donor |
|:---:|:---:|:---:|
| ![Blue and white butterfly on sand](figures/source-butterfly.webp) | ![Butterfly with broad white wing markings after steering f15574](figures/sae-f15574.webp) | ![Moth with a white band across its wings](figures/donor-moth.webp) |

## Run the demo

Reproduce the f15574 embedding edit on a CPU with Python 3.12. No model download is required.

```bash
python -m pip install -r requirements.txt
python -m src.steering
```

[Training and editing](src/README.md) · [Tables](tables/) · [Figures](figures/) · [Credits](ACKNOWLEDGMENTS.md)
