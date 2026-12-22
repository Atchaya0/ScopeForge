"""Run from the repository root with python evaluation/run.py."""
import argparse
import asyncio
import csv
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app.providers import ProviderError, configured_provider, provider_trace
from app.service import analyse

EDGE = {"A02", "A03", "A04", "A05", "A06", "A07", "A11", "A14", "A16", "A17", "A21", "A24", "A26"}


def words(text):
    return set(re.findall(r"\w+", text.casefold()))


def jaccard(source, item, label):
    """Original matcher (kept unchanged for comparability): word Jaccard >= 0.5."""
    left, right = words(item.quote), words(label["evidence"])
    return len(left & right) / len(left | right) if left or right else 0


def span_overlap(source, item, label):
    """Added matcher: share of the labelled evidence span covered by the predicted span."""
    start = source.find(label["evidence"])
    end = start + len(label["evidence"])
    covered = max(0, min(end, item.end) - max(start, item.start))
    # Guard against one whole-paragraph quote claiming any label it happens to contain.
    if (item.end - item.start) > 4 * len(label["evidence"]) + 40:
        return 0
    return covered / len(label["evidence"])


MATCHERS = {"strict_jaccard": jaccard, "span_overlap": span_overlap}


def match(source, extracted, expected, scorer):
    ranked = sorted(((scorer(source, item, label), p, g)
                     for p, (_, item) in enumerate(extracted) for g, label in enumerate(expected)
                     if item.category == label["category"]), reverse=True)
    pairs = {}
    for similarity, p, g in ranked:
        if similarity >= .5 and p not in pairs and g not in pairs.values():
            pairs[p] = g
    return pairs


def ratio(a, b):
    return a / b if b else None


def metric_text(value):
    return f"{value:.3f}" if value is not None else "N/A"


