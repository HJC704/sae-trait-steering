# Butterfly measurements

These tables are compact exports from earlier experiments with the same 16,384-feature ReLU text dictionary. They contain automated measurements. The analysis recomputes outcomes from them without rerunning diffusion or asking an image reader to grade the pictures again.

| Included CSV | Original run and input | Unit |
|---|---|---|
| `features.csv` | `oenone-steering-20261202/features.csv` | Feature, source activation and largest observed activation M |
| `discovery_votes.csv` | Same run, `analysis/trait-directions.csv` | One signed observation per feature, dose, trait and seed after merging synonyms |
| `wing_grades.csv` | `flagship-15574-20261202/report/paired-seeds.csv` and `name-mixing/scores.csv` | One generated image with two species scores, ranks and available reader grades |
| `wing_measurements.csv` | `arthemis-steering-20261201` and `arthemis-dorsal-20261201`, both from `analysis/measurements.csv` | One anatomical side per image and reader |
| `negative_probe.csv` | `arthemis-7016-negative-710028/analysis/blue-measure/summary.csv` | Pixel counts for one seed at three doses |

## Feature screen

Of 326 positive activations for *Junonia oenone*, 95 reached 1. Each was set to zero (`off`) and its own M (`up`) on four seeds. The four unedited images were reused, giving 764 images. The exploratory reader recorded a decrease (−1), no change (0), an increase (1) or an unreadable trait (NA). The export keeps appearance and posture and omits duplicate rows describing the opposite sign. Each feature gets the largest number of seeds supporting a single direction for a single trait at one dose. Searching many traits and keeping the maximum makes these counts a discovery screen. New seeds are needed for evaluation.

## New white band and preserved blue patch

Each of 16 formal seeds shares a prompt and initial noise across conditions. A is *Junonia oenone* and B is *Mesoleuca gratulata*. The two scores are whole-image BioCLIP-2 cosines to species text prototypes. Ranks run from 1 to 166,625. The letters in `band_a`, `blue_a`, `band_b` and `blue_b` instead identify two blinded model readers, GPT-6.2 Astra and Sol.

- `base` is the source. `f15574` and `f15574_150` move one coefficient from 2.194 to 10.987 and 15.384 respectively.
- `bio` interpolates full embeddings. `top` interpolates 32 SAE coefficients selected by absolute activation difference times decoder norm. `drop` omits f15574 from that set, leaving 31. Suffixes are percentages. The 50% interpolation settings in the main comparison were selected on eight separate development seeds. `drop` inherits the dose of `top`.
- `mixed` uses *Junonia gratulata*. No local grades were collected for this condition. Its local counts stay blank.

For each visible part, 0 means absent, 1 means weak or partial and 2 means clear. Blank grades indicate that the reader could not judge the part or the image was invalid. A clear white band must cross roughly half the local width of a single dorsal forewing near its middle. A clear blue patch must extend beyond a thin rim or point on the dorsal hindwing. The clearest side may differ between traits.

For each reader separately, a new band requires 0 or 1 → 2. Strict joint success also requires the blue patch to go from 2 → 2. Both readers must agree on success. If either lacks a required grade, the outcome is unreadable. Otherwise a split decision is a disagreement. Both cases remain in the 16-seed denominator. The exploratory `cooccurrence` count requires a new band and clear blue after editing, even if the original lacked clear blue. One reader changed a band grade after only background leaves were masked during calibration. Treat the local readings as exploratory.

## Eyespots and blue area

For *Limenitis arthemis*, the original and dorsal-view prompts use the same 32 seeds. Each prompt has six arms. Relative to the source, `blue` sets f7016 from 2.223 to 0, `eye_m` and `eye_2m` set f2978 from 0 to 7.918 and 15.837, and `both` combines the corresponding edits. The second dose exceeds the observed maximum.

For a joint hit, both readers must see both measures on one shared side in the source and joint edit. Prefer the anatomical left when both sides work. Average reader values, then require a positive change in eyespot count and negative change in blue percentage. Blue percentage uses the union of the two wing masks on that side. Four-arm effects require the same side across all four conditions for each measure separately. This gives different denominators. Blue changes are signed percentage points relative to the source. Interaction equals the joint change minus both single changes.

The negative f7016 probe holds f2978 at zero. It uses a separate HSV rule inside the anatomical left wing mask (hue 175–250°, saturation ≥ 0.40 and value ≥ 0.22). These three measurements are a single-seed illustration and should stay separate from the two-reader estimates.
