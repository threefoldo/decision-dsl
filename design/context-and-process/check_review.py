"""Replay the notebook example and audit the pilot without writing study files."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

from audit import STUDIES, check, compact, control, digest, load

HERE = Path(__file__).resolve().parent
LIB = STUDIES.parent
PILOT = "layered-context-v1"
sys.path[:0] = [str(HERE.parents[1] / "pages"), str(STUDIES / PILOT), str(STUDIES / "verification-v1")]
import case_runs
from apply_cases import LAKE, build_observed_context, run_lean
from programs import donation_cases


def check_offers(archive):
    """Check just the attributed fundraising turns in the pinned archive."""
    sys.path.insert(0, str(STUDIES / "persuasion-final"))
    from sample import BASE, SHA
    from translate import ZERO

    check(hashlib.sha256(archive.read_bytes()).hexdigest() == SHA, "unexpected archive")
    offers = {r["offer"]: r for _, _, r in donation_cases()}
    counts = Counter()
    with ZipFile(archive) as z, z.open(BASE + "utterances.jsonl") as lines:
        for t in map(json.loads, lines):
            if t["id"] not in offers:
                continue
            row = offers.pop(t["id"])
            check(t["root"] == row["root"] and t["meta"]["role"] == 0
                  and int(t["id"]) <= int(row["through"]), row["root"] + " offer reference")
            check(bool(ZERO.search(t["text"])) == (row["menu"] == "explicit"),
                  row["root"] + " offer wording")
            counts[row["menu"]] += 1
    check(not offers and counts.total() == 247, "missing or duplicated offer")
    return counts


def check_visit_text(original, rows):
    """Tie the displayed input and every table cell to the fresh Lean runs."""
    text = (HERE / "decision-quality.md").read_text()
    program = text.partition("~~~json\n")[2].partition("~~~")[0]
    check(json.loads(program) == original, "published interaction input changed")
    titles = {"contact": "Contact", "presence": "Contact then presence",
              "sharedActivity": "Contact then joint activity on site",
              "ease": "Contact then low effort",
              "effortFirst": "Low effort then contact then presence"}
    for priority, title in titles.items():
        cells = [title]
        for key in ("noVideo", "video", "coded"):
            possible, guaranteed = rows[key][priority]
            value = ", ".join(possible) or "none"
            if key == "coded":
                value += " / " + (", ".join(guaranteed) or "none")
            cells.append(value)
        check("| " + " | ".join(cells) + " |" in text.splitlines(), "published row " + priority)


def visit():
    # Export only the factors. The recorded response is excluded from this process.
    payload = subprocess.check_output(
        [sys.executable, str(Path(case_runs.__file__)), "78836", "--factors"], text=True)
    factors = json.loads(payload)
    original = factors["interaction"]
    check([p["key"] for p in original["plans"]] == ["A", "B", "C"], "visit menu")

    def change(situation, key, **fields):
        return dict(situation, plans=[dict(p, **fields) if p["key"] == key else p
                                     for p in situation["plans"]])

    video = change(original, "C", available=True)
    variants = dict(coded=original, noVideo=change(original, "C", available=False),
                    video=video, live=dict(video, activity="live"),
                    unknownTask=dict(original, activity=None),
                    message=change(original, "B", channel="message"),
                    unknownDrive=change(original, "A", available=None),
                    samePresence=change(video, "C", channel="inPerson"))
    # Lean alone computes all the predictions. Freeze the output before scoring.
    forward = subprocess.check_output(
        [LAKE, "env", "lean", "--run", str(HERE / "InteractionForward.lean")],
        cwd=LIB, text=True, input=compact(list(variants.values())))
    runs = dict(zip(variants, json.loads(forward), strict=True))
    rows = {name: {r["priority"]: ["".join(r[k]) for k in ("possible", "guaranteed")]
                   for r in output["results"]} for name, output in runs.items()}
    check_visit_text(original, rows)
    check(rows["coded"]["contact"] == ["AC", "A"], "unknown video")
    check(rows["video"]["sharedActivity"] == ["A", "A"], "on-site task")
    check(rows["live"]["sharedActivity"] == ["AC", "AC"], "synchronous task")
    check(rows["unknownTask"]["sharedActivity"] == ["AC", "A"], "unknown task")
    check(rows["live"]["presence"] == ["A", "A"], "physical presence")
    check(rows["message"]["contact"] == ["ABC", "AB"], "staying away with contact")
    check(rows["samePresence"]["presence"] == ["AC", "AC"], "equal rival")
    check(not runs["unknownDrive"]["alwaysChoice"], "possibly forced choice")

    # CaseTrace supplies the comparison. B is only an answer-change control.
    actual, flip = case_runs.run(dict(factors=factors, observed=k) for k in ("A", "B"))
    check(actual["interaction"] == flip["interaction"], "answer changed interaction trace")
    for branch, key in (("after", "coded"), ("ifAvailable", "video")):
        check(actual["interaction"][branch] == runs[key], "forward trace and CaseTrace differ")
    fits = [next(r["fit"] for r in row["interactionScores"]["actualAccess"]
                 if r["priority"] == "presence") for row in (actual, flip)]
    check(fits == ["single", "contrary"], "answer control did not change fit")
    return dict(source=factors["source"], problem="pages/problems.psv#L24", input=original,
                forecasts=runs, presenceFit=dict(actual=fits[0], flipped=fits[1]))


def bind_offer(context, menu):
    """Use the offer evidence for each action, independent of display order."""
    origin = {"G": "observed", "K": {"explicit": "observed", "request": "assumed"}[menu]}
    options = [dict(o, basis=origin[o["key"]]) for o in context["options"]]
    return dict(context, options=options)


def donation_origin():
    # Recover the offer wording from the original menu codes, without reading scores.
    menus = {"PFG-" + k: c["menu"] for _, k, c in donation_cases()}
    inputs = load(PILOT, "contexts")
    forecasts = load(PILOT, "forecasts")
    programs = load("properties-v1", "programs", "program")
    check(set(menus) == {k for k in inputs if k.startswith("PFG-")}, "donation cases")
    counts, revised = Counter(), []
    changes = order_changes = revised_order_changes = 0
    for k, menu in menus.items():
        ctx, saved = inputs[k]["context"], forecasts[k]
        check(digest(ctx) == inputs[k]["digest"] == saved["contextDigest"], k + " context")
        check(digest(saved["forecasts"]) == saved["forecastDigest"], k + " forecast")
        give, keep = ctx["options"]
        check((give["key"], keep["key"]) == ("G", "K"), k + " meanings")
        clue = programs[k]["library"]["views"]["evidence"]["basis"]
        check(keep["basis"] == ("assumed" if clue == "assumed" else "observed"), k + " projection")
        counts[menu, keep["basis"]] += 1
        # Move the order control upstream of the adapter. Restore display order
        # before comparing every context field, including provenance.
        check(build_observed_context(k, programs[k]) == ctx, k + " archived adapter")
        reverse = build_observed_context(k, control(programs[k], "reverse"))
        reverse["options"].reverse()
        order_changes += ctx != reverse
        bound = bind_offer(ctx, menu)
        revised_order_changes += bind_offer(reverse, menu) != bound
        changes += ctx != bound
        revised.append(bound)

    def read(name):
        return json.loads((STUDIES / PILOT / (name + ".json")).read_text())

    header = dict(hierarchy=read("hierarchy"), policies=read("policies"))
    lines = [compact(header)] + [compact(dict(context=c)) for c in revised]
    updated = run_lean(["--short"], lines)
    for k, results in zip(menus, updated, strict=True):
        check(results == forecasts[k]["forecasts"], k + " relabeling changed forecast")
    check(revised_order_changes == 0, "order-dependent binding")
    return dict(cases=len(menus), counts={f"{m}/{b}": n for (m, b), n in sorted(counts.items())},
                changedByReordering=order_changes, changedAfterBinding=revised_order_changes,
                changedLabels=changes, identicalForecasts=sum(map(len, updated)),
                example=forecasts["PFG-15830"]["forecasts"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="Check the cited offers in persuasionforgood.zip")
    args = parser.parse_args()
    subprocess.run([LAKE, "build", "DecisionPrinciples.V1", "DecisionPrinciples.V1.LayeredContext"],
                   cwd=LIB, stdout=sys.stderr, check=True)
    subprocess.run([LAKE, "env", "lean", str(HERE / "Composition.lean")],
                   cwd=LIB, stdout=sys.stderr, check=True)
    result = dict(visit=visit(), donations=donation_origin())
    if args.archive:
        result["offersChecked"] = check_offers(args.archive)
    print(json.dumps(result, indent=2))
