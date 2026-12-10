#!/usr/bin/env python3
"""Real constructor/cycle integration with explicitly supplied synthetic semantics.

The fixture observation and review subprocesses supply labelled invented records
and gate judgments. Actual executable concept bodies and rule proofs are produced
by constructors.py, synthesis.py, and search.py; no LLM or network is involved.
"""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cycle
handoff = cycle.handoff


def typed(kind, value):
    return {"type": kind, "value": value}


def atom(predicate, arguments):
    return {"predicate": predicate, "arguments": arguments}


def observation(identity, case, predicate, args, **extra):
    return {"id": identity, "case_id": case, "atom": atom(predicate, args),
            "evidence_ids": ["synthetic:" + identity], **extra}


def logistics():
    schema = {"predicates": {
        "stocked": {"arguments": ["Warehouse", "Product"]},
        "requested": {"arguments": ["Customer", "Product"]},
        "ships": {"arguments": ["Warehouse", "Customer", "Product"], "role": "outcome", "scope_arguments": [0, 1, 2]}}}
    rows = []
    cases = ["delivery", "refused", "unknown", "missing", "hypothetical"]
    for case in cases:
        rows.append(observation(case + ":stock", case, "stocked", [typed("Warehouse", "north"), typed("Product", "bolts")]))
        rows.append(observation(case + ":request", case, "requested", [typed("Customer", "ann"), typed("Product", "bolts")]))
    rows[2]["value"] = False
    rows[4]["value"] = None
    rows[6]["evidence_ids"] = []
    rows[8]["modality"] = "hypothetical"
    target = atom("ships", [typed("Warehouse", "north"), typed("Customer", "ann"), typed("Product", "bolts")])
    document = {"schema": schema, "cases": cases, "observations": rows,
                "targets": [{"id": c + ":target", "case_id": c, "atom": copy.deepcopy(target)} for c in cases],
                "evidence_records": [{"id": "synthetic:" + row["id"], "text": "Invented logistics fact " + row["id"]} for row in rows]}
    template = {"id": "dispatch", "meaning": "Dispatch the requested product from a stocked warehouse",
                "parameters": [{"name": "c", "type": "Customer"}, {"name": "p", "type": "Product"}, {"name": "w", "type": "Warehouse"}],
                "premises": [atom("$linked", ["c", "p", "w"])],
                "head": atom("ships", ["w", "c", "p"]), "slots": {"linked": ["requested"]}}
    operators = {"concept_slots": {"dispatch": {"linked": ["Customer", "Product", "Warehouse"]}}}
    return document, [template], operators


def commitments():
    schema = {"predicates": {
        "promised": {"arguments": ["Person", "Commitment"]},
        "completed": {"arguments": ["Person", "Occurrence"]},
        "fulfills": {"arguments": ["Commitment", "Occurrence"]},
        "satisfied": {"arguments": ["Person", "Commitment"], "role": "outcome", "scope_arguments": [0, 1]}}}
    person, commitment, event = typed("Person", "alice"), typed("Commitment", "task-1"), typed("Occurrence", "task-1")
    rows = []
    for case in ("linked", "unlinked"):
        rows.extend([observation(case + ":promise", case, "promised", [person, commitment]),
                     observation(case + ":event", case, "completed", [person, event])])
    rows.append(observation("fulfillment", "linked", "fulfills", [commitment, event]))
    targets = [{"id": c + ":target", "case_id": c, "atom": atom("satisfied", [person, commitment])} for c in ("linked", "unlinked")]
    template = {"id": "satisfaction", "meaning": "An explicitly linked occurrence fulfills the particular commitment",
                "parameters": [{"name": "p", "type": "Person"}, {"name": "o", "type": "Occurrence"}, {"name": "c", "type": "Commitment"}],
                "premises": [atom("$linked", ["p", "o", "c"]), atom("fulfills", ["c", "o"])],
                "head": atom("satisfied", ["p", "c"]), "slots": {"linked": ["completed"]}}
    return {"schema": schema, "cases": ["linked", "unlinked"], "observations": rows, "targets": targets}, [template], {
        "concept_slots": {"satisfaction": {"linked": ["Person", "Occurrence", "Commitment"]}}}


