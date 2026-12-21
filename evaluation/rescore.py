"""Re-score a saved run folder with both matchers, without new API calls.
Usage: python evaluation/rescore.py evaluation/results/final-live"""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import MATCHERS, match, ratio  # noqa: E402

folder = Path(sys.argv[1])
cases = {c["id"]: c for c in json.loads((Path(__file__).parent / "datasets" / "held_out.json").read_text(encoding="utf-8"))}
totals = dict(expected=0, predicted=0, exact=0, ai=0)
counts = {name: [0, 0] for name in MATCHERS}
for path in sorted(folder.glob("A*.json")):
    saved = json.loads(path.read_text(encoding="utf-8"))
    case, analysis, source = cases[path.stem], saved["analysis"], saved["source"]
    totals["expected"] += len(case["labels"])
    if analysis["mode"] != "ai":
        continue
    totals["ai"] += 1
    extracted = [(state, SimpleNamespace(**item)) for state, key in
                 [("confirmed", "confirmed"), ("unclear", "unclear"), ("exclusion", "exclusions")]
                 for item in analysis[key]]
    totals["predicted"] += len(extracted)
    totals["exact"] += sum(source[i.start:i.end] == i.quote for _, i in extracted)
    for name, scorer in MATCHERS.items():
        pairs = match(source, extracted, case["labels"], scorer)
        counts[name][0] += len(pairs)
        counts[name][1] += sum(extracted[p][0] == case["labels"][g]["state"] for p, g in pairs.items())
result = {"run": folder.name, "ai_cases": totals["ai"], **totals, "metrics": {
    name: dict(precision=ratio(m, totals["predicted"]), recall=ratio(m, totals["expected"]),
               f1=ratio(2 * m, totals["predicted"] + totals["expected"]), classification_accuracy=ratio(s, m))
    for name, (m, s) in counts.items()}}
print(json.dumps(result, indent=2))
