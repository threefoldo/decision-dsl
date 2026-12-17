#!/usr/bin/env python3
"""Read a source episode, then inspect the answer-free program and every Lean interpretation."""
import argparse
import json
from pathlib import Path

from checks import action_status, canonical, checked, freeze_check, replay_candidates, request, signature
from coding import HERE, check, ev, index, payload, pilot, reviewed, rows
from sources import reviewed_source, scale_source

CASES = HERE / "CASES.md"
SCRIPT = "python3 lib/decision-principles/studies/narrative-graph-v2-1/show.py"


def fmt(atom):
    return atom["pred"] + "(" + ", ".join(atom["args"]) + ")"


def join(xs):
    return ", ".join(xs) or "none"


def atoms(xs):
    return join("`" + fmt(x["atom"]) + "`" for x in xs)


def problems():
    sources = {}
    for folder in (HERE, HERE / "stress"):
        location = "" if folder == HERE else "stress/"
        for line, row in enumerate(rows(folder / "stories.psv"), 2):
            key = row["episode"]
            sources[key] = dict(row, link=location + "stories.psv#L" + str(line))
    for row in rows(HERE / "support.psv"):
        sources[row["episode"]].setdefault("supportingPassages", []).append(row)
    return sources


def detailed_batch(cases, sources, kb):
    """Return the exact forward program, observed program, and replayed Lean reports."""
    priors = [
        dict(
            s, dots=[x for x in s["dots"] if x["phase"] == "before"], inventory=None, targets=[], bridges=[]
        )
        for s in cases
    ]
    forward = checked([request(s, kb) for s in priors])
    baseline = checked([request(s, kb) for s in cases])
    results = checked([request(s, kb) for s in cases], True)
    replay_candidates(cases, results, kb)
    for s, p, f, b, r in zip(cases, priors, forward, baseline, results, strict=True):
        yield dict(
            source=sources[s["id"]],
            forwardProgram=payload(p),
            forward=f,
            story=payload(s),
            noAddedHypotheses=b,
            result=r,
            exactReplays=len(r["interpretations"]),
        )


def episode_sheets():
    kb = ev.load_kb()
    sources = problems()
    ledger = index([json.loads(line) for line in (HERE / "ledger.jsonl").read_text().splitlines()], "id")
    for stress in (False, True):
        for data in detailed_batch(pilot(stress=stress), sources, kb):
            key = data["story"]["id"]
            check(
                signature(data["result"]["interpretations"]) == ledger[key]["graph_sha256"],
                key + " ledger drift",
            )
            yield data


def show_step(step):
    return (
        " + ".join(map(fmt, step["premises"]))
        + " → "
        + fmt(step["conclusion"])
        + " ["
        + step["ruleId"]
        + "]"
    )


def print_episode(data):
    s = data["story"]
    print("#", s["id"])
    print("Problem statement")
    print(json.dumps(data["source"], ensure_ascii=False, indent=2))
    print("Forward program before the recorded choice")
    print(canonical(data["forwardProgram"]))
    print("Forward conclusions")
    for step in data["forward"]["steps"]:
        print(" ", show_step(step))
    c = data["forward"]["coverage"]
    print("Unopposed options", join(c["unopposedOptions"]))
    print("Feasible substitutes", join(c["substituteOptions"]))
    print("Observed story, including the decision and later events")
    print(canonical(s))
    print("Connected before adding hypotheses", join(data["noAddedHypotheses"]["coverage"]["connected"]))
    for i, account in enumerate(data["result"]["interpretations"], 1):
        print("\nInterpretation", i, account["label"])
        print("Hypotheses", atoms(account["assumptions"]))
        for step in account["steps"]:
            print(" ", show_step(step))
        cov = account["coverage"]
        for event in cov["events"]:
            print(fmt(event["event"]["atom"]), event["status"], event["link"])
            print("  Supporting roots", join(fmt(a) for a in event["roots"]))
            print("  Opposition", join(event["opposing"]), "  Unanswered", join(event["unanswered"]))
            for premise in event["premises"]:
                print(" ", premise["kind"], fmt(premise["atom"]), premise["source"])
        print("Unused source facts", atoms(cov["unusedFacts"]))
        print("Unused context and hypotheses", atoms(cov["unusedAssumptions"]))
        print("All recorded events connected", cov["complete"])
    print("Exact candidate replays", data["exactReplays"])


def catalog():
    data = pilot() + pilot(stress=True) + list(reviewed().values())
    sources = problems()
    sources.update({c["id"]: reviewed_source(c) for c in data if c["batch"] == "source-review"})
    return index(data, "id"), sources


def inspect_case(key, machine=False, readings=False):
    programs, sources = catalog()
    if key not in programs:
        import scale2000

        scale = index(scale2000.build_2000_cases(), "id")
        if key not in scale:
            raise SystemExit("Unknown episode ID " + key)
        s = scale[key]
        source = scale_source(s)
    else:
        s, source = programs[key], sources[key]
    (data,) = detailed_batch([s], {key: source}, ev.load_kb())
    if readings:
        if s["batch"] != "pilot":
            raise SystemExit("The model comparison covers only the primary pilot.")
        report = json.loads((HERE / "reading_checks.json").read_text())
        data["readingChecks"] = {
            kind: {m: row["episodes"][key] for m, row in group.items()} for kind, group in report.items()
        }
    if machine:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print_episode(data)
        if readings:
            print("Translation differences from the source inventory")
            print(json.dumps(data["readingChecks"], indent=2))


