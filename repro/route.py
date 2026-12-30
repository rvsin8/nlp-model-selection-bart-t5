"""Reproduce the archived TF-IDF routing experiment on an explicit CSV, without pretending to compare actual summary quality."""
import argparse,hashlib,io,json,os,tempfile
from pathlib import Path
import pandas as pd
import numpy as np
import sklearn
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score,confusion_matrix,classification_report

LABELS={"BART":0,"T5":1}
def _read_input(path):
    p=Path(path)
    if not p.is_file():raise FileNotFoundError(f"Missing original-compatible CSV: {p}. See repro/DATA.md. No synthetic substitute is generated.")
    raw=p.read_bytes()
    df=pd.read_csv(io.BytesIO(raw))
    required={"best_model","cleaned_narrative"}
    if not required<=set(df.columns):raise ValueError("Missing input columns: "+str(sorted(required-set(df.columns))))
    y=df["best_model"].map(LABELS)
    valid=df.loc[y.notna(),"cleaned_narrative"]
    if valid.isna().any() or valid.astype(str).str.strip().eq("").any():raise ValueError("Eligible rows contain blank/missing narratives; do not silently change the original experiment")
    count=y.dropna().astype(int).value_counts()
    if not {0,1}<=set(count.index) or min(count)<2:raise ValueError("Both BART and T5 labels need at least two rows")
    return df,y,raw

def validate(path):
    df,y,_=_read_input(path)
    return df,y

def run(path):
    df,y,raw=_read_input(path)
    y=y.dropna().astype(int);x=df.loc[y.index,"cleaned_narrative"]
    if len(y)<6:raise ValueError("At least six eligible rows are needed for a two-label stratified 80/20 split")
    X_train,X_val,y_train,y_val=train_test_split(x,y,test_size=.2,random_state=42,stratify=y)
    if set(y_train)!={0,1} or set(y_val)!={0,1}:raise ValueError("Stratified split does not retain both labels in training and validation")
    pipe=Pipeline([("tfidf",TfidfVectorizer(max_features=20_000,ngram_range=(1,2),stop_words="english")),("clf",LogisticRegression(max_iter=1000))])
    pipe.fit(X_train,y_train);pred=pipe.predict(X_val)
    majority=int(y_train.value_counts().idxmax());baseline=np.full(len(y_val),majority)
    return {"input_sha256":hashlib.sha256(raw).hexdigest(),"raw_shape":list(df.shape),"eligible_rows":len(y),"label_counts":{"BART":int((y==0).sum()),"T5":int((y==1).sum())},"train_rows":len(X_train),"validation_rows":len(X_val),"validation_accuracy":float(accuracy_score(y_val,pred)),"majority_baseline_accuracy":float(accuracy_score(y_val,baseline)),"confusion_matrix_BART_T5":confusion_matrix(y_val,pred,labels=[0,1]).tolist(),"classification_report":classification_report(y_val,pred,labels=[0,1],target_names=["BART","T5"],output_dict=True,zero_division=0),"validation_index_sha256":hashlib.sha256(json.dumps([int(v) for v in X_val.index],separators=(",",":")).encode()).hexdigest(),"versions":{"numpy":np.__version__,"pandas":pd.__version__,"sklearn":sklearn.__version__},"scope":"Routing labels only; no generated-summary quality evidence."}
def write_result(path,text):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=None
    try:
        with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",dir=path.parent,prefix=".routing-",delete=False) as f:
            tmp=Path(f.name);f.write(text)
        os.replace(tmp,path)
    finally:
        if tmp is not None and tmp.exists():tmp.unlink()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv",type=Path,required=True);p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.output and (a.output.resolve()==a.csv.resolve() or
                     (a.output.exists() and a.csv.exists() and a.output.samefile(a.csv))):
        p.error("--output must not overwrite the input CSV")
    r=run(a.csv);s=json.dumps(r,indent=2,allow_nan=False)+"\n"
    if a.output:write_result(a.output,s)
    print(s)
if __name__=="__main__":main()
