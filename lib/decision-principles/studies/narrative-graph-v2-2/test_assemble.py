"""Exercise the reviewed-record boundary independently of raw-source extraction."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from assemble import HERE, SOURCE, PREDICATE, assemble, project, read
from data_processing.narrative_extraction.record import EVENTS, FIELDS, fingerprint


class HandoffTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.review = read(SOURCE / "review.json")
        cls.records = {p.stem: read(p) for p in (SOURCE / "records").glob("*.json")}
        cls.house = cls.records["H100696.1"]
        cls.scenarios = read(HERE / "scenarios.json")

    def test_every_claim_maps_once_with_its_own_phase_and_source(self):
        self.assertEqual(set(PREDICATE), set.union(*FIELDS.values()))
        self.assertEqual(set(self.records), set(self.review["records"]))
        for key, row in self.records.items():
            before = fingerprint(row)
            s = project(row, self.review)
            claims = [x for x in s["dots"] if x["atom"]["pred"] not in ("actor", "option")]
            for c, n in zip(row["claims"], claims, strict=True):
                self.assertEqual(n["phase"], c["time"])
                self.assertEqual(n["kind"], "storyFact")
                self.assertEqual(n["atom"]["pred"], PREDICATE[c["field"]])
                args = [c["subject"], *c["values"]]
                if c["field"] in ("occasion", "occasion_category"):
                    args = c["values"]
                elif c["field"] == "requirement":
                    args.insert(0, row["actor"])
                self.assertEqual(n["atom"]["args"], args)
                a, b = c["span"]
                self.assertEqual(n["source"], f'{row["source"]}/chars/{a}-{b}/reporter/{row["reporter"]}')
            self.assertEqual(
                s["inventory"],
                [n["atom"] for n in claims if n["atom"]["pred"] in {PREDICATE[k] for k in EVENTS}],
            )
            self.assertNotIn(row["window"], str(s))
            self.assertFalse(s["bridges"])
            self.assertEqual(fingerprint(row), before)
            self.assertEqual(row["episode"], key)

    def test_mismatch_is_rejected_without_output_or_a_fallback(self):
        for altered in [
            dict(self.house, claims=self.house["claims"][:-1]),
            dict(self.house, claims=self.house["claims"][1:]),
            dict(self.house, reporter="somebody_else"),
            dict(self.house, menu=self.house["menu"][::-1]),
            dict(self.house, raw="an alternate account"),
            {"text": "I chose to sell my house."},
        ]:
            with TemporaryDirectory() as tmp:
                file = Path(tmp) / "input.json"
                file.write_text(json.dumps(altered))
                run = subprocess.run(
                    [
                        sys.executable,
                        str(HERE / "assemble.py"),
                        str(file),
                        "--scope",
                        "house",
                        "--scenarios",
                        str(HERE / "scenarios.json"),
                        "--op",
                        "fit",
                    ],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(run.returncode, 2)
                self.assertEqual(run.stdout, "")
                self.assertEqual(read(file), altered)

    def test_all_extraction_fields_have_a_typed_projection(self):
        """Synthetic fixture for the contract, independent of any observed story."""
        from cases import build, execute, library

        actor = "writer"
        fields = [
            ("circumstance", actor, "morning"),
            ("occasion", actor, "opening"),
            ("occasion_category", actor, "opening ceremony"),
            ("meets_expectation", "A", "attendance"),
            ("goal", actor, "enter"),
            ("goal_condition", actor, "enter ticket"),
            ("requirement", "B", "permit"),
            ("missing", actor, "ticket"),
            ("satisfied", actor, "permit"),
            ("option_feature", "A", "short_trip"),
            ("option_category", "A", "local_trip"),
            ("available", actor, "A"),
            ("unavailable", actor, "B"),
            ("effect", "A", "ticket"),
            ("negative_effect", "B", "ticket"),
            ("possible_effect", "A", "seat"),
            ("plan", actor, "B"),
            ("revision", actor, "B A"),
            ("choice", actor, "A"),
            ("disclosure", actor, "venue"),
            ("feeling", actor, "happy"),
            ("outcome", actor, "seat"),
        ]
        self.assertEqual({tag for tag, *_ in fields}, set(PREDICATE))
        phases = {key: time for time, keys in FIELDS.items() for key in keys}
        claims = [
            dict(
                time=phases[tag],
                field=tag,
                subject=person,
                values=values.split(),
                span=[i, i + 1],
                sha256="1" * 64,
            )
            for i, (tag, person, values) in enumerate(fields)
        ]
        row = dict(
            schema="narrative-source/1",
            episode="control.1",
            source="synthetic",
            sourceSha256="a" * 64,
            actor=actor,
            reporter="colleague",
            window="Test",
            claims=claims,
            menu=[dict(key=k, meaning=k, origin="reported") for k in ("A", "B")],
        )
        events = [
            ["plan", actor, "B", 16, 17],
            ["revision", actor, "B", "A", 17, 18],
            ["choice", actor, "A", 18, 19],
            ["feeling", actor, "happy", 20, 21],
            ["outcome", actor, "seat", 21, 22],
        ]
        entry = dict(
            status="reviewed",
            basis="Synthetic projection test",
            recordSha256=fingerprint(row),
            events=events,
        )
        register = dict(schema="narrative-release/1", version="test", records={row["episode"]: entry})
        w = assemble(row, register, "transfer")
        observations = w["story"]["dots"][3:]
        self.assertEqual(len(observations), len(claims))
        self.assertTrue(all(n["source"].endswith("/reporter/colleague") for n in observations))
        self.assertEqual(observations[2]["atom"], dict(pred="instance_of", args=["opening", "ceremony"]))
        self.assertEqual(
            observations[6]["atom"], dict(pred="requires_before", args=["writer", "B", "permit"])
        )
        build()
        (result,) = execute([dict(op="validate", library=library(), window=w)])
        self.assertEqual(result["id"], "control.1")

    def test_overrides_cannot_edit_record(self):
        original = project(self.house, self.review)
        sc = self.scenarios["H100696.1"]
        w = assemble(self.house, self.review, "move", scenario=sc)
        self.assertEqual(original["dots"], w["story"]["dots"])
        self.assertEqual(original["inventory"], w["story"]["inventory"])
        self.assertTrue(all(x["kind"] in ("setting", "assumption") for x in w["story"]["context"]))
        for bad in [
            dict(sc, recordSha256="a" * 64),
            dict(sc, remove=["goal_condition"]),
            dict(sc, source=["goal"]),
            dict(sc, premises=[["storyFact", "control", "met", "writer", "x"]]),
            dict(sc, premises=[["assumption", "x", "actual_action", "writer", "A"]]),
            dict(sc, premises=[["assumption", "x", "has_goal", "writer", "x"]]),
            dict(sc, premises=[["assumption", "x", "feasible", "writer", "A"]]),
        ]:
            with self.assertRaises(ValueError):
                assemble(self.house, self.review, "move", scenario=bad)

    def test_no_model_or_raw_reader_import(self):
        code = """import sys
