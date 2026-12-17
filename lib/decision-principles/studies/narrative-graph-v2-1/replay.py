#!/usr/bin/env python3
"""Reconstruct the versioned cohorts with native Lean, then replay their assumptions."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import json

from coding import (
    HERE,
    check,
    ev,
    index,
    observation,
    pilot,
    reviewed,
    rows,
    translations,
)
from checks import (
    BATCH,
    account_reports,
    action_status,
    batch,
    canonical,
    checked,
    forward,
    forward_controls,
    freeze_check,
    replay_candidates,
    request,
    signature,
    single_removals,
    source_support,
    supporting_sources,
)
from select_pilot import check_groups, source_texts
import scale2000

REPORT = HERE / "summary.json"
LEDGER = HERE / "ledger.jsonl"
READINGS = HERE / "reading_checks.json"
CREDIT = {"conditional", "supported"}
STRUCTURE = {"actor", "option", "avoids"}


def metrics():
    return {
        key: Counter()
        for key in (
            "counts",
            "tier",
            "action",
            "event",
            "action_link",
            "forward",
            "context",
            "hypotheses",
            "rules",
            "connected_rules",
            "connected_knowledge",
        )
    }


def count(out, s, base, response):
    """Aggregate Lean's labels. Do not choose a reason, winner or hypothesis here."""
    best = response["interpretations"][0]
    c = best["coverage"]
    a = observation(s)
    seen = out["counts"]
    seen["episodes"] += 1
    seen["scored"] += int(a is not None)
    seen["candidates"] += len(response["interpretations"])
    seen["complete"] += int(c["complete"])
    seen["complete_no_bridges"] += int(base["coverage"]["complete"])
    seen["with_tension"] += int(base["coverage"]["hasTension"])
    seen["missing_events"] += len(c["missingEvents"])
    seen["unexpected_events"] += len(c["unexpectedEvents"])
    seen["observed_events"] += len(c["events"])
    seen["credited_events"] += sum(e["status"] in CREDIT for e in c["events"])
    details = [n for n in s["dots"] if n["atom"]["pred"] not in STRUCTURE]
    unused = [n for n in c["unusedFacts"] if n["atom"]["pred"] not in STRUCTURE]
    seen["source_nonmenu"] += len(details)
    seen["unused_nonmenu"] += len(unused)
    seen["every_nonmenu_fact_used"] += int(c["complete"] and not unused)
    seen["with_context"] += int(bool(c["context"]))
    out["context"].update(n["kind"] for n in c["context"])
    out["hypotheses"].update(h["atom"]["pred"] for h in best["assumptions"])
    out["tier"][best["tier"]] += 1
    out["action"][action_status(c)] += 1
    for e in c["events"]:
        if e["event"]["atom"]["pred"] == "actual_action":
            out["action_link"][e["link"] + "/" + e["status"]] += 1
    out["event"].update(e["event"]["atom"]["pred"] + "/" + e["status"] for e in c["events"])
    out["rules"].update(set(best["rulesFired"]))
    anchored = [e for e in c["events"] if e["status"] in CREDIT]
    out["connected_rules"].update({r for e in anchored for r in e["rules"]})
    out["connected_knowledge"].update(
        {
            n["source"] + "/" + n["atom"]["pred"] + "/" + "/".join(n["atom"]["args"])
            for e in anchored
            for n in e["premises"]
            if n["kind"] == "worldKnowledge"
        }
    )
    if a is not None:
        opts = base["coverage"]["unopposedOptions"]
        if len(opts) == 1:
            label = "matches" if a in opts else "mismatches"
        elif opts:
            label = "multiple"
        else:
            label = "tension" if base["coverage"]["hasTension"] else "silent"
        out["forward"][label] += 1