def fixture_worker(request_path):
    """Supply explicit fixture extraction/review; never executable candidates."""
    request = handoff.read(Path(request_path))
    output = Path(request["output"])
    result = {"stage": request["stage"], "status": "complete", "summary": "Explicit synthetic fixture provider; not semantic discovery", "payload": {}, "feedback": []}
    if request["stage"] == "observation":
        store = handoff.read(Path(request["inputs"]["source"][0]["path"]))["synthetic_semantic_store"]
        handoff.write(output / "semantic-store.json", store)
        result["payload"]["semantic_store"] = "semantic-store.json"
    elif request["stage"] == "evaluation":
        source = request["inputs"]["source"][0]
        evidence = {"path": source["path"], "sha256": source["sha256"], "locator": "explicit synthetic policy fixture"}
        result["payload"]["gate"] = {"phase": request["phase"], "reviewer": "explicit-synthetic-review-provider",
            "checks": {name: {"status": "pass", "evidence": [evidence]} for name in cycle.GATES[request["phase"]]}}
        scenario = handoff.read(Path(request["inputs"]["scenario"][0]["path"]))
        if request["phase"] == "explanation" and scenario.get("register_synthetic_theory"):
            entries = []
            for kind in ("concept", "rule"):
                parent = Path(request["upstream"][kind]["output"])
                artifact = parent / "candidate-registry.json"
                candidate = handoff.read(artifact)[0]
                ref = {"path": str(artifact), "sha256": handoff.digest(artifact), "locator": candidate["id"]}
                diagnostic = parent / ("synthesis.json" if kind == "concept" else "search.json")
                probes = {"path": str(diagnostic), "sha256": handoff.digest(diagnostic),
                          "locator": "explicit synthetic cross-case positive, false, missing and unknown probes"}
                entries.append({"id": candidate["id"], "kind": kind, "definition": candidate["definition"],
                                "artifact": ref, "scope": {"domain": "synthetic-logistics", "cases": ["delivery"]},
                                "dependencies": [evidence],
                                "checks": {name: {"status": "pass", "evidence": [evidence, ref, probes]} for name in cycle.THEORY_CHECKS}})
            result["payload"]["theory_candidates"] = entries
    else:
        raise ValueError("Fixture provider supplies extraction/review only")
    handoff.write(output / "result.json", result)


class ConstructorIntegrationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.counter = 0

    def initialize(self, fixture=None, store_change=None, synthesis_bounds=None, operators_change=None,
                   prior_registry=None, register_theory=False):
        self.counter += 1
        base = self.base / str(self.counter)
        base.mkdir()
        document, templates, operators = copy.deepcopy(fixture or logistics())
        vocabulary = {"schema": copy.deepcopy(document["schema"])}
        if store_change:
            store_change(document)
        if operators_change:
            operators_change(operators)
        inputs = {}
        data = {"source": {"synthetic_semantic_store": document},
                "scenario": {"synthetic": True, "register_synthetic_theory": register_theory},
                "vocabulary": vocabulary, "seeds": {"templates": templates}, "operators": operators,
                "primitives": {"synthetic": True}, "runtime": {"synthetic": True}, "checks": {"synthetic": "protected independent checks"}}
        if prior_registry is not None:
            data["concepts"] = copy.deepcopy(prior_registry)
            data["seeds"] = copy.deepcopy(prior_registry)
            data["operators"] = {}
        for category, value in data.items():
            path = base / (category + ".json")
            handoff.write(path, value)
            inputs[category] = [str(path)]
        provider = [sys.executable, str(Path(__file__).resolve()), "--fixture-worker", "{request}"]
        constructor = [sys.executable, str(HERE / "constructors.py"), "{request}"]
        config = {"mode": "reconstruction", "inputs": inputs,
                  "splits": {"propose": (fixture or logistics())[0]["cases"], "validate": ["protected-validation"], "test": ["protected-test"]},
                  "bounds": {"max_iterations": 2, "max_dispatches": 12, "worker_timeout_seconds": 20,
                             "synthesis": synthesis_bounds or {"max_body_size": 2, "max_candidates": 30}},
                  "workers": {"observation": provider, "concept": constructor, "rule": constructor,
                              "representation": provider, "explanation": provider}}
        config_path = base / "config.json"
        handoff.write(config_path, config)
        run = base / "run"
        cycle.initialize(run, config_path)
        return run

    def run_to_end(self, run):
        result = subprocess.run([sys.executable, str(HERE / "cycle.py"), "run", str(run)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def output(self, run, stage, name):
        return handoff.read(run / "stages" / stage / "r0001" / "output" / name)

    def test_composed_concept_is_actually_consumed_by_rule_and_proof(self):
        run = self.initialize()
        self.assertEqual(self.run_to_end(run)["status"], "complete")
        synthesis = self.output(run, "concept", "synthesis.json")
        search_input = self.output(run, "rule", "search-input.json")
        search = self.output(run, "rule", "search.json")
        composed = [c for c in synthesis["candidates"] if sorted(a["predicate"] for a in c["body"]["atoms"]) == ["requested", "stocked"]]
        self.assertEqual(len(composed), 1)
        candidate = composed[0]
        self.assertIn(candidate["id"], search_input["templates"][0]["slots"]["linked"])
        self.assertEqual(search["target_checks"][0]["case_id"], "delivery")
        self.assertEqual(search["target_checks"][0]["value"], "reconstructed")
        delivery = next(c for c in search["cases"] if c["case_id"] == "delivery")
        inference = [p for p in delivery["proofs"] if p["kind"] == "rule"]
        self.assertTrue(inference)
        self.assertTrue(all(p["evidence_ids"] == ["synthetic:delivery:request", "synthetic:delivery:stock"] for p in inference))
        generated_facts = [f for f in delivery["facts"] if f["atom"]["predicate"] == candidate["id"]]
        self.assertTrue(any(f["id"] in p["dependencies"] for f in generated_facts for p in inference))
        invocations = [handoff.read(p)["argv"] for p in (run / "executions").glob("*/invocation.json")]
        self.assertEqual(sum(str(HERE / "constructors.py") in argv for argv in invocations), 2)

    def test_false_missing_unknown_and_hypothetical_facts_never_become_positive(self):
        run = self.initialize()
        self.assertEqual(self.run_to_end(run)["status"], "complete")
        search = self.output(run, "rule", "search.json")
        checks = {c["case_id"]: c for c in search["target_checks"]}
        for case in ("refused", "unknown", "missing", "hypothetical"):
            with self.subTest(case=case):
                self.assertEqual(checks[case]["value"], "unknown")
                trace = next(c for c in search["cases"] if c["case_id"] == case)
                self.assertFalse(any(f["atom"]["predicate"] == "ships" for f in trace["facts"]))
        synthesis = self.output(run, "concept", "synthesis.json")
        candidate = synthesis["candidates"][0]
        values = {v["case_id"]: v["value"] for v in candidate["evaluations"]}
        self.assertEqual(values["refused"], "false")
        self.assertEqual([values[c] for c in ("unknown", "missing", "hypothetical")], ["unknown"] * 3)

    def test_semantic_kinds_preserve_source_and_reach_direct_rules_without_upgrading_evidence(self):
        document, _, _ = logistics()
        for row in document["observations"]:
            row["kind"] = "state" if row["atom"]["predicate"] == "stocked" else "action"
            row["source_words"] = "Invented source words: " + row["id"]
        parameters = [{"name": name, "type": kind} for name, kind in
                      (("w", "Warehouse"), ("c", "Customer"), ("p", "Product"))]
        template = {"id": "direct-dispatch", "meaning": "Explicit synthetic direct-premise control",
                    "parameters": parameters,
                    "premises": [atom("stocked", ["w", "p"]), atom("requested", ["c", "p"])],
                    "head": atom("ships", ["w", "c", "p"])}
        run = self.initialize((document, [template], {}))
        self.assertEqual(self.run_to_end(run)["status"], "complete")
        search = self.output(run, "rule", "search.json")
        self.assertEqual(search["errors"], [])
        self.assertEqual({t["case_id"]: t["value"] for t in search["target_checks"]},
                         {c: "reconstructed" if c == "delivery" else "unknown" for c in document["cases"]})
        original = self.output(run, "observation", "semantic-store.json")["observations"]
        self.assertEqual(original, document["observations"])
        adapted = {f["id"]: f for f in self.output(run, "rule", "search-input.json")["facts"]}
        for source in original:
            fact = copy.deepcopy(adapted[source["id"]])
            self.assertEqual(fact.pop("semantic_kind"), source["kind"])
            self.assertEqual(fact.pop("kind"), "observation")
            self.assertEqual(fact, {k: v for k, v in source.items() if k != "kind"})
        delivery = next(c for c in search["cases"] if c["case_id"] == "delivery")
        self.assertTrue(any(p["kind"] == "rule" and
                            p["evidence_ids"] == ["synthetic:delivery:request", "synthetic:delivery:stock"]
                            for p in delivery["proofs"]))

    def test_conflicting_semantic_kinds_and_forged_origin_fail_explicitly(self):
        for fields, reason in [({"kind": "action", "semantic_kind": "state"}, "conflicting semantic kind"),
                               ({"kind": "concept"}, "cannot claim concept provenance")]:
            with self.subTest(fields=fields):
                run = self.initialize(store_change=lambda doc: doc["observations"][0].update(fields))
                self.assertEqual(self.run_to_end(run)["status"], "worker_failed")
                self.assertIn(reason, (run / "executions/00004/stderr.txt").read_text())

    def test_target_replacement_leaves_exact_generated_definitions_facts_and_proofs_unchanged(self):
        first = self.initialize()
        second = self.initialize(store_change=lambda doc: [target["atom"]["arguments"][1].update(value="ben") for target in doc["targets"]])
        for run in (first, second):
            self.assertEqual(self.run_to_end(run)["status"], "complete")
        self.assertEqual(self.output(first, "concept", "synthesis.json"), self.output(second, "concept", "synthesis.json"))
        a, b = self.output(first, "rule", "search.json"), self.output(second, "rule", "search.json")
        self.assertEqual(a["candidates"], b["candidates"])
        self.assertEqual(a["cases"], b["cases"])
        self.assertNotEqual(a["target_checks"], b["target_checks"])
        input_a, input_b = self.output(first, "rule", "search-input.json"), self.output(second, "rule", "search-input.json")
        self.assertEqual(input_a["facts"], input_b["facts"])

    def test_commitment_and_occurrence_identity_require_explicit_link(self):
        run = self.initialize(commitments())
        self.assertEqual(self.run_to_end(run)["status"], "complete")
        synthesis = self.output(run, "concept", "synthesis.json")
        candidate = next(c for c in synthesis["candidates"] if sorted(a["predicate"] for a in c["body"]["atoms"]) == ["completed", "promised"])
        self.assertEqual([p["type"] for p in candidate["parameters"]], ["Person", "Occurrence", "Commitment"])
        result = self.output(run, "rule", "search.json")
        checks = {c["case_id"]: c["value"] for c in result["target_checks"]}
        self.assertEqual(checks, {"linked": "reconstructed", "unlinked": "unknown"})
        linked = next(c for c in result["cases"] if c["case_id"] == "linked")
        self.assertTrue(any("synthetic:fulfillment" in p["evidence_ids"] for p in linked["proofs"] if p["kind"] == "rule"))

    def test_atomic_aliases_do_not_exhaust_the_composed_candidate_budget(self):
        run = self.initialize(synthesis_bounds={"max_body_size": 2, "max_candidates": 1})
        self.assertEqual(self.run_to_end(run)["status"], "complete")
        result = self.output(run, "concept", "synthesis.json")
        self.assertEqual(len(result["aliases"]), 2)
        self.assertEqual(len(result["candidates"]), 1)
        self.assertTrue(any(c["value"] == "reconstructed" for c in self.output(run, "rule", "search.json")["target_checks"]))

    def test_wrong_vocabulary_and_protected_store_scope_are_rejected(self):
        for mutation, reason in [(lambda doc: doc["schema"]["predicates"]["stocked"].update(arguments=["Person", "Product"]), "pinned vocabulary"),
                (lambda doc: doc["cases"].append("protected-test"), "proposal case scope"),
                (lambda doc: doc["observations"][0].update(case_id="protected-test"), "outside declared proposal")]:
            with self.subTest(reason=reason):
                run = self.initialize(store_change=mutation)
                self.assertEqual(self.run_to_end(run)["status"], "worker_failed")
                stderr = (run / "executions/00002/stderr.txt").read_text()
                self.assertIn(reason, stderr)
                self.assertFalse((run / "stages/rule").exists())

    def test_pinned_store_and_inputs_cannot_be_tampered_before_constructor_cli(self):
        for artifact in ("upstream", "input"):
            with self.subTest(artifact=artifact):
                run = self.initialize()
                action = cycle.next_action(run)
                fixture_worker(action["request"])
                cycle.complete_action(run)
                concept = cycle.next_action(run)
                request = handoff.read(Path(concept["request"]))
                path = (Path(request["upstream"]["observation"]["output"]) / "semantic-store.json" if artifact == "upstream"
                        else Path(request["inputs"]["vocabulary"][0]["path"]))
                path.write_text(path.read_text() + " ")
                process = subprocess.run([sys.executable, str(HERE / "constructors.py"), concept["request"]], capture_output=True, text=True)
                self.assertNotEqual(process.returncode, 0)
                self.assertIn("changed", process.stderr)
                self.assertFalse((Path(request["output"]) / "result.json").exists())

    def test_outside_artifact_pointer_and_incompatible_concept_slot_remain_explicit_failures(self):
        run = self.initialize(operators_change=lambda doc: doc["concept_slots"]["dispatch"].update(linked=["UnsupportedType"]))
        self.assertEqual(self.run_to_end(run)["status"], "worker_failed")
        self.assertIn("No generated concept matches", (run / "executions/00004/stderr.txt").read_text())
        run = self.initialize()
        action = cycle.next_action(run)
        fixture_worker(action["request"])
        request = handoff.read(Path(action["request"]))
        result_path = Path(request["output"]) / "result.json"
        result = handoff.read(result_path)
        result["payload"]["semantic_store"] = "../unfrozen.json"
        handoff.write(result_path, result)
        cycle.complete_action(run)
        action = cycle.next_action(run)
        process = subprocess.run([sys.executable, str(HERE / "constructors.py"), action["request"]], capture_output=True, text=True)
        self.assertNotEqual(process.returncode, 0)
        self.assertIn("outside frozen upstream", process.stderr)

    def build_registry(self):
        prior_run = self.initialize(register_theory=True)
        self.assertEqual(self.run_to_end(prior_run)["status"], "complete")
        registry = handoff.read(prior_run / "theory.json")
        self.assertEqual({entry["kind"] for entry in registry["entries"]}, {"concept", "rule"})
        self.assertTrue(all(entry["status"] == "tested-scoped" for entry in registry["entries"]))
        return registry

    def fresh_evidence(self, document):
        for row in document["observations"]:
            row["id"] = "current:" + row["id"]
            if row["evidence_ids"]:
                row["evidence_ids"] = ["synthetic:" + row["id"]]
        for record in document["evidence_records"]:
            record["id"] = record["id"].replace("synthetic:", "synthetic:current:", 1)

    def test_tested_concept_and_rule_registry_reuses_definitions_with_fresh_grounded_proofs(self):
        registry = self.build_registry()
        first = self.initialize(prior_registry=registry, store_change=self.fresh_evidence)
        def changed_targets(document):
            self.fresh_evidence(document)
            for target in document["targets"]:
                target["atom"]["arguments"][1]["value"] = "target-only-other-customer"
        second = self.initialize(prior_registry=registry, store_change=changed_targets)
        for run in (first, second):
            self.assertEqual(self.run_to_end(run)["status"], "complete")
        concept = next(entry for entry in registry["entries"] if entry["kind"] == "concept")
        rule = next(entry for entry in registry["entries"] if entry["kind"] == "rule")
        synthesis = self.output(first, "concept", "synthesis.json")
        prior = next(c for c in synthesis["prior_concepts"] if c["id"] == concept["id"])
        positive = next(value for value in prior["evaluations"] if value["case_id"] == "delivery")
        self.assertEqual(positive["value"], "true")
        self.assertEqual(positive["evidence_ids"], ["synthetic:current:delivery:request", "synthetic:current:delivery:stock"])
        search = self.output(first, "rule", "search.json")
        delivery = next(case for case in search["cases"] if case["case_id"] == "delivery")
        proofs = [proof for proof in delivery["proofs"] if proof["kind"] == "rule" and proof["rule_id"] == rule["id"]]
        self.assertTrue(proofs)
        self.assertEqual(proofs[0]["evidence_ids"], positive["evidence_ids"])
        self.assertTrue(any(fact["atom"]["predicate"] == concept["id"] and fact["id"] in proofs[0]["dependencies"] for fact in delivery["facts"]))
        changed = self.output(second, "rule", "search.json")
        self.assertEqual(search["cases"], changed["cases"])
        self.assertEqual(search["candidates"], changed["candidates"])
        self.assertNotEqual(search["target_checks"], changed["target_checks"])
        self.assertEqual(self.output(first, "rule", "search-input.json")["facts"], self.output(second, "rule", "search-input.json")["facts"])

    def test_prior_concept_is_reevaluated_on_unknown_evidence_and_keeps_prior_review_scope(self):
        registry = self.build_registry()
        def unknown_current_evidence(document):
            self.fresh_evidence(document)
            next(row for row in document["observations"] if row["id"] == "current:delivery:stock")["value"] = None
        run = self.initialize(prior_registry=registry, store_change=unknown_current_evidence)
        self.assertEqual(self.run_to_end(run)["status"], "complete")
        concept = next(entry for entry in registry["entries"] if entry["kind"] == "concept")
        synthesis = self.output(run, "concept", "synthesis.json")
        prior = next(c for c in synthesis["prior_concepts"] if c["id"] == concept["id"])
        self.assertEqual(next(value for value in prior["evaluations"] if value["case_id"] == "delivery")["value"], "unknown")
        search = self.output(run, "rule", "search.json")
        delivery = next(case for case in search["cases"] if case["case_id"] == "delivery")
        self.assertFalse(any(fact["atom"]["predicate"] == "ships" for fact in delivery["facts"]))
        self.assertEqual(next(check for check in search["target_checks"] if check["case_id"] == "delivery")["value"], "unknown")
        for kind in ("concept", "rule"):
            entry = next(entry for entry in registry["entries"] if entry["kind"] == kind)
            scopes = self.output(run, kind, "result.json")["payload"]["prior_theory_scopes"]
            self.assertEqual(scopes, [{"id": entry["id"], "kind": kind, "scope": entry["scope"], "use": "hypothesis-requiring-current-review"}])
        invalid = copy.deepcopy(registry)
        next(entry for entry in invalid["entries"] if entry["kind"] == "concept")["status"] = "unreviewed"
        run = self.initialize(prior_registry=invalid)
        self.assertEqual(self.run_to_end(run)["status"], "worker_failed")
        self.assertIn("not tested scoped theory", (run / "executions/00002/stderr.txt").read_text())


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--fixture-worker":
        fixture_worker(sys.argv[2])
    else:
        unittest.main()