def render():
    """Self-contained audit sheets. Source prose stays outside the Lean input."""
    out = [
        "# NarrativeGraph development cases",
        "",
        "Each section covers one actor and decision window. Source links point to the paraphrase and menu. "
        "The [original queue](queue.psv) and [stress queue](stress/queue.psv) identify the originals by digest. "
        "Open the [event ranges](events.psv) or [stress ranges](stress/events.psv) to check an occurrence. "
        "`Conditional` includes the use of a proposed menu. `Generic` means a conjecture with no evidence credit.",
        "",
        "From the repository root run `" + SCRIPT + " H100011.1` with any ID below. "
        "Add `--json` for all inputs, steps, candidates and replay checks. The [study](README.md) defines the measures.",
        "",
    ]
    last_batch = None
    for data in episode_sheets():
        s, p, r, row = data["story"], data["forward"], data["result"], data["source"]
        key = s["id"]
        if last_batch != s["batch"]:
            last_batch = s["batch"]
            out.extend(["## " + ("Stress sample" if last_batch == "stress" else "Primary pilot"), ""])
        proposed = row["proposed"]
        menu_note = (
            "Both alternatives appear in the account."
            if proposed == "-"
            else f"{proposed} is a proposed contrast."
        )
        title = row["window"].rstrip(".")
        out.extend(
            [
                f"### {key}",
                "",
                f"[{s['dataset']} source]({row['link']}) · {row['actor']} · {title}",
                "",
                f"**Problem statement**  \n{row['situation']} {row['decision']}",
                "",
                f"**What accounts for this behavior?**  \nA — {row['A']}  \nB — {row['B']}  \n{menu_note}",
                "",
                "**Later**  \n"
                + ("No later result in this window." if row["after"] == "-" else row["after"]),
                "",
                "**Before the decision**  \n" + atoms([d for d in s["dots"] if d["phase"] == "before"]),
                "",
                "**Context**  \n" + atoms(s["context"]),
                "",
                "**Forward check**  \nUnopposed options "
                + join(p["coverage"]["unopposedOptions"])
                + ". Feasible substitutes "
                + join(p["coverage"]["substituteOptions"])
                + ".",
                "",
                "**Recorded events**  \n" + atoms([d for d in s["dots"] if d["phase"] != "before"]),
                "",
            ]
        )
        for number, i in enumerate(r["interpretations"], 1):
            c = i["coverage"]
            out.extend(
                [
                    f"**Interpretation {number}** · {action_status(c)} · "
                    + ("all events linked" if c["complete"] else "open events"),
                    "",
                    "Hypotheses · " + atoms(i["assumptions"]),
                    "",
                ]
            )
            if i["steps"]:
                out.extend(["```text", *map(show_step, i["steps"]), "```", ""])
            for event in c["events"]:
                out.append(
                    "- `"
                    + fmt(event["event"]["atom"])
                    + "` · "
                    + event["status"]
                    + " · "
                    + event["link"]
                    + " · roots "
                    + join(fmt(x) for x in event["roots"])
                    + " · unanswered opposition "
                    + join(event["unanswered"])
                )
            out.extend(
                [
                    "",
                    "Unused source facts beyond actor and menu · "
                    + atoms(
                        [
                            d
                            for d in c["unusedFacts"]
                            if d["atom"]["pred"] not in ("actor", "option", "avoids")
                        ]
                    ),
                    "",
                    "Candidate replay matched the graph, steps and coverage.",
                    "",
                ]
            )
    out.extend(
        [
            "## Screened accounts without a modeled choice",
            "",
            "| Source | Problem statement | Reason |",
            "|---|---|---|",
        ]
    )
    for r in rows(HERE / "unscored.psv"):
        out.append(f"| {r['key']} | {r['problem']} | {r['scope']} |")
    return "\n".join(out).replace("  \n", "<br>\n") + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("episode", nargs="?")
    parser.add_argument("--json", action="store_true")
    parser.add_argument(
        "--readings", action="store_true", help="Show translation differences for a primary episode"
    )
    parser.add_argument(
        "--episodes",
        action="store_true",
        help="Emit verified pilot episodes as JSON lines for the page builder",
    )
    parser.add_argument("--new-pages", type=Path, help="Render to an absent file")
    args = parser.parse_args()
    freeze_check()
    if args.readings and not args.episode:
        parser.error("--readings needs a primary episode ID")
    if args.episode:
        inspect_case(args.episode, args.json, args.readings)
    elif args.episodes:
        for data in episode_sheets():
            print(canonical(data))
    elif args.new_pages:
        with args.new_pages.open("x") as f:
            f.write(render())
    else:
        check(CASES.read_text() == render(), "Case sheets changed")
        print("Matched all pilot and stress sheets")
