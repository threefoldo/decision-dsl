#!/usr/bin/env python3
"""Bounded, open-world typed concept synthesis (Python stdlib only).

API: ``synthesize(document) -> JSON-compatible dict`` and
``evaluate(definition, document) -> list[dict]``. CLI:
``python synthesis.py INPUT.json --output OUTPUT.json`` (``-`` means stdio).

Input contract (unknown/extra semantics are never inferred):
  schema.predicates: name -> {arguments: [type, ...], role: premise|outcome}
  schema.temporal_links: optional [{left_predicate, left_argument,
                                    right_predicate, right_argument}]
  observations: [{id, case_id, atom: {predicate,
                 arguments: [{type, value}, ...]}, evidence_ids: [str, ...],
                 value: true|false|null (default true),
                 modality: asserted|other (default asserted),
                 uncertainty: certain|other (default certain),
                 event_time: number|timezone-aware ISO8601|null,
                 utterance_time: number|timezone-aware ISO8601|null,
                 role: premise|outcome (default predicate role)}]
  cases: optional [case_id, ...], including cases without evidence. When supplied,
         observations outside this proposal scope are rejected.
  evidence_records: optional [{id, ...source fields...}]; these frozen source
      records are retained verbatim alongside observation_records for independent
      review. Evidence IDs may also refer to separately pinned source artifacts.
  prior_concepts: optional [{id, parameters: [{name, type}, ...], body: {
      atoms: [{kind: observation|concept, predicate, arguments: [variable, ...]}],
      temporal: [{op: before, left: atom_index, right: atom_index,
                  field: event_time|utterance_time}]}}]
  proof_patterns: optional [{id, case_id, observation_ids: [id, ...]}]. Supported
      proof material is a frozen ground-observation subgraph. Other proof formats
      are reported as unsupported, never interpreted as executable definitions.
  bounds: optional {max_body_size: 3, max_candidates: 100,
      max_ground_sets: 10000, max_observations: 10000,
      max_rows_per_case: 1000, max_variables: 12, max_dependency_depth: 8,
      temporal: true, time_field: event_time}.

Bodies are connected conjunctions. All distinct typed ground values become
parameters; there are no case/outcome constants, numeric comparisons, negation,
projection, or LLM-produced bodies. Atomic wrappers are aliases. Exact Boolean
observations with evidence, asserted modality and certain uncertainty can be true
or false; all other observations are unknown. No observation means unknown.
Only explicit schema role links and exact dates permit temporal synthesis. The
JSON evaluator is an adapter, not an implementation of the frozen Racket runtime.
There is no value cache: each call executes against its own input snapshot.
"""

import argparse
import copy
import hashlib
import itertools
import json
import math
import sys
from datetime import datetime, timezone

VERSION = "typed-conjunctions-1"
DEFAULT_BOUNDS = {
    "max_body_size": 3, "max_candidates": 100, "max_ground_sets": 10000,
    "max_observations": 10000, "max_rows_per_case": 1000,
    "max_variables": 12, "max_dependency_depth": 8,
    "temporal": True, "time_field": "event_time",
}


class SynthesisError(ValueError):
    """Invalid or unsupported mandatory input contract."""


