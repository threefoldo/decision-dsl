"""Regression checks for the input boundary, trial, controls and the development register."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import engine
import programs
import verify


class VerificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = programs.programs()
        cls.records = {r["source"]: r for r in engine.read((programs.HERE / "comparisons.jsonl").read_bytes().splitlines())}
        cls.forecasts = {r["factors"]["source"]: r for r in engine.read(
            (programs.HERE / "forecasts.jsonl").read_bytes().splitlines())}

    def test_programs_use_no_score_or_result_files(self):
        original = Path.open

        def coded_only(file, *args, **kwargs):
            self.assertIn(file.name, {"cases.psv", "factors.psv", "sample.psv", "development.psv", "eligibility.psv"})
            return original(file, *args, **kwargs)

        with patch.object(Path, "open", coded_only):
            self.assertEqual(programs.programs(), self.items)
        self.assertEqual(len(self.items), 406)
        self.assertEqual(len(self.records), len(self.items))
        self.assertEqual(self.forecasts.keys(), self.records.keys())
        for r in self.items.values():
            source = r["factors"]["source"]
            self.assertEqual(engine.batch.validate(r["factors"], "forward")[0], source)
            self.assertEqual(self.forecasts[source]["factors"], r["factors"])
            self.assertEqual(engine.digest(self.forecasts[source]), self.records[source]["forecast"])

    def test_leakage_or_unsupported_menu_stops_the_batch(self):
        f = self.items["PFG-15830"]["factors"]
        a, b = f["options"]
        self.assertEqual(engine.read(json.dumps(f, indent=2).encode().splitlines()), [f])
        for invalid in (dict(f, observed="K"), dict(f, motives=["helpOthers"]), dict(f, conclusion="K"),
                        dict(f, options=[dict(a, answer="G"), b]), dict(f, options=[a, a]),
                        dict(f, options=[a, b, dict(b, key="other")]), dict(f, evidenceRef=""),
                        dict(f, options=[dict(a, pressure=True), b], pressureRef="early")):
            with self.assertRaises(ValueError), patch.object(engine, "trace", side_effect=AssertionError):
                engine.forward([invalid])
        with self.assertRaises(ValueError):
            engine.forward([f, f])
        with self.assertRaises(ValueError):
            engine.read(['{"source":"a","source":"b"}'])

    def test_trial_rejects_extra_fields_and_off_menu_predictions(self):
        votes = dict(keys=["left", "right"], cues=["recipientNeed"], stated=[],
                     goals=[["care", ["left"]]], motives=[])
        for bad in (dict(votes, observed="right"), dict(votes, goals=[["care", ["other"]]])):
            result = subprocess.run([engine.batch.LAKE, "env", "lean", "--run", str(engine.HERE / "Trial.lean"),
                                     "--forward"], cwd=engine.batch.LIB, input=json.dumps(bad), capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertRegex(result.stderr, "expected only|invalid CaseTrace predictions")

    def test_trial_preserves_independent_support_and_unknowns(self):
        f = self.items["PFG-15830"]["factors"]
        a, b = f["options"]
        fs = [dict(f, source="need"), dict(f, source="stated", stated=["care"]),
              dict(f, source="taste", cues=["recipientNeed", "recipientTaste"]),
              dict(f, source="missing", options=[a, dict(b, routes=None)]),
              dict(f, source="rival", options=[a, dict(b, routes=a["routes"])]),
              dict(f, source="conflict", signal="limitedFunds", basis="additional", signalRef="test"),
              dict(f, source="late", cues=[], signal="limitedFunds", basis="later", signalRef="test")]
        out = engine.forward(fs)
        self.assertEqual(out["need"]["baseline"]["kept"], ["G"])
        self.assertEqual(out["need"]["candidate"]["kept"], ["G", "K"])
        for source in ("stated", "taste"):
            self.assertFalse(out[source]["withheldCare"])
            self.assertEqual(out[source]["candidate"]["kept"], ["G"])
        for source in ("missing", "rival", "late"):
            for policy in ("baseline", "candidate"):
                self.assertEqual(out[source][policy]["state"], "open")
        self.assertEqual(out["conflict"]["baseline"]["state"], "conflict")
        self.assertEqual(out["conflict"]["candidate"]["kept"], ["K"])

    def test_comparison_never_uses_the_answer_to_select(self):
        keys = ("PFG-13782", "PFG-15830")
        predictions = {k: self.forecasts[k] for k in keys}
        saved = deepcopy(predictions)
        first, second = (predictions[k] for k in keys)
        self.assertEqual(engine.neutral(first["factors"]), engine.neutral(second["factors"]))
        self.assertEqual(first["baseline"]["kept"], second["baseline"]["kept"])
        for answer, grade in (("G", "single"), ("K", "contrary")):
            scores = engine.compare(predictions, {keys[1]: answer})
            self.assertEqual(list(scores), [keys[1]])
            self.assertEqual(scores[keys[1]]["fit"], grade)
            self.assertEqual(scores[keys[1]]["candidateFit"], "open")
            self.assertEqual(predictions, saved)
        self.assertEqual(engine.compare(predictions, {}), {})
        for bad in ({"other": "K"}, {keys[0]: "unknown"}):
            with self.assertRaises(ValueError):
                engine.compare(predictions, bad)

    def test_cli_replays_before_opening_answers(self):
        p = deepcopy(self.forecasts["PFG-15830"])
        p["candidate"]["kept"] = ["K"]
        with tempfile.TemporaryDirectory() as tmp:
            absent = Path(tmp) / "absent.jsonl"
            proc = subprocess.run([sys.executable, str(engine.HERE / "engine.py"), "--compare", str(absent)],
                                  input=json.dumps(p), capture_output=True, text=True)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("Saved forecasts do not replay", proc.stderr)
        row = dict(source="test", observed="G")
        for bad in ([row, row], [dict(row, fit="single")], [dict(row, observed=None)]):
            with self.assertRaises(ValueError):
                engine.answers(bad)

    def test_frozen_register_and_transitions(self):
        ledger = {r["case"]: dict(**r, **self.forecasts[k]) for k, r in self.records.items()}
        notes = verify.review(ledger)
        summary = verify.summarize(ledger, notes)
        self.assertEqual(summary, programs.load(programs.HERE.name, "summary"))
        self.assertEqual(summary["scopes"]["baseline"],
                         dict(single=78, contrary=39, open=229, conflict=14, unscored=46))
        self.assertEqual(summary["changes"]["general"],
                         {"contrary-open": 29, "single-open": 46, "conflict-single": 4, "conflict-contrary": 5})
        self.assertEqual(len(notes), 39)
        group = next(g for g in summary["groups"] if "PFG-15830" in g["cases"])
        self.assertEqual(group["observed"], {"G": 19, "K": 13})
        self.assertEqual(ledger["PFG-11831"]["chat"]["fit"], "single")
        self.assertEqual(ledger["PFG-11831"]["score"]["fit"], "contrary")
        self.assertIsNone(ledger["PFG-6281"]["chat"])
        self.assertEqual(sum(r["score"] is None for r in ledger.values()), 46)
        with self.assertRaises(ValueError):
            verify.review({k: v for k, v in ledger.items() if k != "E11"})

    def test_remove_earlier_clues_under_fixed_rules(self):
        import donations
        original = Path.open

        def earlier_only(file, *args, **kwargs):
            self.assertIn(file.name, {"cases.psv", "development.psv", "eligibility.psv",
                                      "prior.psv", "observations.psv"})
            return original(file, *args, **kwargs)

        with patch.object(Path, "open", earlier_only):
            cases = {k: p for k, p, _ in donations.earlier()}
        self.assertEqual(len(cases), 247)
        for program in cases.values():
            self.assertEqual(set(program), {"situation", "plans", "evidence"})
            for _, changed in donations.variants(program):
                self.assertEqual(changed["situation"]["menu"], program["situation"]["menu"])
                self.assertEqual(changed["plans"], program["plans"])
        self.assertEqual(cases["15830"]["evidence"]["signals"], [])
        self.assertEqual(cases["18538"]["situation"]["facts"], ["scarcity", "room"])
        self.assertEqual(cases["18538"]["evidence"]["signals"], ["peerAsked", "peerActs"])
        outputs = donations.lean([p for k in ("18538", "744") for _, p in donations.variants(cases[k])])
        self.assertEqual([out["combined"] for out in outputs],
                         [["K"], [], ["K", "G"], ["G"], [], [], ["G"], ["G"]])
        self.assertEqual(self.records["PFG-744"]["chat"]["observed"], "G")
        self.assertEqual(self.records["PFG-744"]["score"]["observed"], "K")


if __name__ == "__main__":
    unittest.main()
