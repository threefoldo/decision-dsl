"""Execute the public Lean API and compare observable results on controlled inputs."""
from collections import Counter
from hashlib import sha256
import json

from coding import HERE, ORIGINAL, EVENTS, check, ev, observation, options, payload, rows
from select_pilot import digest

BATCH = 96
REPLAY_FIELDS = ("materialized", "steps", "rulesFired", "coverage")


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"))


def signature(x):
    return sha256(canonical(x).encode()).hexdigest()


def freeze_check():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        expected, name = line.split()
        check(sha256((HERE / name).read_bytes()).hexdigest() == expected, "Study input drift " + name)
    limits = json.loads((HERE / "frozen.json").read_text())
    rules = json.loads(ev.lean_run("--rules"))
    kb = ev.load_kb()
    check(len(rules) == 18 and len(kb) == 22, "Unexpected library size")
    check(signature(rules) == limits.pop("rules"), "Revised rules need a separate study")
    check(signature(kb) == limits.pop("knowledge"), "Revised knowledge needs a separate study")
    for name, expected in limits.items():
        check(sha256((ORIGINAL / name).read_bytes()).hexdigest() == expected, "Archive drift " + name)
    registry = rows(HERE / "knowledge.psv")
    check(len(registry) == len(kb), "Knowledge registry size")
    for row, fact in zip(registry, kb, strict=True):
        key = [row[k] for k in ("source", "predicate", "subject", "object", "phase")]
        check(
            key == [fact["source"], fact["atom"]["pred"], *fact["atom"]["args"], fact["phase"]]
            and all(row[k].strip() for k in ("basis", "scope", "limit")),
            "Missing knowledge provenance for " + str(key),
        )
    return ev.verify_library(kb)


def batch(requests, interpret=False):
    if not requests:
        return []
    data = "".join(json.dumps(r, separators=(",", ":")) + "\n" for r in requests)
    mode = "--interpret-batch" if interpret else "--batch"
    out = list(map(json.loads, ev.lean_run(mode, data).splitlines()))
    check(len(out) == len(requests), mode + " returned the wrong batch size")
    return out


def checked(requests, interpret=False):
    results = []
    for r, env in zip(requests, batch(requests, interpret), strict=True):
        key = r["story"]["id"]
        check(env.get("ok"), key + ": " + env.get("error", "unknown error"))
        check(env["result"]["id"] == key, "Misaligned response for " + key)
        results.append(env["result"])
    return results


def request(story, kb, hs=None):
    return dict(
        story=payload(story) | {"bridges": [] if hs is None else hs}, worldKB=kb, useBridges=hs is not None
    )


def replay_candidates(stories, results, kb):
    requests = []
    candidates = []
    for s, response in zip(stories, results, strict=True):
        check(response["interpretations"], s["id"] + " no interpretation")
        for i in response["interpretations"]:
            requests.append(request(s, kb, i["assumptions"]))
            candidates.append(i)
    for i, replay in zip(candidates, checked(requests), strict=True):
        for key in REPLAY_FIELDS:
            check(i[key] == replay[key], f"{replay['id']} changed {key} on hypothesis replay")
    return len(candidates)


def changed(s, rival, bare=False):
    ds = []
    for d in s["dots"]:
        if d["atom"]["pred"] == "actual_action":
            d = dict(d, atom=dict(pred="actual_action", args=[d["atom"]["args"][0], rival]))
        elif d["atom"]["pred"] == "changed_mind":
            continue  # a revision pointing at the old answer would contradict the new one
        elif bare and d["atom"]["pred"] not in ("actor", "option"):
            continue
        ds.append(d)
    ctx = s.get("context") or []
    if bare:
        ctx = [d for d in ctx if d["atom"]["pred"] == "option"]
    return dict(s, dots=ds, context=ctx, inventory=None, targets=["actual_action"], bridges=[])


def action_status(coverage):
    return next(
        (e["status"] for e in coverage["events"] if e["event"]["atom"]["pred"] == "actual_action"),
        "unscored",
    )


def event_signature(cov):
    return sorted(
        (
            canonical(e["event"]["atom"]),
            e["status"],
            sorted(e["rules"]),
            sorted(map(canonical, e["premises"])),
            sorted(e["unanswered"]),
        )
        for e in cov["events"]
    )


def forward(result):
    c = result["coverage"]
    return (ev.before_sigs(result), sorted(c["unopposedOptions"]), sorted(c["substituteOptions"]))


