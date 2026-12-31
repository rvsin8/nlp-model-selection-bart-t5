import unittest
import pandas as pd
import numpy as np
from .grouped import components, interval, trial, stable_features


def fixture(names, texts, ids=None):
    ids = range(len(names)) if ids is None else ids
    return pd.DataFrame({"name":names, "cleaned_narrative":texts,
                         "link":[f"https://example.invalid/dp/{i:010d}" for i in ids]})


class GroupTests(unittest.TestCase):
    def test_training_frequency_ties_use_lexical_order(self):
        for rows in (["zulu", "alpha", "fox", "fox"], ["fox", "zulu", "fox", "alpha"]):
            model = stable_features(rows, limit=2)
            self.assertEqual(model.vocabulary, {"alpha":0, "fox":1})
            self.assertEqual(model.fit(rows).transform(["zulu unseen"]).nnz, 0)

    def test_transitive_product_and_text_matches(self):
        frame = fixture(["A","a!","B","C","D"], ["x","y","z","Z.","other"], [1,2,2,3,4])
        groups, _ = components(frame)
        self.assertEqual(groups.tolist(), [0,0,0,0,4])

    def test_similarity_cutoff_and_unrelated_text(self):
        words = "zero one two three four five six seven eight"
        frame = fixture(["A","B","C"], [words, words[:-6], "many other words in another order"])
        groups, links = components(frame)
        self.assertEqual(groups.tolist(), [0,0,2])
        self.assertEqual(links["similar_text"], 1)

    def test_reject_unusable_links(self):
        frame = fixture(["A"], ["one"])
        frame.loc[0, "link"] = "unparseable"
        with self.assertRaises(ValueError):
            components(frame)

    def test_grouped_fit_and_paired_interval(self):
        texts = ["red apple", "blue berry"] * 30
        frame = fixture(list(map(str, range(60))), texts)
        groups = np.arange(60) // 2
        score = trial(frame, np.arange(60)%2, groups)
        self.assertEqual(sum(score["fold_counts"]), 60)
        self.assertEqual(score["accuracy"]["tfidf"], 1)
        self.assertEqual(interval(np.tile([1, -1], 30), groups), [0.,0.])
