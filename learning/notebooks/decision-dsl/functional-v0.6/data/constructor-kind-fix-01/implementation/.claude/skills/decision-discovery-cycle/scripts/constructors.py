#!/usr/bin/env python3
"""Execute deterministic concept/rule workers on a frozen JSON semantic store.

Observation workers supply payload.semantic_store, a relative JSON output path
containing observations and separate targets. Vocabulary JSON supplies schema.
Seed JSON supplies templates; operator JSON may supply concept_slots, mapping
template IDs and slot names to exact argument-type vectors. Representation and
explanation remain independent evaluator jobs; this script cannot accept itself.
"""
import copy
import importlib.util
import json
from pathlib import Path
import sys

import stages as handoff

SKILLS = Path(__file__).resolve().parents[2]
VERSION = "json-constructors-2"


def module(name, file):
    spec = importlib.util.spec_from_file_location(name, file)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def artifact(request, stage, field):
    parent = request["upstream"][stage]
    root = Path(parent["output"])
    result = handoff.read(root / "result.json")
    relative = result["payload"][field]
    handoff.ensure(isinstance(relative, str), f"{field} must name an output artifact")
    path = (root / relative).resolve()
    handoff.ensure(path.is_relative_to(root.resolve()) and str(path.relative_to(root.resolve())) in parent["hashes"], "Artifact is outside frozen upstream output")
    return handoff.read(path)


def input_objects(request, category):
    for item in request["inputs"].get(category, []):
        try:
            yield handoff.read(Path(item["path"]))
        except json.JSONDecodeError as error:
            raise ValueError(f"JSON constructor requires a JSON {category} snapshot; use a declared adapter for DSL inputs") from error


def document(request):
    store = artifact(request, "observation", "semantic_store")
    schemas = [value.get("schema", value) for value in input_objects(request, "vocabulary")]
    handoff.ensure(len(schemas) == 1 and "predicates" in schemas[0], "Supply one pinned JSON vocabulary schema")
    if "schema" in store:
        handoff.ensure(store["schema"] == schemas[0], "Observation store changed the pinned vocabulary")
    cases = request["splits"]["propose"]
    handoff.ensure(set(store.get("cases", cases)) == set(cases), "Semantic store must use the proposal case scope")
    return {**copy.deepcopy(store), "schema": copy.deepcopy(schemas[0]), "cases": cases}


def prior_definitions(request, category, kind, field):
    """Reuse tested registries as explicit hypotheses, preserving prior scopes."""
    definitions, scopes = [], []
    for value in input_objects(request, category):
        handoff.ensure(isinstance(value, dict), "Prior theory input must be a JSON object")
        if "entries" in value:
            handoff.ensure(isinstance(value["entries"], list), "Theory entries must be a list")
            for entry in value["entries"]:
                if entry.get("kind") != kind:
                    continue
                handoff.ensure(entry.get("status") == "tested-scoped", "Prior registry entry is not tested scoped theory")
                handoff.ensure(isinstance(entry.get("definition"), dict), "JSON backend needs an executable JSON definition")
                definitions.append({**copy.deepcopy(entry["definition"]), "id": entry["id"]})
                scopes.append({"id": entry["id"], "kind": kind, "scope": entry["scope"], "use": "hypothesis-requiring-current-review"})
        else:
            handoff.ensure(isinstance(value.get(field), list), f"Prior input needs {field} or tested registry entries")
            definitions.extend(copy.deepcopy(value[field]))
    return definitions, scopes


def distinct_concepts(values):
    indexed = {}
    for value in values:
        old = indexed.get(value["id"])
        if old is not None:
            handoff.ensure(all(old.get(field) == value.get(field) for field in ("parameters", "body", "dependencies")),
                           "Conflicting prior/generated definitions share an ID")
        indexed[value["id"]] = value
    return [indexed[key] for key in sorted(indexed)]


def observation_facts(observations):
    """Separate a source observation's semantic kind from proof provenance.

    Legacy stores use kind for action/state/etc.; search uses it exclusively for
    observation/concept origin. Keep semantic labels and all source qualifications
    without mutating the frozen store or upgrading evidence dispositions.
    """
    facts = copy.deepcopy(observations)
    for fact in facts:
        kind = fact.get("kind")
        handoff.ensure(kind != "concept", "Raw observation cannot claim concept provenance")
        if kind is not None and kind != "observation":
            handoff.ensure("semantic_kind" not in fact or fact["semantic_kind"] == kind,
                           "Observation has conflicting semantic kind labels")
            fact["semantic_kind"] = kind
        fact["kind"] = "observation"
    return facts


