# Does the routing signal survive product grouping?

This exploratory follow-up uses the same hash-verified public export as the [original replay](DATA.md). The original split put 130 of 1,002 validation narratives in groups with training rows. A shared group flags possible overlap. It cannot establish the cause of any prediction.

## Method

Before looking at the target labels for splitting, link eligible rows by a shared Amazon product ID, a matching normalized product name, identical normalized text, or a Jaccard overlap of at least 0.80 between sets of consecutive five-word sequences. Normalize Unicode with NFKC, fold case and tokenize word characters. Keep entire connected components together. This joins 5,007 labeled rows into 4,592 groups, with at most seven rows per group. Product names can conflate distinct products. Paraphrases, product variants and other shared templates can escape these rules.

The stratified five-fold split uses seed 42. Each narrative receives one held-out prediction. Only cleaned text enters TF-IDF and logistic regression. Fit the vocabulary, inverse document frequencies and classifier separately in each training fold. The product grouping uses no generated summary, quality score or target. The controls use the training majority, a logistic regression on scaled character and token counts, and a single within-training label permutation per fold.

| Method | Correct out of 5,007 | Accuracy |
| --- | ---: | ---: |
| Narrative TF-IDF | 3,004 | 60.00% |
| Length only | 2,607 | 52.07% |
| Training majority | 2,527 | 50.47% |
| Shuffled training labels | 2,473 | 49.39% |

The paired difference from majority was **+9.53 percentage points**. The 95% percentile interval was **+7.67 to +11.45 points**, resampling whole groups with replacement 5,000 times using seed 9071 and recomputing the row-weighted contrast. This conditions on fitted predictions. Training and split variability remain unmeasured. The earlier 59.58% used a single split, so the difference between the two accuracy estimates cannot measure leakage.

The router missed 2,003 provider labels. These results apply to one export in one product category. Neither generator was run here. The study cannot determine whether choosing either model improves summary quality.

[Grouped aggregates and split fingerprint](grouped-result.json) · [Code](grouped.py)