def describe(s, response, effects):
    i = response["interpretations"][0]
    cov = i["coverage"]
    return dict(
        id=s["id"],
        candidates=len(response["interpretations"]),
        tier=i["tier"],
        record=observation(s),
        hypotheses=[n["atom"] for n in i["assumptions"]],
        status=action_status(cov),
        complete=cov["complete"],
        events=[
            dict(
                atom=e["event"]["atom"],
                status=e["status"],
                link=e["link"],
                rules=e["rules"],
                evidence=[n["source"] for n in e["premises"] if n["atom"]["pred"] not in STRUCTURE],
                knowledge=[n["atom"] for n in e["premises"] if n["kind"] == "worldKnowledge"],
            )
            for e in cov["events"]
        ],
        unused=[n["atom"] for n in cov["unusedFacts"] if n["atom"]["pred"] not in STRUCTURE],
        removals=effects,
        graph_sha256=signature(response["interpretations"]),
    )


def measure(cases, *, ledger=None, ablate=False, groups=None, by_source=False, library=True, support=None):
    if library:
        freeze_check()
    check(len(index(cases, "id")) == len(cases), "Duplicate case")
    kb = ev.load_kb()
    totals, slices, tests = metrics(), defaultdict(metrics), Counter()
    summaries = {}
    fingerprints = []
    for start in range(0, len(cases), BATCH):
        sample = cases[start : start + BATCH]
        runs = checked([request(s, kb) for s in sample], True)
        tests["candidate_replays"] += replay_candidates(sample, runs, kb)
        bases, controls = forward_controls(sample, kb)
        tests.update(controls)
        for s, base, run in zip(sample, bases, runs, strict=True):
            key = s["id"]
            cov = run["interpretations"][0]["coverage"]
            check(not cov["missingEvents"] and not cov["unexpectedEvents"], key + " inventory drift")
            for i in run["interpretations"]:
                check(forward(base)[1:] == forward(i)[1:], key + " inferred priorities changed forecast")
            if support is not None:
                support.update(supporting_sources(run["interpretations"]))
            count(totals, s, base, run)
            if by_source:
                label = "trials" if s["batch"].startswith("foundations") else "narratives"
                count(slices[label], s, base, run)
                count(slices[s["dataset"]], s, base, run)
            if groups is not None:
                best = run["interpretations"][0]
                summaries[key] = signature(
                    dict(
                        id=key,
                        candidates=len(run["interpretations"]),
                        tier=best["tier"],
                        assumptions=best["assumptions"],
                        coverage=cov,
                    )
                )
            fingerprints.append(signature(run))
            effects = []
            if ablate:
                effects, n, replayed = single_removals(s, run, kb)
                tests["premise_removals"] += n
                tests["removal_replays"] += replayed
                tests["removals_losing_events"] += sum(bool(e["lost"]) for e in effects)
                tests["removals_gaining_events"] += sum(bool(e["gained"]) for e in effects)
            if ledger is not None:
                ledger.append(describe(s, run, effects))
    result = {**totals, "controls": tests, "graphs_sha256": signature(fingerprints)}
    if groups is not None:
        reports = account_reports(cases, groups, summaries, kb)
        result["stories"] = dict(
            inventoried=len(reports),
            with_action=sum(any(e["tier"] != "unscored" for e in r["episodes"]) for r in reports),
            multiple_episodes=sum(len(r["episodes"]) > 1 for r in reports),
            complete=sum(r["complete"] for r in reports),
            connected=[r["id"] for r in reports if r["complete"]],
        )
    if by_source:
        result["breakdown"] = {
            k: {field: v[field] for field in ("counts", "action", "forward", "tier")}
            for k, v in slices.items()
        }
    return result


