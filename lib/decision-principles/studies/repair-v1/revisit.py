"""Replay the development repair study with a sealed forward pass and a separate comparison."""
import argparse
import json
from pathlib import Path
from inputs import HERE
import archive
import pipeline
import report
import timing
import repair_program


def replay(items, dataset, create=False, directory=HERE, forward_only=False):
    catalogue, forecasts = pipeline.forward(dataset, create, directory)
    if forward_only:
        return catalogue, forecasts
    scores = pipeline.score(items, dataset, catalogue, forecasts)
    archive.record("scores.jsonl.gz", archive.lines(scores.values()), create, directory)
    late = timing.disclosure(
        {k: x["early"] for k, x in dataset.items()}, {k: r["translation"] for k, r in forecasts.items()}
    )
    archive.record("timing.jsonl.gz", archive.lines(late.values()), create, directory)
    review, summary = report.comparison(items, dataset, catalogue, forecasts, scores, late)
    report.exports(review, summary, create, directory)
    return forecasts, scores, review, late, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    select = parser.add_mutually_exclusive_group()
    select.add_argument("--program", help="Export all earlier facts and route variants for one case")
    select.add_argument("--forward", help="Verify unlabelled programs and export a forecast, without scoring")
    select.add_argument(
        "--case", help="Replay the cohort and print one case with comparisons and late information"
    )
    select.add_argument("--create", action="store_true", help="First capture only. Every output must be new.")
    parser.add_argument(
        "--corpus", type=Path, help="Also check local source archives, timing, speakers and locations"
    )
    args = parser.parse_args()
    items, dataset = pipeline.inputs()
    k = args.program or args.forward or args.case
    if k and k not in items:
        parser.error("unknown development case")
    if args.corpus:
        from audit_sources import originals
        import sys

        print("Source references checked", originals(items, args.corpus), file=sys.stderr)
    if args.program:
        print(json.dumps(repair_program.display(dataset[k]), ensure_ascii=False, indent=2))
        return
    if args.forward:
        catalogue, forecasts = replay(items, dataset, forward_only=True)
        print(
            json.dumps(
                dict(program=repair_program.display(dataset[k]), forecast=forecasts[k], policies=catalogue),
                indent=2,
            )
        )
        return
    forecasts, scores, rows, late, summary = replay(items, dataset, args.create)
    if args.case:
        print(
            json.dumps(
                dict(
                    problem="pages/own/site/" + items[k]["page"] + "#problem",
                    actions=items[k]["actions"],
                    program=repair_program.display(dataset[k]),
                    forecast=forecasts[k],
                    comparison=scores[k],
                    review=rows[k],
                    timing=late.get(k),
                ),
                ensure_ascii=False,
                indent=2,
            )
        )
        return
    print(
        "Replayed",
        summary["total"],
        "programs.",
        summary["scored"],
        "recorded and",
        summary["unscored"],
        "unscored.",
    )
    for name in ("original", "revised", "current", "scoped", "opportunity", "bounded", "wider"):
        r = summary["policies"][name]
        print(name, r["match"], "matches,", r["mismatch"], "mismatches,", r["undecided"], "undecided")
    print(
        "Across all conditional tests",
        summary["reached"],
        "of",
        summary["failed"],
        "initial failures had some fit.",
        summary["withoutSupport"],
        "had none.",
    )
    print(
        len(summary["priority"]),
        "reason names and",
        summary["pairs"]["priority"]["all"],
        "pairs in final pool.",
    )
    print("All saved predictions, controls, scores and diagnostics reproduced.")


if __name__ == "__main__":
    main()
