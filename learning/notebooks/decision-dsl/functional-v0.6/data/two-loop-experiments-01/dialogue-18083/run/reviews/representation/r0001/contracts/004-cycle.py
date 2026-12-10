#!/usr/bin/env python3
"""Bounded two-loop controller over immutable DecisionDSL stage handoffs."""
import argparse
import hashlib
import json
import subprocess
import time
from pathlib import Path

import stages as handoff


GATES = {
    "representation": ("source_fidelity", "semantic_coverage", "concept_meaning", "uncertainty"),
    "explanation": ("intermediate_grounding", "executable_validity", "applicability", "reconstruction", "counterexamples"),
}
THEORY_CHECKS = ("meaning", "applicability", "counterexamples", "usefulness", "reuse")


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def save(run, state):
    handoff.write(run / "cycle.json", state)


def stop(run, state, status, reason):
    state["terminal"] = {"status": status, "reason": reason, "at": handoff.now()}
    save(run, state)
    return state["terminal"]


def initialize(run, config):
    config = Path(config).resolve()
    value = handoff.read(config)
    for field in ("max_iterations", "max_dispatches", "worker_timeout_seconds"):
        bound = value.get("bounds", {}).get(field)
        handoff.ensure(type(bound) is int and bound > 0, f"Declare positive integer {field}")
    workers = value.get("workers", {})
    handoff.ensure(isinstance(workers, dict), "workers must be an argv mapping")
    for name, command in workers.items():
        handoff.ensure(name in (*handoff.STAGES[:3], *GATES), f"Unknown worker {name}")
        handoff.ensure(isinstance(command, list) and command and
                       all(isinstance(arg, str) and arg for arg in command), "Worker must be a nonempty argv list")
        handoff.ensure(any("{request}" in arg for arg in command), "Worker argv must contain {request}")
        for arg in command:
            # Validate supported placeholders before any run directory is created.
            arg.format(request="request.json", stage=name, phase=name)
    handoff.init(argparse.Namespace(config=str(config)), run)
    state = {"version": "2.0", "pending": None, "reviews": {}, "review_requests": {},
             "review_receipts": {}, "review_uses": {}, "feedback_seen": [], "events": [], "terminal": None,
             "metrics": {"worker_calls": 0, "worker_seconds": 0.0, "review_cache_hits": 0,
                         "human_interventions_recorded": 0}}
    save(run, state)
    handoff.write(run / "theory.json", {"version": "1.0", "entries": [], "dispositions": []})
    return {"run": str(run), "next": "observation"}


def sources(request):
    return {str(Path(item["path"]).resolve()) for item in request["inputs"].get("source", [])}


def permitted_files(request):
    allowed = {str(Path(item["path"]).resolve()): item["sha256"]
               for group in request["inputs"].values() for item in group}
    for parent in request["upstream"].values():
        for name, sha in parent["hashes"].items():
            allowed[str((Path(parent["output"]) / name).resolve())] = sha
    return allowed


def evidence_check(evidence, request):
    handoff.ensure(isinstance(evidence, list) and evidence, "Checks need frozen evidence references")
    allowed = permitted_files(request)
    for ref in evidence:
        handoff.ensure(isinstance(ref, dict) and {"path", "sha256", "locator"} <= ref.keys(), "Invalid evidence reference")
        handoff.ensure(isinstance(ref["path"], str) and Path(ref["path"]).is_absolute(), "Evidence path must be absolute")
        path = Path(ref["path"]).resolve()
        handoff.ensure(isinstance(ref["locator"], str) and ref["locator"].strip(), "Evidence needs a locator")
        handoff.ensure(allowed.get(str(path)) == ref["sha256"], "Evidence is not a pinned permitted artifact")
        handoff.ensure(path.is_file() and handoff.digest(path) == ref["sha256"], "Gate evidence changed")


def check_claims(checks, required, request):
    handoff.ensure(isinstance(checks, dict) and set(required) <= checks.keys(), "Missing required semantic checks")
    for name in required:
        claim = checks[name]
        handoff.ensure(isinstance(claim, dict) and claim.get("status") in ("pass", "fail", "unknown"), "Invalid check status")
        evidence_check(claim.get("evidence"), request)
    return all(checks[name]["status"] == "pass" for name in required)


