"""Replay the original compatible export and grouped check, without network access."""
import json
from pathlib import Path
from . import grouped, route

ROOT = Path(__file__).resolve().parent
if __name__ == "__main__":
    source = ROOT.parent / "data/final_narratives.csv"
    for fn, file in [(grouped.run, "grouped-result.json"), (route.run, "recovery-result.json")]:
        report = fn(source)
        if report != json.loads((ROOT / file).read_text()):
            raise SystemExit(f"Replay differs from {file}")
        print(f"Verified {file}")
