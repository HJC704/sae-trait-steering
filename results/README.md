# Evidence guide

This repository reproduces statistics **from recorded model judgments**. It does not rerun a reader or train a generator. [Example images](examples/index.csv) are unmodified generated PNGs. The index records their seeds, conditions, original filenames and checksums. The study manifest covers the numeric inputs.

| Blog question | Evidence | Output |
|---|---|---|
| How were the butterfly candidates selected? | [Four-seed screen](butterfly/README.md) | [Counts by repeatability](../tables/discovery.csv) |
| Did the band appear, and was the original blue still visible? | [Both readers’ grades](butterfly/wing_grades.csv) | [Paired transitions](../tables/butterfly_pairs.csv) and [arm means](../tables/butterfly.csv) |
| Can two features be controlled together? | [Same-side wing measurements](butterfly/wing_measurements.csv) | [Factorial contrasts](../tables/two_feature.csv) |
| How does changing the dose move a bird on the acquisition–retention plot? | [Chosen arms](birds/choices.csv) and [per-seed outcomes](birds/seeds.csv) | [Curves](../tables/bird_curves.csv), [directions](../tables/bird_directions.csv) and [paired comparisons](../tables/bird_summary.csv) |
| Can one fixed dose transfer to other birds? | [Counts by dose](birds/transfer_counts.csv) | [14 directions](../tables/bird_transfer.csv) |

## Background measurements

These are archived descriptive measurements outside the compact reproduction. They are provided to identify the population and the measurement used in the text.

- **Text dictionary.** The original Model A analysis (`WI-001/analysis-002/A-l1-1e-4-seed42/encoded.json`) reports 167,614 texts, 166,625 source identities, mean active count 319.9655 and explained variance 0.932754873. It used the training corpus. The dictionary and full feature matrix are not redistributed.
- **Separability screen.** WI-009 section C, Table C8, used Qwen3-VL-8B on *unedited* endpoints. The target forewing band was recorded for 142/297 readable *J. oenone* and 23/55 *M. gratulata*. The yellow throat was recorded for 0/396 *M. alba* and 46/50 *M. flava*. The corresponding warbler counts were 52/269 *S. cerulea* and 50/52 *S. discolor*. Different denominators reflect the screens and visibility. The butterfly in this screen used eyespots as its source trait. It is excluded from the three bird directions and from the 16-seed blue-patch study.
- **Rotation control.** On a 16-seed subset per bird direction, the best of 19 rotations in the same Top 32 span reached joint success in 4, 11 and 7 cases, versus 1, 6 and 5 for the chosen sparse edit, respectively (warbler, white-to-yellow wagtail, reverse). The controls used the higher-weight single dose. Selecting the best of 19 is an exploratory stress test of uniqueness, not a fair performance estimate for a new method. These are the rotated-control maxima in the archived WI-009 controls summary.
- **Independent reader check.** The alternative AI panel reached only 0.54–0.75 balanced accuracy across ten pilot questions against a 0.80 criterion. The bird comparisons therefore refer to the development reader on new seeds. The training and evaluation subjects are images synthesized by a model. No biological gene, inheritance or real hybrid is being inferred.

## Supplementary comparisons

[All methods for seed 862012](../figures/all_methods.png) include two single-feature doses, the donor, name mixing, interpolation and removal of 15574. At the 50% setting, removing that feature reduced the change in donor similarity from +0.0509 to +0.0185 but left the new-band count at 1/16. This ablation tests its effect *in the presence of the other 31 edits*.

The [two-feature table](../tables/two_feature.csv) distinguishes the two prompts. Under the original prompt the combined edit increased eyespots and reduced blue on the same readable side for 2/10 and 3/9 seeds, at the observed maximum and twice that maximum. With a dorsal prompt those figures were 3/20 and 6/18. Each prompt started with 32 seeds. Visibility changes which comparisons can be made.

In a [separate one-seed probe](../tables/negative_probe.csv), with f2978 fixed at zero, moving f7016 from 2.223 to zero and then to −2.223 changed the estimated left-wing blue fraction from 17.19% to 11.29% to 10.61%. This HSV pixel measure differs from the automated reader's estimates in the factorial experiment. A negative coefficient is an extrapolation outside the ReLU encoder’s range.

For field definitions and procedures, see the [butterfly notes](butterfly/README.md) and [bird notes](birds/README.md).