def gate_check(result, request):
    handoff.result_check(result, "evaluation")
    phase = request["phase"]
    gate = result["payload"].get("gate")
    handoff.ensure(isinstance(gate, dict) and gate.get("phase") == phase, "Missing or incorrect loop gate")
    handoff.ensure(isinstance(gate.get("reviewer"), str) and gate["reviewer"].strip(), "Gate must identify its reviewer")
    passed = check_claims(gate.get("checks"), GATES[phase], request)
    grounding = "source_fidelity" if phase == "representation" else "intermediate_grounding"
    handoff.ensure(any(str(Path(ref["path"]).resolve()) in sources(request)
                       for ref in gate["checks"][grounding]["evidence"]), "Grounding check must cite original source")
    for item in result["feedback"]:
        handoff.ensure(item.get("basis") in ("proposal", "validate", "test"), "Review feedback must declare its evidence split")
        allowed = {"observation", "concept", "manager"} if phase == "representation" else {"observation", "concept", "rule", "manager"}
        handoff.ensure(item["to_stage"] in allowed, "Feedback targets a stage outside this review phase")
        if item["to_stage"] != "manager":
            handoff.ensure(item["basis"] == "proposal", "Protected check feedback cannot revise same-run construction")
            protected = set(request["splits"]["validate"]) | set(request["splits"]["test"])
            handoff.ensure(not any(identifier in protected or any(identifier.startswith(case + ":") for case in protected)
                                   for identifier in item["affected_ids"]), "Protected case feedback is mislabeled proposal")
    return passed and result["status"] == "complete"


def feedback_scope_check(result, request):
    """Construction workers cannot bypass the protected-split boundary either."""
    protected = set(request["splits"]["validate"]) | set(request["splits"]["test"])
    for item in result["feedback"]:
        if item["to_stage"] == "manager":
            continue
        handoff.ensure(item.get("basis", "proposal") == "proposal", "Protected feedback cannot revise construction")
        handoff.ensure(not any(identifier in protected or any(identifier.startswith(case + ":") for case in protected)
                               for identifier in item["affected_ids"]), "Protected case feedback is mislabeled proposal")


def verify_finished_records(run, state, legacy):
    """Terminal success must not mask missing or altered immutable artifacts."""
    for key, sha in legacy["receipts"].items():
        attempt = run / key
        receipt_path = attempt / "receipt.json"
        handoff.ensure(receipt_path.is_file() and handoff.digest(receipt_path) == sha, "Completed receipt changed or missing")
        receipt = handoff.read(receipt_path)
        handoff.ensure(handoff.digest(attempt / "request.json") == legacy["requests"][key] == receipt["request_sha256"], "Completed request changed")
        handoff.verify_request(attempt, live_contracts=False)
        handoff.ensure(handoff.tree(attempt / "output") == receipt["hashes"], "Completed output changed")
    for key in state["review_receipts"]:
        # Archived reviews keep their original contracts; current live staleness is
        # separately visible through the legacy stage status.
        attempt = run / key
        handoff.ensure(handoff.digest(attempt / "request.json") == state["review_requests"][key], "Review request changed")
        receipt_path = attempt / "receipt.json"
        handoff.ensure(receipt_path.is_file() and handoff.digest(receipt_path) == state["review_receipts"][key], "Review receipt changed or missing")
        handoff.verify_request(attempt, live_contracts=False)
        receipt = handoff.read(receipt_path)
        handoff.ensure(receipt["request_sha256"] == state["review_requests"][key] and
                       handoff.tree(attempt / "output") == receipt["hashes"], "Review output changed")


def augment_stage(run, state, response, phase):
    path = Path(response["request"])
    request = handoff.read(path)
    request["phase"] = phase
    handoff.write(path, request)
    legacy = handoff.read(run / "state.json")
    key = legacy["current"][request["stage"]]
    legacy["requests"][key] = handoff.digest(path)
    handoff.write(run / "state.json", legacy)
    state["pending"] = {"kind": "stage", "request": str(path), "phase": phase}
    save(run, state)
    return {"status": "pending", "request": str(path), "stage": request["stage"], "phase": phase}


