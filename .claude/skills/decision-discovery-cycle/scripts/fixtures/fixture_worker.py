#!/usr/bin/env python3
"""Deterministic synthetic workers; harness validation, not reasoning discovery.

Each CLI invocation is a fresh process. The two invented domains contain an
explicit decision policy and raw source quote; no model or network is used.
"""
import hashlib
import json
import os
import sys
import time
from pathlib import Path


REPRESENTATION = ("source_fidelity", "semantic_coverage", "concept_meaning", "uncertainty")
EXPLANATION = ("intermediate_grounding", "executable_validity", "applicability", "reconstruction", "counterexamples")
THEORY = ("meaning", "applicability", "counterexamples", "usefulness", "reuse")


def read(path):
    return json.loads(Path(path).read_text())


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2) + "\n")


def reference(path, locator="synthetic case-a policy quote"):
    path = Path(path).resolve()
    return {"path": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "locator": locator}


def feedback(target, basis="proposal", case="case-a", fid="repair"):
    return {"id": fid, "from_stage": "evaluation", "to_stage": target,
            "kind": "synthetic-source-defect", "affected_ids": [case],
            "problem": "The explicit source threshold was omitted",
            "evidence": [case + ":quote-1"], "requested_change": "Preserve the explicit threshold",
            "basis": basis}


def perform(request_path):
    request = read(request_path)
    scenario = read(request["inputs"]["scenario"][0]["path"])
    mode = scenario.get("fixture_mode", "pass")
    phase = request["phase"]
    output = Path(request["output"])
    if mode == "worker-fail" and phase == "observation" and not (output / "failed-once").exists():
        (output / "failed-once").write_text("synthetic injected worker crash\n")
        return 17
    if mode == "timeout" and phase == "observation":
        time.sleep(2)
    result = {"stage": request["stage"], "status": "complete",
              "summary": "Synthetic explicit-policy fixture; no human reasoning claim",
              "payload": {"synthetic": True, "domain": scenario["domain"]}, "feedback": []}
    if phase == "observation":
        raw = read(request["inputs"]["source"][0]["path"])
        threshold = raw["threshold"]
        if mode == "source-repair" and request["revision"] == 1:
            threshold = None
        result["payload"]["observation"] = {"case": "case-a", "quote": raw["quote"],
                                            "value": raw["value"], "threshold": threshold}
        if mode == "partial":
            result["status"] = "partial"
        if mode == "retryable-partial" and request["revision"] == 1:
            result["status"] = "partial"
            result["payload"]["retryable"] = True
            result["payload"]["remaining_work"] = "Complete bounded extraction of the explicit source threshold"
    elif phase == "concept":
        observed = read(Path(request["upstream"]["observation"]["output"]) / "result.json")["payload"]["observation"]
        definition = {"operator": "greater_or_equal", "left": "source.value", "right": "source.threshold"}
        value = None if observed["threshold"] is None else observed["value"] >= observed["threshold"]
        write(output / "candidates.json", [{"id": "meets-threshold", "definition": definition}])
        # Operational reuse/counterexample evidence is separate from the final
        # selected action. These invented counterfactuals are labelled explicitly.
        if observed["threshold"] is not None:
            threshold = observed["threshold"]
            evaluations = [{"synthetic_counterfactual": True, "value": threshold + delta,
                            "threshold": threshold, "result": (threshold + delta >= threshold)}
                           for delta in (-1, 0, 1)]
            evaluations.append({"synthetic_counterfactual": True, "value": 8, "threshold": None, "result": None})
            write(output / "candidate-evaluations.json", evaluations)
        result["payload"].update({"definition": definition, "value": value})
    elif phase == "rule":
        value = read(Path(request["upstream"]["concept"]["output"]) / "result.json")["payload"]["value"]
        conclusion = scenario["eligible_action"] if value else scenario["ineligible_action"]
        if mode == "rule-repair" and request["revision"] == 1:
            conclusion = scenario["ineligible_action"]
        definition = {"if": "meets-threshold", "then": scenario["eligible_action"]}
        write(output / "candidates.json", [{"id": "explicit-policy", "definition": definition}])
        result["payload"].update({"conclusion": conclusion, "definition": definition})
    else:
        source = reference(request["inputs"]["source"][0]["path"])
        names = REPRESENTATION if phase == "representation" else EXPLANATION
        checks = {name: {"status": "pass", "evidence": [dict(source)]} for name in names}
        result["payload"]["gate"] = {"phase": phase, "reviewer": "fresh-synthetic-worker", "checks": checks}
        if phase == "representation":
            if mode == "source-repair":
                observed = read(Path(request["upstream"]["observation"]["output"]) / "result.json")["payload"]["observation"]
                if observed["threshold"] is None:
                    checks["source_fidelity"]["status"] = "fail"
                    result["feedback"] = [feedback("observation")]
            if mode in ("fail", "unknown"):
                checks["uncertainty"]["status"] = mode
            if mode == "bad-hash":
                checks["source_fidelity"]["evidence"][0]["sha256"] = "0" * 64
            if mode == "no-gate":
                result["payload"].pop("gate")
        elif phase == "explanation":
            if mode == "rule-repair" and Path(request["upstream"]["rule"]["attempt"]).name == "r0001":
                checks["reconstruction"]["status"] = "fail"
                result["feedback"] = [feedback("rule")]
            if mode == "repeated-feedback":
                checks["reconstruction"]["status"] = "fail"
                result["feedback"] = [feedback("rule", fid="repeat-" + str(request["revision"]))]
            if mode == "protected":
                checks["counterexamples"]["status"] = "fail"
                result["feedback"] = [feedback("rule", "test", "case-c")]
            if mode == "protected-manager":
                checks["counterexamples"]["status"] = "unknown"
                result["feedback"] = [feedback("manager", "test", "case-c")]
            if mode.startswith("theory-"):
                artifact = reference(Path(request["upstream"]["concept"]["output"]) / "candidates.json", "meets-threshold")
                candidate = read(artifact["path"])[0]
                theory_checks = {name: {"status": "pass", "evidence": [dict(source), dict(artifact)]} for name in THEORY}
                evaluations = reference(Path(request["upstream"]["concept"]["output"]) / "candidate-evaluations.json",
                                        "synthetic threshold boundary, counterexample, and missing-data probes")
                for name in ("counterexamples", "usefulness", "reuse"):
                    theory_checks[name]["evidence"] = [evaluations]
                if mode == "theory-unknown":
                    theory_checks["usefulness"]["status"] = "unknown"
                if mode == "theory-unreviewed":
                    theory_checks.pop("reuse")
                definition = candidate["definition"]
                if mode == "theory-invalid":
                    definition = {"operator": "fabricated"}
                result["payload"]["theory_candidates"] = [{"id": candidate["id"], "kind": "concept",
                    "definition": definition, "artifact": artifact, "scope": {"domain": scenario["domain"], "cases": ["case-a"]},
                    "dependencies": [source], "checks": theory_checks}]
                if mode == "theory-bad-scope":
                    result["payload"]["theory_candidates"][0]["scope"]["cases"] = ["undeclared-case"]
    write(output / "result.json", result)
    return 0


if __name__ == "__main__":
    print(json.dumps({"synthetic_worker_pid": os.getpid(), "request": sys.argv[1]}), flush=True)
    sys.exit(perform(sys.argv[1]))
