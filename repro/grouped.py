"""Exploratory product- and text-disjoint routing check on the pinned export."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import unicodedata

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .acquire import EXPECTED
from .route import _read_input

SEED = 42
ROOT = Path(__file__).resolve().parent


def words(text):
    return re.findall(r"\w+", unicodedata.normalize("NFKC", text).casefold())


def components(frame):
    """Union transitive matches before splitting. Labels and scores are never used."""
    parents = list(range(len(frame)))
    keys, postings = {}, defaultdict(list)
    sizes, matches = [], Counter()

    def find(i):
        while i != parents[i]:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i

    def merge(i, j, why):
        matches[why] += 1
        a, b = find(i), find(j)
        parents[max(a,b)] = min(a,b)

    for i, row in enumerate(frame.itertuples(index=False)):
        asin = re.search(r"/(?:dp|gp/product)/([A-Z0-9]{10})\b", row.link, re.I)
        tokens = words(row.cleaned_narrative)
        name = tuple(words(row.name))
        if not asin or not tokens or not name:
            raise ValueError("Expected a product ID, product name and narrative")
        for key in (("asin", asin[1].upper()), ("name", name), ("text", tuple(tokens))):
            if key in keys:
                merge(i, keys[key], key[0])
            else:
                keys[key] = i
        # Exact Jaccard comparison via shared five-word shingles. 5I >= 4U.
        shingles = {tuple(tokens[j:j+5]) for j in range(len(tokens)-4)}
        overlaps = Counter(j for shingle in shingles for j in postings[shingle])
        for j, overlap in overlaps.items():
            if 5*overlap >= 4*(len(shingles) + sizes[j] - overlap):
                merge(i, j, "similar_text")
        sizes.append(len(shingles))
        for shingle in shingles:
            postings[shingle].append(i)
    return np.array([find(i) for i in range(len(frame))]), dict(sorted(matches.items()))


def interval(diff, groups):
    """Resample connected components as units. Keep the row-weighted estimand."""
    _, ids = np.unique(groups, return_inverse=True)
    gains, sizes = np.bincount(ids, weights=diff), np.bincount(ids)
    rng = np.random.default_rng(9071)
    values = []
    for _ in range(50):
        draws = rng.integers(len(gains), size=(100, len(gains)))
        values.extend(gains[draws].sum(axis=1) / sizes[draws].sum(axis=1))
    return [float(x) for x in np.quantile(values, [.025, .975])]


def stable_features(training, limit=20_000):
    """Resolve term-frequency ties lexically before computing training IDF."""
    options = dict(ngram_range=(1, 2), stop_words="english")
    analyze = TfidfVectorizer(**options).build_analyzer()
    counts = Counter(term for text in training for term in analyze(text))
    selected = sorted(counts, key=lambda term: (-counts[term], term))[:limit]
    vocabulary = {term:i for i, term in enumerate(sorted(selected))}
    return TfidfVectorizer(**options, vocabulary=vocabulary)


def trial(frame, labels, groups):
    text = frame.cleaned_narrative.to_numpy()
    lengths = np.array([[len(t), len(words(t))] for t in text])
    fold = np.full(len(text), -1)
    predictions = {k: np.full(len(text), -1) for k in
                   ("tfidf", "training_majority", "length_only", "shuffled_train_labels")}
    vocabularies = []
    splits = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEED)
    for k, (train, test) in enumerate(splits.split(text, labels, groups)):
        if (np.intersect1d(groups[train], groups[test]).size or (fold[test] >= 0).any()
                or any(set(labels[ix]) != {0, 1} for ix in (train, test))):
            raise ValueError("Invalid held-out fold")
        fold[test] = k
        y = labels[train]
        features = stable_features(text[train])
        x = features.fit_transform(text[train])
        holdout = features.transform(text[test])
        vocabularies.append(sha256(json.dumps(features.vocabulary_, sort_keys=True).encode()).hexdigest())
        for key, target in (("tfidf", y),
                            ("shuffled_train_labels", np.random.default_rng(100 + k).permutation(y))):
            model = LogisticRegression(max_iter=1000).fit(x, target)
            predictions[key][test] = model.predict(holdout)
        length = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
        predictions["length_only"][test] = length.fit(lengths[train], y).predict(lengths[test])
        predictions["training_majority"][test] = np.bincount(y).argmax()
    if (fold < 0).any() or any((p < 0).any() for p in predictions.values()):
        raise ValueError("Incomplete out-of-fold predictions")
    correct = {k: (p == labels).astype(int) for k, p in predictions.items()}
    gain = correct["tfidf"] - correct["training_majority"]
    return {
        "vocabulary_sha256": vocabularies,
        "fold_counts": np.bincount(fold).tolist(),
        "fold_sha256": sha256(fold.astype("u1").tobytes()).hexdigest(),
        "correct_rows": {k:int(v.sum()) for k,v in correct.items()},
        "accuracy": {k:float(v.mean()) for k,v in correct.items()},
        "tfidf_minus_majority": float(gain.mean()),
        "group_bootstrap_95": interval(gain, groups),
        "confusion_BART_T5": np.bincount(2*labels + predictions["tfidf"],
                                           minlength=4).reshape(2, 2).tolist(),
    }


def run(path):
    frame, y, raw = _read_input(path)
    digest = sha256(raw).hexdigest()
    if digest != EXPECTED:
        raise ValueError("The study requires the pinned public export")
    frame = frame.loc[y.notna(), ["name", "link", "cleaned_narrative"]].reset_index(drop=True)
    y = y.dropna().to_numpy(dtype=int)
    groups, matches = components(frame)
    _, counts = np.unique(groups, return_counts=True)
    train, valid = original_split(y)
    overlap = np.isin(groups[valid], groups[train])
    return {"source_sha256": digest, "rows":len(y), "groups":len(counts),
            "largest_group":int(counts.max()), "matches":matches,
            "original_validation_rows_with_training_group":int(overlap.sum()),
            **trial(frame, y, groups)}


def original_split(y):
    from sklearn.model_selection import train_test_split
    indices = np.arange(len(y))
    train, valid = train_test_split(indices, test_size=.2, random_state=42, stratify=y)
    return train, valid


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=Path("data/final_narratives.csv"))
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = run(args.csv)
    if args.check and result != json.loads((ROOT / "grouped-result.json").read_text()):
        raise SystemExit("Grouped replay differs from the archived result")
    print(json.dumps(result, indent=2, allow_nan=False))
