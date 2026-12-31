"""Replay the original compatible export and grouped check, without network access."""
import json
from pathlib import Path
from . import grouped, route

ROOT = Path(__file__).resolve().parent
if __name__ == "__main__":
    source = ROOT.parent / "data/final_narratives.csv"
    grouped_result = grouped.run(source)
    if grouped_result != json.loads((ROOT / "grouped-result.json").read_text()):
        raise SystemExit("Grouped replay differs from the fixed-vocabulary reference")
    print("Verified all five vocabulary receipts and grouped predictions in aggregate")
    # Preserve both observed legacy executions. Never apply this exception to the new study.
    original = route.run(source)
    for file in ("recovery-result.json", "legacy-cpu.json"):
        if original == json.loads((ROOT / file).read_text()):
            print("Exact original-method match:", file)
            break
    else:
        raise SystemExit("Legacy run differs from both archived CPU variants")
