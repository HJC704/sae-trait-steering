# Can we edit one trait without losing another?

*Exploring sparse autoencoders for fine-grained species generation*

**Jiacheng Hou** · Boston University · CS 599 · Fall 2026

Look at the white stripe on the moth’s wings, on the right. Could we give that stripe to the butterfly on the left and keep the blue on its hindwings?

![A butterfly, a one-feature edit, and a moth generated with the same seed.](../figures/butterfly_steering.png)

*Figure 1. A generated Junonia oenone, its edit and a generated Mesoleuca gratulata. All three started from the same noise, seed 862012. The middle image changes one number in the butterfly’s representation.*

The middle image looks promising. I can trace a broad white band across each forewing, and there’s a patch of blue below it. Now cover the other two pictures and look closely at the original. How much blue can you actually see?

That question changed my experiment. I could show that two traits appeared together after an edit. To say the edit **preserved** a trait, I also needed evidence that it was there before.

> In a follow-up with birds, editing three features kept the source trait in 54.6% of images, compared with 46.1% for editing 32. But keeping one trait and adding another on the same animal proved harder.

I’ll start with the one number that changed these wings, then show how I tested what survived the edit.

## Where does a species name go?

A diffusion model starts with noise and repeatedly refines it into an image. [TaxaAdapter](https://arxiv.org/abs/2603.26128) gives it an extra clue at each stage. Alongside a prompt about the scene, it receives a numerical description of the species, built from its taxonomic name and lineage by [BioCLIP 2](https://arxiv.org/abs/2505.23883).

The obvious way to mix two species is to move halfway between their descriptions. That moves every coordinate where they differ. If I care about just one marking, can I make a smaller, more selective change?

![An SAE decomposes a species embedding before a change is sent to the image generator.](../figures/how_it_works.png)

*Figure 2. The edit path. Each bar in the middle stands for a number. Orange shows a change to one coefficient. The scene prompt and initial noise stay fixed.*

### Learning a vocabulary of edits

I froze the species encoder and image generator. From TreeOfLife-1M annotations I obtained 167,614 distinct resolved taxonomy strings representing 166,625 species identities. Each string gave me a vector of 768 numbers.

A **sparse autoencoder** (SAE) learns to describe that vector using a few entries from a larger dictionary. A linear layer assigns each entry a weight. ReLU sets negative weights to zero. A second linear layer adds the weighted dictionary directions back together. I trained both layers to minimize reconstruction error plus 0.0001 times the sum of the weights.

About 320 of 16,384 entries were active per input. The SAE explained 93.28% of the variance on its training corpus. That tells me how well it reconstructs the vectors. I still have to find out what the entries do.

### Changing one number

For feature 15574, the butterfly’s weight was 2.19 and the moth’s was 10.99. The decoder tells us which way to move the original vector for each unit of that feature.

> Edited vector = original vector + (10.99 − 2.19) × direction 15574

Adding just that difference keeps the part of the original vector the SAE failed to reconstruct. It gives us a precise intervention, even if its visual effects turn out to be broad.

## How I found feature 15574

The butterfly activated 326 entries. I tried all 95 with weight at least 1. For each, I set its weight to zero or to the largest value seen for that entry in the corpus. Four noise seeds per setting, plus four shared originals, gave me **764 images**.

![Three examples from the feature screen. Each row shows suppression, the unchanged image, and enhancement.](../figures/feature_discovery.png)

*Figure 3. Three selected rows. Read left to right within a row. The numbers on the left identify the feature and the noise seed. Turning 7016 off left only a flower in this seed. Turning it up changed the petals too.*

### A discovery screen, with plenty of room for luck

A visual model recorded changes in appearance and pose. Of 95 entries, 73 showed a consistent change on at least two seeds, 18 on at least three, and just three on all four. Increasing 15574 expanded the visible white area on all four. Increasing 7016 expanded blue. Feature 2978, first flagged in a comparison within the genus, suggested a link to eyespots.

I had searched dozens of features and many possible changes. So I took a narrower question to fresh seeds. Would more white form a band in the right place?

## More moth-like, but where?

I asked two automated readers, independently and without method labels, to look for a broad white band across the middle of a forewing and a clear blue patch on a hindwing. Each trait could be absent, partial, clear or unreadable. A new band had to go from absent or partial to clear for both readers.

![The donor rank improves on an example without a confirmed new band. The grid tracks the 16 individual seeds.](../figures/seed_check.png)

*Figure 4. Left, the moth climbed from rank 3,657 to 79 among 166,625 species. Neither reader confirmed a new band. Right, the same 16 seeds at 100% strength. “Also blue” requires a new band and clear blue after editing. “Kept blue” also requires clear blue before editing.*

### Two methods tied on white bands

I used eight development seeds to choose interpolation strengths, then tested 16 new ones. Each method reused the same prompt and noise per seed. ΔA and ΔB measure the change in BioCLIP 2 similarity to the source and donor names. A positive ΔB means the whole image scored closer to the moth.

| Edit | ΔA | ΔB | New band | Also blue | Kept blue |
|---|---:|---:|---:|---:|---:|
| Name mixing | −0.0485 | −0.0592 | — | — | — |
| BioCLIP 50% | −0.0315 | +0.0611 | 4/16 | 1/16 | 0/16 |
| Top 32 at 50% | −0.0168 | +0.0509 | 1/16 | 0/16 | 0/16 |
| Remove 15574 | +0.0087 | +0.0185 | 1/16 | 0/16 | 0/16 |
| **15574 at 100%** | −0.0032 | +0.0445 | 4/16 | 2/16 | 0/16 |
| 15574 at 150% | −0.0147 | +0.0624 | 2/16 | 1/16 | 0/16 |

*Table 1. Top 32 edits the 32 largest activation changes weighted by decoder length. Removing 15574 leaves 31. All three counts require a new band. The mixed name Junonia gratulata has no local scores. A dose of 150% goes halfway beyond the donor.*

Both doses of 15574 raised the donor score on 15/16 seeds. Pushing 50% further raised the average score, yet new bands fell from four to two. At 100%, the source score also fell less than with interpolation. Did the blue survive? Only four originals had confirmed blue, and only three of those lacked a clear band. The single edit kept blue in two of four, interpolation in one of four. Neither added a band while keeping that original blue.

At 100%, six joint comparisons were unreadable and one split the readers. All stayed in the denominator. One reader also changed its band grade when only background leaves were masked in a calibration image. These counts are exploratory.

## Two features, two independent controls?

I switched to a different butterfly, *Limenitis arthemis*. The idea was simple. Raise 2978 to add eyespots. Lower 7016 to reduce blue. If they work independently, the effect of one should be similar at each setting of the other.

![Six paired renders of Limenitis arthemis with two settings for feature 7016 and three for feature 2978.](../figures/two_feature_control.png)

*Figure 5. One illustrative seed, 710028, with the dorsal-view prompt. Read across for eyespots and down for blue. 7.92 was the largest observed weight for 2978. The right column goes well beyond it.*

### What happened over 32 seeds?

I compared the upper-left setting to each edit at the observed maximum. Two model readers counted eyespots and estimated the fraction of visible wing area on one side that was blue or cyan.

| Edit | Change in eyespots | Change in blue area |
|---|---:|---:|
| Raise 2978 | +0.34 | −0.92 points |
| Zero 7016 | +0.05 | −2.61 points |
| Both edits | +0.21 | −3.69 points |

*Table 2. Mean changes for 19 comparable seeds for eyespots and 24 for blue. Area differences are percentage points. Each comparison requires a readable view of the same side of the animal.*

For the two-image comparison of original versus combined edit, 20 seeds were readable. Only **3 of 20** showed both more eyespots and less blue. At twice the maximum it was 6 of 18. The two features have different tendencies, but this grid alone cannot establish independence.

## A fairer test starts before the edit

Could I count on the moth to have a white band in the first place? In a separate screen, Qwen3-VL-8B saw a white band on 42% of readable moths (23/55) and 48% of readable butterflies (142/297). The donor had no clear advantage.

Birds offered a cleaner test. For *Motacilla alba* the reader saw a yellow throat in 0 of 396 readable sources. For *M. flava* it saw one in 46 of 50 donors. I could now ask for a yellow throat while keeping a white belly.

![Two warbler seeds across source, sparse edit, embedding interpolation and routing.](../figures/warblers.png)

*Figure 6. Two contrasting Setophaga cerulea → S. discolor examples. The reader confirmed both traits for Top 3 in the first row, and for interpolation and routing in the second. Look closely at the first row’s belly. These tiny regions make automatic grading difficult.*

### Three questions for each generated bird

I screened 297 candidate pairs. The main comparison covers two pairs in three directions. The warblers above and the white-to-yellow wagtail edit target yellow throats and retain white bellies. Reversing the wagtails swaps the two goals.

I kept seeds whose source already had the trait to preserve and lacked the target. Each edited bird then contributed to three rates. **Acquisition** counts a visible target. **Retention** counts the original trait. **Joint success** requires both on the same bird. Unreadable traits count as unconfirmed. The last test borrows the same-image idea from [work on concept blending](https://arxiv.org/abs/2411.03595v1).

For birds I used separate BatchTopK dictionaries of 4,096 entries each. I changed the three coefficients with the largest absolute source-to-donor differences. Top 3 edited text except for the reverse wagtail direction, where it edited adapter tokens. Top 32 always edited text, so the comparison also varies the editing site.

## How much of the source survives?

An edit that does nothing keeps every original trait. To make the comparison useful, I first tuned each adjustable method to acquire the target about half the time on 24 development seeds per direction. I then froze the choices and tested 64 new, eligible seeds in each direction.

![Acquisition versus retention at all measured doses for the three directions.](../figures/acquisition_retention.png)

*Figure 7. Each line connects measured doses in order, including the original at upper left. Large symbols show frozen settings, sometimes mixtures of neighboring doses. The dashed line marks 50% acquisition. At a given horizontal position, higher means better retention.*

| Method | Acquire | Retain | Both |
|---|---:|---:|---:|
| **SAE Top 3** | 43.0% | 54.6% | 25.9% |
| BioCLIP interpolation | 39.1% | 48.3% | 20.0% |
| Token interpolation | 50.4% | 39.5% | 21.3% |
| SAE Top 32 | 41.3% | 46.1% | 20.5% |
| Token routing | 44.8% | 59.9% | 30.7% |
| Best dense alternative | 52.7% | 61.5% | 35.4% |

*Table 3. Each direction has equal weight. Routing supplies donor tokens during selected layers or steps. The dense row uses the development winner per direction, late routing for the warblers and supervised [CUB](https://data.caltech.edu/records/65de6-vp158) trait directions for both wagtails. No name mix qualified for all three.*

### The most informative comparison

Top 3 and Top 32 acquired the target at similar rates. **Top 3 kept the source trait 8.5 percentage points more often.** Yet in the white-to-yellow wagtail direction, retention rose from 54.4% to 59.7% while joint success stayed at 33.4%. The extra retention came on edits that missed the target.

Joint success was the prespecified test. Top 3 did not beat any interpolation reliably. The best dense alternative led Top 3 by 9.5 points (95% interval 2.7 to 16.3, Holm-adjusted p = 0.041). It also acquired the target more often. The settings chosen on development seeds had drifted.

## What if we match the edits again?

As a sensitivity check, I used the test curves themselves to find the first two adjacent doses that crossed 50% acquisition. I mixed their outcomes in the proportions needed to reach 50%. If no doses bracketed it, I left that comparison out.

![Paired retention differences under frozen and test-rematched strengths.](../figures/heldout_comparison.png)

*Figure 8. Positive differences favor Top 3. Bars are 95% paired bootstrap intervals from 10,000 resamples of 133 distinct seed labels across 192 direction–seed combinations. The intervals describe these directions, not a population of species.*

At 50% acquisition, Top 3 retained the original trait in **53.7%** of images, compared with 37.6% for BioCLIP, 38.0% for tokens and 33.1% for Top 32. That last gap was 20.6 points. Its interval ran from 0.8 to 29.5 points.

There is a catch. About 35% of the resamples failed to reach the target for these comparisons. The intervals use only the matched draws. Choosing doses on test data can also bias the comparison. Another caution came from the two wagtail directions. At equal acquisition the supervised directions kept the source trait 18.1 points more often than Top 3.

### What I would trust

I would use a sparse edit to try a specific change. I would check the original trait in every source image first, and I would still compare with a supervised direction when labels are available. On 14 new directions, one fixed Top 3 recipe reached 50% acquisition only three times. On eight, even the full dose sweep fell short.

The bird measurements also depend on one reader, Qwen3-VL-8B, used both for development and scoring. A separate AI panel failed its validation check. And rotating directions within the same feature subspace sometimes improved the result. One useful edit is weak evidence that a single coordinate uniquely represents the trait.

> Go back to the first butterfly. The white band and blue patch look convincing together. It takes the unedited image to tell us whether the blue survived.

### Further reading

[Stevens et al. on testing SAE interpretations](https://arxiv.org/abs/2502.06755) · [Olson et al. on SAE interventions in vision models](https://openaccess.thecvf.com/content/ICCV2025W/Findings/papers/Olson_Probing_the_Representational_Power_of_Sparse_Autoencoders_in_Vision_Models_ICCVW_2025_paper.pdf)

*All animal images here were generated with TaxaAdapter. The companion repository includes the recorded readings, code, statistical checks and AI-use notes.*