async def run():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-name", default=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
    parser.add_argument("--delay", type=float, default=15)
    parser.add_argument("--cases", default="", help="Comma-separated case ids (default: all)")
    parser.add_argument("--dataset", default="held_out.json", help="Reference dataset filename")
    args = parser.parse_args()
    folder = ROOT / "evaluation"
    target = folder / "results" / args.run_name
    target.mkdir(parents=True, exist_ok=False)
    cases = json.loads((folder / "datasets" / args.dataset).read_text(encoding="utf-8"))
    if args.cases:
        wanted = set(args.cases.split(","))
        cases = [case for case in cases if case["id"] in wanted]
    for case in cases:
        assert all(label["evidence"] in case["source"] for label in case["labels"]), case["id"]
    provider = configured_provider()
    rows, review = [], []
    confusion = {name: Counter() for name in MATCHERS}
    if provider:
        for case in cases:
            source = case["source"]
            start = perf_counter()
            trace = []
            trace_token = provider_trace.set(trace)
            try:
                result = await analyse(source, provider)
            finally:
                provider_trace.reset(trace_token)
            latency = round((perf_counter() - start) * 1000)
            (target / (case["id"] + ".json")).write_text(
                json.dumps({"source": source, "analysis": result.model_dump(),
                            "latency_ms": latency, "provider_trace": trace}, indent=2, ensure_ascii=False), encoding="utf-8")
            print(case["id"], result.mode, latency, "ms", flush=True)
            row = dict(id=case["id"], mode=result.mode, latency_ms=latency, expected=len(case["labels"]))
            if result.mode != "ai":
                row.update(predicted=0, exact_quotes=0, warning=" ".join(result.warnings))
                for name in MATCHERS:
                    row.update({f"{name}_matches": 0, f"{name}_status_matches": 0})
                rows.append(row)
                await asyncio.sleep(args.delay)
                continue
            expected = case["labels"]
            extracted = [(state, item) for state, group in [
                ("confirmed", result.confirmed), ("unclear", result.unclear),
                ("exclusion", result.exclusions)] for item in group]
            row.update(predicted=len(extracted), warning=" ".join(result.warnings),
                       exact_quotes=sum(source[item.start:item.end] == item.quote for _, item in extracted))
            for name, scorer in MATCHERS.items():
                pairs = match(source, extracted, expected, scorer)
                for index, (state, _) in enumerate(extracted):
                    label = expected[pairs[index]]["state"] if index in pairs else "unmatched"
                    confusion[name][label + " -> " + state] += 1
                for index, label in enumerate(expected):
                    if index not in pairs.values():
                        confusion[name][label["state"] + " -> missed"] += 1
                row[f"{name}_matches"] = len(pairs)
                row[f"{name}_status_matches"] = sum(extracted[p][0] == expected[g]["state"] for p, g in pairs.items())
                if name == "span_overlap":
                    for p, (state, item) in enumerate(extracted):
                        if state == "confirmed" and (p not in pairs or expected[pairs[p]]["state"] != "confirmed"):
                            review.append(dict(id=case["id"], source=source, category=item.category,
                                               claim=item.claim, quote=item.quote,
                                               matched_label=expected[pairs[p]] if p in pairs else None))
            rows.append(row)
            await asyncio.sleep(args.delay)
    ai_rows = [row for row in rows if row["mode"] == "ai"]
    totals = {key: sum(row[key] for row in rows) for key in ("expected", "predicted", "exact_quotes")}

    class FailingProvider:
        async def structured(self, *args):
            raise ProviderError("Synthetic outage")

    recovery = await analyse("Build a modern website quickly.", FailingProvider())
    report = dict(status="measured" if ai_rows else "blocked", dataset_size=len(cases),
                  provider=provider.provider if provider else None,
                  model=provider.model if provider else None,
                  fallback_model=getattr(provider, "fallback", "") or None,
                  live_ai_cases=len(ai_rows), live_fallback_cases=len(rows) - len(ai_rows),
                  dataset=args.dataset, simulated_outage_recovery=recovery.mode == "manual" and not recovery.confirmed,
                  totals=totals, metrics={}, classification_confusion={k: dict(v) for k, v in confusion.items()},
                  confirmed_for_manual_review=review)
    if ai_rows:
        latencies = sorted(row["latency_ms"] for row in ai_rows)
        report.update(quote_validity=ratio(totals["exact_quotes"], totals["predicted"]),
                      mean_latency_ms=round(sum(latencies) / len(latencies), 1),
                      median_latency_ms=latencies[len(latencies) // 2],
                      p90_latency_ms=latencies[min(len(latencies) - 1, int(len(latencies) * .9))])
        for name in MATCHERS:
            matches = sum(row[f"{name}_matches"] for row in rows)
            status = sum(row[f"{name}_status_matches"] for row in rows)
            report["metrics"][name] = dict(
                matches=matches, status_matches=status,
                precision=ratio(matches, totals["predicted"]), recall=ratio(matches, totals["expected"]),
                f1=ratio(2 * matches, totals["predicted"] + totals["expected"]),
                classification_accuracy=ratio(status, matches),
                end_to_end_status_recall=ratio(status, totals["expected"]))
    else:
        report["reason"] = "No configured provider credentials." if not provider else "No live request completed in AI mode."
    (target / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    keys = list(rows[0]) if rows else ["id"]
    with (target / "cases.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)
    lines = ["# Evaluation run", "", f"Live status **{report['status']}**. Provider `{report['provider']}`, "
             f"model `{report['model']}`, fallback `{report['fallback_model']}`.",
             f"AI-mode coverage **{len(ai_rows)} / {len(cases)}** cases.",
             "Simulated provider outage switched to manual review without confirming items: "
             + str(report["simulated_outage_recovery"]) + "."]
    if not ai_rows:
        lines.append(report["reason"] + " No live precision, recall, F1 or latency was measured.")
    else:
        lines += ["", "| Matcher | Precision | Recall | F1 | Classification accuracy |", "|---|---|---|---|---|"]
        for name, m in report["metrics"].items():
            lines.append(f"| {name} | {metric_text(m['precision'])} | {metric_text(m['recall'])} | {metric_text(m['f1'])} | "
                         f"{metric_text(m['classification_accuracy'])} |")
        lines += ["", f"- Exact quote validity: {metric_text(report['quote_validity'])} ({totals['exact_quotes']}/{totals['predicted']})",
                  f"- Latency (AI cases): mean {report['mean_latency_ms']} ms, median {report['median_latency_ms']} ms, "
                  f"p90 {report['p90_latency_ms']} ms",
                  f"- Confirmed items needing manual adjudication: {len(review)} (listed in report.json)",
                  f"- Counts: {totals}"]
    (target / "SUMMARY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    asyncio.run(run())
