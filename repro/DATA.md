# Dataset recovery and exact metric replay

The archived notebook (commit `8060093a268ddb5d45c753220ba89d8b06830408`) read `/kaggle/input/amazon-reviews-dataset/final_narratives.csv`. Its metadata identifies dataset ID **9461163**, dataset version ID **14797416**. That exact source ID was not recoverable without access, and the archived input bytes/hash were not saved.

A public provider record, [Nada Arfaoui, Amazon Reviews & AI Narratives Dataset](https://www.kaggle.com/datasets/nadaarfaoui/amazon-reviews-and-ai-narratives-dataset), identifies `final_narratives.csv` and `complete_results.csv` as the supplied files. Dataset ID **9286405**, version **1**, dated January 18, 2026. The dataset page declares Apache 2.0 and separately describes educational/research use. We preserve source attribution and do not redistribute the raw dataset or claim rights for commercial use. The provider labels refer to previous evaluation scores, not our own newly generated summaries.

The exact downloaded public compatible CSV is pinned at SHA256 `9929d1db0e3de3baa70f24227aa35bff9ae7cdd8a1cb1cc9f1f817a890af3383`. Download and verify it using the official provider endpoint (no private credentials required in our test):

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-local.txt
python -m repro.acquire
python -m repro.route --csv data/final_narratives.csv --output repro/results/routing.json
python -m unittest repro.test_route -v
```

For the notebook, set `BART_T5_DATA=/path/to/final_narratives.csv` or put the verified input at `data/final_narratives.csv`. Missing input stops execution; no fallback labels/text are created.

## Actually reproduced December 22, 2026

| Measurement | Archived notebook | Public compatible export rerun |
|---|---:|---:|
| Raw data shape | 5010 × 12 | 5010 × 12 |
| BART/T5 labeled rows | 2480 / 2527 | 2480 / 2527 |
| Validation rows | 1002 | 1002 |
| Accuracy | 0.5958083832335329 | **0.5958083832335329** |
| Same-split training-majority control | not recorded | 0.5049900199600799 |

Confusion matrix for the rerun, BART/T5 order: `[[285,211],[194,312]]`. Exact agreement on shape, label counts, accuracy and rounded report establishes **metric reproduction** using a compatible source, not byte-equivalence to the inaccessible original dataset version. Raw file is ignored; the aggregate `recovery-result.json` contains only metrics and digests.

The split is a fixed random stratified 80/20 row split. The [follow-up](GROUPS.md) measures product overlap and evaluates a separate group-disjoint split. The task is prediction of existing BART/T5 labels from text, not a new comparison of actual generated-summary quality or a verified production router. The candidate export is suitable to reproduce the original exploratory experiment; no new superiority claim.
