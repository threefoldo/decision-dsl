"""Compile fact-only programs, run the study stages, seal the predictions and score separately."""
from inputs import HERE, V1, menus, engine, check
import experiment
import followup
import scope
import focus
import sweep
import bridge
import bounded
import archive

STAGES = ("translation", "events", "scope", "inquiries", "routes", "final")
ROUNDS = (
    experiment.POLICIES,
    followup.POLICIES,
    scope.POLICIES,
    focus.POLICIES,
    bridge.POLICIES,
    bounded.POLICIES,
)
FIXED = tuple(n for group in ROUNDS for n in group)
TRIAL = "bounded"
CONTROL = "reverse"
digest = engine.digest


def inputs():
    items, payloads = menus()
    revisions = followup.inputs(payloads)
    additions = scope.additions()
    inquiries = focus.inquiries()
    expanded = bridge.versions(payloads)
    dataset = {
        k: dict(
            early=p,
            revisions=revisions[k],
            additions=additions[k],
            method=inquiries.get(k),
            expanded=expanded[k],
        )
        for k, p in payloads.items()
    }
    return items, dataset


def validate_projection(program, a, b, c, d, f):
    """Ensure that the page's input program has exactly the facts used by all stages."""
    extra = program["additions"]
    offer = b["details"]["invitation"]
    check(
        a["program"] == digest(program["early"])
        and {k: v for k, v in b["details"].items() if k not in followup.FROM_FIRST} == program["revisions"]
        and c["details"]["contrast"] == extra["contrast"]
        and f["models"] == program["expanded"],
        a["case"] + " program diverged",
    )
    if offer:
        for field in ("inquiry", "exchange"):
            check(c["details"]["appeal"][field] == extra[field], a["case"] + " " + field)
        check(d["details"]["offer"]["inquiry"] == program["method"], a["case"] + " method")
    else:
        check(
            c["details"]["appeal"] is None
            and d["details"]["offer"] is None
            and program["method"] is None
            and extra["inquiry"] is None
            and extra["exchange"] is None,
            a["case"] + " unrelated conversation input",
        )


def forward(dataset, create=False, directory=HERE):
    save = lambda file, content: archive.record(file, content, create, directory)
    save("programs.jsonl.gz", archive.lines(dict(case=k, program=p) for k, p in dataset.items()))
    payloads = {k: p["early"] for k, p in dataset.items()}
    first = experiment.predictions(payloads)
    second = followup.forward(payloads, first)
    third = scope.forward(first, second)
    fourth = focus.forward(second, third)
    early_names, initial = sweep.forward(first, second, third, fourth)
    fifth = bridge.forward(payloads, fourth)
    names, sensitivity = sweep.forward(first, second, third, fourth, fifth)
    last = bounded.forward(payloads, third, fourth, fifth, sensitivity)
    catalogue = dict(stages=dict(zip(STAGES, ROUNDS, strict=True)), prior=early_names, priority=names)
    save("policies.json", experiment.compact(catalogue) + "\n")
    forecasts = {}
    for k, p in dataset.items():
        stages = [step[k] for step in (first, second, third, fourth, fifth, last)]
        validate_projection(p, *stages[:5])
        check(
            all(stage["case"] == k for stage in stages + [initial[k], sensitivity[k]]), k + " key alignment"
        )
        forecasts[k] = dict(
            case=k,
            program=digest(p),
            **dict(zip(STAGES, stages, strict=True)),
            initial=initial[k],
            priority=sensitivity[k],
        )
    save("forecasts.jsonl.gz", archive.lines(forecasts.values()))
    return catalogue, forecasts


def trials(r):
    return [t for stage in STAGES for t in r[stage]["attempts"]]


def scoring_program(p, catalogue, r):
    check(digest(p) == r["program"], "different input at scoring time")
    scoring = sweep.scoring([p["early"]] + [r[n] for n in STAGES[:-1]], catalogue["priority"], r["priority"])
    scoring["run"]["attempts"].extend(r["final"]["attempts"])

    def trial(name, v):
        return dict(name=name, result=dict(kept=v))

    scoring["run"]["attempts"].extend(
        trial("early." + n, v) for n, v in zip(catalogue["prior"], r["initial"]["promoted"], strict=True)
    )
    scoring["run"]["attempts"].extend(
        trial("earlyPair." + "+".join(pair), v) for pair, v in r["initial"]["pairs"]
    )
    names = [t["name"] for t in scoring["run"]["attempts"]]
    check(len(set(names)) == len(names) and set(FIXED) <= set(names), r["case"] + " policy join")
    return scoring


def score(items, dataset, catalogue, forecasts):
    # No comparison file has been read by the forward stages.
    actual = list(experiment.jsonlines(V1 / "comparisons.jsonl"))
    old = {r["case"]: r for r in actual}
    check(
        len(old) == len(actual) and items.keys() == old.keys() == forecasts.keys(),
        "different study population",
    )
    inputs = {k: scoring_program(dataset[k], catalogue, r) for k, r in forecasts.items()}
    labels = {k: r["score"]["observed"] for k, r in old.items() if r["score"]}
    chat = {k: r["chat"]["observed"] for k, r in old.items() if r["chat"]}
    scores = experiment.score(inputs, labels)
    positions = experiment.score(inputs, chat)
    out = {}
    for k, row in old.items():
        for field in ("study", "menu", "dataset", "page", "actions"):
            check(items[k][field] == row[field], k + " changed " + field)
        check(row["source"] == items[k]["factors"]["source"], k + " source changed")
        for original, assessment in ((row["score"], scores.get(k)), (row["chat"], positions.get(k))):
            if original:
                check(
                    assessment["original"] == original["fit"]
                    and assessment["withhold"] == original["candidateFit"],
                    k + " changed reference assessment",
                )
            else:
                check(assessment is None, k + " unexpected score")
        out[k] = dict(
            case=k,
            forecast=digest(forecasts[k]),
            observed=labels.get(k),
            primary=scores.get(k),
            position=chat.get(k),
            chat=positions.get(k),
        )
    return out
