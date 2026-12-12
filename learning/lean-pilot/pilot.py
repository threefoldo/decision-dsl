"""Run the paired Wake/Sleep pilot. All model inference is local and frozen."""
import argparse
import gzip
import hashlib
import json
import random
import re
import statistics
import tempfile
import time
from pathlib import Path

from cases import (HERE, SOURCE, SOURCE_SHA, ENGINE, POLICIES, cases, split, digest,
                   baseline)
from wake import (MODEL, MODEL_SHA, SECONDS, TOKENS, ask, compile_lean, construct,
                  helper, library, verify_model, wake)

ARMS = ("bounded", "fixed", "expanded")
REP = ("source_fidelity", "coverage", "option_links", "uncertainty")
EXPL = ("grounding", "applicability", "reconstruction", "rivals", "uncertainty")


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2, sort_keys=True)+"\n")


def review(case, conclusions=None, target=None):
    source = case["header"]+"\n"+case["stimulus"]
    if conclusions is None:
        keys = REP
        payload = {"options": case["options"], "ratings_in_descending_validity": case["ratings"],
                   "personal_strategy": "unknown", "validity_percent": [90,80,70,60]}
        question = ("Review whether this encoding faithfully preserves the evidence needed for "
                    "comparing expert votes, both option links, ranking, and the explicitly unknown personal strategy. "
                    "The attached source header is retained verbatim as part of the encoding.")
    else:
        keys = EXPL
        payload = {"conditional_explanations": conclusions, "observed_key": target}
        question = ("Review these conditional explanations of the recorded human response. "
                    "Tally counts positive ratings. Priority takes the first differing expert. "
                    "Check intermediate calculations and applicability against the source. "
                    "Reconstruction passes if at least one supported strategy yields the recorded key. "
                    "Check all reported rival outcomes, including conflicting options. The participant's "
                    "strategy remains unknown even on a match; each explanation is only conditional.")
    prompt = (question + "\nSource:\n" + source + "\nCandidate: " + json.dumps(payload) +
              "\nReturn one JSON object. For each of " + ", ".join(keys) +
              ' give a boolean true for pass or false for fail/unknown. Add a "reason" of at most 15 words.')
    verdict, call = ask(prompt, 140, time.monotonic()+SECONDS)
    passed = isinstance(verdict, dict) and all(verdict.get(key) is True for key in keys)
    if conclusions is not None:
        passed = passed and any(h["option"] == target for h in conclusions.values())
    return {"passed": passed, "verdict": verdict, "call": call}


def lean_tokens(code):
    return len(re.findall(r"[A-Za-z_][A-Za-z_0-9]*|\d+|:=|[^\s]", code))


def quality(rows):
    return [r["status"] == "complete" and len(r["events"]) == 2
            and all("tier" in e for e in r["events"]) for r in rows]


