"""Run the same Lean comparisons under changed menus, facts, parameters and records."""
from copy import deepcopy
import json
import unittest
from unittest.mock import patch

import controls
import inputs_map
import profile_data
import replay
import runner as run


def example(label):
    return json.loads((run.HERE / "examples" / (label + ".json")).read_text())


def prediction(forecast):
    (result,) = run.outputs(forecast).values()
    return result["result"]["state"], result["result"]["kept"]


def suite(program, overrides):
    return run.forward(
        dict(program, parameters=program.get("parameters", {}) | change) for change in overrides
    )


class PropertyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        run.build()
        cls.programs = inputs_map.load()

    def test_planned_check_can_be_first_equal_or_ignored(self):
        runs = suite(example("planning"), [{}, {"prioritizePlans": False}, {"considerPlans": False}])
        self.assertEqual(
            list(map(prediction, runs)),
            [("single", ["wait"]), ("conflict", ["now", "wait"]), ("single", ["now"])],
        )
        for f in runs:
            self.assertNotIn("event.risk", f["trace"]["facts"])
        self.assertEqual(len({f["modelHash"] for f in runs}), 1)
        self.assertEqual(len({f["inputHash"] for f in runs}), 3)

    def test_source_timing_and_cleared_checks(self):
        p = example("planning")
        active = dict(
            p, situation=dict(p["situation"], evidence=["scope.before", "outstanding", "basis.goal"])
        )
        cleared = dict(p, situation=dict(p["situation"], evidence=["scope.before", "cleared", "basis.goal"]))
        tests = [active, cleared]
        for phase in ("disclosure", "later", "hypothetical"):
            tests.append(
                dict(
                    p,
                    situation=dict(
                        p["situation"], evidence=[{"fact": "scope.plan", "phase": phase}, "basis.goal"]
                    ),
                )
            )
        f, *rest = run.forward(tests)
        self.assertEqual(run.outputs(f)["choice"]["result"]["first"], ["unmetCondition"])
        self.assertEqual(list(map(prediction, rest)), [("single", ["now"])] * 4)

    def test_hard_requirements_precede_preferences(self):
        p = example("service")
        values = suite(
            p,
            [
                {},
                {"costLimit": 60},
                {"costLimit": 59},
                {"costLimit": 140, "requireClearance": True},
                {"enforceDuration": True, "durationLimit": 2},
                {"enforceQuality": True, "qualityFloor": 88},
            ],
        )
        self.assertEqual(
            [prediction(f) for f in values],
            [
                ("single", ["express"]),
                ("required", ["basic"]),
                ("unavailable", []),
                ("incomplete", ["basic", "express", "custom"]),
                ("required", ["express"]),
                ("unavailable", []),
            ],
        )
        self.assertEqual(
            [v["grades"]["choice"] for v in run.compare((f, "express") for f in values)],
            ["single", "contrary", "unavailable", "incomplete", "single", "unavailable"],
        )
        for f in values[1:]:
            self.assertFalse(f["trace"]["tests"])
            self.assertFalse(run.outputs(f)["choice"]["reasons"])

    def test_only_remaining_option_unknown(self):
        p = example("service")
        p["situation"]["options"][0]["properties"]["cost"] = None
        f = suite(p, [{"costLimit": 50}])[0]
        self.assertEqual(prediction(f), ("incomplete", ["basic"]))
        self.assertEqual(run.compare([(f, "basic")])[0]["grades"]["choice"], "incomplete")

    def test_inline_task_and_priority_scope(self):
        p = example("rooms")
        changed = [
            dict(p, claims=[dict(p["claims"][0], kind=kind)])
            for kind in ("actorComparison", "primaryInScope", "otherSpeaker", "otherScope", "later")
        ]
        forecasts = run.forward(
            changed + [dict(p, parameters={"minimizeWalk": True}), dict(p, parameters={"attendees": 11})]
        )
        self.assertEqual(
            list(map(prediction, forecasts)),
            [("single", ["east"])] * 2
            + [("conflict", ["east", "west"])] * 3
            + [("single", ["west"]), ("required", ["west"])],
        )
        with self.assertRaisesRegex(ValueError, "invalid ordering"):
            run.forward(
                [
                    dict(
                        p,
                        claims=p["claims"]
                        + [dict(first="distance", second="acoustics", kind="primaryInScope")],
                    )
                ]
            )

    def test_partial_tie_and_equal_rivals(self):
        p = example("rooms")
        p["parameters"] = {"minimizeWalk": True}
        p["situation"]["options"][2]["properties"]["video"] = True
        p["situation"]["options"][2]["properties"]["walk"] = 3
        tied = run.forward([p])[0]
        self.assertEqual(prediction(tied), ("tie", ["west", "annex"]))
        grades = run.compare([(tied, "annex"), (tied, "east")])
        self.assertEqual([x["grades"]["room"] for x in grades], ["narrow", "contrary"])
        for option in p["situation"]["options"]:
            option["properties"] = p["situation"]["options"][1]["properties"]
        self.assertEqual(prediction(run.forward([p])[0]), ("noReason", ["east", "west", "annex"]))

    def test_unknown_boolean_is_not_false(self):
        p = example("planning")
        p["situation"]["options"][1]["properties"]["participates"] = None
        p["situation"]["evidence"] = ["scope.plan"]
        empty = deepcopy(p)
        empty["situation"]["options"][1]["properties"] = {}
        forecasts = run.forward([p, empty])
        for f in forecasts:
            self.assertEqual(prediction(f), ("noReason", ["now", "wait"]))
            self.assertTrue(all(v["selected"] is None for v in f["trace"]["tests"]))

    def test_model_errors_and_topology(self):
        p = example("rooms")
        spec = p["profile"]
        for update in (
            dict(outputs=["missing"]),
            dict(flags=spec["flags"] + ["walk"]),
            dict(facts=["@minimizeWalk"]),
            dict(requirements=[dict(field="seats", test="present")]),
            dict(requirements=[dict(field="walk", test="atMost", limit="missing")]),
            dict(rules=[dict(spec["rules"][0], gate=dict(all=["undefined"]))]),
            dict(steps=spec["steps"][::-1]),
            dict(steps=[dict(spec["steps"][0], only=["undefined"])] + spec["steps"][1:]),
        ):
            with self.subTest(update=update), self.assertRaises(ValueError):
                run.forward([dict(p, profile=spec | update)])

    def test_input_boundary(self):
        p = example("service")
        o = p["situation"]["options"]
        foreign = [
            dict(p, observed="basic"),
            dict(p, goals=[]),
            dict(p, parameters={"costLimit": True}),
            dict(p, parameters={"qualityFloor": -1}),
            dict(p, parameters={"enforceCost": 1}),
            dict(p, parameters={"unregistered": True}),
            dict(p, situation=dict(p["situation"], options=o[:1])),
            dict(p, situation=dict(p["situation"], options=o[:1] * 2)),
            dict(p, situation=dict(p["situation"], evidence=["@enforceCost"])),
            dict(p, situation=dict(p["situation"], evidence=["cleared", "outstanding"])),
            dict(p, profile=dict(example("rooms")["profile"], observed="basic")),
        ]
        for field, value in (("cost", -1), ("cost", False), ("feature", 1), ("verdict", True)):
            bad = deepcopy(p)
            bad["situation"]["options"][0]["properties"][field] = value
            foreign.append(bad)
        for bad in foreign:
            with self.subTest(keys=bad.keys()), self.assertRaises(ValueError):
                run.forward([bad])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            json.loads('{"key":"A","key":"B"}', object_pairs_hook=profile_data.unique)

    def test_source_views_cannot_contain_conclusions(self):
        for path, value in [
            (["library", "views", "original", "observed"], "K"),
            (["library", "situation", "reasons"], []),
            (["library", "evidence", "result"], {}),
            (["library", "views", "precise", "goals"], []),
            (["library", "views", "evidence", "options", 0, "key"], "K"),
            (["situation", "options", 1, "ranking"], 1),
            (["situation", "evidence"], ["completeRoutes"]),
            (["situation", "evidence"], ["scope.before", "scope.plan"]),
            (["claims"], [{"observed": "G"}]),
        ]:
            p = deepcopy(self.programs["PFG-15830"])
            row = p
            for part in path[:-1]:
                row = row[part]
            row[path[-1]] = value
            with self.subTest(field=path), self.assertRaises(ValueError):
                run.forward([p])

    def test_actual_program_without_a_record_store(self):
        program = self.programs["PFG-15830"]
        with patch.object(inputs_map, "load", side_effect=AssertionError("read archive")), patch.object(
            replay, "lines", side_effect=AssertionError("read grades")
        ):
            runs = suite(program, [{}, {"prioritizePlans": False}, {"considerPlans": False}])
        options = [run.outputs(f)["bounded"]["result"]["kept"] for f in runs]
        self.assertEqual(options, [["K"], ["G", "K"], ["G"]])
        frozen = run.digest(runs[0])
        grades = run.compare([(runs[0], "G"), (runs[0], "K")])
        self.assertEqual([r["grades"]["bounded"] for r in grades], ["contrary", "single"])
        self.assertEqual(frozen, run.digest(runs[0]))
        with self.assertRaisesRegex(ValueError, "invalid observation"):
            run.compare([(runs[0], "none")])
        run.outputs(runs[0])["bounded"]["result"]["kept"] = ["G"]
        with self.assertRaisesRegex(ValueError, "forecast changed"):
            run.compare([(runs[0], "K")])

    def test_lean_transport_checks_nested_fields(self):
        program = self.programs["PFG-15830"]
        body, defaults = run.model("comparison")
        request = run.prepare(program, body, defaults, True)
        run.wire(program, request, run.projections([program]))
        bad = deepcopy(request)
        bad["library"]["views"][0]["observed"] = "K"
        with self.assertRaisesRegex(ValueError, "expected exactly"):
            run.invoke("forward", [bad], body)
        bad = deepcopy(request)
        bad["library"]["plans"][0]["key"] = "K"
        with self.assertRaisesRegex(ValueError, "library menu mismatch"):
            run.invoke("forward", [bad], body)
        impossible = dict(keys=["G", "K"], observed="K", retained=[dict(state="single", kept=["G", "K"])])
        with self.assertRaisesRegex(ValueError, "invalid forecast state"):
            run.invoke("score", [impossible])

    def test_parameter_contrasts_keep_the_same_evidence(self):
        totals = []
        changes = {x["case"]: x for x in replay.lines(run.HERE / "changes.jsonl.gz")}
        for entry in replay.lines(run.HERE / "contrasts.jsonl.gz"):
            k = entry.pop("case")
            for name, f in entry.items():
                run.verify(f)
                p = self.programs[k]
                changed = dict(p, parameters={name: not run.profile("comparison")["parameters"][name]})
                self.assertEqual(f["inputHash"], run.digest(changed))
                self.assertEqual(run.outputs(f)["bounded"]["result"], changes[k][name]["result"])
                totals.append("bounded" in changes[k][name]["choices"])
        self.assertEqual((len(totals), sum(totals)), (101, 69))

    def test_archives(self):
        cases = list(replay.lines(run.HERE / "forecasts.jsonl.gz"))
        self.assertEqual([x["case"] for x in cases], list(self.programs))
        forecasts = {row["case"]: row["forecast"] for row in cases}
        rows, counts = replay.parity(forecasts)
        self.assertEqual(counts, {"trials": 32886, "aliases": 51, "aliasCases": 41})
        self.assertTrue(all(x["trials"] == 81 for x in rows.values()))
        summary = json.loads((run.HERE / "summary.json").read_text())
        self.assertEqual(summary["grades"], {"single": 162, "contrary": 26, "open": 172, "unscored": 46})
        self.assertEqual(summary["controls"], {k: 32886 for k in controls.CONTROLS})
        self.assertEqual(set(summary["variations"]), set(controls.VARIATIONS))
        for f in cases:
            self.assertEqual(f["forecast"]["inputHash"], run.digest(self.programs[f["case"]]))


if __name__ == "__main__":
    unittest.main()
