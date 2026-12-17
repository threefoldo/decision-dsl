"""Replay behavior checks on the existing development inputs, without a translator."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STUDIES = ROOT / "lib/decision-principles/studies"
SNAPSHOT = ROOT / "releases/decision-principles/experimental-20261214"
ARCHIVE = SNAPSHOT / "experimental-20261214.tar.gz"
LAKE = shutil.which("lake") or str(Path.home() / ".elan/bin/lake")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def verify():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split("  ", 1)
        check(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name)


def load(folder):
    return json.loads((STUDIES / folder / "results.json").read_text())


def engine(work):
    """Run the published experimental engine and unchanged study drivers in isolation."""
    with tarfile.open(ARCHIVE, "r:gz") as bundle:
        bundle.extractall(work, filter="data")
    lib = work / "lib/decision-principles"
    for name in ("priority-transfer", "effectiveness", "persuasion-reconstruction", "persuasion-principles"):
        path = lib / "studies" / name / "Run.lean"
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(STUDIES / name / path.name, path)
    for cmd in (
        [LAKE, "build", "DecisionPrinciples.V1"],
        [LAKE, "env", "lean", "-DwarningAsError=true", str(HERE / "Checks.lean")],
    ):
        result = subprocess.run(cmd, cwd=lib, text=True, capture_output=True)
        if result.returncode:
            raise RuntimeError(result.stderr + result.stdout)

    def run(name, requests, *args):
        driver = work / "pages/CaseTrace.lean" if name == "CaseTrace" else lib / "studies" / name / "Run.lean"
        text = "".join(json.dumps(r) + "\n" for r in requests)
        result = subprocess.run(
            [LAKE, "env", "lean", "--run", str(driver), *args],
            cwd=lib,
            input=text,
            text=True,
            capture_output=True,
        )
        if result.returncode:
            raise RuntimeError(f"{driver.name} failed\n{result.stderr}\n{result.stdout[-500:]}")
        lines = [json.loads(line) for line in result.stdout.splitlines()]
        check(len(lines) == len(requests), name + " response count")
        return lines

    return run


def comparisons():
    priority = load("priority-transfer")
    first = load("standards-transfer")
    check(len(priority) == 67 and len(first) == 57 and first.keys() <= priority.keys(), "cohort")
    for k, record in priority.items():
        data = first[k] if k in first else record["comparison"]
        f = data["base"]["factors"]
        p = record["input"]["problem"]
        answer = record["input"]["observed"]
        check(f["source"] == k and data["base"]["observed"] == data["trial"]["observed"] == answer, k)
        check([a["key"] for a in f["options"]] == [a["key"] for a in p["plans"]] == ["A", "B"], k)
        check(p["stated"] == f["stated"] and f["signal"] is None, k + " coding")
        check({x: p[x] for x in ("plans", "evidence")} == data["trial"]["problem"], k + " standards")
        yield k, record, data


def variants(f, p):
    """Change coded inputs only. Never copy old predictions into a new comparison."""
    p = {x: p[x] for x in ("plans", "evidence", "claims")}
    empty = dict(p, evidence=dict(signals=[], reportedShare=None, preferredShare=None))
    no_goals = dict(f, cues=[], stated=[], evidenceRef="")
    yield "base", f, p
    yield "noCues", dict(f, cues=[]), p
    yield "noStated", dict(f, stated=[]), p
    yield "noGoals", no_goals, p
    yield "noStandards", f, empty
    yield "noOrder", f, dict(p, claims=[])
    yield "empty", no_goals, dict(empty, claims=[])
    common = list(dict.fromkeys(r for o in f["options"] for r in o["routes"]))
    yield "sharedRoutes", dict(f, options=[dict(o, routes=common) for o in f["options"]]), p
    for i, option in enumerate(f["options"]):
        changed = [dict(o, routes=None) if i == j else o for j, o in enumerate(f["options"])]
        yield "missing" + option["key"], dict(f, options=changed), p
    yield "noRoles", f, dict(p, plans=[dict(x, participates=None) for x in p["plans"]])
    signals = p["evidence"]["signals"]
    if "checkRequired" in signals and "unverified" in signals:
        for tag, remove, add in [
            ("noRequirement", "checkRequired", []),
            ("noStatus", "unverified", []),
            ("passed", "unverified", ["verified"]),
        ]:
            after = [s for s in signals if s != remove] + add
            yield tag, f, dict(p, evidence=dict(p["evidence"], signals=after))


def narratives(run):
    cases, trials = {}, {}
    for k, record, data in comparisons():
        cases[k] = dict(
            roles=data["roles"],
            menu=data["menu"],
            observed=data["base"]["observed"],
            frozen=record["run"],
            previous=data,
            variants={},
        )
        for tag, f, p in variants(data["base"]["factors"], record["input"]["problem"]):
            trials[k, tag] = (f, p)

    # The first pass has no observation. Keep the complete set of rival goals.
    forward = run("CaseTrace", [f for f, _ in trials.values()], "--forward")
    standard, ranked = [], []
    for ((k, tag), (f, p)), trace in zip(trials.items(), forward, strict=True):
        check(trace["source"] == k, k + " source mismatch")
        answer = cases[k]["observed"]
        problem = {x: p[x] for x in ("plans", "evidence")}
        standard.append(dict(problem=problem, observed=answer))
        combined = dict(p, goals=trace["goals"], stated=f["stated"])
        ranked.append(dict(problem=combined, observed=answer))
        cases[k]["variants"][tag] = dict(factors=f, goals=trace, problem=combined)

    # Only the forward portions of hypothetical study runs are retained.
    tests = run("standards-transfer", standard)
    orders = run("priority-transfer", ranked)
    for (k, tag), rule, order in zip(trials, tests, orders, strict=True):
        case = cases[k]
        row = case["variants"][tag]
        row.update(standards=rule["forward"], priority=order["forward"])
        if tag == "base":
            old = case.pop("previous")
            check(row["goals"] == old["baseline"]["forward"] and rule == old["result"], k + " baseline")
            check(order == case.pop("frozen"), k + " priority replay")
            case["grade"] = order["grade"]

    # Score either key as a control. A changed key is never a second observation.
    full = run(
        "CaseTrace",
        [
            dict(factors=c["variants"]["base"]["factors"], observed=a)
            for c in cases.values()
            for a in ("A", "B")
        ],
    )
    for (k, c), a, b in zip(cases.items(), full[::2], full[1::2], strict=True):
        check(a["source"] == b["source"] == k, k + " full run order")
        check(a["pair"] == a["full"] and b["pair"] == b["full"], k + " menu")

        def predictions(r):
            return [(x["goal"], x["prediction"]) for x in r["pair"]["readings"]]

        check(predictions(a) == predictions(b), k + " answer-dependent prediction")
        c["creditByKey"] = {"A": a["pair"], "B": b["pair"]}
        v = c["variants"]
        trace = v["base"]["goals"]
        check(not trace["motives"], k + " unexpected motive")
        for key, reading in c["creditByKey"].items():
            check(
                bool(reading["leaders"]) == any(kept == [key] for _, kept in trace["goals"]),
                k + " disagreement with the binary credit theorem",
            )

        def result(tag):
            return v[tag]["priority"]["source"]

        check(result("empty")["state"] == "noReason", k + " empty")
        check(result("noOrder") == v["base"]["priority"]["unranked"], k + " order")
        for tag in ("sharedRoutes", "missingA", "missingB"):
            check(result(tag) == result("noGoals"), k + " neutralized goals")
        check(result("noRoles") == result("noStandards"), k + " neutralized standards")
    return cases


def effects(run, cases):
    data = load("effectiveness")
    check(data.keys() == cases.keys(), "effectiveness cohort")
    reviewed = {k: r for k, r in data.items() if r["trial"]["input"]["readings"] is not None}
    conflicts = {
        k for k, c in cases.items() if c["variants"]["base"]["priority"]["unranked"]["state"] == "conflict"
    }
    check(reviewed.keys() == conflicts and len(reviewed) == 11, "effect review selection")
    requests = []
    for k, r in reviewed.items():
        t = r["trial"]
        p = t["input"]["problem"]
        check(t["observed"] == cases[k]["observed"], k + " effects answer")
        requests.extend([t, dict(t, input=dict(t["input"], problem=dict(p, claims=[])))])
    rows = run("effectiveness", requests)
    for (k, r), base, no_order in zip(reviewed.items(), rows[::2], rows[1::2], strict=True):
        check(base == r["run"], k + " effect replay")
        check(
            base["forward"]["reference"]["result"] == cases[k]["variants"]["base"]["priority"]["source"],
            k + " different reference",
        )
        cases[k]["effects"] = dict(
            criteria=r["criteria"],
            inputs=r["trial"]["input"],
            original=base["forward"],
            noOrder=no_order["forward"],
        )


def donations(run):
    # Reuse the study's before/disclosure split and the separate record fields.
    sys.path.insert(0, str(STUDIES / "persuasion-principles"))
    from compare import request

    initial, expanded = load("persuasion-reconstruction"), load("persuasion-principles")
    rows = {k: r for k, r in expanded.items() if r["cohort"] == "development"}
    check(len(rows) == 211, "donation development cohort")
    trials = {}
    for k, row in rows.items():
        c = initial[k]
        check(c["cohort"] == row["cohort"] and c["root"] == row["root"] == k, k)
        for phase in ("early", "full"):
            trials[k, phase] = request(c, row["observations"], earlier=phase == "early")
        check(trials[k, "full"] == row["request"], k + " donor request")
    first = run(
        "persuasion-reconstruction",
        [{j: t[j] for j in ("situation", "position", "recorded")} for t in trials.values()],
    )
    second = run("persuasion-principles", list(trials.values()))
    output = defaultdict(dict)
    for ((k, phase), t), paths, rules in zip(trials.items(), first, second, strict=True):
        check(paths == initial[k]["before" if phase == "early" else "full"], k + " chains")
        check(rules == rows[k][phase], k + " standards")
        output[k][phase] = dict(request=t, reconstruction=paths, comparison=rules)
    return dict(output)


def donor_controls(run, rows):
    """Isolate two inputs that the donation drivers use in more than one place."""
    tests = {}
    for k, data in rows.items():
        for phase, row in data.items():
            original = row["request"]
            for tag, remove, signals in (
                ("noNeed", {"need"}, set()),
                ("noRequirement", {"verifyFirst"}, {"checkRequired"}),
                ("neither", {"need", "verifyFirst"}, {"checkRequired"}),
            ):
                # Keep the independent verification status, prior uses and all other clues.
                s, e = original["situation"], original["evidence"]
                changed = dict(s, facts=[f for f in s["facts"] if f not in remove])
                evidence = dict(e, signals=[x for x in e["signals"] if x not in signals])
                tests[k, phase, tag] = dict(original, situation=changed, evidence=evidence)
    outputs = run("persuasion-principles", list(tests.values()))
    for ((k, phase, tag), trial), result in zip(tests.items(), outputs, strict=True):
        row = rows[k][phase]
        if trial == row["request"]:
            check(result == row["comparison"], k + " unchanged control")
        row.setdefault("controls", {})[tag] = {
            x: result[x] for x in ("signals", "baseline", "additional", "combined")
        }


def summary(cases, dialogues):
    def result(case, tag):
        return case["variants"][tag]["priority"]["source"]

    def transition(case, tag):
        before, after = result(case, "base"), result(case, tag)
        if before["state"] != after["state"]:
            return before["state"] + " to " + after["state"]
        return "unchanged" if before["kept"] == after["kept"] else "reversal"

    rows = cases.values()
    controls = ("base", "noCues", "noStated", "noGoals", "noStandards", "noOrder", "empty")
    effects_rows = [c["effects"] for c in rows if "effects" in c]
    alternatives = {}
    for tag in controls:
        alternatives[tag] = dict(
            states=Counter(result(c, tag)["state"] for c in rows),
            transitions=Counter(transition(c, tag) for c in rows),
        )
    # Tabulate the labels and lists returned by Lean. The swapped key is only a control.
    credit = Counter()
    both = []
    for k, c in cases.items():
        keys = [a for a, r in c["creditByKey"].items() if r["leaders"]]
        credit[f"{len(keys)} keys, " + result(c, "base")["state"]] += 1
        if len(keys) == 2:
            both.append(k)
    robust = {
        order: {
            mode: sum(bool(e[order][mode]["robust"]) for e in effects_rows)
            for mode in ("report", "actorOnly")
        }
        for order in ("original", "noOrder")
    }
    by_menu = {}
    for kind in ("explicit", "assumed"):
        selected = [c for c in rows if c["menu"] == kind]
        by_menu[kind] = dict(
            n=len(selected),
            states=Counter(result(c, "base")["state"] for c in selected),
            fits=Counter(c["grade"] for c in selected),
        )
    narrative = dict(
        n=len(cases),
        menus=by_menu,
        controls=alternatives,
        credit=credit,
        goalStates=Counter(c["variants"]["base"]["goals"]["state"] for c in rows),
        bothKeys=both,
        orderAndEffects=dict(n=len(effects_rows), robust=robust),
    )
    donation = dict(n=len(dialogues))
    for phase in ("early", "full"):
        chains = [row[phase]["reconstruction"] for row in dialogues.values()]
        # The exact membership condition is proved in Checks.lean (direction_iff).
        paths = [c for entry in chains for c in entry["chains"] if c["anchors"] and len(c["kept"]) == 1]
        trust = Counter()
        trust_menu = defaultdict(list)
        label = {
            (True, True): "both",
            (True, False): "chain only",
            (False, True): "standard only",
            (False, False): "neither",
        }
        for k, row in dialogues.items():
            r = row[phase]
            anchored = any(
                c["principle"] == "verification" and c["anchors"] and len(c["kept"]) == 1
                for c in r["reconstruction"]["chains"]
            )
            conditional = any(
                t["rule"] == "trustRequirement" and t["status"] == "conditional" and len(t["kept"]) == 1
                for t in r["comparison"]["tests"]
            )
            if conditional:
                trust_menu["".join(sorted(r["comparison"]["combined"]))].append(k)
            trust[label[anchored, conditional]] += 1
        controls = {}
        for tag in ("original", "noNeed", "noRequirement", "neither"):
            outputs = [
                row[phase]["comparison"] if tag == "original" else row[phase]["controls"][tag]
                for row in dialogues.values()
            ]
            controls[tag] = dict(
                combined=Counter("".join(sorted(r["combined"])) or "none" for r in outputs),
                givingMenus={
                    field: sum("G" in r[field] for r in outputs)
                    for field in ("baseline", "additional", "combined")
                },
            )
        donation[phase] = dict(
            directionCounts=Counter(str(len(c["directions"])) for c in chains),
            directionalPaths=len(paths),
            gapCounts=Counter(str(len(c["gaps"])) for c in paths),
            byPrinciple=Counter(c["principle"] for c in paths),
            verification=trust,
            conditionalTrust=dict(trust_menu),
            controls=controls,
            zeroGaps=sum(not c["gaps"] for c in paths),
        )
    return dict(narratives=narrative, donations=donation)


def main():
    sys.dont_write_bytecode = True
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", help="Print the original Lean trace and controls for one study ID")
    parser.add_argument("--corpus", type=Path, help="Also verify the original sources used in the case notes")
    args = parser.parse_args()
    verify()
    with tempfile.TemporaryDirectory() as tmp:
        run = engine(Path(tmp))
        cases = narratives(run)
        dialogues = donations(run)
        donor_controls(run, dialogues)
        effects(run, cases)
    if args.corpus:
        import sources

        sources.verify(args.corpus, cases, dialogues)
        print("Checked the source records for all twelve case notes.", file=sys.stderr)
    report = summary(cases, dialogues)
    check(report == json.loads((HERE / "summary.json").read_text()), "different review totals")
    if args.case:
        if args.case not in cases and args.case not in dialogues:
            parser.error("Unknown review ID")
        report = {args.case: (cases | dialogues)[args.case]}
    print(json.dumps(report, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
