"""Separate, unscored diagnostic. Include reasons first reported with a choice only here."""
from collections import defaultdict
import csv

import experiment
from inputs import programs, read, donations, check
from pfg_trace import lean


def disclosure(payloads, first):
    # Only call after freezing earlier results and comparing records.
    # Extract only typed reason codes from the disclosure. The position
    # and the amount are not fields in the reconstructed program.
    replies = programs.rows("persuasion-reconstruction", "disclosure", "root")
    prior, notes = defaultdict(list), defaultdict(list)
    for directory, name, groups in (
        ("persuasion-reconstruction", "prior", prior),
        ("persuasion-principles", "observations", notes),
    ):
        with (programs.STUDIES / directory / (name + ".psv")).open() as stream:
            for r in csv.DictReader(stream, delimiter="|"):
                groups[r["root"]].append(r)
    archive = programs.load("persuasion-principles", "results")
    requests, rows = {}, {}
    for _, k, case in programs.donation_cases():
        key = "PFG-" + k
        r = replies.get(k)
        stop = case["stop"]
        check((r is None) == (stop == "-"), key + " disclosure")
        item = {n: r[n] for n in ("facts", "detail")} if r else None
        items = donations.evidence(case, prior[k], item)
        obs = sorted([dict(n, at=n["turn"] == stop) for n in notes[k]], key=lambda x: int(x["turn"]))
        check(
            all(
                n["turn"] == stop if n["at"] else int(n["turn"]) <= int(case["through"]) for n in items + obs
            ),
            key + " timing",
        )
        story = dict(items=items, request=dict(situation=dict(menu=donations.MENU)))
        pre = donations.request(story, obs, earlier=True)
        post = donations.request(story, obs, earlier=False)
        check(all(payloads[key]["supplement"][n] == v for n, v in pre.items()), key + " forecast changed")
        requests[key] = post
        rows[key] = dict(
            case=key,
            turn=stop,
            facts=[f for x in items if x["at"] for f in x["facts"]],
            signals=[x["signal"] for x in obs if x["at"]],
            before=archive[k]["early"]["combined"],
            changed=pre != post,
        )
    for (k, p), trace in zip(requests.items(), lean(requests.values()), strict=True):
        check(
            all(
                trace[n] == archive[k[4:]]["full"][n]
                for n in ("baseline", "additional", "combined", "signals", "tests")
            ),
            k + " disclosure reconstruction",
        )
        rows[k].update(after=trace["combined"], program=experiment.digest(p), run=experiment.digest(trace))
    late = {"atGoal": "goal", "atFear": "fear", "atAvoid": "avoid"}
    requests = {}
    for k, r in read("accounts").items():
        if r["basis"] not in late:
            continue
        p = payloads[k]
        check(p["supplement"]["basis"] == "none" and not first[k]["paths"], k + " disclosure leak")
        alt = dict(
            p,
            supplement=dict(p["supplement"], basis=late[r["basis"]], features=[r["featureA"], r["featureB"]]),
        )
        requests[k] = experiment.arguments(alt, first[k]["traces"])
    for k, trace in zip(requests, experiment.run(requests.values(), "forward"), strict=True):
        rows[k] = dict(case=k, disclosure=trace["paths"])
    return rows