def main(out):
    out.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    verify_model()
    with SOURCE.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SOURCE_SHA:
            raise ValueError("source snapshot differs")
    manifest = {"split": split(), "source": SOURCE_SHA, "model": MODEL, "digest": MODEL_SHA,
        "seconds_per_search": SECONDS, "tokens_per_search": TOKENS, "trials": [1, 2],
        "code": {p.name: digest(p.read_bytes()) for p in
                 [*HERE.glob("*.py"), HERE/"lean-toolchain", HERE/"Ratings.lean", ENGINE]}}
    write(out/"protocol.json", manifest)
    with tempfile.TemporaryDirectory() as workspace, gzip.open(out/"trace.jsonl.gz","wt") as trace:
        def log(stage, **record):
            trace.write(json.dumps(dict(stage=stage, **record), separators=(",",":"))+"\n")
            trace.flush()

        folder = Path(workspace)
        ok, invariants = compile_lean(folder, HERE/"Ratings.lean", time.monotonic()+SECONDS,
                                      folder/"Ratings.olean")
        if not ok:
            raise RuntimeError(invariants)
        log("invariants", output=invariants)
        library(folder, [])
        dev, promotion = (cases(split()[k]) for k in ("development", "promotion"))
        # Representation review gates every development and promotion input too.
        training = {}
        training_review_tokens = 0
        learn_start = time.monotonic()
        for phase, items in [("development", dev), ("promotion", promotion)]:
            training[phase] = []
            for case, _ in items:
                assessment = review(case)
                training_review_tokens += assessment["call"]["tokens"]
                log("representation", split=phase, case=case, assessment=assessment)
                if assessment["passed"]:
                    training[phase].append(case)
        dev_runs = []
        for case in training["development"]:
            run = wake(folder, case, [])
            log("development_wake", case_id=case["id"], result=run)
            dev_runs.append((case, run))
        dev_tokens = sum(r["tokens"] for _,r in dev_runs)
        print("Development complete", flush=True)
        active, gates, replay_tokens = [], [], 0
        for p in POLICIES:
            uses = [c for c,r in dev_runs if any(e.get("pattern") == p for e in r["events"])]
            before = lean_tokens(construct(p)+" (by decide)")
            after = lean_tokens("learned_"+p+" (by decide)")
            definition_size = lean_tokens(helper(p).split("#print")[0])
            saving = len(uses)*(before-after)-definition_size
            gate = {"policy": p, "uses": len(uses), "participants": len({c["participant"] for c in uses}),
                    "distinct_rating_pairs": len({str(c["ratings"]) for c in uses}),
                    "body_tokens_before": before, "body_tokens_after": after,
                    "definition_tokens": definition_size, "net_lexical_tokens_saved": saving}
            gates.append(gate)
            src, audit = library(folder, [*active,p])
            gate["kernel_audit"] = audit.strip()
            # Check every proposed rewrite in its original case before promotion.
            from wake import trial
            for case, run in dev_runs:
                for event in run["events"]:
                    if event.get("pattern") == p:
                        passed, diag = trial(folder, event["statement"], f"exact learned_{p} (by decide)",
                                             time.monotonic()+SECONDS)
                        if not passed:
                            raise RuntimeError(diag)
            if gate["participants"] < 2 or gate["distinct_rating_pairs"] < 2 or saving <= 0:
                gate["disposition"] = "insufficient compression or distinct tasks"
                continue
            paired = {}
            for label, lib in [("without",active), ("with",[*active,p])]:
                library(folder, lib)
                rows = []
                for case in training["promotion"]:
                    r = wake(folder, case, lib)
                    log("promotion_replay", candidate=p, arm=label, case_id=case["id"], result=r)
                    rows.append(r)
                paired[label] = rows
                replay_tokens += sum(r["tokens"] for r in rows)
            plain, augmented = paired.values()
            gate["paired_trials"] = len(plain)
            gate["tokens"] = [sum(r["tokens"] for r in rows) for rows in paired.values()]
            gate["median_tokens"] = [statistics.median([r["tokens"] for r in rows]) if rows else None
                                     for rows in paired.values()]
            unchanged = all(a["conclusions"] == b["conclusions"] for a,b in zip(plain,augmented))
            better = bool(plain) and all(quality(plain)) and all(quality(augmented)) and unchanged and (
                gate["median_tokens"][1] < gate["median_tokens"][0])
            gate["disposition"] = "active" if better else "no paired utility gain"
            if better:
                active.append(p)
        learn_seconds = time.monotonic()-learn_start
        sleep = {"gates": gates, "active": active, "development_search_tokens": dev_tokens,
                 "representation_review_tokens": training_review_tokens, "promotion_replay_tokens": replay_tokens,
                 "seconds_including_development": round(learn_seconds, 4),
                 "total_tokens": dev_tokens+replay_tokens+training_review_tokens}
        src, audit = library(folder, active)
        (out/"Library.lean").write_text(src)
        write(out/"freeze.json", {"protocol_sha256": digest((out/"protocol.json").read_bytes()),
              "library_sha256": digest(src.encode()), "sleep": sleep})
        print("Library frozen:", active, flush=True)
        # First protected transcript access comes after the library and protocol freeze.
        protected = cases(split()["protected"])
        records = []
        for case, target in protected:
            rep = review(case)
            log("representation", split="protected", case=case, assessment=rep)
            runs = {}
            order = list(ARMS)
            random.Random(case["id"]).shuffle(order)
            for arm in order:
                if not rep["passed"]:
                    runs[arm] = {"status": "representation_unresolved", "conclusions": {}, "tokens": 0, "seconds": 0}
                elif arm == "bounded":
                    then = time.monotonic()
                    conclusions, stats = baseline(case)
                    runs[arm] = {"status": "complete", "conclusions": conclusions, "tokens": 0,
                                 "seconds": time.monotonic()-then, "search": stats}
                else:
                    lib = [] if arm == "fixed" else active
                    then = time.monotonic()
                    library(folder, lib)
                    runs[arm] = wake(folder, case, lib)
                    runs[arm]["seconds_with_staging"] = time.monotonic()-then
                log("protected_search", arm=arm, case_id=case["id"], result=runs[arm])
            # Independent, arm-blind fresh model contexts. Review identical output once;
            # charge each arm the standalone cost of its own review.
            reviews = {}
            for arm in ARMS:
                run = runs[arm]
                key = json.dumps(run["conclusions"], sort_keys=True)
                if rep["passed"] and key not in reviews:
                    reviews[key] = review(case, run["conclusions"], target)
                    log("explanation", case_id=case["id"], conclusions=run["conclusions"],
                        target=target, assessment=reviews[key])
                exp = reviews.get(key, {})
                calls = [rep["call"]] + ([exp["call"]] if exp else [])
                outcome = set(v["option"] for v in run["conclusions"].values())
                records.append({"arm":arm,"case":case["id"],"accepted":bool(exp.get("passed")),
                    "target":target,"matched":target in outcome,"rival":bool(outcome-{target}),
                    "search_tokens":run["tokens"],"search_seconds":run.get("seconds_with_staging",run["seconds"]),
                    "review_tokens":sum(c["tokens"] for c in calls),"review_seconds":sum(c["seconds"] for c in calls),
                    "formal_closed":sum("tier" in e for e in run.get("events",[])),
                    "formal_attempted":len(run.get("events",[])),
                    "tier0":sum(e.get("tier")==0 for e in run.get("events",[])),
                    "helper_uses":sum(str(e.get("pattern")).startswith("learned_") for e in run.get("events",[])),
                    "status":run["status"]})
        summary = {}
        for arm in ARMS:
            rows = [r for r in records if r["arm"]==arm]
            totals = {k: sum(r[k] for r in rows) for k in rows[0] if k not in {"arm","case","target","status"}}
            cost = totals["search_seconds"]+totals["review_seconds"]+(learn_seconds if arm=="expanded" else 0)
            totals.update(trials=len(rows), charged_seconds=round(cost,4),
                charged_tokens=totals["search_tokens"]+totals["review_tokens"]+(sleep["total_tokens"] if arm=="expanded" else 0),
                accepted_per_100_seconds=round(100*totals["accepted"]/cost,3))
            summary[arm]=totals
        write(out/"results.json", {"summary":summary,"trials":records,"elapsed":time.monotonic()-start})
        print(json.dumps(summary,indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory for frozen run artifacts")
    main(parser.parse_args().output.resolve())
