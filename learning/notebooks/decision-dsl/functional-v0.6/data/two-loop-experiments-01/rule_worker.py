#!/usr/bin/env python3
"""CI-policy construction worker using only this suite's frozen JSON backend.

Usage: python3 rule_worker.py /absolute/path/to/rule/request.json

The initial active search is the complete bounded constructor pool. A revision
can remove declared templates only when proposal unsupported-inference feedback
explicitly identifies their candidates in the previous frozen registry. It does
not inspect target results to select templates, alter executable candidate bodies,
or perform independent semantic evaluation. No argument besides the assigned
request is accepted. All run artifacts are written to request.output.
"""

import copy
import importlib.util
import json
from pathlib import Path
import shutil
import sys

sys.dont_write_bytecode = True
SUITE = Path(__file__).resolve().parent
FROZEN = SUITE / "implementation/.claude/skills"
CONSTRUCTORS = FROZEN / "decision-discovery-cycle/scripts/constructors.py"
SEARCH = FROZEN / "decision-rule-stage/scripts/search.py"


def load_backend():
    sys.path.insert(0, str(CONSTRUCTORS.parent))
    spec = importlib.util.spec_from_file_location("ci_policy_frozen_constructors", CONSTRUCTORS)
    backend = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(backend)
    backend.handoff.ensure(Path(backend.handoff.__file__).resolve() == CONSTRUCTORS.with_name("stages.py"),
                           "Worker loaded a handoff implementation outside the frozen suite")
    return backend


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def previous_registry(request, handoff):
    """Read an assigned completed prior attempt, verifying its receipt and hashes."""
    previous = request.get("previous_attempt")
    if previous is None:
        return None
    attempt = Path(previous).resolve()
    rule_root = (SUITE / "ci-policy/run/stages/rule").resolve()
    handoff.ensure(attempt.parent == rule_root, "Previous attempt is outside this CI-policy rule scope")
    handoff.verify_request(attempt, live_contracts=False)
    prior_request = handoff.read(attempt / "request.json")
    handoff.ensure(prior_request["stage"] == "rule", "Previous attempt is not a rule attempt")
    receipt_path = attempt / "receipt.json"
    handoff.ensure(receipt_path.is_file(), "Previous candidate registry has no frozen completion receipt")
    receipt = handoff.read(receipt_path)
    handoff.ensure(receipt["request_sha256"] == handoff.digest(attempt / "request.json"),
                   "Previous request differs from its completion receipt")
    output = Path(prior_request["output"]).resolve()
    handoff.ensure(output == attempt / "output", "Previous output is outside its assigned attempt")
    handoff.ensure(handoff.tree(output) == receipt["hashes"], "Previous frozen output changed")
    result = handoff.read(output / "result.json")
    registry_path = (output / result["payload"]["registry"]).resolve()
    handoff.ensure(registry_path.is_relative_to(output), "Previous registry is outside frozen output")
    registry = handoff.read(registry_path)
    handoff.ensure(isinstance(registry, list), "Previous registry must be a candidate list")
    input_name = result["payload"].get("full_execution_input", "search-input.json")
    input_path = (output / input_name).resolve()
    handoff.ensure(input_path.is_relative_to(output), "Previous execution input is outside frozen output")
    return {"attempt": str(attempt), "registry": registry, "input": handoff.read(input_path),
            "provenance": {"attempt": str(attempt), "request_sha256": receipt["request_sha256"],
                           "registry_path": str(registry_path), "registry_sha256": handoff.digest(registry_path),
                           "execution_input_path": str(input_path), "execution_input_sha256": handoff.digest(input_path),
                           "receipt_path": str(receipt_path), "receipt_sha256": handoff.digest(receipt_path)}}


