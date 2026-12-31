# Does the routing signal survive product grouping?

This exploratory follow-up uses the same hash-verified public export as the [original replay](DATA.md). The original split put 130 of 1,002 validation narratives in groups with training rows. A shared group flags possible overlap. It cannot establish the cause of any prediction.

## Method

Before looking at the target labels for splitting, link eligible rows by a shared Amazon product ID, a matching normalized product name, identical normalized text, or a Jaccard overlap of at least 0.80 between sets of consecutive five-word sequences. Normalize Unicode with NFKC, fold case and tokenize word characters. Keep entire connected components together. This joins 5,007 labeled rows into 4,592 groups, with at most seven rows per group. Product names can conflate distinct products. Paraphrases, product variants and other shared templates can escape these rules.

The stratified five-fold split uses seed 42. Each narrative receives one held-out prediction. Only cleaned text enters TF-IDF and logistic regression. Fit the vocabulary, inverse document frequencies and classifier separately in each training fold. The product grouping uses no generated summary, quality score or target. The controls use the training majority, a logistic regression on scaled character and token counts, and a single within-training label permutation per fold.

| Method | Correct out of 5,007 | Accuracy |
| --- | ---: | ---: |
| Narrative TF-IDF | 3,007 | 60.06% |
| Length only | 2,607 | 52.07% |
| Training majority | 2,527 | 50.47% |
| Shuffled training labels | 2,472 | 49.37% |

The paired difference from majority was **+9.59 percentage points**. The 95% percentile interval was **+7.72 to +11.51 points**, resampling whole groups with replacement 5,000 times using seed 9071 and recomputing the row-weighted contrast. This conditions on fitted predictions. Training and split variability remain unmeasured. The earlier 59.58% used a single split, so the difference between the two accuracy estimates cannot measure leakage.

The router missed 2,000 provider labels. These results apply to one export in one product category. Neither generator was run here. The study cannot determine whether choosing either model improves summary quality.

[Grouped aggregates and split fingerprint](grouped-result.json) · [Code](grouped.py)

## Portability check

On this export, equal token frequencies at the 20,000-feature cutoff matter. With NumPy CPU features varied, the original method produced [597](recovery-result.json) or [598](legacy-cpu.json) correct predictions on exactly the same 1,002-row split. The preliminary grouped run scored 3,004 both ways but differed on the [confusion counts](grouped-before-tiebreak.json) and [permutation control](grouped-cpu.json). Both earlier grouped outputs are retained.

The final grouped method ranks training terms by descending count and resolves ties lexicographically. It then fixes the vocabulary before fitting IDF. The 3,007 result and five vocabulary digests matched both on the default runtime and with `NPY_DISABLE_CPU_FEATURES=AVX512F,AVX512_SKX,AVX2,FMA3` on x86. This portability change followed the first run. The three extra correct labels are descriptive. They provide no evidence that the revised method generalizes better.

The verifier requires an exact match to the one fixed grouped report and one of the two documented legacy reports. It prints which legacy version was observed. New variations must be investigated.
