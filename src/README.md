# Editing the conditioning vector

Run the commands from the repository root. Only NumPy is required for the edit.

```bash
python -m src.steering
python -m unittest discover -s tests -p 'test_model.py'
```

## One real edit in 5 KB

[The small fixture](f15574.npz) contains the original 768-value *Junonia oenone* vector and the decoder row for feature 15574. Both arrays are float32. The feature's original activation was 2.1940701007843018 and its activation for *Mesoleuca gratulata* was 10.987218856811523. The demo applies the difference and compares the SHA-256 of the little-endian float32 output to the vector recorded at image generation.

The fixture comes from row 163096 of the frozen BioCLIP-2 embedding table and row 15574 of the exported butterfly dictionary. The source vector and decoder row were checked against the original `flagship-15574-20261202/conditions.json` before packaging. The demo ends at the conditioning vector. It does not run diffusion.

## From activations to an image condition

For model files in the numerical export format, the same operation extends to several features.

```python
from src.sae import SAE
from src.steering import rank_features, steer

def edit(weights_path, source, donor, k, dose, ranking):
    sae = SAE.load(weights_path)
    z_a, z_b = sae.encode(source), sae.encode(donor)
    ids = rank_features(z_a, z_b, sae.W_dec, ranking=ranking)[:k]
    return steer(sae, source, donor, ids, dose=dose)
```

Each endpoint must be one vector from the same site as the dictionary. The edit adds the selected signed coefficient differences times the corresponding decoder rows and preprocessing scale to the **original source**. This preserves the source reconstruction residual. Zero dose returns the source exactly. At unit dose the selected coefficients take their donor values in the edit calculation. Encoding the edited vector again can change other activations because the decoder rows overlap.

- **Butterfly** uses `ranking="butterfly"`, sorting by absolute activation difference times decoder-row length. The Top 32 ablation removes 15574 from that fixed list, leaving 31. For the single-feature arm, pass `[15574]` directly to `steer`. The 150% arm extrapolates the difference with `dose=1.5`.
- **Birds** use `ranking="s1"`, the largest absolute activation differences. The sparse arm edits three coordinates at the chosen site. The Top 32 comparator edits up to 32 text coordinates. For *S. cerulea* to *S. discolor*, the text dictionary gives indices 1333, 770 and 2808. Their IDs have meaning only within that dictionary.

The `.npz` export stores float32 arrays `W_enc[D,F]`, `b_enc[F]`, `W_dec[F,D]`, `b_dec[D]`, `center[D]` and scalars `scale`, `rule`, `param`. Inference supports `relu` and `threshold`. A full model and the full embedding table are external inputs. To render an edit, inject it at the original BioCLIP-2 text embedding or at the four flattened 768-dimensional taxonomic tokens of [TaxaAdapter](https://github.com/Imageomics/TaxaAdapter/tree/1f8f64a53b2d5ac88aaa1e98ea0ed12e35b4a506). Preserve the prompt, sampler and initial noise for paired comparisons.

## How the dictionaries were trained

[The portable training example](train_sae.py) implements the butterfly ReLU + L1 objective using PyTorch 2.x, an optional dependency. The input is an uncentered float32 NumPy array with one frozen text embedding per row. The full experiment used 167,614 rows, 768 input dimensions and 16,384 features. The following command shows the full-size settings and requires a suitable GPU and external data.

```bash
python -m src.train_sae embeddings.npy model.npz --epochs 597 --device cuda
```

The butterfly recipe uses seed 42, Adam with a peak learning rate of 0.0004, 500 warmup steps followed by cosine decay, batches of 16,384 including the final partial batch, and a gradient norm cap of 1. Its objective is mean squared error over all entries plus 0.0001 times the batch mean of each code's L1 norm. Encoder and decoder start as transposes and optimize separately. The portable loop simplifies shuffling, numerical kernels and checkpointing. Retraining will produce different feature IDs. For a smaller demonstration choose a width no larger than the number of input rows and reduce the batch size and epochs.

The bird dictionaries used a different recipe. BatchTopK allocated 32 slots per training row **on average** across a batch. At inference each example uses a fixed threshold calibrated on the training rows, so a single code can have more or fewer than 32 active coordinates. The dictionaries had 4,096 features, centered and scaled inputs, and an auxiliary loss for inactive features. The three-coordinate edit budget is a separate choice. The code here supports inference with these exports. It does not train the bird dictionaries.

The training example draws on the project's Model A configuration and the optimizer, initialization and gradient projection of [saev](https://github.com/Imageomics/saev/tree/9715c45ffc5aa822bfdac9610b62664503ed1a71) ([MIT notice](LICENSE-saev)). The encoding and edit routines are compact versions of the project's text and token experiments.
