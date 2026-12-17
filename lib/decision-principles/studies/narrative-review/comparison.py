"""Replay the predeclared one-sentence comparison without a model or network."""
from collections import Counter
import json

from cohort import HERE, audit, check, digest
import probe

METRICS = ("valid", "pair", "completion", "event", "purpose", "full")


def expected(sample, cases, factors, answers):
    """Use mention order, independently of the A/B keys assigned for Lean."""
    out = {k: [*c["expected"][:3], [c["expected"][3]]] for k, c in probe.CONTROLS.items()}
    for k in sample:
        if k not in cases:
            out[k] = [0, 0, 0, [0]]
            continue
        positions = [int(cases[k][f]) for f in ("first", "second")]
        line = int(answers[k]["line"]) if k in answers else 0
        aims = audit.locations(factors[k]["purpose"], int(sample[k]["lines"]))
        out[k] = [*positions, line, aims or [0]]
    return out


def validate(log, sample, texts):
    """Re-parse every raw response, require complete paired calls and compare token hashes."""
    keys = [*probe.CONTROLS, *sample]
    calls = [(r["key"], r["seed"], r["mode"]) for r in log]
    check(calls == list(probe.schedule(keys)), "Missing, duplicated or reordered translation")
    available = {k: c["lines"] for k, c in probe.CONTROLS.items()} | texts
    prefixes, bodies, prompts = {}, {}, {}
    for r in log:
        k, seed, mode = r["key"], r["seed"], r["mode"]
        n = int(sample[k]["lines"]) if k in sample else len(available[k])
        if k in available:
            packet = probe.packet(available[k], seed, mode)
            check(digest(packet["prompt"]) == r["promptHash"], k + " prompt")
        check(prompts.setdefault((k, mode), r["promptHash"]) == r["promptHash"], k + " changed prompt")
        prefix = (r["prefixTokens"], r["prefixHash"])
        body = (r["sourceTokens"], r["bodyHash"])
        check(prefixes.setdefault(mode, prefix) == prefix, k + " prefix")
        check(bodies.setdefault(k, body) == body, k + " different source tokens")
        check(r["tokensEvaluated"] == prefix[0] + body[0] + 6 and
              r["tokensEvaluated"] + probe.OPTIONS["num_predict"] <= probe.OPTIONS["num_ctx"],
              k + " context")
        # The server's generation count can include stop tokens absent from context.
        check(0 < len(r["outputTokens"]) <= r["generated"] <= probe.OPTIONS["num_predict"] and
              r["elapsed"] > 0, k + " generation")
        raw = r["response"]
        check(raw is not None and probe.safe(raw) and digest(raw) == r["outputHash"], k + " response")
        refs, status = probe.parse(raw, n, r["reason"])
        check(status == r["status"] and json.dumps(refs) == json.dumps(r["refs"]), k + " parse")
    check(len(set(prefixes.values())) == 2 and len(bodies) == len(keys), "Prompt treatment")
    return dict(prefixTokens={m: p[0] for m, p in prefixes.items()},
                maxInput=max(r["tokensEvaluated"] for r in log), bodies=len(bodies), calls=len(log))


def group(want):
    if not want[0]:
        return "excluded"
    return "shared" if want[0] == want[1] else "separate"


def measure(want, r):
    refs = r["refs"]
    compared = probe.matches(refs, want)
    # Distinguish invalid entries from explicit all-zero answers. Keep them
    # in the denominator and give them no match credit, even on exclusions.
    flags = []
    if refs is not None:
        have, need = bool(refs[0]), bool(want[0])
        if have != need:
            flags.append("extraPair" if have else "missedPair")
        if have and refs[0] == refs[1]:
            flags.append("sharedLine")
            if not compared["pair"]:
                flags.append("wrongSharedLine")
        if not compared["event"]:
            flags.append("extraCompletion" if refs[2] else "missedCompletion")
        elif not compared["completion"]:
            flags.append("wrongCompletionLine")
        if not compared["purpose"]:
            flags.append("wrongPurposeLine" if refs[3] and want[3] != [0] else
                         "extraPurpose" if refs[3] else "missedPurpose")
    return dict(status=r["status"], refs=refs, match=compared, flags=flags)


