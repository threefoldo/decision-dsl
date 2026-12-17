"""Check the development replay, the boundary around the recorded choice and the stopping rule."""
from collections import Counter
from copy import deepcopy
import csv
import gzip
from itertools import combinations
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import archive
import challenge
import experiment
from inputs import HERE, engine, read
import pipeline
import repair_program
import report
import sensitivity


def rows(label):
    with gzip.open(HERE / (label + ".jsonl.gz"), "rt") as f:
        records = [json.loads(s, object_pairs_hook=engine.batch.unique) for s in f]
    result = {r["case"]: r for r in records}
    if len(result) != len(records):
        raise ValueError("repeated record")
    return result


class RepairStudy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items, cls.programs = pipeline.inputs()
        cls.candidates = json.loads((HERE / "policies.json").read_text())
        cls.forecasts = rows("forecasts")
        cls.scores = rows("scores")
        cls.timing = rows("timing")
        cls.review = rows("review")
        cls.summary = json.loads((HERE / "summary.json").read_text())
        cls.direct = rows("sensitivity")

    def test_inputs_use_only_source_coding(self):
        allowed = {
            "accounts",
            "cases",
            "changes",
            "checks",
            "claims",
            "connections",
            "contrasts",
            "development",
            "dialogues",
            "eligibility",
            "exchanges",
            "factors",
            "inquiries",
            "observations",
            "offers",
            "prior",
            "ratings",
            "sample",
        }
        real_open = Path.open

        def earlier(file, *args, **kwargs):
            self.assertEqual(file.suffix, ".psv")
            self.assertIn(file.stem, allowed)
            return real_open(file, *args, **kwargs)

        with patch.object(Path, "open", earlier):
            items, programs = pipeline.inputs()
        self.assertEqual(items, self.items)
        self.assertEqual(programs, self.programs)
        stored = rows("programs")
        self.assertEqual(len(programs), 406)
        self.assertEqual(stored.keys(), programs.keys())
        for k, p in programs.items():
            self.assertEqual(p, stored[k]["program"])
            public = repair_program.display(p)
            self.assertNotRegex(
                json.dumps(public),
                r'"(actual|observed|recorded|answers?|position|fit|kept|verdict|chains|score)"\s*:',
                k,
            )
            self.assertEqual(repair_program.decode(public), p)
            sensitivity.validate(p)
            self.assertEqual(p["early"]["models"]["original"], items[k]["factors"])
            self.assertEqual(self.forecasts[k]["program"], engine.digest(p))

    def test_both_forecasts_and_scores_match_the_displayed_program(self):
        records, summary = report.comparison(
            self.items, self.programs, self.candidates, self.forecasts, self.scores, self.timing
        )
        self.assertEqual(records, self.review)
        self.assertEqual(summary, self.summary)
        self.assertEqual(len(pipeline.FIXED), 81)
        self.assertEqual(len(self.candidates["priority"]), 110)
        for k, forecast in self.forecasts.items():
            trials = pipeline.trials(forecast)
            self.assertEqual([t["name"] for t in trials], list(pipeline.FIXED))
            self.assertEqual(self.direct[k]["attempts"], engine.digest(trials))
            self.assertEqual(self.direct[k]["program"], forecast["program"])
            self.assertEqual(self.scores[k]["forecast"], engine.digest(forecast))
            self.assertEqual(self.direct[k]["full"], next(t for t in trials if t["name"] == "bounded"))
            self.assertEqual(set(self.direct[k]["without"]), set(sensitivity.REMOVALS))
            self.assertEqual(self.review[k]["kept"], self.direct[k]["full"]["result"]["kept"])
            for target, key in (("primary", "observed"), ("chat", "position")):
                scores = self.scores[k][target]
                label = self.scores[k][key]
                if label is None:
                    self.assertIsNone(scores)
                    continue
                for trial in trials:
                    retained = trial["result"]["kept"]
                    expected = (
                        "open" if len(retained) == 2 else "single" if retained == [label] else "contrary"
                    )
                    self.assertEqual(scores[trial["name"]], expected, (k, target, trial["name"]))

    def test_all_failures_and_regressions(self):
        s = self.summary
        self.assertEqual((s["scored"], s["unscored"], s["failed"], s["after"]), (360, 46, 282, 198))
        self.assertEqual(s["comparison"]["before"], dict(single=78, contrary=39, open=229, conflict=14))
        self.assertEqual(s["comparison"]["after"], dict(single=162, contrary=26, open=163, conflict=9))
        self.assertEqual(
            s["policies"]["bounded"],
            dict(
                match=162,
                mismatch=26,
                undecided=172,
                unscored=46,
                corrected=13,
                resolved=72,
                reversed=0,
                withdrawn=1,
                newErrors=0,
                reopened=0,
            ),
        )
        self.assertEqual(
            s["diagnoses"],
            dict(
                recovered=85,
                alternative=102,
                noDirection=68,
                onlyRival=27,
                retained=77,
                withdrawn=1,
                unscored=46,
            ),
        )
        self.assertEqual(s["data"], dict(evidence=68, routes=26, changed=87))
        self.assertEqual([s["stages"][n] for n in report.STEPS], [76, 71, 19, 9, 2, 9, 1, 0, 95])
        self.assertEqual(s["policies"]["revised"]["corrected"], 0)
        self.assertEqual(s["policies"]["wider"]["reversed"], 2)
        self.assertEqual(s["policies"]["wider"]["newErrors"], 11)
        self.assertEqual(s["negativeOnly"], ["PFG-3936"])
        self.assertEqual(self.scores["PFG-3936"]["primary"]["reverse"], "single")
        self.assertEqual(self.review["PFG-3936"]["diagnostic"], "onlyRival")
        self.assertEqual(self.review["A05"]["diagnostic"], "noDirection")
        self.assertEqual(self.review["E06"]["diagnostic"], "withdrawn")
        self.assertEqual(self.direct["E06"]["without"]["revision"]["result"]["kept"], ["B"])
        self.assertEqual(self.review["E16"]["after"], "conflict")
        self.assertEqual(
            self.direct["E16"]["full"]["reasons"], [["priorCommitment", "A"], ["sustainBond", "B"]]
        )
        self.assertEqual(self.direct["H48795"]["full"]["reasons"], [["sustainBond", "A"]])
        self.assertEqual(self.direct["H39502"]["full"]["reasons"], [["sustainBond", "B"]])

    def test_each_unsupported_case_has_a_question_and_no_available_fit(self):
        questions = read("questions")
        self.assertEqual(len(questions), 95)
        self.assertEqual(self.summary["pairs"]["priority"], dict(all=3669, scored=3655))
        for k, r in self.review.items():
            forecast = self.forecasts[k]
            for stage in ("initial", "priority"):
                t = forecast[stage]
                names = [n for n, _ in t["alone"]]
                self.assertEqual([tuple(pair) for pair, _ in t["pairs"]], list(combinations(names, 2)))
                possible = {held[0] for _, held in t["alone"] if len(held) == 1}
                self.assertEqual(possible, set(t["possible"]))
                for _, held in t["pairs"]:
                    if len(held) == 1:
                        self.assertIn(held[0], possible, k)
            if k in questions:
                self.assertEqual(r["question"], questions[k]["missing"])
                self.assertNotIn(r["observed"], r["possible"])
                self.assertFalse(r["fits"] or r["reasons"])
                self.assertTrue(
                    all(x["result"]["kept"] != [r["observed"]] for x in self.direct[k]["without"].values())
                )
            elif r["observed"]:
                self.assertIn(r["observed"], r["possible"])
            else:
                self.assertEqual(r["diagnostic"], "unscored")
        removed = json.loads((HERE / "sensitivity.json").read_text())
        self.assertTrue(all(not r["uncovered"] for r in removed.values()))

    def test_identical_programs_with_different_records(self):
        self.assertEqual(
            self.summary["collisions"], dict(groups=175, mixed=15, cases=81, minimum=30, unsupported=60)
        )
        floor = 0
        for group in self.summary["masked"]:
            self.assertEqual(
                len({engine.digest(report.neutral(self.programs[k])) for k in group["cases"]}), 1
            )
            self.assertEqual(len({tuple(self.review[k]["kept"]) for k in group["cases"]}), 1)
            counts = Counter(self.scores[k]["observed"] for k in group["cases"])
            self.assertEqual(min(counts["G"], counts["K"]), group["minimum"])
            floor += group["minimum"]
        self.assertEqual(floor, 30)

    def test_first_position_and_later_information_are_separate(self):
        self.assertEqual(self.summary["timing"]["all"]["positions"], dict(same=128, different=33, unknown=86))
        stats = self.summary["timing"]["unsupported"]
        self.assertEqual(
            (stats["total"], stats["noReply"], stats["newDirection"], stats["unique"]), (85, 15, 18, 10)
        )
        self.assertEqual((self.scores["PFG-744"]["position"], self.scores["PFG-744"]["observed"]), ("G", "K"))
        self.assertEqual(self.timing["PFG-15830"]["turn"], "15851")
        self.assertEqual(
            self.programs["PFG-15830"]["additions"]["inquiry"], dict(scope="plan", outstanding=False)
        )
        self.assertEqual(self.direct["PFG-15830"]["full"]["reasons"], [["currentCheck", "K"]])
        self.assertEqual(self.direct["PFG-15830"]["without"]["timing"]["result"]["kept"], ["G"])
        self.assertEqual(self.direct["PFG-18784"]["full"]["reasons"], [["care", "G"]])
        late = [k for k, r in self.timing.items() if "disclosure" in r]
        self.assertEqual(len(late), 13)
        for k in late:
            self.assertEqual(self.programs[k]["early"]["supplement"]["basis"], "none")
            self.assertEqual(self.programs[k]["early"]["supplement"]["features"], ["unknown", "unknown"])
            self.assertFalse(self.forecasts[k]["translation"]["paths"])

    def test_direct_lean_run_has_no_file_dependencies_on_answers(self):
        keys = ["PFG-15830", "PFG-744", "A05", "E16", "H39502"]
        batch = {k: self.programs[k] for k in keys}
        with patch.object(Path, "open", side_effect=AssertionError("unexpected file dependency")):
            result = sensitivity.forward(batch)
        for k in keys:
            self.assertEqual(dict(case=k, **result[k]), self.direct[k])
        digest = engine.digest(result)
        records = {k: self.scores[k]["observed"] for k in keys}
        rivals = {k: next(key for key in result[k]["keys"] if key != label) for k, label in records.items()}
        actual = sensitivity.compare(result, records)
        other = sensitivity.compare(result, rivals)
        self.assertEqual(engine.digest(result), digest)
        self.assertEqual(actual["PFG-15830"]["full"], "single")
        self.assertEqual(other["PFG-15830"]["full"], "contrary")
        for k in keys:
            self.assertEqual({n: engine.FLIP[v] for n, v in actual[k].items()}, other[k])

    def test_reject_answer_fields_and_inconsistent_representations(self):
        for path in (
            (),
            ("early", "supplement"),
            ("early", "models", "original"),
            ("expanded", "shared"),
            ("revisions", "invitation"),
            ("additions", "inquiry"),
            ("early", "supplement", "situation", "menu", 0),
        ):
            p = deepcopy(self.programs["PFG-15830"])
            nested = p
            for name in path:
                nested = nested[name]
            nested["observed"] = "K"
            with self.assertRaises(ValueError, msg=path):
                sensitivity.validate(p)
        for path, name, value in (
            (("early", "supplement"), "basis", "atGoal"),
            (("revisions", "invitation"), "own", []),
            (
                ("early", "models", "revised"),
                "options",
                self.programs["PFG-15830"]["early"]["models"]["original"]["options"],
            ),
        ):
            p = deepcopy(self.programs["PFG-15830"])
            nested = p
            for part in path:
                nested = nested[part]
            nested[name] = value
            with self.assertRaises(ValueError):
                sensitivity.validate(p)
        p = next(p for p in self.programs.values() if p["additions"]["exchange"])
        invalid = repair_program.display(p)
        invalid["additions"]["exchange"]["answer"] = "K"
        with self.assertRaises(ValueError):
            repair_program.decode(invalid)

    def test_lean_rejects_leaked_records_and_invented_survivors(self):
        k = "PFG-15830"
        q = experiment.arguments(self.programs[k]["early"], self.forecasts[k]["translation"]["traces"])
        nested = deepcopy(q)
        nested["supplement"]["observed"] = "K"
        grade = dict(keys=["G", "K"], observed="G", retained=[["K"]])
        for mode, record in (
            ("--forward", dict(q, observed="K")),
            ("--forward", nested),
            ("--score", dict(grade, observed="X")),
            ("--score", dict(grade, retained=[["X"]])),
        ):
            proc = subprocess.run(
                [engine.batch.LAKE, "env", "lean", "--run", str(HERE / "Run.lean"), mode],
                cwd=engine.batch.LIB,
                input=json.dumps(record) + "\n",
                text=True,
                capture_output=True,
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertRegex(proc.stderr, "expected exactly|invalid answer|invalid survivors")

    def test_family_replay_starts_from_unlabelled_programs(self):
        saved = rows("challenge-forward")
        tests = challenge.direct(self.programs)
        self.assertEqual(len(tests), 406)
        self.assertEqual(sum(bool(x["groups"]) for x in tests.values()), 43)
        self.assertEqual(sum(len(x["trials"]) for x in tests.values()), 654)
        scores = rows("challenge-scores")
        for k, result in tests.items():
            self.assertEqual(dict(case=k, **result), saved[k])
            self.assertEqual(engine.digest(result), scores[k]["forecast"])
            self.assertEqual(result["trials"][0]["result"], self.direct[k]["full"]["result"])
            self.assertEqual(result["attempts"], self.direct[k]["attempts"])
            for field, target in (("primary", "observed"), ("chat", "position")):
                record = self.scores[k][target]
                if record is None:
                    self.assertIsNone(scores[k][field])
                    continue
                for attempt in result["trials"]:
                    remaining = attempt["result"]["kept"]
                    expected = (
                        "open" if len(remaining) > 1 else "single" if remaining == [record] else "contrary"
                    )
                    self.assertEqual(scores[k][field][attempt["code"]], expected)
            if self.review[k]["question"]:
                self.assertTrue(
                    all(v["result"]["kept"] != [self.review[k]["observed"]] for v in result["trials"])
                )
        example = scores["PFG-2501"]
        self.assertEqual((example["primary"]["20"], example["chat"]["20"]), ("contrary", "single"))
        self.assertEqual((example["primary"]["00"], example["chat"]["00"]), ("single", "contrary"))

    def test_all_global_assignments_track_each_changed_record(self):
        families, codes = challenge.catalog()
        raw = rows("challenge-forward")
        scores = rows("challenge-scores")
        table = json.loads((HERE / "challenge.json").read_text())
        self.assertEqual((table["total"], table["improved"], table["preserved"]), (6561, 0, 1))
        self.assertEqual(table["families"], families)
        self.assertEqual(sum(x["count"] for x in table["assignments"]), 6561)
        by_name = {v["name"]: i for i, v in enumerate(families)}
        affected = {k: [by_name[n] for n, _ in r["groups"]] for k, r in raw.items() if r["groups"]}
        self.assertEqual(len(affected), 43)
        outside = Counter(
            r["primary"]["bounded"] for k, r in self.scores.items() if r["primary"] and k not in affected
        )
        with (HERE / "assignments.psv").open() as stream:
            full = list(csv.DictReader(stream, delimiter="|"))
        self.assertEqual([r["code"] for r in full], codes)
        for row in full:
            c = row["code"]
            counts = outside.copy()
            for k, positions in affected.items():
                local = "".join(c[i] for i in positions)
                counts[scores[k]["primary"][local]] += 1
            self.assertEqual(
                (counts["single"], counts["contrary"], counts["open"]),
                tuple(int(row[x]) for x in ("match", "mismatch", "undecided")),
            )
            if c != "00000000":
                self.assertGreater(int(row["reversed"]) + int(row["withdrawn"]), 0)
        self.assertEqual(max(int(r["match"]) for r in full), 164)
        self.assertEqual(max(int(r["corrected"]) for r in full), 15)
        self.assertEqual(min(int(r["mismatch"]) for r in full), 11)

    def test_family_replay_uses_the_same_controls_as_the_first_run(self):
        keys = ["PFG-2501", "PFG-18872", "PFG-18784", "PFG-2244", "PFG-744", "H48795", "E16"]
        batch = {
            (k, op): sensitivity.control(self.programs[k], op) for k in keys for op in sensitivity.CONTROLS
        }
        trials = challenge.direct(batch)
        reference = rows("challenge-forward")
        for k in keys:
            orig = reference[k]
            for name in sensitivity.CONTROLS:
                altered = trials[k, name]
                if name in ("noEvidence", "equal", "hideA", "hideB"):
                    self.assertFalse(altered["groups"])
                    self.assertEqual(altered["trials"][0]["result"]["state"], "noReason")
                else:
                    self.assertEqual([n for n, _ in orig["groups"]], [n for n, _ in altered["groups"]])
                    swap = dict(zip(orig["keys"], orig["keys"][::-1]))
                    for a, b in zip(orig["trials"], altered["trials"], strict=True):
                        v = a["result"]["kept"]
                        expected = (
                            v[::-1] if name == "reverse" else [swap[x] for x in v] if name == "rename" else v
                        )
                        self.assertEqual(b["result"]["kept"], expected)

    def test_frozen_capture_rejects_mismatch_and_overwrite(self):
        with TemporaryDirectory() as tmp:
            for name in ("record.psv", "program.jsonl.gz"):
                p = Path(tmp) / name
                archive.capture(p, "first", create=True)
                archive.capture(p, "first")
                with self.assertRaises(FileExistsError):
                    archive.capture(p, "change", create=True)
                with self.assertRaises(ValueError):
                    archive.capture(p, "change")
                archive.capture(p, "first")


if __name__ == "__main__":
    unittest.main()