def forward_controls(stories, kb):
    variants, erased = [], []
    noise = kb + ev.adversarial_kb_noise()
    for s in stories:
        observed = observation(s)
        variants.append(request(s, kb))
        for cutoff in (["before", "decision"], ["before"]):
            variants.append(
                request(dict(s, dots=[d for d in s["dots"] if d["phase"] in cutoff], inventory=None), kb)
            )
        variants.append(request(s, noise))
        variants.append(request(dict(s, dots=s["dots"][::-1], context=(s.get("context") or [])[::-1]), kb))
        if observed is not None:
            (other,) = [o for o in options(s) if o != observed]
            variants.append(request(changed(s, other), kb))
            erased.extend(request(changed(s, answer, bare=True), kb) for answer in [observed, other])
        if s["bridges"]:
            variants.append(request(s, kb, s["bridges"]))
    runs = iter(checked(variants))
    bases, checks = [], Counter()
    for s in stories:
        key = s["id"]
        base, no_after, prior, irrelevant, reverse = [next(runs) for _ in range(5)]
        bases.append(base)
        check(base["coverage"]["hypothesisCount"] == 0, key + " silent assumption")
        check(forward(base) == forward(no_after) == forward(prior), key + " phase leak")
        check(ev.all_sigs(base) == ev.all_sigs(irrelevant), key + " unrelated knowledge changed graph")
        check(
            ev.all_sigs(base) == ev.all_sigs(reverse)
            and event_signature(base["coverage"]) == event_signature(reverse["coverage"]),
            key + " order dependence",
        )
        checks["phase_order_noise"] += 1
        if observation(s) is not None:
            check(forward(base) == forward(next(runs)), key + " recorded answer changed forward graph")
            checks["rival"] += 1
        if s["bridges"]:
            hand = next(runs)
            check(hand["coverage"]["hypothesisCount"] == len(s["bridges"]), key + " manual replay")
            checks["supplied_replays"] += 1
    check(next(runs, None) is None, "Excess control responses")
    checked_erased = checked(erased, True)
    for resp in checked_erased:
        for i in resp["interpretations"]:
            c = i["coverage"]
            check(not c["connected"] and not c["complete"], resp["id"] + " empty situation credited")
        checks["erased_including_rival"] += 1
    # Erasure generates new conjectures. Check their entire replay, too.
    if erased:
        checks["erased_replays"] += replay_candidates([r["story"] for r in erased], checked_erased, kb)
    return bases, checks


def single_removals(s, result, kb):
    """Ablate nonstructural source premises one at a time, holding the menu fixed."""
    remove = []
    for d in s["dots"]:
        a = d["atom"]
        if d["phase"] != "before" or a["pred"] in ("actor", "option", "initial_plan"):
            continue
        if a["pred"] == "occasion" and any(
            t["atom"]["pred"] == "instance_of" and t["atom"]["args"][0] == a["args"][0]
            for t in s["dots"] + (s.get("context") or [])
        ):
            continue  # deleting a declaration alone would leave a broken reference
        remove.append(d)
    variants = [dict(s, dots=[t for t in s["dots"] if t != d]) for d in remove]
    runs = checked([request(x, kb) for x in variants], True)
    replay_count = replay_candidates(variants, runs, kb)
    before = result["interpretations"][0]["coverage"]
    effects = []
    for d, r in zip(remove, runs, strict=True):
        after = r["interpretations"][0]["coverage"]
        lost = [tag for tag in before["connected"] if tag not in after["connected"]]
        gained = [tag for tag in after["connected"] if tag not in before["connected"]]
        if lost or gained:
            effects.append(dict(removed=d["atom"], lost=lost, gained=gained))
    return effects, len(variants), replay_count


def account_reports(cases, groups, expected, kb):
    """Send an independent ordered roster to Lean. Check all replayed episode summaries."""
    check([s["id"] for s in cases] == list(groups), "Group roster changed")
    by_group = {}
    for s in cases:
        key = groups[s["id"]]
        req = by_group.setdefault(key, dict(id=key, worldKB=kb, expected=[], episodes=[]))
        req["episodes"].append(payload(s))
        req["expected"].append(dict(id=s["id"], events=s["inventory"]))
    requests = list(by_group.values())
    raw = ev.lean_run("--account-batch", "".join(canonical(r) + "\n" for r in requests))
    out = []
    for req, env in zip(requests, map(json.loads, raw.splitlines()), strict=True):
        check(env["ok"], env.get("error", req["id"]))
        report = env["result"]
        check(report["id"] == req["id"], "Wrong account")
        for s, e in zip(req["episodes"], report["episodes"], strict=True):
            check(
                s["id"] == e["id"] and signature(e) == expected[e["id"]],
                s["id"] + " account differs from episode replay",
            )
        out.append(report)
    return out


def source_support(cases, texts=None):
    """Check the source range of each earlier fact on every credited pilot path."""
    seen = set()
    for row in rows(HERE / "support.psv"):
        key, code = row["episode"], row["fact"]
        batch = "pilot" if key in cases["pilot"] else "stress"
        check(key in cases[batch], key + " outside the sample")
        locator = f"{batch}/stories/{key}/storyFact/{code}"
        check(locator not in seen and row["basis"] and row["scope"], key + " duplicate or incomplete range")
        seen.add(locator)
        start, end = int(row["start"]), int(row["end"])
        check(0 <= start < end and len(row["sha256"]) == 64, key + " invalid support range")
        if texts is not None:
            raw = texts[key.split(".")[0]]
            check(
                end <= len(raw) and digest(raw[start:end]) == row["sha256"], key + " support range changed"
            )
    return seen


def supporting_sources(interpretations):
    structural = {"actor", "option", "avoids", *EVENTS.values()}
    return {
        n["source"]
        for i in interpretations
        for e in i["coverage"]["events"]
        if e["status"] in ("conditional", "supported")
        for n in e["premises"]
        if n["kind"] == "storyFact" and n["atom"]["pred"] not in structural
    }