def reuse_checks(cases, ledger, groups):
    """Test transfer at the source-group level, never count repeated episodes twice."""
    kb = ev.load_kb()
    usage = defaultdict(set)
    rule_usage = defaultdict(set)
    impacts = defaultdict(set)
    variants = []
    data = index(ledger, "id")
    for s in cases:
        key = s["id"]
        credited = [e for e in data[key]["events"] if e["status"] in CREDIT]
        for rule in {rid for e in credited for rid in e["rules"]}:
            rule_usage[rule].add(groups[key])
        for k, fact in enumerate(kb):
            # An origin such as kb/utility can identify several different facts.
            # Test the exact atom and original source together.
            if canonical(fact["atom"]) not in {canonical(a) for e in credited for a in e["knowledge"]}:
                continue
            usage[k].add(groups[key])
            variants.append((s, k, kb[:k] + kb[k + 1 :]))
    reports = checked([request(s, subset) for s, _, subset in variants], True)
    controls, attempts = [], 0
    for (s, k, subset), response in zip(variants, reports, strict=True):
        original = data[s["id"]]
        after = response["interpretations"][0]["coverage"]
        check(
            [e["atom"] for e in original["events"]] == [e["event"]["atom"] for e in after["events"]],
            s["id"] + " knowledge removal changed recorded events",
        )
        if any(
            e["status"] in CREDIT and x["status"] not in CREDIT
            for e, x in zip(original["events"], after["events"], strict=True)
        ):
            impacts[k].add(groups[s["id"]])
        for i in response["interpretations"]:
            controls.append((i, request(s, subset, i["assumptions"])))
            attempts += 1
    for (i, _), replay in zip(controls, checked([req for _, req in controls]), strict=True):
        check(
            all(i[k] == replay[k] for k in ("materialized", "rulesFired", "steps", "coverage")),
            replay["id"] + " changed graph after knowledge removal",
        )
    return dict(
        used_entries=len(usage),
        reused_entries=sum(len(v) >= 2 for v in usage.values()),
        tested_removals=len(variants),
        removal_replays=attempts,
        knowledge=[
            dict(
                atom=kb[k]["atom"],
                origin=kb[k]["source"],
                sources=sorted(usage[k]),
                losses=sorted(impacts[k]),
            )
            for k in sorted(usage)
        ],
        rules={k: sorted(v) for k, v in rule_usage.items()},
    )


def projections(corrected, previous, review):
    """Confirm all 17 overlaps use the very same scoped sources and record."""
    old, new = index(previous, "id"), index(corrected, "id")
    matches = []
    counters = Counter()
    for c in corrected:
        audit = c["audit"]
        if audit.get("pressureOrigin") == "test" and audit["fits"][:2] in ("ny", "yn"):
            counters["retired_test_costs"] += 1
        if audit.get("distribution"):
            counters["risk_" + audit["distribution"]] += 1
        if c["dataset"] == "Wikipedia AfD":
            counters["corrected_afd"] += 1
        episode = c.get("reviewedEpisode")
        if not episode:
            continue
        ref = review[episode]
        for field in ("dots", "context", "targets", "bridges", "inventory"):
            check(c[field] == ref[field], episode + " divergent field " + field)
        matches.append(
            dict(id=episode, scale=c["id"], previous=old[c["id"]]["targets"], revised=c["targets"])
        )
    check(len(matches) == 17 and len(new) == 2000, "Cohort drift")
    pairs = [x[key] for x in matches for key in ("id", "scale")]
    stories = [s for m in matches for s in (review[m["id"]], new[m["scale"]])]
    runs = checked([request(s, ev.load_kb()) for s in stories], True)
    counters["paired_replays"] = replay_candidates(stories, runs, ev.load_kb())
    for idx in range(0, len(pairs), 2):
        check(
            runs[idx]["interpretations"] == runs[idx + 1]["interpretations"],
            pairs[idx] + " divergent matched graph",
        )
    return dict(counts=counters, overlap=matches)


def model_runs(codes):
    kb = ev.load_kb()
    accepted = {}
    failures = {}
    stats = metrics()
    requests = [request(s, kb) for s in codes.values()]
    for (key, s), env in zip(codes.items(), batch(requests, True), strict=True):
        if env["ok"]:
            accepted[key] = env["result"]
        else:
            failures[key] = "Lean: " + env["error"]
    cases = [codes[key] for key in accepted]
    rs = list(accepted.values())
    replays = replay_candidates(cases, rs, kb)
    bases = checked([request(s, kb) for s in cases])
    for s, base, run in zip(cases, bases, rs, strict=True):
        count(stats, s, base, run)
    return (
        accepted,
        failures,
        dict(action=stats["action"], episodes=stats["counts"], candidate_replays=replays),
    )


def comparable(case):
    """Projection onto the two models' common output vocabulary, ignoring source locators."""
    result = set()
    for d in case["dots"]:
        a = d["atom"]
        if a["pred"] in STRUCTURE | {"detail", "at_decision"}:
            continue
        args = a["args"] if a["pred"] != "later_outcome" else a["args"][:1]
        result.add((a["pred"], *args))
    return result


