# BART vs T5: text-based model routing

I explored whether the wording of a product narrative provides enough information to predict the BART-or-T5 label selected by a previous evaluation pipeline. The model is deliberately small: English TF-IDF unigrams/bigrams and logistic regression, with a seeded stratified split.

**Reproducibility update:** A public provider export was recovered and the experiment was rerun locally. It matches the archived notebook's 5,010 × 12 shape, 5,007 eligible rows and exact validation accuracy (59.58%). The majority-label control is 50.50% on the same 1,002 validation rows. A different source dataset ID prevents claiming that the old input bytes are identical. This is a routing-label experiment, not evidence that one model actually generates better summaries.

- [Dataset source, reproducibility commands and limits](repro/DATA.md)
- [Rerun aggregate results](repro/recovery-result.json)
- [Original workflow notebook](model_selection_bart_vs_t5.ipynb)
- [Archived interactive comparison](https://github.com/rvsin8/nlp-model-selection-bart-t5/tree/ux/model-compare-dec21)

The public compatible input is downloaded from its provider and checked against an exact digest. Raw data, private source files and model artifacts are not bundled. The revised notebook accepts a local input path and fails clearly if data are missing.

## Offline regression checks

Use the pinned `requirements-local.txt` environment and run `python -B -m unittest repro.test_route -v` from the repository root. The tests fit the actual classifier on a tiny, deliberately separable synthetic text fixture; this is an engineering smoke check, not an empirical routing-quality claim. They verify deterministic split receipts, exact input-byte hashing, small or class-absent split rejection, strict JSON output and preservation of the source CSV (including hard-linked aliases). JSON output uses an atomic replacement, so a failed write leaves the previous report intact.