def select(request, full_input, full_registry, prior, request_ref, handoff):
    """Pure provenance-based template removal, with no target-value access."""
    feedback = request.get("feedback", [])
    handoff.ensure(isinstance(feedback, list), "Feedback must be a list")
    indexed = {c["id"]: c for c in full_registry}
    prior_index = {c["id"]: c for c in prior["registry"]} if prior else {}
    template_ids = {t["id"] for t in full_input["templates"]}
    handoff.ensure(len(template_ids) == len(full_input["templates"]), "Declared template IDs repeat")
    rejected, excluded_templates, handled, unresolved, log = set(), set(), set(), [], []
    protected = set(request["splits"]["validate"]) | set(request["splits"]["test"])
    for index, item in enumerate(feedback):
        handoff.check_feedback(item)
        entry = {"feedback": copy.deepcopy(item),
                 "provenance": {**request_ref, "locator": "feedback[" + str(index) + "]"},
                 "explicit_candidate_ids": [], "excluded_template_ids": []}
        if (item.get("from_stage") != "evaluation" or item.get("to_stage") != "rule"
                or item.get("kind") != "unsupported-inference"):
            entry["disposition"] = "no_explicit_unsupported_inference_rejection"
            log.append(entry)
            continue
        handoff.ensure(item.get("basis") == "proposal", "Only explicit proposal feedback may select current templates")
        handoff.ensure(not any(case == identifier or identifier.startswith(case + ":")
                               for case in protected for identifier in item["affected_ids"]),
                       "Protected cases cannot steer current rule selection")
        identities = sorted(set(item["affected_ids"]) & set(prior_index))
        entry["explicit_candidate_ids"] = identities
        if not identities:
            entry["disposition"] = "no_explicit_prior_registry_candidate_rejected"
            unresolved.append(item["id"])
            log.append(entry)
            continue
        for identity in identities:
            old = prior_index[identity]
            handoff.ensure(identity in indexed and indexed[identity]["definition"] == old["definition"],
                           "Rejected prior candidate is absent or changed in current bounded pool: " + identity)
            origins = old.get("origins", [])
            handoff.ensure(origins and all(isinstance(o, dict) and o.get("template_id") in template_ids for o in origins),
                           "Rejected candidate lacks declared-template origin: " + identity)
            origins_ids = {o["template_id"] for o in origins}
            rejected.add(identity)
            excluded_templates.update(origins_ids)
            entry["excluded_template_ids"].extend(origins_ids)
        handled.add(item["id"])
        entry["excluded_template_ids"] = sorted(set(entry["excluded_template_ids"]))
        entry["disposition"] = "declared_templates_excluded_by_explicit_candidate_rejection"
        log.append(entry)
    selected_input = copy.deepcopy(full_input)
    selected_input["templates"] = [t for t in full_input["templates"] if t["id"] not in excluded_templates]
    return selected_input, {
        "mode": "full_declared_pool" if not rejected else "feedback_selected_declared_templates",
        "full_candidate_ids": sorted(indexed), "explicitly_rejected_candidate_ids": sorted(rejected),
        "excluded_template_ids": sorted(excluded_templates),
        "selected_template_ids": sorted(t["id"] for t in selected_input["templates"]),
        "handled_feedback_ids": sorted(handled), "unresolved_feedback_ids": sorted(set(unresolved)),
        "feedback_provenance": log,
        "selection_reads_targets": False,
    }