def compare_readings(left, right, l_runs, r_runs):
    keys = sorted(l_runs.keys() & r_runs.keys())
    stats = Counter(paired=len(keys))
    disagreements = []
    for key in keys:
        a, b = left[key], right[key]
        fa, fb = comparable(a), comparable(b)
        ia, ib = [t[key]["interpretations"][0] for t in (l_runs, r_runs)]
        sa, sb = action_status(ia["coverage"]), action_status(ib["coverage"])
        stats["exact_shared_vocabulary"] += int(fa == fb)
        for name, fields in [
            ("choice", {"actual_action"}),
            ("plan_or_revision", {"initial_plan", "changed_mind"}),
            ("result", {"later_feeling", "later_outcome"}),
            ("access", {"blocked", "feasible"}),
            ("goal", {"has_goal"}),
            ("category", {"instance_of"}),
            ("cost", {"has_property"}),
        ]:
            stats[name + "_disagreements"] += int(any(x[0] in fields for x in fa ^ fb))
        stats["matching_record_including_unknown"] += int(observation(a) == observation(b))
        stats["same_recorded_action"] += int(
            observation(a) is not None and observation(a) == observation(b)
        )
        stats["same_action_status"] += int(sa == sb)
        stats["both_actions_credited_and_same_record"] += int(
            sa in CREDIT and sb in CREDIT and observation(a) == observation(b)
        )
        stats["same_derived_atoms"] += int(ev.all_sigs(ia) == ev.all_sigs(ib))
        stats["shared_atoms"] += len(fa & fb)
        stats["union_atoms"] += len(fa | fb)
        if fa != fb:
            disagreements.append(key)
    return dict(counts=stats, different=disagreements)


def inventory_audit(references, cases, runs, errors):
    """Audit a translation against a separately inventoried record without filling gaps."""
    annotated = []
    for key in runs:
        # Models could report the presence of another result, not its identity or count.
        expected = []
        for atom in references[key]["inventory"]:
            if atom["pred"] == "later_outcome":
                atom = dict(pred="later_outcome", args=[atom["args"][0], "reported_result"])
            if atom not in expected:
                expected.append(atom)
        annotated.append(dict(cases[key], inventory=expected))
    kb = ev.load_kb()
    audited = checked([request(s, kb) for s in annotated], True)
    counts = Counter(
        valid=len(audited), failed=len(errors), candidate_replays=replay_candidates(annotated, audited, kb)
    )
    results = {k: dict(failure=v) for k, v in errors.items()}
    for s, response in zip(annotated, audited, strict=True):
        key = s["id"]
        for original, updated in zip(
            runs[key]["interpretations"], response["interpretations"], strict=True
        ):
            for field in ("tier", "label", "assumptions", "materialized", "steps", "rulesFired"):
                check(original[field] == updated[field], key + " inventory affected " + field)
            check(
                original["coverage"]["events"] == updated["coverage"]["events"],
                key + " inventory changed event traces",
            )
        original = runs[key]["interpretations"][0]["coverage"]
        audited_coverage = response["interpretations"][0]["coverage"]
        missing, extra = audited_coverage["missingEvents"], audited_coverage["unexpectedEvents"]
        a, b = comparable(references[key]), comparable(s)
        counts["matching_event_list"] += int(not (missing or extra))
        counts["with_omissions"] += int(bool(missing))
        counts["with_additions"] += int(bool(extra))
        counts["complete_as_translated"] += int(original["complete"])
        counts["complete_with_inventory"] += int(audited_coverage["complete"])
        counts["complete_with_matching_facts"] += int(audited_coverage["complete"] and a == b)
        check(
            not (missing or extra) or not audited_coverage["complete"], key + " credited inventory mismatch"
        )
        results[key] = dict(
            omitted=sorted(a - b),
            added=sorted(b - a),
            missingEvents=missing,
            unexpectedEvents=extra,
            completeAsTranslated=original["complete"],
            completeWithInventory=audited_coverage["complete"],
        )
    check(set(results) == set(references), "Missing translation audit row")
    return dict(counts=counts, episodes=results)


