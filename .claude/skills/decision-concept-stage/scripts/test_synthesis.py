"""Executable adapter checks; fixtures are harness tests, not discovery evidence."""

import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from synthesis import SynthesisError, evaluate, synthesize


def obs(identity, case, predicate, args, types, time=None, **extra):
    return dict({"id": identity, "case_id": case,
                 "atom": {"predicate": predicate,
                          "arguments": [{"value": value, "type": t} for value, t in zip(args, types)]},
                 "evidence_ids": ["source:" + identity], "event_time": time}, **extra)


def hiring():
    return {
        "schema": {"predicates": {
            "asks": {"arguments": ["Person", "Condition"]},
            "answers": {"arguments": ["Person", "Condition"]},
            "chooses": {"arguments": ["Person", "Option"], "role": "outcome"}},
            "temporal_links": [{"left_predicate": "asks", "left_argument": 1,
                                "right_predicate": "answers", "right_argument": 1}]},
        "cases": ["known", "undated", "unlinked", "absent"],
        "observations": [
            obs("k1", "known", "asks", ["alice", "salary"], ["Person", "Condition"], 10),
            obs("k2", "known", "answers", ["alice", "salary"], ["Person", "Condition"], 20),
            obs("u1", "undated", "asks", ["bob", "schedule"], ["Person", "Condition"], None),
            obs("u2", "undated", "answers", ["bob", "schedule"], ["Person", "Condition"], 20),
            obs("n1", "unlinked", "asks", ["carl", "salary"], ["Person", "Condition"], 10),
            obs("n2", "unlinked", "answers", ["carl", "schedule"], ["Person", "Condition"], 20),
            obs("choice", "known", "chooses", ["alice", "offer-a"], ["Person", "Option"], 30)],
        "bounds": {"max_body_size": 3, "max_candidates": 100},
    }


def logistics():
    return {"schema": {"predicates": {
        "stocked": {"arguments": ["Warehouse", "Product"]},
        "requested": {"arguments": ["Customer", "Product"]},
        "ships": {"arguments": ["Warehouse", "Customer"]}}},
        "cases": ["delivery", "refused", "missing"],
        "observations": [
            obs("s1", "delivery", "stocked", ["north", "bolts"], ["Warehouse", "Product"]),
            obs("r1", "delivery", "requested", ["ann", "bolts"], ["Customer", "Product"]),
            obs("s2", "refused", "stocked", ["south", "screws"], ["Warehouse", "Product"], value=False),
            obs("r2", "refused", "requested", ["ben", "screws"], ["Customer", "Product"]),
            obs("s3", "missing", "stocked", ["west", "nuts"], ["Warehouse", "Product"], evidence_ids=[]),
            obs("r3", "missing", "requested", ["cat", "nuts"], ["Customer", "Product"])],
        "bounds": {"max_body_size": 2}}


def joined(result, predicates, temporal=False):
    return [c for c in result["candidates"]
            if sorted(a["predicate"] for a in c["body"]["atoms"]) == sorted(predicates)
            and bool(c["body"]["temporal"]) == temporal]