import assemble as a
w=a.reviewed_window("H100696.1","sale","requireKnown")
for name in ("translate","select_pilot","data_processing.narrative_extraction.review",
             "data_processing.narrative_extraction.corpus","urllib.request"):
    assert name not in sys.modules,name
"""
        subprocess.run([sys.executable, "-c", code], cwd=HERE, check=True)

    def test_standalone_assembly_and_saved_program_execute_like_the_examples(self):
        from cases import build, example, execute, request

        build()
        wed = SOURCE / "records/Sai8xi5.3.json"
        weekend = SOURCE / "records/Sai8xi5.1.json"
        cmd = [sys.executable, HERE / "assemble.py", "--scope", "theater", "--assume-offered"]
        extra = ["--scenarios", HERE / "scenarios.json", "--defaults", HERE / "defaults.json"]
        raw = json.loads(subprocess.check_output([*cmd, weekend, wed, "--op", "fit"]))
        self.assertEqual(raw, example("theater", source_only=True))
        full = json.loads(subprocess.check_output([*cmd, weekend, wed, "--op", "fit", *extra]))
        self.assertEqual(full, example("theater"))
        (report,) = execute([full])
        saved = report["solutions"][0]["policy"]
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "policy.json"
            path.write_text(json.dumps(saved))
            requests = [
                json.loads(subprocess.check_output([*cmd, wed, "--op", op, "--policy", path, *extra]))
                for op in ("forward", "assess", "explain")
            ]
            for job in requests:
                self.assertEqual(job, request(full["windows"][1], full["library"], saved, job["op"]))
            story = requests[0]["window"]["story"]
            self.assertIsNone(story["inventory"])
            self.assertFalse(story["targets"])
            self.assertTrue(all(n["phase"] == "before" for n in story["dots"]))
            f, score, audit = execute(requests)
            self.assertEqual(f, score["forecast"])
            self.assertEqual(audit["assessment"], score)
            self.assertEqual(score["grade"], "matchRecord")
            # Do not emit a partial group when its second input failed review.
            altered = dict(read(wed), claims=[])
            path.write_text(json.dumps(altered))
            failure = subprocess.run([*cmd, weekend, path, "--op", "fit"], capture_output=True)
            self.assertEqual(failure.returncode, 2)
            self.assertEqual(failure.stdout, b"")
            self.assertIn(b"inventory mismatch", failure.stderr)

    def test_lean_accepts_each_reviewed_record_before_any_scenario(self):
        from cases import build, execute, library, request

        build()
        ws = [assemble(x, self.review, "handoff", "assumeOffered") for x in self.records.values()]
        rs = execute([dict(op="validate", library=library(), window=w) for w in ws])
        self.assertEqual([r["id"] for r in rs], list(self.records))
        raw = assemble(self.house, self.review, "move", "assumeOffered")
        framed = assemble(self.house, self.review, "move", "assumeOffered", self.scenarios["H100696.1"])
        a, b = execute([request(w, library()) for w in [raw, framed]])
        self.assertEqual(a["decision"]["result"]["state"], "noReason")
        self.assertEqual(b["decision"]["result"]["kept"], ["A"])
        self.assertEqual(b["decision"]["leadingEvidence"], [["relocate", "conditional"]])

    def test_visit_preserves_all_four_events_without_asserting_the_expectation(self):
        from cases import build, example, execute, request

        build()
        observed, proposed = example("visit", source_only=True), example("visit")
        original, w = [job["windows"][0] for job in (observed, proposed)]
        s = w["story"]
        self.assertEqual(s["dots"], original["story"]["dots"])
        self.assertEqual(s["inventory"], original["story"]["inventory"])
        self.assertNotIn("gather_with_family_in_person", str(s["dots"]))
        self.assertEqual(s["targets"], ["initial_plan", "changed_mind", "actual_action", "later_feeling"])
        self.assertIn(dict(pred="occasion", args=["Easter"]), [n["atom"] for n in s["dots"]])
        self.assertEqual(s["context"][-1]["kind"], "assumption")
        before, after = execute([observed, proposed])
        self.assertEqual(before["trials"][0]["unrankedGrade"], "contrary")
        self.assertFalse(before["solutions"])
        self.assertEqual(after["trials"][0]["unrankedGrade"], "openResult")
        (solution,) = after["solutions"]
        (audit,) = execute([request(w, proposed["library"], solution["policy"], "explain")])
        (shift,) = audit["shifts"]
        readings = (audit["withoutPolicy"], audit["withPolicy"], shift)
        self.assertEqual([len(x["coverage"]["connected"]) for x in readings], [2, 3, 4])
        self.assertEqual([x["allEventsExplained"] for x in readings], [False, False, True])
        self.assertEqual(shift["hypotheses"][-1]["atom"]["pred"], "salience_shift")


if __name__ == "__main__":
    unittest.main(verbosity=2)