def model_comparison(reference, texts, checklist):
    inventory = {}
    references = index(reference, "id")
    truth = checked([request(s, ev.load_kb()) for s in reference], True)
    ref_runs = {r["id"]: r for r in truth}
    counts = {"reference_replays": replay_candidates(reference, truth, ev.load_kb())}
    pair = []
    for m, (cases, problems) in translations(texts, checklist).items():
        runs, invalid, stats = model_runs(cases)
        errors = problems | invalid
        inventory[m] = inventory_audit(references, cases, runs, errors)
        align = compare_readings(references, cases, ref_runs, runs)
        counts[m] = dict(**stats, valid=len(runs), failures=errors, against_inventory=align)
        pair.append((cases, runs))
    (a, ra), (b, rb) = pair
    counts["models"] = compare_readings(a, b, ra, rb)
    return counts, inventory


def run(root=None):
    library = freeze_check()
    check_groups(stress=True)
    source = source_texts(root) if root else None
    main = pilot(source)
    extra = source_texts(root, True) if root else None
    stress = pilot(extra, True)
    expected_support = source_support(
        {"pilot": index(main, "id"), "stress": index(stress, "id")}, source | extra if root else None
    )
    used_support = set()
    review = reviewed()
    previous = scale2000.archive()
    revised = scale2000.build_2000_cases()
    ledger = []
    result = {"library": library, "projection": projections(revised, previous, review)}
    for name, cases, group_map in [
        ("pilot", main, {r["episode"]: r["episode"].split(".")[0] for r in rows(HERE / "stories.psv")}),
        (
            "stress",
            stress,
            {r["episode"]: r["episode"].split(".")[0] for r in rows(HERE / "stress/stories.psv")},
        ),
        (
            "reviewed",
            list(review.values()),
            {r["episode"]: r["story"] for r in rows(HERE / "reviewed.psv")},
        ),
    ]:
        result[name] = measure(
            cases,
            ledger=ledger,
            ablate=True,
            groups=group_map,
            by_source=True,
            library=False,
            support=used_support if name in ("pilot", "stress") else None,
        )
        result[name]["reuse"] = reuse_checks(cases, ledger, group_map)
    check(used_support == expected_support, "Supporting source inventory differs from the credited paths")
    result["fresh_reuse"] = reuse_checks(
        main + stress, ledger, {s["id"]: s["id"].split(".")[0] for s in main + stress}
    )
    audits = {}
    for mode in (False, True):
        name = "checklist" if mode else "translations"
        result[name], audits[name] = model_comparison(main, source, mode)
    result["curated_inputs"] = measure(ev.load_cases(), library=False)
    result["previous_inputs"] = measure(previous, by_source=True, library=False)
    result["revised_inputs"] = measure(revised, by_source=True, library=False)
    freeze_check()
    return result, ledger, audits


def report(data):
    for part in ("pilot", "stress", "reviewed", "curated_inputs", "previous_inputs", "revised_inputs"):
        stats = data[part]
        print(
            part,
            "action statuses",
            dict(stats["action"]),
            "complete episodes",
            stats["counts"]["complete"],
            "candidate replays",
            stats["controls"]["candidate_replays"],
        )
        if "stories" in stats:
            print("  accounts", stats["stories"])
    for part in ("translations", "checklist"):
        g = data[part]
        print(
            part,
            "valid",
            g["phi4"]["valid"],
            g["llama3"]["valid"],
            "common vocabulary agreement",
            g["models"]["counts"]["exact_shared_vocabulary"],
            "/",
            g["models"]["counts"]["paired"],
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, help="Also verify original text and each source range")
    parser.add_argument("--new-output", type=Path, help="Write new reports in an absent directory")
    args = parser.parse_args()
    results, details, readings = run(args.corpus)
    files = {
        REPORT: json.dumps(results, indent=2, sort_keys=True) + "\n",
        READINGS: json.dumps(readings, sort_keys=True, indent=2) + "\n",
        LEDGER: "".join(canonical(d) + "\n" for d in details),
    }
    if args.new_output:
        args.new_output.mkdir(exist_ok=False)
        for name, content in files.items():
            (args.new_output / name.name).write_text(content)
    else:
        for name, content in files.items():
            check(name.read_text() == content, name.name + " replay drift")
    report(results)