def counts(keys, comparisons, seed, mode):
    rows = [comparisons[k][str(seed)][mode] for k in keys]
    return dict(n=len(rows), status=dict(Counter(r["status"] for r in rows)),
                flags=dict(Counter(f for r in rows for f in r["flags"])),
                **{field: sum(r["match"][field] for r in rows) for field in METRICS})


def changes(keys, comparisons, seed):
    out = {}
    for field in METRICS:
        gain, loss = [], []
        for k in keys:
            old, new = [comparisons[k][str(seed)][m]["match"][field] for m in probe.MODES]
            if old != new:
                (gain if new else loss).append(k)
        out[field] = dict(gain=gain, loss=loss)
    return out


def criteria(groups, control_changes):
    def delta(group_name, field):
        pair = groups[group_name]
        return pair["repeat"][field] - pair["original"][field]
    return dict(improvedShared=delta("shared", "pair") > 0,
                preservedSeparate=delta("separate", "pair") >= 0,
                preservedExcluded=delta("excluded", "pair") >= 0,
                preservedFull=delta("all", "full") >= 0,
                preservedValidity=delta("all", "valid") >= 0,
                noNewControlFailures=not control_changes["full"]["loss"])


def compare(sample, cases, factors, answers, texts):
    for name in ("probe", "translations"):
        audit.hashes(HERE / (name + ".sha256"))
    probe.fixtures()
    model = json.loads((HERE / "model.json").read_text())
    check((model["name"], model["digest"], model["prompts"], model["options"], model["seeds"]) ==
          (probe.MODEL, probe.SHA, probe.PROMPTS, probe.OPTIONS, list(probe.SEEDS)), "Model configuration")
    log = [json.loads(line) for line in (HERE / "translations.jsonl").read_text().splitlines()]
    diagnostics = validate(log, sample, texts)
    ref = expected(sample, cases, factors, answers)
    by_key = {k: {"expected": v, "group": group(v)} for k, v in ref.items()}
    for r in log:
        k = r["key"]
        by_key[k].setdefault(str(r["seed"]), {})[r["mode"]] = measure(ref[k], r)

    groups = {"all": list(sample), "controls": list(probe.CONTROLS),
              "pairs": list(cases), "reported": list(answers), "pending": [k for k in cases if k not in answers]}
    for key in ("shared", "separate", "excluded"):
        groups[key] = [k for k in sample if group(ref[k]) == key]
    times = {}
    for prefix in "ERA" + "C":
        keys = [k for k in ref if k.startswith(prefix)]
        if prefix != "C":
            groups[prefix] = keys
        rows = [r for r in log if r["key"] in keys]
        times[prefix] = dict(calls=len(rows), seconds=round(sum(r["elapsed"] for r in rows), 4))

    results = {}
    for seed in probe.SEEDS:
        scores = {name: {mode: counts(keys, by_key, seed, mode) for mode in probe.MODES}
                  for name, keys in groups.items()}
        diffs = {name: changes(groups[name], by_key, seed) for name in ("all", "controls")}
        passed = criteria(scores, diffs["controls"])
        results[str(seed)] = dict(groups=scores, changes=diffs, criteria=passed)

    stability = {}
    calls = {(r["key"], r["mode"], r["seed"]): r for r in log}
    for mode in probe.MODES:
        same_text, valid_both, same_refs = [], [], []
        for k in sample:
            a, b = (calls[k, mode, s] for s in probe.SEEDS)
            if a["response"] == b["response"]:
                same_text.append(k)
            if a["refs"] is not None and b["refs"] is not None:
                valid_both.append(k)
                if a["refs"] == b["refs"]:
                    same_refs.append(k)
        stability[mode] = dict(n=len(sample), sameText=len(same_text), bothValid=len(valid_both),
                               sameValidReferences=len(same_refs))
    return by_key, dict(runs=results, stability=stability, timing=times, diagnostics=diagnostics,
                        candidate=all(all(r["criteria"].values()) for r in results.values()))