def make_stage(run, state, legacy, stage):
    bound = legacy["config"]["bounds"]["max_iterations"]
    if len(list((run / "stages" / stage).glob("r*"))) >= bound:
        return stop(run, state, "budget_exhausted", f"{stage} attempt budget exhausted")
    response = handoff.start(argparse.Namespace(stage=stage, rerun=False), run, legacy)
    phase = "explanation" if stage == "evaluation" else stage
    return augment_stage(run, state, response, phase)


def representation_key(run, legacy):
    parents = {}
    for stage in ("observation", "concept"):
        handoff.ensure(handoff.inspect_current(run, legacy, stage) == "complete", f"Need completed {stage}")
        receipt = handoff.read(run / legacy["current"][stage] / "receipt.json")
        parents[stage] = receipt["hashes"]
    inputs = {name: [item["sha256"] for item in group]
              for name, group in legacy["inputs"].items() if name != "checks"}
    contracts = {str(p): handoff.digest(p) for p in handoff.contracts("evaluation")}
    return fingerprint({"parents": parents, "inputs": inputs, "contracts": contracts})


def make_review(run, state, legacy, key):
    folder = run / "reviews" / "representation"
    revision = len(list(folder.glob("r*"))) + 1
    if revision > legacy["config"]["bounds"]["max_iterations"]:
        return stop(run, state, "budget_exhausted", "Representation review attempt budget exhausted")
    attempt = folder / f"r{revision:04d}"
    upstream = {}
    import shutil
    for name in ("observation", "concept"):
        parent = run / legacy["current"][name]
        dest = attempt / "upstream" / name
        shutil.copytree(parent / "output", dest)
        upstream[name] = {"attempt": str(parent), "output": str(dest), "hashes": handoff.tree(dest)}
    output = attempt / "output"
    output.mkdir()
    request = {"stage": "evaluation", "phase": "representation", "revision": revision,
               "created": handoff.now(), "mode": legacy["config"]["mode"],
               "splits": {"propose": legacy["config"]["splits"]["propose"], "validate": [], "test": []},
               "bounds": legacy["config"]["bounds"],
               "inputs": {name: group for name, group in legacy["inputs"].items() if name != "checks"},
               "contracts": handoff.snapshot(handoff.contracts("evaluation"), attempt / "contracts"),
               "upstream": upstream, "output": str(output), "dependency_fingerprint": key,
               "feedback": [], "previous_attempt": None}
    path = attempt / "request.json"
    handoff.write(path, request)
    state["review_requests"][str(attempt.relative_to(run))] = handoff.digest(path)
    state["pending"] = {"kind": "representation", "request": str(path), "phase": "representation"}
    save(run, state)
    return {"status": "pending", "request": str(path), "stage": "evaluation", "phase": "representation"}


def verify_review(run, state, path):
    key = str(path.relative_to(run))
    handoff.ensure(handoff.digest(path / "request.json") == state["review_requests"][key], "Review request changed")
    request = handoff.verify_request(path)
    if key in state["review_receipts"]:
        handoff.ensure((path / "receipt.json").is_file() and handoff.digest(path / "receipt.json") == state["review_receipts"][key], "Review receipt changed or missing")
        receipt = handoff.read(path / "receipt.json")
        handoff.ensure(receipt["request_sha256"] == state["review_requests"][key], "Review receipt refers to another request")
        handoff.ensure(handoff.tree(path / "output") == receipt["hashes"], "Frozen review output changed")
    return request


