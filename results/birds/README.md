# Reading the bird experiment

These files start at the automatic trait readings. Reproduction needs no generator, model checkpoint, image downloads or Slurm. The source experiment was WI-009, with development choices frozen at commit `f889318` before rendering edited test images.

| Direction ID | Source → donor | Acquire T | Retain R |
|---|---|---|---|
| 150940-165474 | *Setophaga cerulea* → *S. discolor* | Yellow throat | White belly |
| 16462-70542 | *Motacilla alba* → *M. flava* | Yellow throat | White belly |
| 70542-16462 | *Motacilla flava* → *M. alba* | White belly | Yellow throat |

## What is measured

[seeds.csv](seeds.csv) holds 7,808 scored records, one per direction, arm, setting and seed for the unedited source A and the selected methods' dose curves. Each direction uses 64 held-out seeds with a single source bird, T initially absent and R initially present, both readable. There are 192 direction–seed units but only 133 seed labels. Qwen3-VL-8B yes/no readings use `1` for visible and present, `0` for readable and absent and `?` for unreadable. Acquisition counts T=1, retention counts R=1 and J requires both on the same image. Every image stays in each denominator. The same reader informed selection on separate development seeds. Independent AI ratings failed pilot validation, so these are model judgments.

[choices.csv](choices.csv) records the method selected within each family on 24 development seeds per direction. The sparse edit uses the three largest absolute code differences from a BatchTopK SAE (4,096 features, training k=32, seed 42). The first two directions edit text embeddings and the third edits adapter tokens. The dense comparison uses late-step routing for the warbler direction and supervised CUB trait directions for the wagtails. Thus the dense and routing rows for the warbler use the very same inputs. No name mixture qualified for that direction.

## Reading the reproduced tables

- **Frozen.** Apply the development weights to the test readings. A weight `w` gives `w × score(lo) + (1 − w) × score(hi)`. This is a mixture of observed outcomes at two doses. A single image can only score zero or one.
- **Resolved.** Refit the dose weights on the held-out curve as a descriptive check. Find the first upward crossing of 50% acquisition in dose order, starting from the unedited source. Use the same weights for retention and J. Never extrapolate. A name has no dose and qualifies within 15 percentage points of 50%, so its row can differ from 50%.
- **Pooling.** Give equal weight to each available direction. Differences in `bird_summary.csv` are sparse minus comparator on their shared directions. Check the `directions` column before comparing levels. At the refitted point only the three interpolations cover all three directions.
- **Uncertainty.** Resample the 133 seed labels 10,000 times with NumPy seed 0, sharing each draw across arms and directions. Repeat matching within each refitted draw. The 95% intervals are paired percentile intervals among the draws for which every required match exists. The missing fraction is `dropped_share`. For the sparse row this refers to that method alone. Only the pooled frozen J tests have confirmatory status. They use one sign per seed label, one million random sign patterns, seed 0 and Holm correction over six comparisons. Name mixing counts as p=1 for adjustment and has no three-direction test.
- **Curves.** In `bird_curves.csv` only connect settings within the same direction and method, in dose order. A dose of 1 can mean different interventions in different methods.

## Transfer check

[transfer_counts.csv](transfer_counts.csv) contains integer outcome counts for 32 eligible seeds in each of 14 additional directions. The first two groups contain seven external directions in total, and the near group has seven more in *Setophaga*. Some share species and generated images. The global rule uses the token SAE in every direction, with weights 0.8125 and 0.1875 on doses 1 and 1.5. The file includes all eight sparse doses to test whether any reach 50%. It includes the two weighted doses of the CUB trait direction wherever available. The results are descriptive.

In `bird_transfer.csv`, three of the 14 sparse directions reach 50% at the fixed mixture. Eight never reach that threshold on the whole tested grid. In all ten directions with a dense alternative, J is lower for the sparse method. These comparisons do not match acquisition on the new species.

## Source fingerprints

The CSV extracts use the eligible scored rows of the original held-out or transfer block. These SHA-256 digests identify the original study files for provenance. The originals are not required to run this repository.

| Original file | SHA-256 |
|---|---|
| heldout.parquet | `2156624df368f869719c26b752ce8f3d9f8067fc60ac5b070c4eebe561738831` |
| freeze/choice.json | `ad290a0ad32a79453ca1037e4b20b61bd7744c3ff01e4a0ab6d6ef085f26ef87` |
| transfer.parquet | `44ee860acedaebddc69e3ffe429a399d1d09a8ab03bb0ee52aefb923d3c26b1a` |
| transfer-ext.parquet | `37f5c09f16fd4b882a1372560f99ae74419eb2a50a9fd9e45e011bcf855a65d2` |
| transfer-near.parquet | `01f8b9ba42b5adf0760ee0c4907a6f90ded6c364e67c887874a20a65025ffcd0` |