class TypedSynthesisTests(unittest.TestCase):
    def test_hiring_temporal_has_actual_time_and_condition_links(self):
        result = synthesize(hiring())
        temporal = joined(result, ["asks", "answers"], temporal=True)
        self.assertEqual(len(temporal), 1)
        concept = temporal[0]
        self.assertEqual(len(concept["parameters"]), 2)
        by_case = {case: [r for r in concept["evaluations"] if r["case_id"] == case]
                   for case in hiring()["cases"]}
        self.assertEqual(by_case["known"][0]["value"], "true")
        self.assertEqual(by_case["known"][0]["evidence_ids"], ["source:k1", "source:k2"])
        self.assertTrue(all(r["value"] == "unknown" for r in by_case["undated"]))
        self.assertTrue(any(m["reason"] == "missing_or_incomparable_exact_time"
                            for m in by_case["undated"][0]["missing"]))
        self.assertTrue(all(r["value"] == "unknown" for r in by_case["unlinked"]))
        self.assertTrue(all(r["value"] == "unknown" for r in by_case["absent"]))

    def test_distinct_condition_events_do_not_acquire_temporal_link(self):
        doc = hiring()
        doc["cases"] = ["unlinked"]
        doc["observations"] = [o for o in doc["observations"] if o["case_id"] == "unlinked"]
        result = synthesize(doc)
        self.assertTrue(result["candidates"])
        self.assertFalse(any(c["body"]["temporal"] for c in result["candidates"]))
        doc["schema"].pop("temporal_links")
        self.assertFalse(any(c["body"]["temporal"] for c in synthesize(doc)["candidates"]))

    def test_logistics_shares_product_without_conflating_roles(self):
        result = synthesize(logistics())
        candidate = joined(result, ["stocked", "requested"])[0]
        self.assertEqual(len(candidate["parameters"]), 3)
        self.assertEqual(sorted(p["type"] for p in candidate["parameters"]), ["Customer", "Product", "Warehouse"])
        by_case = {r["case_id"]: r for r in candidate["evaluations"]}
        self.assertEqual(by_case["delivery"]["value"], "true")
        self.assertEqual(by_case["refused"]["value"], "false")
        self.assertIn("source:s2", by_case["refused"]["evidence_ids"])
        self.assertEqual(by_case["missing"]["value"], "unknown")
        self.assertIn("missing_evidence", [m["reason"] for m in by_case["missing"]["missing"]])

    def test_same_spelling_different_types_is_not_an_entity_link(self):
        doc = {"schema": {"predicates": {"person": {"arguments": ["Person"]},
                                          "location": {"arguments": ["Location"]}}},
               "observations": [obs("p", "case", "person", ["Paris"], ["Person"]),
                                obs("l", "case", "location", ["Paris"], ["Location"])]}
        result = synthesize(doc)
        self.assertEqual(result["search"]["alias_count"], 2)
        self.assertEqual(result["candidates"], [])
        doc["observations"][1]["atom"]["arguments"][0]["type"] = "Person"
        with self.assertRaisesRegex(SynthesisError, "typed"):
            synthesize(doc)

    def test_outcome_excluded_and_cannot_enter_prior_definition(self):
        doc = hiring()
        result = synthesize(doc)
        self.assertEqual(result["excluded_observations"], [{"id": "choice", "reason": "outcome_is_not_a_premise"}])
        self.assertFalse(any(a["predicate"] == "chooses" for group in (result["aliases"], result["candidates"])
                             for c in group for a in c["body"]["atoms"]))
        doc["prior_concepts"] = [{"id": "bad", "parameters": [{"name": "x", "type": "Person"},
                                                                              {"name": "y", "type": "Option"}],
                                  "body": {"atoms": [{"predicate": "chooses", "arguments": ["x", "y"]}]}}]
        with self.assertRaisesRegex(SynthesisError, "outcome"):
            synthesize(doc)

    def test_aliases_do_not_spend_composition_budget(self):
        doc = logistics()
        doc["bounds"]["max_candidates"] = 1
        result = synthesize(doc)
        self.assertEqual(len(result["aliases"]), 2)
        self.assertEqual(len(result["candidates"]), 1)
        self.assertTrue(all(a["equivalence"] == "exact_atomic_wrapper" for a in result["aliases"]))
        # A duplicate report must not generate the conjunction P(x) & P(x).
        doc = {"schema": {"predicates": {"reported": {"arguments": ["Entity"]}}},
               "observations": [obs("one", "c", "reported", ["e"], ["Entity"]),
                                obs("two", "c", "reported", ["e"], ["Entity"])]}
        self.assertEqual(synthesize(doc)["candidates"], [])

    def test_stable_ids_alpha_renaming_and_input_order(self):
        doc = hiring()
        first = synthesize(doc)
        reordered = copy.deepcopy(doc)
        reordered["observations"].reverse()
        reordered["cases"].reverse()
        second = synthesize(reordered)
        self.assertEqual(first["aliases"], second["aliases"])
        self.assertEqual(first["candidates"], second["candidates"])
        # The entity spellings, source IDs, and case names are not in bodies/IDs.
        renamed = copy.deepcopy(doc)
        for observation in renamed["observations"]:
            for argument in observation["atom"]["arguments"]:
                argument["value"] = "renamed:" + argument["value"]
        third = synthesize(renamed)
        self.assertEqual([c["id"] for c in first["candidates"]], [c["id"] for c in third["candidates"]])

    def test_modal_and_uncertain_evidence_remains_unknown(self):
        doc = logistics()
        doc["observations"][0]["modality"] = "hypothetical"
        doc["observations"][1]["uncertainty"] = "possible"
        candidate = joined(synthesize(doc), ["stocked", "requested"])[0]
        value = next(r for r in candidate["evaluations"] if r["case_id"] == "delivery")
        self.assertEqual(value["value"], "unknown")
        self.assertEqual(len(value["evidence_ids"]), 2)
        self.assertEqual([q["modality"] for q in value["qualifications"]], ["asserted", "hypothetical"])

    def test_unknown_dates_not_zero_and_reverse_known_dates_false(self):
        doc = hiring()
        temporal = joined(synthesize(doc), ["asks", "answers"], temporal=True)[0]
        doc["observations"][0]["event_time"] = 30
        values = evaluate(temporal, doc)
        self.assertEqual(next(r for r in values if r["case_id"] == "known")["value"], "false")
        doc["observations"][0]["event_time"] = "2026-01-01T00:00:00Z"
        doc["observations"][1]["event_time"] = "2026-01-01T01:00:00+00:00"
        self.assertEqual(next(r for r in evaluate(temporal, doc) if r["case_id"] == "known")["value"], "true")
        doc["observations"][0]["event_time"] = "2026-01-01"  # Unqualified local date.
        self.assertEqual(next(r for r in evaluate(temporal, doc) if r["case_id"] == "known")["value"], "unknown")

    def test_prior_composition_dependencies_and_fresh_evaluation(self):
        doc = logistics()
        doc["prior_concepts"] = [{"id": "availability", "parameters": [
            {"name": "w", "type": "Warehouse"}, {"name": "p", "type": "Product"}],
            "body": {"atoms": [{"predicate": "stocked", "arguments": ["w", "p"]}]}}]
        first = synthesize(doc)
        higher = [c for c in joined(first, ["availability", "requested"])
                  if any(a["kind"] == "concept" for a in c["body"]["atoms"])][0]
        self.assertEqual(higher["depth"], 2)
        self.assertEqual(higher["expanded_size"], 2)
        self.assertEqual(set(higher["dependencies"]), {"availability"})
        renamed = copy.deepcopy(doc)
        renamed["prior_concepts"][0]["parameters"][0]["name"] = "warehouse"
        renamed["prior_concepts"][0]["body"]["atoms"][0]["arguments"][0] = "warehouse"
        self.assertEqual(first["dependency_hashes"], synthesize(renamed)["dependency_hashes"])
        changed = copy.deepcopy(doc)
        changed["schema"]["predicates"]["reserved"] = {"arguments": ["Warehouse", "Product"]}
        changed["prior_concepts"][0]["body"]["atoms"][0]["predicate"] = "reserved"
        changed["observations"].append(obs("hold", "delivery", "reserved", ["north", "bolts"], ["Warehouse", "Product"], value=False))
        second = synthesize(changed)
        self.assertNotEqual(first["dependency_hashes"], second["dependency_hashes"])
        higher2 = joined(second, ["availability", "requested"])[0]
        self.assertNotEqual(higher["id"], higher2["id"])
        self.assertEqual(next(r for r in higher2["evaluations"] if r["case_id"] == "delivery")["value"], "false")
        self.assertEqual(second["cache"], {"enabled": False, "fresh_execution": True})
        with self.assertRaisesRegex(SynthesisError, "stale"):
            evaluate(higher, changed)

    def test_partial_bindings_are_visible_from_either_atom(self):
        doc = logistics()
        candidate = joined(synthesize(doc), ["stocked", "requested"])[0]
        doc["observations"][1]["atom"]["arguments"][1]["value"] = "unstocked-nails"
        values = [r for r in evaluate(candidate, doc) if r["case_id"] == "delivery"]
        self.assertTrue(all(r["value"] == "unknown" for r in values))
        products = {arg["value"] for r in values for arg in r["bindings"].values()
                    if arg and arg["type"] == "Product"}
        self.assertEqual(products, {"bolts", "unstocked-nails"})

    def test_uncertain_event_date_cannot_make_temporal_conjunction_false(self):
        doc = hiring()
        candidate = joined(synthesize(doc), ["asks", "answers"], temporal=True)[0]
        doc["observations"][0]["event_time"] = 30
        doc["observations"][0]["uncertainty"] = "possible"
        known = [r for r in evaluate(candidate, doc) if r["case_id"] == "known"]
        self.assertTrue(all(r["value"] == "unknown" for r in known))

    def test_source_records_are_preserved_for_review(self):
        doc = logistics()
        doc["evidence_records"] = [{"id": "source:s1", "source": "fixture/transcript.txt",
                                    "location": {"line": 7}, "text": "North has bolts, reportedly."}]
        result = synthesize(doc)
        self.assertEqual(result["evidence_records"], doc["evidence_records"])
        self.assertEqual(len(result["observation_records"]), len(doc["observations"]))

    def test_cycle_and_protected_scope_rejected(self):
        doc = logistics()
        params = [{"name": "w", "type": "Warehouse"}, {"name": "p", "type": "Product"}]
        doc["prior_concepts"] = [{"id": "a", "parameters": params,
                                  "body": {"atoms": [{"kind": "concept", "predicate": "b", "arguments": ["w", "p"]}]}},
                                 {"id": "b", "parameters": params,
                                  "body": {"atoms": [{"kind": "concept", "predicate": "a", "arguments": ["w", "p"]}]}}]
        with self.assertRaisesRegex(SynthesisError, "cyclic"):
            synthesize(doc)
        doc = logistics()
        doc["cases"] = ["delivery"]
        with self.assertRaisesRegex(SynthesisError, "outside declared proposal"):
            synthesize(doc)

    def test_proof_subgraphs_are_grounded_and_unsupported_shapes_reported(self):
        doc = logistics()
        doc["proof_patterns"] = [
            {"id": "proof", "case_id": "delivery", "observation_ids": ["s1", "r1"]},
            {"id": "abstract", "body": {"invented": True}},
            {"id": "cross-case", "case_id": "delivery", "observation_ids": ["s1", "r2"]}]
        result = synthesize(doc)
        candidate = joined(result, ["stocked", "requested"])[0]
        origin = next(o for o in candidate["origins"] if o["case_id"] == "delivery")
        self.assertEqual(origin["proof_ids"], ["proof"])
        self.assertEqual(len(result["unsupported"]), 2)

    def test_ground_search_and_evaluation_bounds_are_explicit(self):
        doc = hiring()
        doc["bounds"]["max_ground_sets"] = 1
        result = synthesize(doc)
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["search"]["stop_reason"], "max_ground_sets")
        self.assertGreater(result["search"]["unvisited_ground_sets"], 0)
        doc = {"schema": {"predicates": {"seen": {"arguments": ["Entity"]}}},
               "observations": [obs(str(i), "c", "seen", [str(i)], ["Entity"]) for i in range(3)],
               "bounds": {"max_rows_per_case": 1}}
        result = synthesize(doc)
        self.assertEqual(result["status"], "partial")
        self.assertTrue(any(item["reason"] == "bounded_evaluations" for item in result["unsupported"]))

    def test_cli_json_and_failure_exit(self):
        script = Path(__file__).with_name("synthesis.py")
        completed = subprocess.run([sys.executable, str(script), "-"], input=json.dumps(logistics()),
                                   text=True, capture_output=True, check=True)
        self.assertEqual(json.loads(completed.stdout)["generator"], "typed-conjunctions-1")
        rejected = subprocess.run([sys.executable, str(script), "-"], input="{}",
                                  text=True, capture_output=True)
        self.assertEqual(rejected.returncode, 2)
        self.assertIn("schema.predicates", rejected.stderr)


if __name__ == "__main__":
    unittest.main()
