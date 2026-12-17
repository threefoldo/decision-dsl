"""Regression and falsification checks. No fixture counts as an independent reading."""
from collections import Counter
import copy
import csv
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from cohort import HERE, PREV, audit, read, verify
import agreement
import comparison
import forward
import independent
import inspect_round
import pilot
import probe
import replay


def saved(name):
    return json.loads((HERE / (name + ".json")).read_text())


class ReviewChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sample, cls.review, cls.cases, cls.access, cls.factors, cls.choices = map(
            read, ("sample", "review", "cases", "access", "factors", "choices"))
        cls.forward, cls.scores, cls.by_key, cls.summary = map(saved, ("forward", "scores", "comparisons", "summary"))
        cls.log = [json.loads(line) for line in (HERE / "translations.jsonl").read_text().splitlines()]

    def test_group_reconciliation(self):
        sample, texts = verify()
        self.assertFalse(texts)
        self.assertEqual(sample, self.sample)
        old = {r["group"] for r in audit.read("sample").values()}
        now = {r["group"] for r in sample.values()}
        with (HERE / "remaining.psv").open() as f:
            remaining = list(csv.DictReader(f, delimiter="|"))
        later = {r["group"] for r in remaining}
        self.assertEqual((len(now), len(later), len(later | old | now)), (123, 1205, 1418))
        self.assertEqual(Counter(r["family"] for r in remaining), {"stackexchange": 616, "reddit-shp": 589})
        self.assertEqual({r["disposition"] for r in remaining}, {"queued"})
        self.assertEqual(len(old | now), 213)

    def test_no_current_answers_in_forecasts(self):
        op = Path.open

        def guarded(path, *a, **kw):
            if path.parent == HERE and path.name in {"choices.psv", "answers.sha256", "scores.json",
                                                    "translations.jsonl", "comparisons.json"}:
                raise AssertionError(path.name)
            return op(path, *a, **kw)

        with patch.object(Path, "open", guarded):
            self.assertEqual(forward.run()[-1], self.forward)
        for k, f in self.factors.items():
            record = self.forward[k]
            labels, x, p = pilot.inputs(dict(self.sample[k], decision="invented"), dict(f, observed="B"))
            self.assertEqual((labels, x, p), tuple(record[n] for n in ("labels", "factors", "problem")))
            # Standards reports the status of each tested path on the output side.
            self.assertNotIn('"status":', json.dumps((x, p)))
            for name in ("observed", "choice", "position", "after", "decision", "situation", "question"):
                self.assertNotIn('"' + name + '":', json.dumps(record))
            self.assertEqual([r["key"] for r in x["options"]], [r["key"] for r in p["plans"]])
            pilot.controls(k, record["tests"])

    def test_answer_and_access_guards(self):
        def check_rows(choices, access):
            replay.inspect_rows(self.sample, self.review, self.cases, access, choices)

        check_rows(self.choices, self.access)
        self.assertEqual(set(self.choices), set(self.scores))
        self.assertEqual(len(set(self.forward) - set(self.scores)), 29)
        extra = dict(self.choices, E45=dict(self.choices["E47"], line="5"))
        with self.assertRaisesRegex(ValueError, "Answer coverage"):
            check_rows(extra, self.access)
        changed = copy.deepcopy(self.access)
        changed["A41"]["accessTwo"] = "-"
        with self.assertRaisesRegex(ValueError, "access status"):
            forward.check_pairs(self.sample, self.cases, self.factors, changed)
        with self.assertRaisesRegex(ValueError, "taken option"):
            check_rows(self.choices, changed)
        for k, score in self.scores.items():
            self.assertEqual(score["swappedCheck"], dict(fit=pilot.FLIP[score["fit"]], grade=pilot.OTHER[score["grade"]]))
            self.assertEqual(self.forward[k]["labels"][score["observed"]], int(self.choices[k]["position"]))

    def test_parser_no_credit_for_invalid_entries(self):
        probe.fixtures()
        for reason in ("length", None):
            self.assertEqual(probe.parse(self.log[0]["response"], 2, reason), (None, "unfinished"))
        self.assertFalse(any(probe.matches(None, [0, 0, 0, [0]]).values()))
        self.assertEqual(probe.parse('{"first": 1, "second": 1, "completed": 2, "purpose": "0"}', 2, "stop"),
                         (None, "type"))
        self.assertEqual(probe.parse('{"first": 1, "second": 1, "completed": 2, "purpose": 0, "purpose": 0}',
                                     2, "stop"), (None, "syntax"))

    def test_log_and_token_controls(self):
        for rows in (self.log[:-1], [self.log[0], *self.log], self.log[::-1]):
            with self.assertRaisesRegex(ValueError, "translation"):
                comparison.validate(rows, self.sample, {})
        for change, error in (({"bodyHash": "unexpected"}, "source tokens"), ({"refs": [0]*4}, "parse"),
                              ({"tokensEvaluated": 8400}, "context"), ({"response": "{}"}, "response"),
                              ({"promptHash": "wrong"}, "prompt")):
            rows = self.log[:]
            rows[1] = dict(rows[1], **change)
            with self.assertRaisesRegex(ValueError, error):
                comparison.validate(rows, self.sample, {})

    def test_treatment_contrast_includes_exclusions(self):
        with patch.object(probe, "local_api", side_effect=AssertionError("Attempted network access")):
            by_key, result = comparison.compare(self.sample, self.cases, self.factors, self.choices, {})
        self.assertEqual(by_key, self.by_key)
        self.assertEqual(result, self.summary["readings"])
        self.assertFalse(result["candidate"])
        self.assertEqual(result["diagnostics"]["calls"], 4 * (123 + 8))
        for seed, run in result["runs"].items():
            for name, n in (("shared", 25), ("separate", 24), ("excluded", 74),
                            ("all", 123), ("pairs", 49), ("reported", 20), ("controls", 8)):
                for mode in probe.MODES:
                    counts = run["groups"][name][mode]
                    self.assertEqual(counts["n"], n)
                    self.assertEqual(sum(counts["status"].values()), n)
                    self.assertLessEqual(counts["full"], counts["pair"])
                    self.assertLessEqual(counts["pair"], counts["valid"])
            for mode in probe.MODES:
                self.assertEqual(run["groups"]["shared"][mode]["pair"], 3)
                self.assertEqual(run["groups"]["reported"][mode]["full"], 0)
                self.assertEqual(run["groups"]["pairs"][mode]["full"], 1)
            for field in comparison.METRICS:
                changed = run["changes"]["all"][field]
                self.assertFalse(set(changed["gain"]) & set(changed["loss"]))
                both = run["groups"]["all"]
                self.assertEqual(both["repeat"][field] - both["original"][field],
                                 len(changed["gain"]) - len(changed["loss"]))
            self.assertFalse(run["criteria"]["improvedShared"])
        first = result["runs"]["1703"]
        self.assertEqual(first["changes"]["controls"]["full"], {"gain": ["C1"], "loss": []})
        changes = first["changes"]["all"]["pair"]
        self.assertTrue(all(k not in self.cases for k in changes["loss"] + changes["gain"]))
        self.assertFalse(result["runs"]["1704"]["criteria"]["preservedValidity"])

    def test_criterion_rejects_gain_that_loses_a_control(self):
        run = copy.deepcopy(self.summary["readings"]["runs"]["1703"])
        groups = run["groups"]
        groups["shared"]["repeat"]["pair"] += 1
        controls = run["changes"]["controls"]
        self.assertTrue(all(comparison.criteria(groups, controls).values()))
        controls["full"]["loss"].append("C2")
        self.assertFalse(comparison.criteria(groups, controls)["noNewControlFailures"])
        groups["separate"]["repeat"]["pair"] -= 1
        self.assertFalse(comparison.criteria(groups, controls)["preservedSeparate"])

    def test_predictions_and_mention_subsets(self):
        s = self.summary["study"]
        for name, n in (("all", 11), ("withoutRatings", 9), ("withoutOmission", 10), ("withoutBoth", 8)):
            self.assertEqual(s[name]["confirmed"]["n"], n)
            self.assertEqual(s[name]["confirmed"]["goals"].get("single", 0), 0)
            self.assertEqual(s[name]["confirmed"]["standards"].get("alignedOnly", 0), 0)
        self.assertEqual(s["all"]["unique"]["goals"], dict(keys=["A39", "A41"], n=2, matches=0, first=0, second=2))
        self.assertEqual(s["all"]["unique"]["standards"], dict(keys=["R72"], n=1, matches=1, first=1, second=0))
        self.assertEqual(s["all"]["confirmed"]["withoutGoal"], 8)
        self.assertEqual(s["all"]["completed"]["position"], {"1": 8, "2": 12})
        self.assertEqual(s["all"]["goalStates"], {"single": 7, "open": 41, "conflict": 1})
        self.assertFalse(set(s["all"]["pending"]["goalSingle"]) & set(self.scores))

    def test_source_inspection_and_assumptions(self):
        inspected = saved("inspection")
        rows = read("alignment")
        self.assertEqual(inspect_round.alignment(rows, self.by_key, self.cases, self.choices), inspected["alignment"])
        for mode in probe.MODES:
            self.assertEqual(inspected["alignment"][mode]["reported"]["alsoCompletionAndPurpose"], ["A42"])
        rows["A31"]["repeat"] = "covered"
        with self.assertRaisesRegex(ValueError, "line inspection"):
            inspect_round.alignment(rows, self.by_key, self.cases, self.choices)
        for k, results in inspected["tests"].items():
            self.assertEqual(results["original"]["score"], self.scores[k])
            for label, row in results.items():
                if label != "original":
                    self.assertEqual(row["score"]["fit"], "open")
                    self.assertIn(row["score"]["grade"], ("bothSides", "noAnchor"))
        before = saved("sensitivity")
        self.assertEqual(len(before), 11)
        self.assertEqual({k for k, r in before.items() if r["narrow"]["score"]["fit"] != "open"}, {"A08"})
        self.assertEqual(sum("shared" in r for r in before.values()), 4)
        self.assertTrue(all(r["shared"]["score"]["fit"] == "open" for r in before.values() if "shared" in r))
        with (PREV / "reader-form.psv").open() as f:
            self.assertTrue(all(not any(x for key, x in r.items() if key != "key") for r in csv.DictReader(f, delimiter="|")))

    def test_unanimity_keeps_invalid_and_disputed_rows(self):
        result = agreement.run()
        ordered = [(name, b["n"]) for name, b in result.items()]
        self.assertEqual(ordered, [("completed", 16), ("unresolved", 18), ("noPair", 21),
                                  ("different", 28), ("invalid", 40)])
        self.assertEqual(Counter(k for b in result.values() for k in b["keys"]), Counter(self.sample.keys()))
        self.assertEqual(result["noPair"]["availableReports"], ["R54", "R61"])
        self.assertEqual(result["noPair"]["primary"]["pending"], 3)
        self.assertEqual(result["completed"]["primary"]["reported"], 2)
        self.assertEqual(result["completed"]["full"], [])
        self.assertEqual(result["invalid"]["primary"]["reported"], 10)
        self.assertEqual(agreement.classify([[0]*4, None, [0]*4, [0]*4]), "invalid")
        self.assertEqual(agreement.classify([[1,1,0,0]]*3 + [[1,1,1,0]]), "different")

    def test_combined_available_reports(self):
        cases = audit.read("cases")
        before = json.loads((PREV / "scores.json").read_text())
        self.assertTrue(before.keys().isdisjoint(self.scores))
        combined = before | self.scores
        cases.update(self.cases)
        eligible = [s for k, s in combined.items() if cases[k]["access"] == "confirmed"]
        self.assertEqual((len(combined), len(eligible)), (46, 18))
        self.assertTrue(all(s["fit"] != "single" and s["grade"] != "alignedOnly" for s in eligible))
        self.assertEqual(sum(s["fit"] == "contrary" for s in eligible), 1)

    def test_independent_review_is_blank_and_separate(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "form.psv"
            independent.form(path, self.sample)
            self.assertEqual(path.read_bytes(), (HERE / "reader-form.psv").read_bytes())
            with self.assertRaises(FileExistsError):
                independent.form(path, self.sample)
            with path.open() as f:
                rows = list(csv.DictReader(f, delimiter="|"))
        self.assertEqual(len(independent.validate(rows, self.sample, partial=True)), 123)
        with patch.object(independent, "read", side_effect=AssertionError("coding opened too soon")):
            with self.assertRaisesRegex(ValueError, "incomplete"):
                list(independent.differences(rows, self.sample))
        with self.assertRaisesRegex(ValueError, "reordered"):
            independent.validate(rows[::-1], self.sample, partial=True)
        # A self-copy is just a positive control for field comparison.
        for r in rows:
            k = r["key"]
            if k not in self.cases:
                r.update({n: "-" for n in independent.FIELDS})
                continue
            source = {**self.cases[k], **self.factors[k], **self.access[k],
                      "completed": self.choices.get(k, {}).get("line", "-")}
            r.update({n: source[n] for n in independent.FIELDS})
        self.assertTrue(all(not v for _, v in independent.differences(rows, self.sample)))
        by_key = {r["key"]: r for r in rows}
        by_key["A41"]["completed"] = "-"
        by_key["E47"]["oneRoutes"] = "?"
        by_key["E72"].update({n: "-" for n in independent.FIELDS})
        self.assertEqual({k: f for k, f in independent.differences(rows, self.sample) if f},
                         {"A41": ["completed"], "E47": ["oneRoutes"], "E72": ["pair"]})
        by_key["A41"]["oneRoutes"] = "unknownRoute"
        with self.assertRaisesRegex(ValueError, "unknown or repeated"):
            independent.validate(rows, self.sample)


if __name__ == "__main__":
    unittest.main()
