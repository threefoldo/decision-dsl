#!/usr/bin/env python3
"""Observable two-loop workflow checks with invented sources and real workers.

Run: python .claude/skills/decision-discovery-cycle/scripts/test_cycle.py -v
These are controller checks, not evidence of discovering human reasoning.
"""
import argparse
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cycle
handoff = cycle.handoff
SPEC = importlib.util.spec_from_file_location("synthetic_worker", HERE / "fixtures/fixture_worker.py")
worker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(worker)


class CycleTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        # Isolate contract edits and concurrent repository work for API tests.
        self.contracts = {}
        for stage in handoff.STAGES:
            path = self.base / "contracts" / (stage + ".md")
            handoff.write(path, {"synthetic_stage_contract": stage})
            self.contracts[stage] = [path]
        self.contract_patch = patch.object(handoff, "contracts", side_effect=lambda stage: self.contracts[stage])
        self.contract_patch.start()
        self.addCleanup(self.contract_patch.stop)
        self.run = self.base / "run"

    def initialize(self, mode="pass", domain="shipping", max_iterations=3, max_dispatches=24, timeout=5, workers=True):
        self.domain = domain
        if domain == "shipping":
            quote = "Synthetic customer: Send express when the parcel weighs at least 5 kg; this parcel weighs 8 kg."
            eligible, ineligible, value, threshold = "express", "standard", 8, 5
        else:
            quote = "Synthetic scheduler: Offer the morning slot when at least 2 seats remain; 3 seats remain."
            eligible, ineligible, value, threshold = "morning", "afternoon", 3, 2
        inputs = {}
        for name in handoff.REQUIRED | {"checks"}:
            path = self.base / (name + ".json")
            payload = {"synthetic": True, "category": name}
            if name == "source":
                payload.update({"case": "case-a", "quote": quote, "threshold": threshold, "value": value})
            elif name == "scenario":
                payload.update({"fixture_mode": mode, "domain": domain, "eligible_action": eligible, "ineligible_action": ineligible})
            elif name == "checks":
                payload.update({"case-b": "Synthetic validation policy", "case-c": "Synthetic protected counterexample"})
            handoff.write(path, payload)
            inputs[name] = [str(path)]
        config = {"mode": "reconstruction", "inputs": inputs,
                  "splits": {"propose": ["case-a"], "validate": ["case-b"], "test": ["case-c"]},
                  "bounds": {"max_iterations": max_iterations, "max_dispatches": max_dispatches, "worker_timeout_seconds": timeout}}
        if workers:
            config["workers"] = {phase: [sys.executable, str(HERE / "fixtures/fixture_worker.py"), "{request}"]
                                 for phase in ("observation", "concept", "rule", "representation", "explanation")}
        self.config = self.base / "config.json"
        handoff.write(self.config, config)
        cycle.initialize(self.run, self.config)

    def advance(self):
        action = cycle.next_action(self.run)
        self.assertEqual(action["status"], "pending")
        self.assertEqual(worker.perform(action["request"]), 0)
        return action, cycle.complete_action(self.run)

    def through_representation(self):
        actions = [self.advance()[0] for _ in range(3)]
        self.assertEqual([a["phase"] for a in actions], ["observation", "concept", "representation"])
        return actions

    def state(self):
        return handoff.read(self.run / "state.json")

    def cycle_state(self):
        return handoff.read(self.run / "cycle.json")

    def files(self, directory):
        return {str(p.relative_to(directory)): p.read_bytes() for p in directory.rglob("*") if p.is_file()}

    def test_representation_review_precedes_rules_and_hides_checks(self):
        self.initialize()
        actions = self.through_representation()
        request = handoff.read(Path(actions[-1]["request"]))
        self.assertEqual(set(request["upstream"]), {"observation", "concept"})
        self.assertNotIn("checks", request["inputs"])
        self.assertEqual(request["splits"]["test"], [])
        self.assertFalse((self.run / "stages/rule").exists())
        self.assertEqual(cycle.next_action(self.run)["phase"], "rule")

    def test_source_repair_routes_earliest_stage_and_preserves_history(self):
        self.initialize("source-repair")
        self.advance()
        self.advance()
        before = self.files(self.run / "stages")
        _, outcome = self.advance()
        self.assertTrue(outcome["revision_requested"])
        self.assertEqual(self.state()["current"], {})
        action = cycle.next_action(self.run)
        request = handoff.read(Path(action["request"]))
        self.assertEqual((action["phase"], request["revision"]), ("observation", 2))
        self.assertEqual(request["feedback"][0]["to_stage"], "observation")
        self.assertTrue(request["previous_attempt"].endswith("observation/r0001"))
        for name, content in before.items():
            self.assertEqual((self.run / "stages" / name).read_bytes(), content)
        worker.perform(action["request"])
        cycle.complete_action(self.run)
        self.assertEqual(cycle.run_workers(self.run)["status"], "complete")
        self.assertEqual(len(list((self.run / "reviews/representation").glob("r*"))), 2)
        self.assertTrue((self.run / "reviews/representation/r0001/receipt.json").exists())

    def test_rule_feedback_reuses_review_and_keeps_representation_frozen(self):
        self.initialize("rule-repair")
        self.through_representation()
        before = {name: self.files(self.run / "stages" / name) for name in ("observation", "concept")}
        review = self.files(self.run / "reviews")
        self.advance()
        _, outcome = self.advance()
        self.assertTrue(outcome["revision_requested"])
        self.assertEqual(set(self.state()["current"]), {"observation", "concept"})
        self.assertEqual(cycle.run_workers(self.run)["status"], "complete")
        for name in before:
            self.assertEqual(self.files(self.run / "stages" / name), before[name])
        self.assertEqual(self.files(self.run / "reviews"), review)
        self.assertEqual(len(list((self.run / "stages/rule").glob("r*"))), 2)
        self.assertEqual(self.cycle_state()["metrics"]["review_cache_hits"], 1)

    def test_real_cli_with_fresh_processes_in_two_synthetic_domains(self):
        self.initialize(domain="appointments")
        # The subprocess controller uses repository contracts, unlike isolated API tests.
        self.contract_patch.stop()
        cli_run = self.base / "cli-run"
        for command in (["init", str(cli_run), "--config", str(self.config)], ["run", str(cli_run)]):
            result = subprocess.run([sys.executable, str(HERE / "cycle.py"), *command], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            response = json.loads(result.stdout)
        self.assertEqual(response["status"], "complete")
        pids = [json.loads(p.read_text())["synthetic_worker_pid"] for p in (cli_run / "executions").glob("*/stdout.txt")]
        self.assertEqual(len(pids), 5)
        self.assertEqual(len(set(pids)), 5)
        conclusion = handoff.read(cli_run / "stages/rule/r0001/output/result.json")["payload"]["conclusion"]
        self.assertEqual(conclusion, "morning")
        # Also execute the same harness in the shipping domain.
        self.run = self.base / "shipping-run"
        self.initialize(domain="shipping")
        self.assertEqual(cycle.run_workers(self.run)["status"], "complete")
        self.assertEqual(handoff.read(self.run / "stages/rule/r0001/output/result.json")["payload"]["conclusion"], "express")

    def test_unknown_or_failed_gate_never_starts_rules(self):
        for mode in ("unknown", "fail"):
            with self.subTest(mode=mode):
                self.run = self.base / mode
                self.initialize(mode)
                outcome = cycle.run_workers(self.run)
                self.assertEqual(outcome["status"], "unresolved")
                self.assertFalse((self.run / "stages/rule").exists())

    def test_complete_status_without_gate_cannot_open_loop(self):
        self.initialize("no-gate")
        outcome = cycle.run_workers(self.run)
        self.assertEqual(outcome["status"], "invalid_output")
        self.assertIn("gate", outcome["reason"])
        self.assertFalse((self.run / "stages/rule").exists())

    def test_evidence_hash_is_checked_independently_of_pass_label(self):
        self.initialize("bad-hash")
        outcome = cycle.run_workers(self.run)
        self.assertEqual(outcome["status"], "invalid_output")
        self.assertIn("pinned permitted artifact", outcome["reason"])

    def test_external_evidence_and_non_source_grounding_are_rejected(self):
        self.initialize()
        self.advance()
        self.advance()
        action = cycle.next_action(self.run)
        worker.perform(action["request"])
        request = handoff.read(Path(action["request"]))
        path = Path(request["output"]) / "result.json"
        result = handoff.read(path)
        original = json.loads(json.dumps(result))
        outsider = self.base / "outsider.json"
        handoff.write(outsider, {"synthetic": "unpinned"})
        result["payload"]["gate"]["checks"]["concept_meaning"]["evidence"] = [worker.reference(outsider)]
        handoff.write(path, result)
        with self.assertRaisesRegex(ValueError, "pinned permitted"):
            cycle.complete_action(self.run)
        original["payload"]["gate"]["checks"]["source_fidelity"]["evidence"] = [
            worker.reference(Path(request["upstream"]["concept"]["output"]) / "result.json")]
        handoff.write(path, original)
        with self.assertRaisesRegex(ValueError, "original source"):
            cycle.complete_action(self.run)

    def test_evidence_schema_misuse_never_freezes_a_review(self):
        self.initialize()
        self.advance()
        self.advance()
        action = cycle.next_action(self.run)
        worker.perform(action["request"])
        request = handoff.read(Path(action["request"]))
        path = Path(request["output"]) / "result.json"
        valid = handoff.read(path)
        valid_ref = valid["payload"]["gate"]["checks"]["source_fidelity"]["evidence"][0]
        for evidence in ([], ["case-a:quote"], [{**valid_ref, "locator": " "}],
                         [{**valid_ref, "path": "relative-source.json"}]):
            with self.subTest(evidence=evidence):
                result = json.loads(json.dumps(valid))
                result["payload"]["gate"]["checks"]["source_fidelity"]["evidence"] = evidence
                handoff.write(path, result)
                with self.assertRaises(ValueError):
                    cycle.complete_action(self.run)
                self.assertFalse((path.parent.parent / "receipt.json").exists())

    def test_constructor_feedback_cannot_bypass_protected_split(self):
        self.initialize()
        action = cycle.next_action(self.run)
        worker.perform(action["request"])
        path = Path(handoff.read(Path(action["request"]))["output"]) / "result.json"
        result = handoff.read(path)
        item = worker.feedback("observation", basis="test", case="case-c")
        item["from_stage"] = "observation"
        result["feedback"] = [item]
        handoff.write(path, result)
        with self.assertRaisesRegex(ValueError, "Protected|protected"):
            cycle.complete_action(self.run)
        self.assertEqual(self.state()["feedback"], [])

    def test_unknown_stage_claims_remain_auditable_when_required_gates_pass(self):
        self.initialize()
        self.advance()
        self.advance()
        self.advance()
        action = cycle.next_action(self.run)
        worker.perform(action["request"])
        path = Path(handoff.read(Path(action["request"]))["output"]) / "result.json"
        result = handoff.read(path)
        result["payload"]["competing_explanations"] = [{"id": "optional-claim", "status": "unknown",
            "reason": "The synthetic source supplies no preference among equal-cost actions"}]
        handoff.write(path, result)
        cycle.complete_action(self.run)
        self.assertEqual(cycle.run_workers(self.run)["status"], "complete")
        frozen = handoff.read(path)
        self.assertEqual(frozen["payload"]["competing_explanations"][0]["status"], "unknown")

    def test_protected_manager_feedback_does_not_taint_proposal_rule_repair(self):
        self.initialize("rule-repair")
        self.through_representation()
        self.advance()
        action = cycle.next_action(self.run)
        worker.perform(action["request"])
        path = Path(handoff.read(Path(action["request"]))["output"]) / "result.json"
        result = handoff.read(path)
        result["feedback"].append(worker.feedback("manager", "test", "case-c", "protected-disposition"))
        handoff.write(path, result)
        cycle.complete_action(self.run)
        self.assertEqual(set(self.state()["current"]), {"observation", "concept"})
        self.assertEqual(cycle.run_workers(self.run)["status"], "complete")
        rule_request = handoff.read(self.run / "stages/rule/r0002/request.json")
        self.assertEqual([f["basis"] for f in rule_request["feedback"]], ["proposal"])
        self.assertEqual(len(self.state()["feedback"]), 2)

    def test_protected_feedback_cannot_modify_same_run_construction(self):
        self.initialize("protected")
        self.through_representation()
        self.advance()
        before = self.state()["current"].copy()
        outcome = cycle.run_workers(self.run)
        self.assertEqual(outcome["status"], "invalid_output")
        self.assertIn("Protected", outcome["reason"])
        self.assertEqual({k: v for k, v in self.state()["current"].items() if k != "evaluation"}, before)
        self.assertEqual(self.state()["feedback"], [])

    def test_protected_manager_disposition_is_preserved_without_revision(self):
        self.initialize("protected-manager")
        self.assertEqual(cycle.run_workers(self.run)["status"], "unresolved")
        self.assertEqual(len(self.state()["feedback"]), 1)
        disposition = handoff.read(self.run / self.state()["feedback"][0])
        self.assertEqual((disposition["basis"], disposition["to_stage"]), ("test", "manager"))
        self.assertEqual(len(list((self.run / "stages/rule").glob("r*"))), 1)

    def test_dispatch_and_attempt_budgets_preserve_partial_history(self):
        self.initialize(max_dispatches=2)
        self.assertEqual(cycle.run_workers(self.run)["status"], "budget_exhausted")
        self.assertEqual(self.cycle_state()["metrics"]["worker_calls"], 2)
        self.assertTrue((self.run / "stages/concept/r0001/receipt.json").exists())
        self.run = self.base / "bounded-repair"
        self.initialize("source-repair", max_iterations=1)
        outcome = cycle.run_workers(self.run)
        self.assertEqual(outcome["status"], "budget_exhausted")
        self.assertIn("observation", outcome["reason"])
        self.assertTrue((self.run / "stages/observation/r0001/receipt.json").exists())

    def test_partial_handoff_is_preserved_and_blocks_rules(self):
        self.initialize("partial")
        self.assertEqual(cycle.run_workers(self.run)["status"], "unresolved")
        self.assertEqual(handoff.read(self.run / "stages/observation/r0001/receipt.json")["status"], "partial")
        self.assertFalse((self.run / "stages/concept").exists())

    def test_retryable_partial_uses_new_bounded_attempt(self):
        self.initialize("retryable-partial", max_iterations=2)
        self.assertEqual(cycle.run_workers(self.run)["status"], "complete")
        self.assertEqual(handoff.read(self.run / "stages/observation/r0001/receipt.json")["status"], "partial")
        self.assertEqual(handoff.read(self.run / "stages/observation/r0002/receipt.json")["status"], "complete")
        request = handoff.read(self.run / "stages/observation/r0002/request.json")
        self.assertTrue(request["previous_attempt"].endswith("observation/r0001"))

    def test_retryable_partial_respects_attempt_bound(self):
        self.initialize("retryable-partial", max_iterations=1)
        self.assertEqual(cycle.run_workers(self.run)["status"], "budget_exhausted")
        self.assertEqual(len(list((self.run / "stages/observation").glob("r*"))), 1)

    def test_identical_feedback_stops_when_relevant_dependencies_do_not_change(self):
        self.initialize("repeated-feedback")
        outcome = cycle.run_workers(self.run)
        self.assertEqual(outcome["status"], "unresolved")
        self.assertIn("Repeated feedback", outcome["reason"])
        self.assertEqual(len(list((self.run / "stages/rule").glob("r*"))), 2)
        self.assertEqual(len(list((self.run / "stages/evaluation").glob("r*"))), 2)
        self.assertEqual(len(self.state()["feedback"]), 1)

    def test_worker_failure_retry_resumes_same_pending_request(self):
        self.initialize("worker-fail")
        outcome = cycle.run_workers(self.run)
        self.assertEqual(outcome["status"], "worker_failed")
        request = self.cycle_state()["pending"]["request"]
        self.assertEqual(cycle.run_workers(self.run, retry=True)["status"], "complete")
        self.assertEqual(len(list((self.run / "stages/observation").glob("r*"))), 1)
        invocations = [handoff.read(p)["request"] for p in sorted((self.run / "executions").glob("*/invocation.json"))]
        self.assertEqual(invocations[:2], [request, request])
        self.assertEqual(self.cycle_state()["metrics"]["worker_calls"], 6)

    def test_worker_timeout_preserves_pending_request(self):
        self.initialize("timeout", timeout=1)
        self.assertEqual(cycle.run_workers(self.run)["status"], "worker_failed")
        self.assertEqual(self.cycle_state()["pending"]["phase"], "observation")
        self.assertGreaterEqual(self.cycle_state()["metrics"]["worker_seconds"], 1)

    def test_manual_interruption_resumes_pending_without_new_attempt(self):
        self.initialize(workers=False)
        first = cycle.next_action(self.run)
        worker.perform(first["request"])
        second = cycle.next_action(self.run)
        self.assertEqual(second["request"], first["request"])
        cycle.complete_action(self.run)
        with self.assertRaisesRegex(ValueError, "No pending"):
            cycle.complete_action(self.run)
        self.assertEqual(cycle.next_action(self.run)["phase"], "concept")

    def test_run_recovers_written_result_without_dispatching_worker_again(self):
        self.initialize()
        pending = cycle.next_action(self.run)
        worker.perform(pending["request"])
        request = handoff.read(Path(pending["request"]))
        result_path = Path(request["output"]) / "result.json"
        written_result = result_path.read_bytes()
        written_time = result_path.stat().st_mtime_ns
        self.assertEqual(cycle.run_workers(self.run)["status"], "complete")
        self.assertEqual(self.cycle_state()["metrics"]["worker_calls"], 4)
        invocations = [handoff.read(p)["request"] for p in (self.run / "executions").glob("*/invocation.json")]
        self.assertNotIn(pending["request"], invocations)
        self.assertEqual(result_path.read_bytes(), written_result)
        self.assertEqual(result_path.stat().st_mtime_ns, written_time)
        self.assertEqual(len(list((self.run / "stages/observation").glob("r*"))), 1)

        # Explicit retry of rejected output must dispatch a replacement worker.
        self.run = self.base / "invalid-result-retry"
        self.initialize()
        pending = cycle.next_action(self.run)
        worker.perform(pending["request"])
        request = handoff.read(Path(pending["request"]))
        result_path = Path(request["output"]) / "result.json"
        malformed = handoff.read(result_path)
        malformed["status"] = "invalid-status"
        handoff.write(result_path, malformed)
        self.assertEqual(cycle.run_workers(self.run)["status"], "invalid_output")
        self.assertEqual(self.cycle_state()["metrics"]["worker_calls"], 0)
        self.assertEqual(cycle.run_workers(self.run, retry=True)["status"], "complete")
        self.assertEqual(self.cycle_state()["metrics"]["worker_calls"], 5)
        self.assertEqual(handoff.read(self.run / "executions/00001/invocation.json")["request"], pending["request"])

    def test_complete_recovers_recorded_stage_receipt_without_rewriting_it(self):
        self.initialize()
        pending = cycle.next_action(self.run)
        worker.perform(pending["request"])
        handoff.finish(argparse.Namespace(stage="observation"), self.run, self.state())
        receipt_path = Path(pending["request"]).parent / "receipt.json"
        receipt_bytes = receipt_path.read_bytes()
        receipt_time = receipt_path.stat().st_mtime_ns
        self.assertEqual(self.cycle_state()["pending"]["request"], pending["request"])
        outcome = cycle.complete_action(self.run)
        self.assertEqual(outcome["status"], "ready")
        self.assertIsNone(self.cycle_state()["pending"])
        self.assertEqual(self.cycle_state()["metrics"]["worker_calls"], 0)
        self.assertEqual(receipt_path.read_bytes(), receipt_bytes)
        self.assertEqual(receipt_path.stat().st_mtime_ns, receipt_time)
        self.assertEqual(len(self.state()["receipts"]), 1)
        self.assertEqual(cycle.run_workers(self.run)["status"], "complete")
        self.assertEqual(self.cycle_state()["metrics"]["worker_calls"], 4)
        self.assertEqual(receipt_path.read_bytes(), receipt_bytes)
        self.assertEqual(receipt_path.stat().st_mtime_ns, receipt_time)

    def test_optional_theory_requires_matching_definition_and_all_reviews(self):
        for mode, expected, entries, dispositions in [("theory-good", "complete", 1, 0),
                ("theory-unknown", "complete", 0, 1), ("theory-invalid", "invalid_output", 0, 0),
                ("theory-unreviewed", "invalid_output", 0, 0), ("theory-bad-scope", "invalid_output", 0, 0)]:
            with self.subTest(mode=mode):
                self.run = self.base / mode
                self.initialize(mode)
                self.assertEqual(cycle.run_workers(self.run)["status"], expected)
                registry = handoff.read(self.run / "theory.json")
                self.assertEqual(len(registry["entries"]), entries)
                self.assertEqual(len(registry["dispositions"]), dispositions)
                if entries:
                    entry = registry["entries"][0]
                    self.assertEqual(entry["scope"], {"domain": "shipping", "cases": ["case-a"]})
                    self.assertEqual(entry["status"], "tested-scoped")

    def test_changed_source_invalidates_pending_representation_and_preserves_receipts(self):
        self.initialize()
        self.advance()
        self.advance()
        first_review = cycle.next_action(self.run)
        replacement = self.base / "replacement-source.json"
        raw = handoff.read(self.base / "source.json")
        raw["value"] = 9
        handoff.write(replacement, raw)
        handoff.update_input(argparse.Namespace(name="source", files=[str(replacement)], reason="Synthetic source correction"), self.run, self.state())
        action = cycle.next_action(self.run)
        self.assertEqual(action["phase"], "observation")
        self.assertIn("r0002", action["request"])
        self.assertTrue(Path(first_review["request"]).exists())
        self.assertTrue((self.run / "stages/observation/r0001/receipt.json").exists())
        self.assertTrue(any(e["event"] == "abandoned-stale-request" for e in self.cycle_state()["events"]))

    def test_changed_completed_concept_reopens_representation_review(self):
        self.initialize()
        self.through_representation()
        concept = self.run / self.state()["current"]["concept"] / "output/result.json"
        concept.write_text(concept.read_text() + " ")
        action = cycle.next_action(self.run)
        self.assertEqual(action["phase"], "concept")
        worker.perform(action["request"])
        cycle.complete_action(self.run)
        # Identical repaired output can reuse the unchanged semantic fingerprint.
        self.assertEqual(cycle.next_action(self.run)["phase"], "rule")

    def test_review_request_receipt_output_tampering_is_detected(self):
        self.initialize()
        actions = self.through_representation()
        folder = Path(actions[-1]["request"]).parent
        for name in ("request.json", "receipt.json", "output/result.json"):
            with self.subTest(artifact=name):
                path = folder / name
                original = path.read_bytes()
                path.write_bytes(original + b" ")
                with self.assertRaises(ValueError):
                    cycle.next_action(self.run)
                path.write_bytes(original)

    def test_terminal_completion_does_not_hide_tampering(self):
        self.initialize()
        self.assertEqual(cycle.run_workers(self.run)["status"], "complete")
        artifact = self.run / self.state()["current"]["concept"] / "output/result.json"
        artifact.write_text(artifact.read_text() + " ")
        # A completed status is an auditable claim about frozen dependencies.
        with self.assertRaisesRegex(ValueError, "Completed output changed"):
            cycle.next_action(self.run)
        with self.assertRaisesRegex(ValueError, "Completed output changed"):
            cycle.status(self.run)


if __name__ == "__main__":
    unittest.main()