def next_action(run):
    state = handoff.read(run / "cycle.json")
    legacy = handoff.read(run / "state.json")
    if state["terminal"]:
        verify_finished_records(run, state, legacy)
        if state["terminal"]["status"] == "complete":
            stages = handoff.status(run, legacy)["stages"]
            if any(value["status"] != "complete" for value in stages.values()):
                return {"status": "stale", "reason": "Completed cycle has revised dependencies; start or explicitly revise the affected stages", "stages": stages}
        return state["terminal"]
    handoff.refresh(run, legacy)
    handoff.write(run / "state.json", legacy)
    if state["pending"]:
        pending = state["pending"]
        path = Path(pending["request"])
        request = handoff.read(path)
        # Never dispatch a request whose live upstream revision has changed.
        current = all(legacy["current"].get(s) == str(Path(parent["attempt"]).relative_to(run))
                      for s, parent in request["upstream"].items())
        if pending["kind"] == "stage":
            current = current and legacy["current"].get(request["stage"]) == str(path.parent.relative_to(run))
        if current:
            if pending["kind"] == "representation":
                verify_review(run, state, path.parent)
            else:
                handoff.inspect_current(run, legacy, request["stage"])
            return {"status": "pending", **pending, "stage": request["stage"]}
        state["events"].append({"event": "abandoned-stale-request", **pending})
        state["pending"] = None
        save(run, state)
    for stage in ("observation", "concept"):
        if stage not in legacy["current"]:
            return make_stage(run, state, legacy, stage)
        status = handoff.inspect_current(run, legacy, stage)
        if status != "complete":
            return stop(run, state, "unresolved", f"{stage} handoff is {status}")
    key = representation_key(run, legacy)
    if key not in state["reviews"]:
        return make_review(run, state, legacy, key)
    review = run / state["reviews"][key]
    request = verify_review(run, state, review)
    handoff.ensure(gate_check(handoff.read(review / "output/result.json"), request), "Cached representation gate is not passed")
    for stage in ("rule", "evaluation"):
        if stage not in legacy["current"]:
            if stage == "rule":
                if state["review_uses"].get(key, 0):
                    state["metrics"]["review_cache_hits"] += 1
                state["review_uses"][key] = state["review_uses"].get(key, 0) + 1
                save(run, state)
            return make_stage(run, state, legacy, stage)
        status = handoff.inspect_current(run, legacy, stage)
        if status != "complete":
            return stop(run, state, "unresolved", f"{stage} handoff is {status}")
    # Completion is set by complete_action only after the explanation gate passes.
    return stop(run, state, "unresolved", "Completed stages lack a processed explanation gate")


def route_feedback(run, state, request, result_path, result):
    actionable = False
    for item in result["feedback"]:
        key = fingerprint({"feedback": {k: v for k, v in item.items() if k != "id"},
                           "inputs": {name: [v["sha256"] for v in group] for name, group in request["inputs"].items()},
                           "upstream": {name: parent["hashes"] for name, parent in request["upstream"].items()}})
        if key in state["feedback_seen"]:
            stop(run, state, "unresolved", f"Repeated feedback without changed dependencies: {item['id']}")
            return False
        legacy = handoff.read(run / "state.json")
        try:
            handoff.feedback(argparse.Namespace(file=str(result_path), id=item["id"]), run, legacy)
        except ValueError as error:
            if "Identical feedback already routed" not in str(error):
                raise
            stop(run, state, "unresolved", str(error))
            return False
        state["feedback_seen"].append(key)
        state["events"].append({"event": "feedback", "id": item["id"], "to_stage": item["to_stage"]})
        actionable = actionable or item["to_stage"] != "manager"
    save(run, state)
    return actionable


def register_theory(run, result, request):
    registry = handoff.read(run / "theory.json")
    candidates = result["payload"].get("theory_candidates", [])
    handoff.ensure(isinstance(candidates, list), "Theory candidates must be a list")
    for candidate in candidates:
        handoff.ensure(isinstance(candidate, dict) and {"id", "kind", "definition", "artifact", "scope", "dependencies", "checks"} <= candidate.keys(), "Incomplete theory candidate")
        kind = candidate["kind"]
        handoff.ensure(kind in ("concept", "rule"), "Invalid theory kind")
        scope = candidate["scope"]
        handoff.ensure(isinstance(scope, dict) and isinstance(scope.get("domain"), str) and scope["domain"].strip(), "Theory needs a domain scope")
        cases = scope.get("cases")
        all_cases = {case for split in request["splits"].values() for case in split}
        handoff.ensure(isinstance(cases, list) and cases and all(isinstance(case, str) and case in all_cases for case in cases), "Theory scope must cite declared cases")
        evidence_check([candidate["artifact"]], request)
        evidence_check(candidate["dependencies"], request)
        path = Path(candidate["artifact"]["path"]).resolve()
        root = Path(request["upstream"][kind]["output"]).resolve()
        handoff.ensure(path.is_relative_to(root), "Candidate definition must come from its frozen construction stage")
        if path.suffix == ".jsonl":
            records = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
        else:
            records = handoff.read(path)
            records = records if isinstance(records, list) else [records]
        matches = [record for record in records if record.get("id", record.get("candidate_id")) == candidate["id"]]
        handoff.ensure(len(matches) == 1 and matches[0].get("definition") == candidate["definition"], "Reviewed definition differs from generated candidate")
        passed = check_claims(candidate["checks"], THEORY_CHECKS, request)
        if not passed:
            registry["dispositions"].append({"id": candidate["id"], "status": "unresolved", "checks": candidate["checks"]})
            continue
        identity = fingerprint({"kind": kind, "definition": candidate["definition"]})
        existing = next((entry for entry in registry["entries"] if entry["definition_sha256"] == identity), None)
        record = {**candidate, "definition_sha256": identity, "status": "tested-scoped",
                  "review_request": str(Path(request["output"]).parent / "request.json")}
        if existing is None:
            registry["entries"].append(record)
        else:
            existing.setdefault("additional_reviews", []).append(record)
    return registry


