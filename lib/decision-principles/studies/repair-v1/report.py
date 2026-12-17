"""Audit disagreements after scoring. No selection in this module can change a forward result."""
from collections import Counter, defaultdict
import json
import archive
from inputs import HERE, engine, read, check
import pipeline

TRIAL = pipeline.TRIAL
STEPS = (
    "translation",
    "events",
    "scope",
    "inquiries",
    "first priority",
    "routes",
    "second priority",
    "final",
    "none",
)


def outcome(score, trial, name):
    g = score["primary"]
    if not g:
        return "unscored"
    return "conflict" if trial["result"]["state"] == "conflict" else g[name]


def totals(rows, name, target="primary"):
    scores = [r[target] for r in rows if r[target]]
    tally = Counter(g[name] for g in scores)
    c = Counter((g["original"], g[name]) for g in scores)
    return dict(
        match=tally["single"],
        mismatch=tally["contrary"],
        undecided=tally["open"],
        unscored=len(rows) - len(scores),
        corrected=c["contrary", "single"],
        resolved=c["open", "single"],
        reversed=c["single", "contrary"],
        withdrawn=c["single", "open"],
        newErrors=c["open", "contrary"],
        reopened=c["contrary", "open"],
    )


def neutral(p):
    def anonymized(models):
        return {n: engine.neutral(v) for n, v in models.items()}

    early = dict(p["early"], models=anonymized(p["early"]["models"]))
    return dict(p, early=early, expanded=anonymized(p["expanded"]))


def groups(items, dataset, forecasts, scores):
    # Never equate unrelated A/B menus. For G/K preserve menu type too.
    buckets = defaultdict(list)
    for k, p in dataset.items():
        if p["early"]["supplement"]["situation"] is None:
            continue
        key = engine.batch.compact([items[k]["menu"], items[k]["actions"], neutral(p)])
        buckets[key].append(k)
    result = []
    for ks in buckets.values():

        def emitted(k):
            r = forecasts[k]
            return (
                [t["result"] for t in pipeline.trials(r)],
                dict(r["initial"], case=None),
                dict(r["priority"], case=None),
            )

        check(all(emitted(k) == emitted(ks[0]) for k in ks[1:]), "identical inputs, different results")
        counts = Counter(scores[k]["observed"] for k in ks)
        check(set(counts) <= {"G", "K"}, "missing donation record")
        result.append(
            dict(
                cases=ks,
                menu=items[ks[0]]["menu"],
                observed=dict(counts),
                minimum=min(counts["G"], counts["K"]),
            )
        )
    return result


def first_fit(g):
    # This is coverage in an experiment, never a rule to select for a case.
    if not g:
        return "unscored"
    if g["original"] == "single":
        return "original"
    ordered = list(pipeline.ROUNDS[:4]) + [
        tuple(n for n in g if n.startswith("early.")),
        pipeline.ROUNDS[4],
        tuple(n for n in g if n.startswith("prefer.")),
        pipeline.ROUNDS[5],
    ]
    for label, policies in zip(STEPS[:-1], ordered, strict=True):
        if any(g[n] == "single" and n != pipeline.CONTROL for n in policies):
            return label
    return "none"


def diagnostic(s, r):
    moves = r["priority"]
    g, key = s["primary"], s["observed"]
    if not g:
        return "unscored"
    # Independently check the score and the set reported by the sweep.
    for prefix, case, pairs in (("early.", "initial", "earlyPair."), ("prefer.", "priority", "pair.")):
        available = key in r[case]["possible"]
        check(
            any(g[n] == "single" for n in g if n.startswith(prefix)) == available, s["case"] + " leader reach"
        )
        check(available or not any(g[n] == "single" for n in g if n.startswith(pairs)), s["case"] + " pair")
    if key in moves["possible"]:
        if g[TRIAL] == "single":
            return "retained" if g["original"] == "single" else "recovered"
        return "withdrawn" if g["original"] == "single" else "alternative"
    check(first_fit(g) == "none", s["case"] + " reach discrepancy")
    check(not any(v == key for _, v in moves["reasons"]), s["case"] + " same-name conflict needs review")
    return "onlyRival" if moves["reasons"] else "noDirection"


