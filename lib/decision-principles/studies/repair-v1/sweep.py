"""Enumerate all present named reasons, ties of two names, and the combined set."""
import experiment
import followup
import scope
import focus
import bridge
from inputs import check

FIXED = experiment.POLICIES + followup.POLICIES + scope.POLICIES + focus.POLICIES
REFERENCE = "opportunity"


def attempts(*stages):
    trials = [trial for stage in stages for trial in stage["attempts"]]
    check(len(stages) in (4, 5), "unexpected stage count")
    names = FIXED + (bridge.POLICIES if len(stages) == 5 else ())
    check(tuple(t["name"] for t in trials) == names and len(set(names)) == len(names), "strategy order")
    return trials


def named_reasons(trials, event):
    # These are directions actually emitted by Lean. Do not add hypothetical
    # effects from Gaps.enumerate, oppositeEvent or reversal control votes.
    prior = {}
    for trial in trials:
        if trial["name"] == "reverse":
            continue
        for name, key in scope.directions(trial):
            name = "event." + event if name == "event" else name
            prior[name, key] = None
    return [list(v) for v in prior]


def pool(stages):
    rows = {}
    vocabulary = set()
    for k in stages[0]:
        trials = attempts(*(step[k] for step in stages))
        event = stages[1][k]["details"]["revision"]["event"]
        prior = named_reasons(trials, event)
        vocabulary.update(name for name, _ in prior)
        (recovery,) = [t for t in trials if t["name"] == REFERENCE]
        rows[k] = dict(
            keys=stages[1][k]["details"]["keys"], reasons=prior, fallback=recovery["result"]["kept"]
        )
    return rows, sorted(vocabulary)


def variants(p):
    yield "actual", p
    yield "unordered", dict(p, reasons=p["reasons"][::-1])
    yield "empty", dict(p, reasons=[], fallback=p["keys"])
    yield "reverse", dict(p, keys=p["keys"][::-1], fallback=p["fallback"][::-1])
    swap = dict(zip(p["keys"], p["keys"][::-1]))
    yield "rename", dict(
        p,
        keys=p["keys"][::-1],
        reasons=[[n, swap[k]] for n, k in p["reasons"]],
        fallback=[swap[k] for k in p["fallback"]],
    )


def forward(*stages):
    rows, names = pool(stages)
    queries = {(k, variant): dict(u, names=names) for k, p in rows.items() for variant, u in variants(p)}
    result = dict(zip(queries, experiment.run(queries.values(), "forward", "Sweep.lean"), strict=True))
    forecasts = {}
    for k, p in rows.items():
        r = result[k, "actual"]
        n = len(r["alone"])
        check(len(r["pairs"]) == n * (n - 1) // 2 and len(r["promoted"]) == len(names), k + " sweep sizes")
        check(
            all(name in names and r["promoted"][names.index(name)] == kept for name, kept in r["alone"]),
            k + " sole leader",
        )
        swap = dict(zip(p["keys"], p["keys"][::-1]))
        for control in ("unordered", "empty", "reverse", "rename"):
            row = result[k, control]

            def target(v):
                if control == "empty":
                    return p["keys"]
                if control == "reverse":
                    return v[::-1]
                return [swap[x] for x in v] if control == "rename" else v

            check(
                [target(v) for v in r["promoted"]] == row["promoted"] and target(r["all"]) == row["all"],
                k + " sweep " + control,
            )
            if control == "empty":
                check(not row["possible"] and not row["pairs"], k + " no reasons")
            else:
                check(
                    target(r["possible"]) == row["possible"]
                    and {tuple(sorted(pair)): target(v) for pair, v in r["pairs"]}
                    == {tuple(sorted(pair)): v for pair, v in row["pairs"]},
                    k + " pair " + control,
                )
        forecasts[k] = dict(case=k, **r)
    return names, forecasts


def scoring(rows, names, priority):
    """Transport the actual survivor sets to the separate scoring command."""
    check(len(names) == len(priority["promoted"]), "priority names")

    def trial(n, v):
        return dict(name=n, result=dict(kept=v))

    extra = [trial("prefer." + n, v) for n, v in zip(names, priority["promoted"], strict=True)]
    extra += [trial("pair." + "+".join(pair), v) for pair, v in priority["pairs"]]
    extra.append(trial("union", priority["all"]))
    return dict(program=rows[0], run=dict(attempts=attempts(*rows[1:]) + extra))