def complete_action(run):
    state = handoff.read(run / "cycle.json")
    handoff.ensure(state["pending"] is not None, "No pending two-loop request")
    pending = state["pending"]
    path = Path(pending["request"])
    legacy = handoff.read(run / "state.json")
    request = handoff.read(path)
    if pending["kind"] == "representation":
        request = verify_review(run, state, path.parent)
        handoff.ensure(request["dependency_fingerprint"] == representation_key(run, legacy), "Representation dependencies changed")
    else:
        handoff.ensure(legacy["current"].get(request["stage"]) == str(path.parent.relative_to(run)), "Pending stage is no longer current")
        handoff.inspect_current(run, legacy, request["stage"])
    already_frozen = (str(path.parent.relative_to(run)) in state["review_receipts"]
                      if pending["kind"] == "representation" else
                      str(path.parent.relative_to(run)) in legacy["receipts"])
    result_path = Path(request["output"]) / "result.json"
    result = handoff.read(result_path)
    handoff.result_check(result, request["stage"])
    feedback_scope_check(result, request)
    passed = gate_check(result, request) if request["stage"] == "evaluation" else result["status"] == "complete"
    if not passed and request["stage"] != "evaluation" and result["payload"].get("retryable") is True:
        handoff.ensure(isinstance(result["payload"].get("remaining_work"), str) and result["payload"]["remaining_work"].strip(),
                       "Retryable partial work must identify remaining work")
    registry = None
    if request["phase"] == "explanation" and passed and not any(f["to_stage"] != "manager" for f in result["feedback"]):
        # Validate optional admission records before freezing the stage or changing the registry.
        registry = register_theory(run, result, request)
    if pending["kind"] == "representation":
        key = str(path.parent.relative_to(run))
        receipt = {"stage": "evaluation", "phase": "representation", "status": result["status"],
                   "passed": passed, "finished": handoff.now(), "hashes": handoff.tree(Path(request["output"])),
                   "request_sha256": handoff.digest(path)}
        if not already_frozen:
            handoff.write(path.parent / "receipt.json", receipt)
            state["review_receipts"][key] = handoff.digest(path.parent / "receipt.json")
        if passed:
            state["reviews"][request["dependency_fingerprint"]] = key
    else:
        if not already_frozen:
            handoff.finish(argparse.Namespace(stage=request["stage"]), run, legacy)
    state["pending"] = None
    state["events"].append({"event": "finished", "phase": request["phase"], "request": str(path), "passed": passed})
    save(run, state)
    actionable = route_feedback(run, state, request, result_path, result)
    if state["terminal"]:
        return state["terminal"]
    if not passed and not actionable and request["stage"] != "evaluation" and result["payload"].get("retryable") is True:
        remaining = result["payload"].get("remaining_work")
        handoff.ensure(isinstance(remaining, str) and remaining.strip(), "Retryable partial work must identify remaining work")
        legacy = handoff.read(run / "state.json")
        handoff.invalidate(legacy, request["stage"], "Retryable incomplete work: " + remaining)
        handoff.write(run / "state.json", legacy)
        state["events"].append({"event": "bounded-partial-retry", "stage": request["stage"], "remaining_work": remaining})
        save(run, state)
        return {"status": "ready", "finished": request["phase"], "passed": False, "retry_requested": True}
    if not passed and not actionable:
        return stop(run, state, "unresolved", f"{request['phase']} did not pass; no source-supported revision available")
    if request["phase"] == "explanation" and passed and not actionable:
        handoff.write(run / "theory.json", registry)
        return stop(run, state, "complete", "Both loop gates passed with recorded reviewer evidence")
    return {"status": "ready", "finished": request["phase"], "passed": passed, "revision_requested": actionable}


