> **Current review:** [Model Switchboard](https://github.com/rvsin8/nlp-model-selection-bart-t5/tree/ux/model-compare-dec21) — archived router-versus-majority comparison; does not establish better summaries. Review commit `38fe8f6c`. This is a separate branch; the default source and any hosted release are not replaced.

This project explores NLP-based model selection by framing the choice between BART and T5 as a supervised classification problem.

Using a dataset of cleaned text narratives labeled by which model performed better downstream, I built an end-to-end pipeline to learn textual patterns associated with model performance. 

The workflow includes label encoding, train/validation splitting with stratification, TF-IDF feature extraction using unigrams and bigrams and training a logistic regression classifier within a scikit-learn pipeline. 

The model achieves ~60% accuracy on a balanced validation set, outperforming random baseline and demonstrating that text-level signals alone can inform model routing decisions. 

While no deep learning models were trained or fine-tuned, this project reflects a real-world approach to optimizing LLM usage based on input characteristics rather than static model choice.