def _json(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _hash(value):
    return hashlib.sha256(_json(value).encode()).hexdigest()


def _key(arg):
    return arg["type"], _json(arg["value"])


def _time(value):
    """Unknown/approximate dates remain unknown; zero is an actual numeric date."""
    if type(value) in (int, float) and math.isfinite(value):
        return "numeric", value
    if isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            if parsed.tzinfo is not None:
                return "iso8601", parsed.astimezone(timezone.utc).timestamp()
        except (ValueError, OverflowError):
            pass
    return None


def _connected(atoms):
    if not atoms:
        return False
    reached, variables = {0}, set(atoms[0]["arguments"])
    while True:
        added = {i for i, atom in enumerate(atoms)
                 if i not in reached and variables.intersection(atom["arguments"])}
        if not added:
            return len(reached) == len(atoms)
        reached.update(added)
        for i in added:
            variables.update(atoms[i]["arguments"])


def _canonical(atoms, types, temporal=(), parameter_order=None):
    """Exact alpha canonicalization, also canonicalizing conjunction order.

    At most four atoms are admitted, bounding this permutation algorithm. Choosing
    the minimum first-occurrence renaming across all atom orders is independent of
    the original variable names, observation order, and entity values.
    """
    best = None
    for order in itertools.permutations(range(len(atoms))):
        names = {name: "v" + str(i) for i, name in enumerate(parameter_order or [])}
        parameters = [{"name": names[name], "type": types[name]} for name in parameter_order or []]
        renamed = []
        for index in order:
            atom = atoms[index]
            args = []
            for old in atom["arguments"]:
                if old not in names:
                    names[old] = "v" + str(len(names))
                    parameters.append({"name": names[old], "type": types[old]})
                args.append(names[old])
            renamed.append({"kind": atom.get("kind", "observation"),
                            "predicate": atom["predicate"], "arguments": args})
        positions = {old: new for new, old in enumerate(order)}
        relations = sorted(({"op": "before", "left": positions[r["left"]],
                             "right": positions[r["right"]], "field": r["field"]}
                            for r in temporal), key=_json)
        result = {"parameters": parameters,
                  "body": {"atoms": renamed, "temporal": relations}}
        serialized = _json(result)
        if best is None or serialized < best[0]:
            best = serialized, result
    return best[1]


def _prepare(document):
    if not isinstance(document, dict) or not isinstance(document.get("schema"), dict):
        raise SynthesisError("document must contain schema.predicates")
    doc = copy.deepcopy(document)
    bounds = dict(DEFAULT_BOUNDS, **doc.get("bounds", {}))
    if set(bounds) - set(DEFAULT_BOUNDS):
        raise SynthesisError("unknown bounds: " + str(sorted(set(bounds) - set(DEFAULT_BOUNDS))))
    for key in DEFAULT_BOUNDS:
        if key not in ("temporal", "time_field"):
            if type(bounds[key]) is not int or bounds[key] < 1:
                raise SynthesisError(key + " must be a positive integer")
    if bounds["max_body_size"] > 4:
        raise SynthesisError("max_body_size > 4 is unsupported by exact alpha canonicalization")
    if type(bounds["temporal"]) is not bool or bounds["time_field"] not in ("event_time", "utterance_time"):
        raise SynthesisError("unsupported temporal bounds")
    schema = doc.get("schema", {}).get("predicates", {})
    if not isinstance(schema, dict) or not schema:
        raise SynthesisError("schema.predicates must be a nonempty object")
    for name, predicate in schema.items():
        if not isinstance(name, str) or not name or not isinstance(predicate, dict):
            raise SynthesisError("invalid predicate declaration")
        args = predicate.get("arguments")
        if not isinstance(args, list) or not args or any(not isinstance(t, str) or not t for t in args):
            raise SynthesisError(name + ": arguments must be a nonempty list of type names")
        if predicate.get("role", "premise") not in ("premise", "outcome"):
            raise SynthesisError(name + ": unsupported role")
    links = doc.get("schema", {}).get("temporal_links", [])
    for link in links:
        for side in ("left", "right"):
            p, i = link.get(side + "_predicate"), link.get(side + "_argument")
            if p not in schema or type(i) is not int or not 0 <= i < len(schema[p]["arguments"]):
                raise SynthesisError("invalid temporal role link")
        if (schema[link["left_predicate"]]["arguments"][link["left_argument"]] !=
                schema[link["right_predicate"]]["arguments"][link["right_argument"]]):
            raise SynthesisError("temporal role link has unequal types")
    observations = doc.get("observations", [])
    if not isinstance(observations, list) or len(observations) > bounds["max_observations"]:
        raise SynthesisError("observations exceed declared input bound or are not a list")
    cases = doc.get("cases")
    if cases is not None and (not isinstance(cases, list) or any(not isinstance(c, str) or not c for c in cases)):
        raise SynthesisError("cases must be a list of nonempty case IDs")
    ids, admitted, excluded = set(), [], []
    for obs in observations:
        if not isinstance(obs, dict) or not isinstance(obs.get("id"), str) or not obs["id"]:
            raise SynthesisError("observation requires a nonempty id")
        if obs["id"] in ids:
            raise SynthesisError("duplicate observation id: " + obs["id"])
        ids.add(obs["id"])
        if not isinstance(obs.get("case_id"), str) or not obs["case_id"]:
            raise SynthesisError("observation requires case_id")
        if cases is not None and obs["case_id"] not in cases:
            raise SynthesisError("observation outside declared proposal cases: " + obs["id"])
        atom = obs.get("atom", {})
        p, args = atom.get("predicate"), atom.get("arguments")
        if p not in schema or not isinstance(args, list) or len(args) != len(schema[p]["arguments"]):
            raise SynthesisError("unknown predicate or wrong arity: " + obs["id"])
        for arg, expected in zip(args, schema[p]["arguments"]):
            if not isinstance(arg, dict) or arg.get("type") != expected or "value" not in arg or arg["value"] is None:
                raise SynthesisError("typed non-null argument required: " + obs["id"])
            if isinstance(arg["value"], (dict, list)):
                raise SynthesisError("argument values must be JSON scalars: " + obs["id"])
            _json(arg["value"])
        evidence = obs.get("evidence_ids", [])
        if not isinstance(evidence, list) or any(not isinstance(e, str) or not e for e in evidence):
            raise SynthesisError("evidence_ids must be strings: " + obs["id"])
        obs["evidence_ids"] = sorted(set(evidence))
        if obs.get("value", True) is not None and type(obs.get("value", True)) is not bool:
            raise SynthesisError("observation value must be Boolean or null")
        role = obs.get("role", schema[p].get("role", "premise"))
        if role not in ("premise", "outcome"):
            raise SynthesisError("unsupported observation role")
        if role == "outcome" or schema[p].get("role") == "outcome":
            excluded.append({"id": obs["id"], "reason": "outcome_is_not_a_premise"})
        else:
            admitted.append(obs)
    doc["observations"] = sorted(admitted, key=lambda o: (o["case_id"], o["id"]))
    doc["cases"] = sorted(set(cases if cases is not None else [o["case_id"] for o in observations]))
    doc["bounds"], doc["excluded"] = bounds, excluded
    evidence_records = doc.get("evidence_records", [])
    if (not isinstance(evidence_records, list) or any(not isinstance(r, dict)
            or not isinstance(r.get("id"), str) or not r["id"] for r in evidence_records)
            or len({r["id"] for r in evidence_records}) != len(evidence_records)):
        raise SynthesisError("evidence_records require unique nonempty ids")
    doc["evidence_records"] = sorted(evidence_records, key=lambda r: r["id"])
    if not isinstance(doc.get("proof_patterns", []), list):
        raise SynthesisError("proof_patterns must be a list")
    prior = doc.get("prior_concepts", [])
    if not isinstance(prior, list):
        raise SynthesisError("prior_concepts must be a list")
    concepts = {}
    for concept in prior:
        if not isinstance(concept, dict) or not isinstance(concept.get("id"), str) or not concept["id"]:
            raise SynthesisError("prior concept requires id")
        if concept["id"] in concepts:
            raise SynthesisError("duplicate prior concept id")
        concepts[concept["id"]] = concept
    for concept in concepts.values():
        _validate_definition(concept, schema, concepts, links, bounds)
    fingerprints, depths = {}, {}

    def visit(name, active):
        if name in active:
            raise SynthesisError("cyclic concept dependency: " + name)
        if name in fingerprints:
            return
        c = concepts[name]
        deps = sorted({a["predicate"] for a in c["body"]["atoms"] if a.get("kind", "observation") == "concept"})
        for dep in deps:
            visit(dep, active | {name})
        depths[name] = 1 + max((depths[d] for d in deps), default=0)
        if depths[name] > bounds["max_dependency_depth"]:
            raise SynthesisError("prior concept exceeds dependency depth bound")
        canonical = _canonical(c["body"]["atoms"], {p["name"]: p["type"] for p in c["parameters"]},
                               c["body"].get("temporal", []), [p["name"] for p in c["parameters"]])
        # Pin the positional calling convention, independent of variable spelling.
        fingerprints[name] = _hash({"definition": canonical,
                                    "dependencies": {d: fingerprints[d] for d in deps}})
    for name in sorted(concepts):
        visit(name, set())
    doc["concepts"], doc["fingerprints"], doc["depths"] = concepts, fingerprints, depths
    return doc


def _role_link(left, right, links):
    if left.get("kind", "observation") != "observation" or right.get("kind", "observation") != "observation":
        return False
    for link in links:
        for a, b in ((left, right), (right, left)):
            if a["predicate"] == link["left_predicate"] and b["predicate"] == link["right_predicate"]:
                if a["arguments"][link["left_argument"]] == b["arguments"][link["right_argument"]]:
                    return True
    return False


def _validate_definition(definition, schema, concepts, links, bounds):
    params = definition.get("parameters", [])
    if not isinstance(params, list) or any(not isinstance(p, dict) or not isinstance(p.get("name"), str)
                                           or not isinstance(p.get("type"), str) for p in params):
        raise SynthesisError("invalid concept parameters")
    types = {p["name"]: p["type"] for p in params}
    if len(types) != len(params) or len(types) > bounds["max_variables"]:
        raise SynthesisError("duplicate parameters or variable bound exceeded")
    body = definition.get("body", {})
    atoms = body.get("atoms", [])
    if (not isinstance(atoms, list) or not 1 <= len(atoms)
            or len(atoms) + len(body.get("temporal", [])) > bounds["max_body_size"]):
        raise SynthesisError("concept body exceeds declared size bound")
    used = set()
    for atom in atoms:
        kind, p = atom.get("kind", "observation"), atom.get("predicate")
        if kind == "observation" and p in schema:
            if schema[p].get("role") == "outcome":
                raise SynthesisError("outcome predicate in concept premise")
            signature = schema[p]["arguments"]
        elif kind == "concept" and p in concepts:
            signature = [a["type"] for a in concepts[p].get("parameters", [])]
        else:
            raise SynthesisError("unknown atom predicate/kind")
        args = atom.get("arguments")
        if not isinstance(args, list) or len(args) != len(signature):
            raise SynthesisError("concept atom has wrong arity")
        for name, t in zip(args, signature):
            if not isinstance(name, str) or types.get(name) != t:
                raise SynthesisError("concept variable type mismatch")
            used.add(name)
    if used != set(types) or not _connected(atoms):
        raise SynthesisError("concept must use every parameter and have a connected body")
    for relation in body.get("temporal", []):
        l, r = relation.get("left"), relation.get("right")
        if (relation.get("op") != "before" or relation.get("field") not in ("event_time", "utterance_time")
                or type(l) is not int or type(r) is not int or not 0 <= l < len(atoms)
                or not 0 <= r < len(atoms) or l == r):
            raise SynthesisError("unsupported temporal expression")
        if not _role_link(atoms[l], atoms[r], links):
            raise SynthesisError("temporal expression lacks explicit typed role link")


def _observation_row(obs):
    missing = []
    if not obs["evidence_ids"]:
        missing.append("missing_evidence")
    if obs.get("modality", "asserted") != "asserted":
        missing.append("modality:" + str(obs.get("modality")))
    if obs.get("uncertainty", "certain") != "certain":
        missing.append("uncertainty:" + str(obs.get("uncertainty")))
    value = obs.get("value", True)
    if value is None:
        missing.append("unknown_observation_value")
    disposition = "unknown" if missing else ("true" if value else "false")
    return {"kind": "observation", "predicate": obs["atom"]["predicate"],
            "arguments": obs["atom"]["arguments"], "case_id": obs["case_id"],
            "value": disposition, "evidence_ids": obs["evidence_ids"],
            "observation_ids": [obs["id"]], "missing": missing,
            "qualifications": [{"observation_id": obs["id"],
                "modality": obs.get("modality", "asserted"),
                "uncertainty": obs.get("uncertainty", "certain"),
                "event_time": obs.get("event_time"), "utterance_time": obs.get("utterance_time")}],
            "event_time": obs.get("event_time"), "utterance_time": obs.get("utterance_time")}


def _truth(values):
    if "false" in values:
        return "false"
    return "unknown" if "unknown" in values else "true"


def _evaluate(definition, doc, material):
    atoms = definition["body"]["atoms"]
    records = []
    for case in doc["cases"]:
        states = []
        truncated = False
        # Anchor once on each atom. A single left join would omit a requested
        # product that lacks stock whenever a different product has stock.
        for anchor in range(len(atoms)):
            partial = [({}, [None] * len(atoms))]
            order = [anchor] + [i for i in range(len(atoms)) if i != anchor]
            for index in order:
                atom = atoms[index]
                pool = [r for r in material.get(case, []) if r["kind"] == atom.get("kind", "observation")
                        and r["predicate"] == atom["predicate"]]
                next_states = []
                for binding, matched in partial:
                    compatible = []
                    for row in pool:
                        extended = dict(binding)
                        valid = True
                        for variable, arg in zip(atom["arguments"], row["arguments"]):
                            if variable in extended and _key(extended[variable]) != _key(arg):
                                valid = False
                                break
                            extended[variable] = arg
                        if valid:
                            match = list(matched)
                            match[index] = row
                            compatible.append((extended, match))
                    if not compatible:
                        compatible = [(binding, matched)]
                    next_states.extend(compatible)
                    if len(next_states) > doc["bounds"]["max_rows_per_case"]:
                        truncated = True
                        next_states = next_states[:doc["bounds"]["max_rows_per_case"]]
                        break
                partial = next_states
            states.extend(partial)
        case_records = []
        for bindings, matched in states:
            values, missing, evidence, obs_ids, qualifications = [], [], set(), set(), []
            for index, row in enumerate(matched):
                if row is None:
                    values.append("unknown")
                    missing.append({"atom": index, "reason": "missing_observation"})
                else:
                    values.append(row["value"])
                    evidence.update(row["evidence_ids"])
                    obs_ids.update(row["observation_ids"])
                    qualifications.extend(row["qualifications"])
                    missing.extend({"atom": index, "reason": reason} for reason in row["missing"])
            for relation in definition["body"].get("temporal", []):
                left, right = matched[relation["left"]], matched[relation["right"]]
                ltime = _time(left.get(relation["field"])) if left else None
                rtime = _time(right.get(relation["field"])) if right else None
                if (left is None or right is None or left["value"] != "true" or right["value"] != "true"
                        or ltime is None or rtime is None or ltime[0] != rtime[0]):
                    values.append("unknown")
                    missing.append({"temporal": relation, "reason": "missing_or_incomparable_exact_time"})
                else:
                    values.append("true" if ltime[1] < rtime[1] else "false")
            record = {"case_id": case,
                      "bindings": {p["name"]: bindings.get(p["name"]) for p in definition["parameters"]},
                      "value": _truth(values), "evidence_ids": sorted(evidence),
                      "observation_ids": sorted(obs_ids), "missing": missing,
                      "qualifications": sorted({_json(q): q for q in qualifications}.values(), key=_json)}
            case_records.append(record)
        unique = {_json(r): r for r in case_records}
        if len(unique) > doc["bounds"]["max_rows_per_case"]:
            truncated = True
        records.extend(unique[k] for k in sorted(unique)[:doc["bounds"]["max_rows_per_case"]])
        if truncated:
            records.append({"case_id": case, "bindings": {}, "value": "unknown",
                            "evidence_ids": [], "observation_ids": [], "qualifications": [],
                            "missing": [{"reason": "evaluation_row_bound", "unvisited": "unknown"}]})
    return records


def _material(doc):
    material = {c: [] for c in doc["cases"]}
    for obs in doc["observations"]:
        material[obs["case_id"]].append(_observation_row(obs))
    pending = set(doc["concepts"])
    doc["material_gaps"] = []
    while pending:
        for name in sorted(pending):
            concept = doc["concepts"][name]
            deps = {a["predicate"] for a in concept["body"]["atoms"] if a.get("kind", "observation") == "concept"}
            if deps & pending:
                continue
            for result in _evaluate(concept, doc, material):
                if any(m["reason"] == "evaluation_row_bound" for m in result["missing"]):
                    doc["material_gaps"].append({"reason": "prior_evaluation_row_bound", "concept_id": name,
                                                 "case_id": result["case_id"]})
                args = [result["bindings"].get(p["name"]) for p in concept["parameters"]]
                # A partial/unbound result remains an evaluation record, not an
                # invented ground entity that can seed another candidate.
                if any(arg is None for arg in args):
                    continue
                material[result["case_id"]].append({
                    "kind": "concept", "predicate": name, "arguments": args,
                    "case_id": result["case_id"], "value": result["value"],
                    "evidence_ids": result["evidence_ids"], "observation_ids": result["observation_ids"],
                    "missing": [m["reason"] for m in result["missing"]],
                    "qualifications": result["qualifications"],
                    "event_time": None, "utterance_time": None})
            pending.remove(name)
            break
    for case, rows in material.items():
        material[case] = sorted({_json(r): r for r in rows}.values(), key=_json)
    return material


def evaluate(definition, document):
    """Execute a definition against fresh typed evidence; no absence-to-false rule."""
    doc = _prepare(document)
    _validate_definition(definition, doc["schema"]["predicates"], doc["concepts"],
                         doc["schema"].get("temporal_links", []), doc["bounds"])
    deps = {a["predicate"] for a in definition["body"]["atoms"] if a.get("kind", "observation") == "concept"}
    if "dependencies" in definition and definition["dependencies"] != {d: doc["fingerprints"][d] for d in sorted(deps)}:
        raise SynthesisError("definition dependency hashes are stale; synthesize a new revision")
    return _evaluate(definition, doc, _material(doc))


def _definition(rows, doc, temporal=()):
    types, atoms = {}, []
    for row in rows:
        args = []
        for arg in row["arguments"]:
            key = _key(arg)
            types[key] = arg["type"]
            args.append(key)
        atoms.append({"kind": row["kind"], "predicate": row["predicate"], "arguments": args})
    # Duplicate source reports cannot turn an atomic wrapper into a composition.
    if len({_json(atom) for atom in atoms}) != len(atoms):
        return None
    if len(types) > doc["bounds"]["max_variables"] or not _connected(atoms):
        return None
    canonical = _canonical(atoms, types, temporal)
    deps = sorted({a["predicate"] for a in atoms if a["kind"] == "concept"})
    dependency_hashes = {d: doc["fingerprints"][d] for d in deps}
    depth = 1 + max((doc["depths"][d] for d in deps), default=0)
    if depth > doc["bounds"]["max_dependency_depth"]:
        return None
    signature = dict(canonical, dependencies=dependency_hashes)
    canonical.update({"id": "c_" + _hash(signature)[:20], "dependencies": dependency_hashes,
                      "depth": depth, "size": len(atoms) + len(temporal),
                      "expanded_size": _expanded_size(atoms, doc) + len(temporal),
                      "output_type": "Boolean", "missing_evidence": "unknown"})
    return canonical


def _expanded_size(atoms, doc):
    total = 0
    for atom in atoms:
        if atom.get("kind", "observation") == "observation":
            total += 1
        else:
            body = doc["concepts"][atom["predicate"]]["body"]
            total += _expanded_size(body["atoms"], doc) + len(body.get("temporal", []))
    return total


def _proofs(doc):
    proofs, unsupported = [], []
    obs = {o["id"]: o for o in doc["observations"]}
    for index, pattern in enumerate(doc.get("proof_patterns", [])):
        identity = pattern.get("id", "proof-" + str(index)) if isinstance(pattern, dict) else "proof-" + str(index)
        reason = None
        if not isinstance(pattern, dict) or set(pattern) != {"id", "case_id", "observation_ids"}:
            reason = "only_ground_observation_subgraphs_supported"
        elif not isinstance(pattern["id"], str) or not isinstance(pattern["observation_ids"], list) or not pattern["observation_ids"]:
            reason = "invalid_ground_observation_subgraph"
        elif any(not isinstance(i, str) or i not in obs for i in pattern["observation_ids"]):
            reason = "unknown_or_excluded_observation_in_proof"
        elif any(obs[i]["case_id"] != pattern["case_id"] for i in pattern["observation_ids"]):
            reason = "cross_case_proof_links_unsupported"
        if reason:
            unsupported.append({"id": identity, "reason": reason})
        else:
            proofs.append({"id": identity, "case_id": pattern["case_id"],
                           "observation_ids": sorted(set(pattern["observation_ids"]))})
    return sorted(proofs, key=_json), sorted(unsupported, key=_json)


def synthesize(document):
    """Deterministically enumerate connected bodies from permitted ground material.

    Search uses size-first enumeration then sorted case/row order. A ground-set
    bound limits inspected subsets, and a separate candidate bound limits unique
    compositions. Atomic aliases never spend the composition budget. Proof
    subgraphs annotate eligible proposal material; they introduce no inferred
    facts. Truncation reports unvisited ground sets rather than claiming exhaustion.
    """
    doc = _prepare(document)
    bounds, material = doc["bounds"], _material(doc)
    proofs, unsupported = _proofs(doc)
    unsupported.extend(doc["material_gaps"])
    aliases, candidates = {}, {}
    visited, stop_reason = 0, None

    def record(definition, rows, destination):
        if definition is None:
            return
        identity = definition["id"]
        if identity not in destination:
            definition["origins"] = []
            destination[identity] = definition
        observation_ids = sorted({o for r in rows for o in r["observation_ids"]})
        origin = {"case_id": rows[0]["case_id"], "observation_ids": observation_ids,
                  "proof_ids": [p["id"] for p in proofs if p["case_id"] == rows[0]["case_id"]
                                and set(observation_ids) <= set(p["observation_ids"])]}
        if origin not in destination[identity]["origins"]:
            destination[identity]["origins"].append(origin)

    for case in doc["cases"]:
        for row in material[case]:
            definition = _definition([row], doc)
            if definition:
                definition["equivalence"] = "exact_atomic_wrapper"
                record(definition, [row], aliases)

    total_ground_sets = sum(sum(math.comb(len(rows), size) for size in range(2, bounds["max_body_size"] + 1)
                                if size <= len(rows)) for rows in material.values())
    for size in range(2, bounds["max_body_size"] + 1):
        for case in doc["cases"]:
            for rows in itertools.combinations(material[case], size):
                if visited >= bounds["max_ground_sets"]:
                    stop_reason = "max_ground_sets"
                    break
                visited += 1
                definition = _definition(rows, doc)
                if definition is None:
                    continue
                variants = [definition]
                if bounds["temporal"] and size < bounds["max_body_size"]:
                    for left, right in itertools.combinations(range(len(rows)), 2):
                        a, b = rows[left], rows[right]
                        # A modal/uncertain/non-evidenced time is not a supported
                        # premise for discovering an ordered relation.
                        if a["value"] != "true" or b["value"] != "true":
                            continue
                        linked_a = dict(a, arguments=[_key(x) for x in a["arguments"]])
                        linked_b = dict(b, arguments=[_key(x) for x in b["arguments"]])
                        if not _role_link(linked_a, linked_b, doc["schema"].get("temporal_links", [])):
                            continue
                        ta, tb = _time(a.get(bounds["time_field"])), _time(b.get(bounds["time_field"]))
                        if ta is None or tb is None or ta[0] != tb[0] or ta[1] == tb[1]:
                            continue
                        before, after = (left, right) if ta[1] < tb[1] else (right, left)
                        temporal = [{"op": "before", "left": before, "right": after,
                                     "field": bounds["time_field"]}]
                        variant = _definition(rows, doc, temporal)
                        if variant:
                            variants.append(variant)
                for variant in variants:
                    if variant["id"] not in candidates and len(candidates) >= bounds["max_candidates"]:
                        stop_reason = "max_candidates"
                        break
                    record(variant, rows, candidates)
                if stop_reason:
                    break
            if stop_reason:
                break
        if stop_reason:
            break
    for group in (aliases, candidates):
        for definition in group.values():
            definition["origins"].sort(key=_json)
            definition["evaluations"] = _evaluate(definition, doc, material)
            definition["supported_case_ids"] = sorted({r["case_id"] for r in definition["evaluations"] if r["value"] == "true"})
    row_truncations = sum(1 for group in (aliases, candidates) for c in group.values()
                          for r in c["evaluations"] if any(m["reason"] == "evaluation_row_bound" for m in r["missing"]))
    if row_truncations:
        unsupported.append({"reason": "bounded_evaluations", "truncated_case_evaluations": row_truncations})
    return {"generator": VERSION, "status": "partial" if stop_reason or row_truncations or doc["material_gaps"] else "complete",
            "input_digest": _hash(document), "dependency_hashes": doc["fingerprints"],
            "cache": {"enabled": False, "fresh_execution": True},
            "bounds": bounds, "aliases": sorted(aliases.values(), key=lambda d: d["id"]),
            "candidates": sorted(candidates.values(), key=lambda d: (d["size"], d["id"])),
            "observation_records": doc["observations"], "evidence_records": doc["evidence_records"],
            "excluded_observations": sorted(doc["excluded"], key=_json),
            "proof_patterns": proofs, "unsupported": unsupported,
            "search": {"material_rows": sum(map(len, material.values())),
                       "ground_sets_visited": visited, "ground_sets_total": total_ground_sets,
                       "unvisited_ground_sets": total_ground_sets - visited,
                       "unvisited_variants": "unknown" if stop_reason == "max_candidates" else 0,
                       "stop_reason": stop_reason, "alias_count": len(aliases),
                       "composition_count": len(candidates)}}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", help="JSON document path, or - for stdin")
    parser.add_argument("--output", default="-", help="result JSON path, or - for stdout")
    args = parser.parse_args(argv)
    try:
        if args.input == "-":
            document = json.load(sys.stdin)
        else:
            with open(args.input, encoding="utf-8") as source:
                document = json.load(source)
        result = synthesize(document)
        serialized = json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n"
        if args.output == "-":
            sys.stdout.write(serialized)
        else:
            with open(args.output, "w", encoding="utf-8") as output:
                output.write(serialized)
    except (SynthesisError, OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(2, "synthesis: " + str(error) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
