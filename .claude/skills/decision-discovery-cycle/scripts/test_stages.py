#!/usr/bin/env python3
"""Behavioral regression checks for immutable stage handoffs, using temporary fixture files."""
import argparse
import importlib.util
import tempfile
import unittest
from pathlib import Path


SPEC = importlib.util.spec_from_file_location("stage_handoffs", Path(__file__).with_name("stages.py"))
workflow = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(workflow)


class HandoffTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        original = workflow.REPO
        self.addCleanup(setattr, workflow, "REPO", original)
        # Isolate instruction edits from the project's real contracts.
        contract_paths = {p.relative_to(original) for s in workflow.STAGES for p in workflow.contracts(s) if p != Path(workflow.__file__)}
        workflow.REPO = self.base / "repo"
        for rel in contract_paths:
            p = workflow.REPO / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(f"Fixture contract {rel}\n")
        inputs = {}
        for name in sorted(workflow.CATEGORIES):
            p = self.base / f"{name}.txt"
            p.write_text(f"Fixture input {name}\n")
            inputs[name] = [str(p)]
        self.config = self.base / "config.json"
        workflow.write(self.config, {"mode": "reconstruction", "bounds": {"max_iterations": 2},
                                   "splits": {"propose": ["a"], "validate": ["b"], "test": ["c"]}, "inputs": inputs})
        self.run = self.base / "run"
        workflow.init(argparse.Namespace(config=str(self.config)), self.run)

    def state(self):
        return workflow.read(self.run / "state.json")

    def start(self, stage, rerun=False):
        return workflow.start(argparse.Namespace(stage=stage, rerun=rerun), self.run, self.state())

    def finish(self, stage, status="complete", feedback=None):
        state = self.state()
        attempt = self.run / state["current"][stage]
        workflow.write(attempt / "output/result.json", {"stage": stage, "status": status, "summary": "Fixture bounded work",
                                                       "payload": {"fixture": True}, "feedback": feedback or []})
        return workflow.finish(argparse.Namespace(stage=stage), self.run, state)

    def complete(self, stages=workflow.STAGES):
        for stage in stages:
            self.start(stage)
            self.finish(stage)

    def feedback(self, destination="concept", fid="F1"):
        p = self.base / f"feedback-{fid}.json"
        workflow.write(p, {"stage": "evaluation", "status": "complete", "summary": "Fixture review", "payload": {}, "feedback": [
            {"id": fid, "from_stage": "evaluation", "to_stage": destination, "kind": "fixture-defect", "affected_ids": ["a"],
             "problem": "Fixture defect", "evidence": ["a:E1"], "requested_change": "Review the grounded distinction"}]})
        return workflow.feedback(argparse.Namespace(file=str(p), id=fid), self.run, self.state())

    def test_order_and_visibility(self):
        with self.assertRaisesRegex(ValueError, "completed observation"):
            self.start("concept")
        self.complete()
        state = self.state()
        observed = workflow.read(self.run / state["current"]["observation"] / "request.json")
        self.assertEqual(set(observed["inputs"]), {"source", "scenario", "vocabulary"})
        evaluated = workflow.read(self.run / state["current"]["evaluation"] / "request.json")
        self.assertIn("checks", evaluated["inputs"])
        self.assertEqual(set(evaluated["upstream"]), {"observation", "concept", "rule"})

    def test_partial_blocks_dependency(self):
        self.start("observation")
        self.finish("observation", "partial")
        with self.assertRaisesRegex(ValueError, "completed observation"):
            self.start("concept")
        self.start("observation", rerun=True)
        self.finish("observation")
        self.start("concept")

    def test_completed_output_change_invalidates_dependents(self):
        self.complete()
        state = self.state()
        p = self.run / state["current"]["concept"] / "output/result.json"
        p.write_text(p.read_text() + " ")
        status = workflow.status(self.run, self.state())["stages"]
        self.assertEqual(status["observation"]["status"], "complete")
        self.assertEqual(status["concept"]["status"], "stale")
        self.assertEqual(status["evaluation"]["status"], "stale")
        with self.assertRaises(ValueError):
            self.start("rule")

    def test_request_and_receipt_changes_are_detected(self):
        self.complete(("observation",))
        state = self.state()
        p = self.run / state["current"]["observation"] / "request.json"
        request = p.read_text()
        data = workflow.read(p)
        data["mode"] = "prediction"
        workflow.write(p, data)
        self.assertEqual(workflow.status(self.run, state)["stages"]["observation"]["status"], "stale")
        p.write_text(request)
        receipt = p.parent / "receipt.json"
        data = workflow.read(receipt)
        data["status"] = "partial"
        workflow.write(receipt, data)
        self.assertEqual(workflow.status(self.run, state)["stages"]["observation"]["status"], "stale")

    def test_deleted_receipt_cannot_reopen_completed_attempt(self):
        self.complete(("observation",))
        state = self.state()
        p = self.run / state["current"]["observation"]
        (p / "receipt.json").unlink()
        self.assertEqual(workflow.status(self.run, state)["stages"]["observation"]["status"], "stale")
        with self.assertRaisesRegex(ValueError, "already finished"):
            workflow.finish(argparse.Namespace(stage="observation"), self.run, state)

    def test_input_update_preserves_history_and_restarts(self):
        self.complete()
        before = self.state()["current"].copy()
        replacement = self.base / "revised.txt"
        replacement.write_text("New vocabulary meaning\n")
        workflow.update_input(argparse.Namespace(name="vocabulary", files=[str(replacement)], reason="Grounded correction"), self.run, self.state())
        self.assertEqual(self.state()["current"], {})
        self.assertTrue((self.run / before["observation"] / "receipt.json").exists())
        request = self.start("observation")
        self.assertEqual(workflow.read(Path(request["request"]))["revision"], 2)

    def test_feedback_invalidates_only_dependent_stages(self):
        self.complete()
        old = self.state()["current"].copy()
        self.feedback()
        self.assertEqual(set(self.state()["current"]), {"observation"})
        self.assertTrue((self.run / old["concept"] / "receipt.json").exists())
        request = workflow.read(Path(self.start("concept")["request"]))
        self.assertEqual(request["feedback"][0]["id"], "F1")
        with self.assertRaisesRegex(ValueError, "already routed"):
            self.feedback(fid="RENAMED")

    def test_manager_feedback_and_checks_update(self):
        self.complete()
        before = self.state()["current"].copy()
        self.feedback("manager")
        self.assertEqual(self.state()["current"], before)
        replacement = self.base / "new-checks.txt"
        replacement.write_text("Evaluation-only evidence\n")
        workflow.update_input(argparse.Namespace(name="checks", files=[str(replacement)], reason="New check evidence"), self.run, self.state())
        self.assertEqual(set(self.state()["current"]), {"observation", "concept", "rule"})

    def test_contract_update_invalidates_correct_stage(self):
        self.complete()
        p = workflow.REPO / ".claude/skills/decision-concept-stage/SKILL.md"
        p.write_text(p.read_text() + "Revised instruction\n")
        status = workflow.status(self.run, self.state())["stages"]
        self.assertEqual(status["observation"]["status"], "complete")
        self.assertEqual(status["concept"]["status"], "stale")
        self.assertEqual(status["evaluation"]["status"], "stale")

    def test_fixed_input_tampering_and_invalid_splits(self):
        self.complete(("observation",))
        source = Path(self.state()["inputs"]["source"][0]["path"])
        source.write_text("Changed frozen source\n")
        with self.assertRaises(ValueError):
            self.start("concept")
        config = workflow.read(self.config)
        config["splits"]["test"] = ["a"]
        workflow.write(self.config, config)
        with self.assertRaisesRegex(ValueError, "overlap"):
            workflow.init(argparse.Namespace(config=str(self.config)), self.base / "invalid-run")
        self.assertFalse((self.base / "invalid-run").exists())


if __name__ == "__main__":
    unittest.main()