def run_workers(run, retry=False):
    state = handoff.read(run / "cycle.json")
    force_worker = retry and state["terminal"] and state["terminal"]["status"] in ("worker_failed", "invalid_output")
    if force_worker:
        state["terminal"] = None
        save(run, state)
    while True:
        action = next_action(run)
        if action["status"] != "pending":
            return action
        state = handoff.read(run / "cycle.json")
        config = handoff.read(run / "state.json")["config"]
        request = handoff.read(Path(action["request"]))
        if not force_worker and (Path(request["output"]) / "result.json").is_file():
            # Resume after a worker completed but the caller disconnected before
            # freezing the result. Avoid another paid model/worker invocation.
            try:
                complete_action(run)
            except (ValueError, OSError, KeyError, TypeError) as error:
                return stop(run, state, "invalid_output", str(error))
            continue
        force_worker = False
        if state["metrics"]["worker_calls"] >= config["bounds"]["max_dispatches"]:
            return stop(run, state, "budget_exhausted", "Worker dispatch budget exhausted")
        command = config.get("workers", {}).get(action["phase"])
        if command is None:
            return {"status": "pending", "reason": f"Configure {action['phase']} worker or dispatch the request through agent tools", **action}
        argv = [arg.format(request=action["request"], stage=action["stage"], phase=action["phase"]) for arg in command]
        state["metrics"]["worker_calls"] += 1
        call = state["metrics"]["worker_calls"]
        log = run / "executions" / f"{call:05d}"
        log.mkdir(parents=True)
        handoff.write(log / "invocation.json", {"argv": argv, "request": action["request"], "at": handoff.now()})
        save(run, state)
        started = time.monotonic()
        failure = None
        try:
            with (log / "stdout.txt").open("w") as stdout, (log / "stderr.txt").open("w") as stderr:
                process = subprocess.run(argv, cwd=run, stdout=stdout, stderr=stderr, shell=False,
                                         timeout=config["bounds"]["worker_timeout_seconds"])
            if process.returncode != 0:
                failure = f"{action['phase']} worker exited {process.returncode}; see {log}"
        except (OSError, subprocess.TimeoutExpired) as error:
            failure = str(error)
        state = handoff.read(run / "cycle.json")
        elapsed = time.monotonic() - started
        state["metrics"]["worker_seconds"] += elapsed
        handoff.write(log / "completion.json", {"seconds": elapsed, "failure": failure})
        save(run, state)
        if failure:
            return stop(run, state, "worker_failed", failure)
        try:
            complete_action(run)
        except (ValueError, OSError, KeyError, TypeError, json.JSONDecodeError) as error:
            state = handoff.read(run / "cycle.json")
            return stop(run, state, "invalid_output", str(error))


def status(run):
    state = handoff.read(run / "cycle.json")
    legacy = handoff.read(run / "state.json")
    verify_finished_records(run, state, legacy)
    return {"terminal": state["terminal"], "pending": state["pending"], "metrics": state["metrics"],
            "representation_reviews": len(state["review_receipts"]),
            "theory_entries": len(handoff.read(run / "theory.json")["entries"]),
            **handoff.status(run, legacy)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("init", "next", "complete", "run", "status"):
        command = commands.add_parser(name)
        command.add_argument("run")
        if name == "init":
            command.add_argument("--config", required=True)
        if name == "run":
            command.add_argument("--retry", action="store_true")
    args = parser.parse_args()
    run = Path(args.run).resolve()
    try:
        if args.command == "init":
            response = initialize(run, args.config)
        elif args.command == "run":
            response = run_workers(run, args.retry)
        else:
            response = {"next": next_action, "complete": complete_action, "status": status}[args.command](run)
        print(json.dumps(response, indent=2))
    except (ValueError, OSError, KeyError, TypeError) as error:
        parser.exit(1, f"Cycle error: {error}\n")


if __name__ == "__main__":
    main()
