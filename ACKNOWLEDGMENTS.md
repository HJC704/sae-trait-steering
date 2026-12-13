# Project credits

**Jiacheng Hou** · Boston University · CS 599, Deep Visual Generative Models · Fall 2026

## Project and upstream work

The course investigation explored SAE feature discovery, controlled changes to species conditioning, and tests of trait acquisition and preservation. It used pre-existing generative and representation models. All animal images in this package are outputs of the experiments. They are illustrations of what a model produces and should not be interpreted as natural-history records.

- Khurana et al., [TaxaAdapter](https://arxiv.org/abs/2603.26128). The study uses its taxonomic conditioning and generation pipeline. [Upstream implementation](https://github.com/Imageomics/TaxaAdapter/tree/1f8f64a53b2d5ac88aaa1e98ea0ed12e35b4a506) · [MIT notice](src/LICENSE-TaxaAdapter).
- [BioCLIP 2](https://arxiv.org/abs/2505.23883) provides the taxonomic representation and whole-image species scores. The initial SAE text corpus came from the project's TreeOfLife-1M annotations. The model and raw corpus are external to this package.
- Stevens et al., [Interpretable and Testable Vision Features via Sparse Autoencoders](https://arxiv.org/abs/2502.06755). The portable training example adapts initialization and training ideas from [saev](https://github.com/Imageomics/saev/tree/9715c45ffc5aa822bfdac9610b62664503ed1a71). See the [MIT notice](src/LICENSE-saev).
- Olson et al., [Probing the Representational Power of Sparse Autoencoders in Vision Models](https://openaccess.thecvf.com/content/ICCV2025W/Findings/papers/Olson_Probing_the_Representational_Power_of_Sparse_Autoencoders_in_Vision_Models_ICCVW_2025_paper.pdf). Related work on manipulating features in vision and text representations.
- Matsuhira et al., [Investigating Conceptual Blending of a Diffusion Model for Improving Nonword-to-Image Generation](https://arxiv.org/abs/2411.03595v1). This project's same-animal joint score is an adaptation of the co-occurrence question. Its denominators and scoring procedure differ from MCD and BCD.
- Wah et al., [Caltech-UCSD Birds-200-2011](https://data.caltech.edu/records/65de6-vp158). The bird experiments used attribute labels for screening and for supervised comparisons.
- The study used the Ohio Supercomputer Center for computation.

## AI assistance and measurement

AI tools helped with research planning, coding, analysis checks, drafting and editing the English blog, and preparing the figures and repository. The experimental data are from the archived study runs. No new model-generated cases or human annotations were added for this report.

The automatic scorers are also part of the measurement method. Two blinded visual-model readers graded butterfly parts in the focal trial. [Qwen3-VL-8B](https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct) judged the bird traits. A separate pilot panel did not clear its validation threshold. The [butterfly](results/butterfly/README.md) and [bird](results/birds/README.md) notes document uncertainty, missing grades and the limits of the comparisons.