def run(request_path):
    backend = load_backend()
    handoff = backend.handoff
    path = Path(request_path).resolve()
    rule_root = (SUITE / "ci-policy/run/stages/rule").resolve()
    handoff.ensure(path.name == "request.json" and path.parent.parent == rule_root,
                   "Assign an actual CI-policy rule request to this worker")
    request = handoff.verify_request(path.parent)
    handoff.ensure(request["stage"] == "rule", "This worker accepts rule requests only")
    output = Path(request["output"]).resolve()
    handoff.ensure(output == path.parent / "output", "Output is outside the assigned rule attempt")
    handoff.ensure(not (path.parent / "receipt.json").exists(), "Completed rule output is immutable")
    request_ref = {"path": str(path), "sha256": handoff.digest(path)}
    provenance = {
        "request": request_ref,
        "worker": {"path": str(Path(__file__).resolve()), "sha256": handoff.digest(Path(__file__))},
        "implementations": [{"path": str(p), "sha256": handoff.digest(p)} for p in
                            (CONSTRUCTORS, SEARCH, CONSTRUCTORS.with_name("stages.py"))],
        "inputs": copy.deepcopy(request["inputs"]), "upstream": copy.deepcopy(request["upstream"]),
        "selection_policy": "Only explicit proposal unsupported-inference candidate rejections remove originating declared templates.",
        "semantic_evaluation_performed": False,
    }
    try:
        # Required first operation: execute the real full bounded constructor.
        payload = backend.construct(path)
        for source, dest in (("search.json", "search-all.json"), ("search-input.json", "search-input-all.json"),
                             ("result.json", "constructor-result.json")):
            shutil.copyfile(output / source, output / dest)
        full = handoff.read(output / "search-all.json")
        full_input = handoff.read(output / "search-input-all.json")
        registry = handoff.read(output / "candidate-registry.json")
        handoff.ensure(registry == full["candidates"], "Full constructor registry does not match its actual search")
        prior = previous_registry(request, handoff)
        if prior:
            # A feedback-selected rule invocation holds the reviewed facts fixed.
            for field in ("schema", "cases", "facts", "bounds"):
                handoff.ensure(canonical(prior["input"].get(field)) == canonical(full_input.get(field)),
                               "Feedback-only rule revision changed its computed input: " + field)
            provenance["previous_frozen_registry"] = prior["provenance"]
        selected_input, selection = select(request, full_input, registry, prior, request_ref, handoff)
        if selection["explicitly_rejected_candidate_ids"]:
            engine = backend.module("ci_policy_selected_rule_search", SEARCH)
            active = engine.search(selected_input)
        else:
            active = copy.deepcopy(full)
        full_by_id = {c["id"]: c for c in registry}
        for candidate in active["candidates"]:
            handoff.ensure(candidate["id"] in full_by_id
                           and candidate["definition"] == full_by_id[candidate["id"]]["definition"],
                           "Selection altered or invented an executable candidate definition")
        selection["active_candidate_ids"] = sorted(c["id"] for c in active["candidates"])
        selection["other_candidates_excluded_by_template_selection"] = sorted(
            set(full_by_id) - set(selection["active_candidate_ids"]) - set(selection["explicitly_rejected_candidate_ids"]))
        handoff.ensure(not set(selection["explicitly_rejected_candidate_ids"]) & set(selection["active_candidate_ids"]),
                       "An explicitly rejected candidate remained active")
        handoff.write(output / "search-input.json", selected_input)
        handoff.write(output / "search.json", active)
        handoff.write(output / "candidate-registry-active.json", active["candidates"])
        handoff.write(output / "active-selection.json", selection)
        handoff.write(output / "rejection-log.json", selection["feedback_provenance"])
        handoff.write(output / "worker-provenance.json", provenance)
        status = "complete" if full["status"] == active["status"] == "complete" else "partial"
        payload.update({
            "search": "search.json", "execution_input": "search-input.json", "registry": "candidate-registry.json",
            "full_search": "search-all.json", "full_execution_input": "search-input-all.json",
            "active_registry": "candidate-registry-active.json", "selection": "active-selection.json",
            "rejection_log": "rejection-log.json", "provenance": "worker-provenance.json",
            "search_status": active["status"], "full_search_status": full["status"],
            "target_checks": active["target_checks"],
            "unsupported": active.get("errors", []),
            "active_selection": {key: selection[key] for key in ("mode", "active_candidate_ids", "selected_template_ids",
                                                                  "explicitly_rejected_candidate_ids", "excluded_template_ids")},
            "handled_feedback_ids": selection["handled_feedback_ids"],
            "unresolved_feedback_ids": selection["unresolved_feedback_ids"],
            "semantic_evaluation_performed": False,
        })
        handoff.write(output / "result.json", {
            "stage": "rule", "status": status,
            "summary": "Executed the full bounded rule pool and recorded the active declared-template selection; semantic review remains independent.",
            "payload": payload, "feedback": [],
        })
        return payload
    except (ValueError, OSError, KeyError, TypeError) as error:
        provenance["execution_failure"] = str(error)
        handoff.write(output / "worker-provenance.json", provenance)
        handoff.write(output / "result.json", {
            "stage": "rule", "status": "partial", "summary": "Rule construction or provenance-based selection could not finish.",
            "payload": {"error": str(error), "provenance": "worker-provenance.json", "retryable": False,
                        "remaining_work": "Resolve the recorded frozen-input or selection failure before further construction."},
            "feedback": [],
        })
        return {"status": "partial", "error": str(error)}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 rule_worker.py /absolute/path/to/CI-policy/rule/request.json")
    try:
        print(json.dumps(run(sys.argv[1]), indent=2))
    except (ValueError, OSError, KeyError, TypeError) as error:
        raise SystemExit("Rule worker: " + str(error))