def comparison(items, dataset, catalogue, forecasts, scores, timing):
    paired = groups(items, dataset, forecasts, scores)
    collisions = {k: r for r in paired if r["minimum"] for k in r["cases"]}
    questions = read("questions")
    dialogue = read("dialogues")
    rows = {}
    for k, s in scores.items():
        result, g = forecasts[k], s["primary"]
        by_name = {t["name"]: t for t in pipeline.trials(result)}
        check(
            tuple(by_name) == pipeline.FIXED and s["forecast"] == engine.digest(result), k + " stale result"
        )
        check(not g or (g["union"] == g["pooled"]), k + " pooled assessment")
        label = diagnostic(s, result)
        check((k in questions) == (label in ("noDirection", "onlyRival")), k + " missing question")
        first = first_fit(g)
        fitting = [n for n in pipeline.FIXED if g and n != pipeline.CONTROL and g[n] == "single"]
        favours = [n for n, kept in result["priority"]["alone"] if kept == [s["observed"]]]
        stage = by_name[TRIAL]
        rows[k] = dict(
            case=k,
            source=items[k]["factors"]["source"],
            page=items[k]["page"],
            dataset=items[k]["dataset"],
            before=outcome(s, by_name["original"], "original"),
            after=outcome(s, stage, TRIAL),
            diagnostic=label,
            first=first,
            question=questions.get(k, {}).get("missing"),
            reasons=favours,
            fits=fitting,
            possible=result["priority"]["possible"],
            earlier=s["position"],
            collision=collisions.get(k),
            observed=s["observed"],
            kept=stage["result"]["kept"],
            noRecipient=k in dialogue and dialogue[k]["recipientTurns"] == "0",
        )
    evidence = set(dialogue)
    active = {k for k, s in scores.items() if s["primary"]}
    failures = {k for k in active if rows[k]["before"] != "single"}
    residual = {k for k in active if rows[k]["after"] != "single"}
    no_support = set(questions)
    check(questions.keys() <= failures, "no-support group")

    def timing_totals(group):
        keys = group & evidence
        added = {
            k
            for k in keys
            if scores[k]["observed"] not in timing[k]["before"]
            and scores[k]["observed"] in timing[k]["after"]
        }
        return dict(
            total=len(keys),
            changed=sum(timing[k]["changed"] for k in keys),
            newDirection=len(added),
            unique=sum(len(timing[k]["after"]) == 1 for k in added),
            noReply=sum(rows[k]["noRecipient"] for k in keys),
            positions=dict(
                Counter(
                    "unknown"
                    if not scores[k]["chat"]
                    else "same"
                    if scores[k]["position"] == scores[k]["observed"]
                    else "different"
                    for k in keys
                )
            ),
        )

    fixed = {n: totals(scores.values(), n) for n in pipeline.FIXED}
    promote = lambda group, prefix: {n: totals(scores.values(), prefix + n) for n in catalogue[group]}
    by_dataset = {}
    for d in sorted({v["dataset"] for v in items.values()}):
        group = {k for k, r in rows.items() if r["dataset"] == d}
        rs = [scores[k] for k in group]
        by_dataset[d] = dict(
            original=totals(rs, "original"),
            bounded=totals(rs, TRIAL),
            total=len(rs),
            unsupported=len(group & no_support),
            failed=len(group & failures),
            residual=len(group & residual),
        )
    pair_counts = {}
    for name in ("initial", "priority"):
        pair_counts[name] = dict(
            all=sum(len(r[name]["pairs"]) for r in forecasts.values()),
            scored=sum(len(forecasts[k][name]["pairs"]) for k in active),
        )
    # Additional source pointers alone are not semantic input changes.
    original_models = [neutral(v)["early"]["models"] for v in dataset.values()]
    summary = dict(
        total=len(rows),
        scored=len(active),
        unscored=len(rows) - len(active),
        failed=len(failures),
        after=len(residual),
        withoutSupport=len(no_support),
        byDataset=by_dataset,
        policies=fixed,
        comparison={n: dict(Counter(rows[k][n] for k in active)) for n in ("before", "after")},
        stages={n: sum(rows[k]["first"] == n for k in failures) for n in STEPS},
        diagnoses=dict(Counter(r["diagnostic"] for r in rows.values())),
        reached=sum(k not in no_support for k in failures),
        negativeOnly=[
            k for k in scores if k in no_support and scores[k]["primary"][pipeline.CONTROL] == "single"
        ],
        priorityOnly=[k for k, r in rows.items() if r["reasons"] and not r["fits"]],
        prior=promote("prior", "early."),
        priority=promote("priority", "prefer."),
        pairs=pair_counts,
        timing={
            name: timing_totals(group)
            for name, group in (
                ("all", active),
                ("failed", failures),
                ("after", residual),
                ("unsupported", no_support),
            )
        },
        positions={name: totals([scores[k] for k in evidence], name, "chat") for name in pipeline.FIXED},
        collisions=dict(
            groups=len(paired),
            mixed=sum(bool(r["minimum"]) for r in paired),
            cases=len(collisions),
            minimum=sum(r["minimum"] for r in paired),
            unsupported=sum(k in no_support for k in collisions),
        ),
        masked=paired,
        controlStates=dict(
            Counter(
                forecasts[k]["final"]["attempts"][0]["result"]["state"] for k in scores if k not in active
            )
        ),
        data=dict(
            evidence=sum(v["original"] != v["evidence"] for v in original_models),
            routes=sum(v["original"] != v["routes"] for v in original_models),
            changed=sum(v["original"] != v["revised"] for v in original_models),
        ),
    )
    return rows, summary


def exports(rows, summary, create=False, directory=HERE):
    save = lambda name, content: archive.record(name, content, create, directory)
    save("review.jsonl.gz", archive.lines(rows.values()))
    save("summary.json", json.dumps(summary, indent=2, sort_keys=True) + "\n")
    header = (
        "case",
        "problem",
        "dataset",
        "record",
        "original",
        "bounded",
        "kept",
        "status",
        "firstFit",
        "matchingReasons",
        "matchingPolicies",
        "chat",
        "mixedGroup",
        "missingEvidence",
    )

    def cells(r):
        return (
            r["case"],
            "pages/own/site/" + r["page"] + "#problem",
            r["dataset"],
            r["observed"] or "-",
            r["before"],
            r["after"],
            ",".join(r["kept"]),
            r["diagnostic"],
            r["first"],
            ",".join(r["reasons"]) or "-",
            ",".join(r["fits"]) or "-",
            r["earlier"] or "-",
            ",".join(r["collision"]["cases"]) if r["collision"] else "-",
            r["question"] or "-",
        )

    save("cases.psv", archive.table(header, (cells(r) for r in rows.values())))
    labels = tuple(summary["policies"]["original"])
    tests = (
        (phase, n, *(values[j] for j in labels))
        for phase in ("policies", "prior", "priority")
        for n, values in summary[phase].items()
    )
    save("comparisons.psv", archive.table(("group", "policy", *labels), tests))
