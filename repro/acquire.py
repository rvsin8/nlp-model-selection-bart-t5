"""Download provider's pinned public version as local-only research input, verifying bytes."""
import argparse,hashlib,os,subprocess,tempfile
from pathlib import Path
URL="https://www.kaggle.com/api/v1/datasets/download/nadaarfaoui/amazon-reviews-and-ai-narratives-dataset/final_narratives.csv?datasetVersionNumber=1"
EXPECTED="9929d1db0e3de3baa70f24227aa35bff9ae7cdd8a1cb1cc9f1f817a890af3383"
def acquire(path):
    path=Path(path)
    if path.exists():
        if hashlib.sha256(path.read_bytes()).hexdigest()!=EXPECTED:raise ValueError("existing file mismatch; will not overwrite")
        return path
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix=".download-",dir=path.parent);os.close(fd)
    part=Path(tmp)
    try:
        subprocess.run(["curl","--fail","--location","--silent","--show-error","--max-time","300","--max-filesize","20000000",URL,"--output",str(part)],check=True)
        if hashlib.sha256(part.read_bytes()).hexdigest()!=EXPECTED:raise ValueError("source digest mismatch; data may have changed; refusing")
        part.replace(path)
    finally:
        part.unlink(missing_ok=True)
    return path
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,default=Path("data/final_narratives.csv"));a=p.parse_args();print(acquire(a.output))