def construct(request_path):
    request_path = Path(request_path).resolve()
    request = handoff.verify_request(request_path.parent)
    output = Path(request["output"])
    doc = document(request)
    if request["stage"] == "concept":
        engine = module("typed_concept_worker", SKILLS / "decision-concept-stage/scripts/synthesis.py")
        doc.pop("targets", None)
        doc["bounds"] = request["bounds"].get("synthesis", {})
        doc["prior_concepts"], prior_scopes = prior_definitions(request, "concepts", "concept", "concepts")
        doc["proof_patterns"] = [entry for value in input_objects(request, "proofs")
                                for entry in value.get("proof_patterns", [])]
        result = engine.synthesize(doc)
        result["prior_concepts"] = [{**definition, "evaluations": engine.evaluate(definition, doc)}
                                    for definition in doc["prior_concepts"]]
        candidates = result["candidates"]
        registry = [{"id": c["id"], "definition": {k: v for k, v in c.items()
                    if k not in ("id", "evaluations", "origins", "supported_case_ids")}}
                    for c in distinct_concepts(result["prior_concepts"] + candidates)]
        handoff.write(output / "synthesis.json", result)
        handoff.write(output / "synthesis-input.json", doc)
        handoff.write(output / "candidate-registry.json", registry)
        payload = {"synthesis": "synthesis.json", "execution_input": "synthesis-input.json", "registry": "candidate-registry.json",
                   "search_status": result["status"], "search": result["search"],
                   "unsupported": result["unsupported"], "aliases": len(result["aliases"]), "prior_theory_scopes": prior_scopes}
    elif request["stage"] == "rule":
        engine = module("typed_rule_worker", SKILLS / "decision-rule-stage/scripts/search.py")
        synthesis = artifact(request, "concept", "synthesis")
        candidates = distinct_concepts(synthesis.get("prior_concepts", []) + synthesis["candidates"])
        templates, prior_scopes = prior_definitions(request, "seeds", "rule", "templates")
        selectors = {}
        for value in input_objects(request, "operators"):
            for identity, slots in value.get("concept_slots", {}).items():
                handoff.ensure(identity not in selectors, "Duplicate concept-slot operator declaration")
                selectors[identity] = slots
        facts = observation_facts(doc["observations"])
        for candidate in candidates:
            types = [parameter["type"] for parameter in candidate["parameters"]]
            doc["schema"]["predicates"][candidate["id"]] = {"arguments": types, "role": "premise"}
            for index, value in enumerate(candidate["evaluations"]):
                arguments = [value["bindings"].get(p["name"]) for p in candidate["parameters"]]
                if any(argument is None for argument in arguments):
                    continue
                facts.append({"id": candidate["id"] + ":" + str(index), "case_id": value["case_id"],
                              "atom": {"predicate": candidate["id"], "arguments": arguments},
                              "value": value["value"], "evidence_ids": value["evidence_ids"], "kind": "concept",
                              "modality": "asserted", "uncertainty": "certain" if value["value"] != "unknown" else "unknown"})
        for template in templates:
            for slot, types in selectors.get(template["id"], {}).items():
                handoff.ensure(slot in template.get("slots", {}), "Concept selector must fill a declared template slot")
                choices = [c["id"] for c in candidates if [p["type"] for p in c["parameters"]] == types]
                handoff.ensure(choices, "No generated concept matches the declared slot; preserve this capability gap")
                template["slots"][slot] = sorted(choices)
        search_doc = {"schema": doc["schema"], "cases": doc["cases"], "facts": facts, "templates": templates,
                      "targets": doc.get("targets", []), "bounds": request["bounds"].get("rule_search", {})}
        result = engine.search(search_doc)
        handoff.write(output / "search-input.json", search_doc)
        handoff.write(output / "search.json", result)
        handoff.write(output / "candidate-registry.json", result["candidates"])
        payload = {"search": "search.json", "registry": "candidate-registry.json", "prior_theory_scopes": prior_scopes,
                   "search_status": result["status"], "target_checks": result["target_checks"],
                   "unsupported": result.get("errors", [])}
    else:
        raise ValueError("JSON constructors implement concept and rule workers only")
    # Executing every operation in a declared bounded search is completed work;
    # truncated/unvisited search remains an explicit diagnostic, never a pass.
    payload["constructor"] = VERSION
    handoff.write(output / "result.json", {"stage": request["stage"], "status": "complete",
                  "summary": "Executed the declared bounded JSON constructor; independent semantic review required.",
                  "payload": payload, "feedback": []})
    return payload


if __name__ == "__main__":
    try:
        print(json.dumps(construct(sys.argv[1]), indent=2))
    except (ValueError, OSError, KeyError, TypeError) as error:
        raise SystemExit(f"Constructor error: {error}")
