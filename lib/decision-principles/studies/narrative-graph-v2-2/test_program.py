"""Adversarial tests of the public JSON interface. Run from the repository root."""
from copy import deepcopy
import unittest

from cases import (
    alternative,
    build,
    earlier,
    example,
    execute,
    fit,
    frame,
    library,
    node,
    omit,
    policy,
    request,
    window,
)


def add(w, *rows):
    out = deepcopy(w)
    out["story"]["dots"].extend(node(p, list(args), "control/earlier") for p, *args in rows)
    return out


def swap(w):
    out = deepcopy(w)
    for n in out["story"]["dots"] + out["story"]["context"]:
        n["atom"]["args"] = [{"A": "B", "B": "A"}.get(x, x) for x in n["atom"]["args"]]
    out["story"]["inventory"] = None
    return out


def outcomes(ws, lib, p=None):
    return [r["decision"]["result"] for r in execute([request(w, lib, p) for w in ws])]


class TestProgram(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build()
        cls.lib = library()
        cls.house = example("house")["windows"][0]
        cls.trip = example("theater")
        cls.week, cls.wed = cls.trip["windows"]
        (cls.solved,) = execute([cls.trip])
        cls.priority = cls.solved["solutions"][0]["policy"]

    def rejects(self, invalid):
        valid = request(self.house, self.lib)
        rows = execute([valid, *invalid, valid], errors=True)
        self.assertTrue(rows[0]["ok"])
        self.assertEqual(rows[0], rows[-1])
        for r in rows[1:-1]:
            self.assertFalse(r["ok"], str(r)[:250])
            self.assertTrue(r["error"])

    def test_sale_uses_every_required_premise(self):
        h = self.house
        missing = [
            omit(h, key) for key in ("has_goal", "goal_requires", "unmet", "establishes", "leaves_unmet")
        ]
        satisfied = add(omit(h, "unmet"), ("met", "writer", "house_sold"))
        both = add(omit(h, "leaves_unmet"), ("establishes", "B", "house_sold"))
        rows = outcomes([h, swap(h), satisfied, both, *missing], self.lib)
        self.assertEqual([r["kept"] for r in rows[:2]], [["A"], ["B"]])
        self.assertEqual(rows[3]["state"], "tie")
        self.assertTrue(all(r["state"] == "noReason" for r in [rows[2], *rows[4:]]))
        self.assertEqual(rows[0]["first"], ["relocate"])

    def test_same_operation_distinguishes_an_attempt(self):
        ballot, ride = [example(k)["windows"][0] for k in ["ballot", "ride"]]
        alternative_ride = add(ride, ("establishes", "B", "ride_available"))
        rows = outcomes([ballot, ride, alternative_ride], self.lib)
        self.assertEqual([r["kept"] for r in rows], [["A"], ["A", "B"], ["B"]])

    def test_chain_references_all_stages_once(self):
        # Synthetic transfer. Entry requires a pass, which requires registration.
        control = add(
            frame(self.house),
            ("has_goal", "writer", "enter"),
            ("goal_requires", "writer", "enter", "pass"),
            ("goal_requires", "writer", "pass", "registered"),
            ("unmet", "writer", "pass"),
            ("unmet", "writer", "registered"),
            ("establishes", "B", "registered"),
            ("leaves_unmet", "A", "registered"),
        )
        reverse = deepcopy(control)
        reverse["story"]["dots"].reverse()
        broken = omit(control, "unmet", "writer", "pass")
        self.rejects([request(add(broken, ("met", "writer", "pass")), self.lib)])
        met = add(
            omit(broken, "unmet", "writer", "registered"),
            ("met", "writer", "pass"),
            ("met", "writer", "registered"),
        )
        rows = execute([request(w, self.lib) for w in [control, reverse, broken, met]])
        self.assertEqual(rows[0]["decision"], rows[1]["decision"])
        self.assertEqual(rows[0]["decision"]["result"]["kept"], ["B"])
        self.assertEqual(rows[0]["view"]["comparison"]["votes"], [{"name": "enter", "supports": "B"}])
        (path,) = rows[0]["view"]["paths"]
        self.assertEqual(
            [s["ruleId"] for s in path["steps"]], ["u_pending_dependency", "u_clear_prerequisite"]
        )
        self.assertEqual(len(path["premises"]), 9)
        self.assertTrue(all(r["decision"]["result"]["state"] == "noReason" for r in rows[2:]))

    def test_explicit_goal_and_joint_cost(self):
        ws = [
            self.week,
            self.wed,
            omit(self.wed, "detail", "writer_and_mother", "early_work"),
            omit(self.wed, "has_property", "A", "late_finish"),
            omit(self.wed, "has_property", "A", "long_travel"),
            omit(self.week, "has_goal"),
            swap(self.wed),
        ]
        rs = outcomes(ws, self.trip["library"], self.priority)
        self.assertEqual([r["kept"] for r in rs], [[k] for k in "BBAAAAA"])
        self.assertEqual([r["first"] for r in rs[:2]], [["return_favor"], ["time_cost"]])
        # Remove only the default, keeping the exact same facts and priority.
        self.assertEqual(outcomes([self.wed], self.lib, self.priority)[0]["kept"], ["A"])

    def test_default_checks_same_option_and_cutoff(self):
        split = add(
            omit(self.wed, "has_property", "A", "late_finish"), ("has_property", "B", "late_finish")
        )
        later = omit(self.wed, "detail", "writer_and_mother", "early_work")
        later["story"]["dots"].append(
            node("at_decision", ["writer_and_mother", "early_work"], "control/disclosure", phase="decision")
        )
        rows = execute([request(w, self.trip["library"], self.priority, "assess") for w in (split, later)])
        self.assertTrue(all(r["grade"] == "contrary" for r in rows))
        self.assertTrue(all(t["missing"] for row in rows for t in row["forecast"]["view"]["properties"]))

    def test_local_and_joint_search(self):
        lib = self.trip["library"]
        alone, reversed_pair = execute([fit([self.wed], lib), fit([self.wed, self.week], lib)])
        self.assertEqual(len(alone["solutions"]), 2)
        self.assertEqual(self.solved["search"]["cyclic"], 1)
        self.assertEqual(len(self.solved["solutions"]), 1)
        self.assertEqual(self.priority, reversed_pair["solutions"][0]["policy"])
        self.assertEqual(
            self.priority["order"], [["return_favor", "travel_burden"], ["time_cost", "return_favor"]]
        )
        self.assertNotIn("actual_action", str(self.priority))

    def test_no_single_priority_can_explain_identical_inputs_and_opposite_choices(self):
        changed = alternative(self.week)
        changed["story"]["id"] = "control/other"
        (contradictory,) = execute([fit([self.week, changed], self.trip["library"])])
        self.assertEqual(contradictory["solutions"], [])
        self.assertEqual(contradictory["search"]["cyclic"], 1)

    def test_freeze_before_scoring_and_refitting(self):
        lib = self.trip["library"]
        rival = alternative(self.wed)
        base, observed, changed, refit = execute(
            [
                request(self.wed, lib, self.priority),
                request(self.wed, lib, self.priority, "assess"),
                request(rival, lib, self.priority, "assess"),
                fit([rival], lib),
            ]
        )
        self.assertEqual(observed["forecast"], base)
        self.assertEqual(changed["forecast"], base)
        self.assertEqual([observed["grade"], changed["grade"]], ["matchRecord", "contrary"])
        self.assertTrue(refit["solutions"])
        self.assertNotEqual(refit["solutions"][0]["policy"], self.priority)

    def test_no_answer_no_support_and_mismatch(self):
        phone, routine, dating, unscored = execute(
            [example("phone"), example("routine"), example("dating"), fit([earlier(self.house)], self.lib)]
        )
        self.assertTrue(all(not r["solutions"] for r in (phone, routine, dating, unscored)))
        self.assertEqual(phone["trials"][0]["unranked"]["result"]["state"], "noReason")
        self.assertEqual(routine["trials"][1]["unrankedGrade"], "contrary")
        self.assertEqual(dating["trials"][1]["unrankedGrade"], "openResult")
        self.assertEqual(unscored["trials"][0]["unrankedGrade"], "unscored")

    def test_access_is_a_setting_and_hard_blocks_are_respected(self):
        strict = dict(self.house, access="requireKnown")
        pending = add(strict, ("blocked", "writer", "B"))
        certain = add(pending, ("feasible", "writer", "A"))
        unavailable = add(pending, ("blocked", "writer", "A"))
        blocked = add(self.house, ("blocked", "writer", "A"))
        ws = [self.house, strict, pending, certain, unavailable, blocked]
        rs = execute([request(w, self.lib, op="assess") for w in ws])
        states = [r["forecast"]["decision"]["result"]["state"] for r in rs]
        self.assertEqual(
            states, ["single", "incomplete", "incomplete", "required", "unavailable", "required"]
        )
        self.assertEqual(rs[2]["grade"], "openResult")
        self.assertEqual(rs[-1]["grade"], "contrary")
        self.assertEqual(rs[-1]["forecast"]["decision"]["result"]["kept"], ["B"])

    def test_tie_mixed_effect_and_unanswered_harm(self):
        base = add(frame(self.house), ("has_goal", "writer", "safety"))
        pro = add(base, ("instance_of", "A", "safe_action"))
        tie = add(pro, ("instance_of", "B", "safe_action"))
        mixed = add(pro, ("instance_of", "A", "unsafe_action"))
        harm = add(base, ("instance_of", "B", "unsafe_action"))
        rows = outcomes([tie, mixed, harm], self.lib)
        self.assertEqual([r["state"] for r in rows], ["tie", "mixedEffects", "unanswered"])
        self.assertTrue(all(r["kept"] == ["A", "B"] for r in rows))

    def test_shared_cost_is_a_tie_and_cannot_hide_a_separate_contrast(self):
        common = add(
            frame(self.house), ("has_property", "A", "long_travel"), ("has_property", "B", "long_travel")
        )
        extra = add(common, ("has_property", "A", "time_opportunity_cost"))
        both_fail = add(omit(self.house, "establishes"), ("leaves_unmet", "A", "house_sold"))
        rs = execute([request(w, self.lib) for w in [common, extra, both_fail]])
        self.assertEqual([r["decision"]["result"]["state"] for r in rs], ["tie", "single", "tie"])
        self.assertEqual(rs[0]["view"]["comparison"]["shared"], ["travel_burden"])
        self.assertEqual(rs[1]["decision"]["result"]["kept"], ["B"])
        self.assertEqual(rs[2]["view"]["comparison"]["shared"], ["relocate"])

    def test_reject_injected_answer_prose_hypothesis_or_unknown_field(self):
        clean = request(self.house, self.lib)
        things = [dict(clean, answer="A"), dict(clean, window=self.house)]
        for key, value in [
            ("inventory", []),
            ("targets", ["actual_action"]),
            ("title", "prose"),
            ("unknown", True),
            ("bridges", [node("outweighs", ["writer", "x", "y"], "test", kind="hypothesis")]),
        ]:
            bad = deepcopy(clean)
            bad["window"]["story"][key] = value
            things.append(bad)
        for pred, args, phase in [
            ("at_decision", ["writer", "x"], "decision"),
            ("later_outcome", ["writer", "x"], "after"),
            ("actual_action", ["writer", "A"], "before"),
            ("pro_reason", ["writer", "A", "x"], "before"),
            ("outweighs", ["writer", "x", "y"], "before"),
            ("establishes", ["B", "sold"], "after"),
        ]:
            bad = deepcopy(clean)
            bad["window"]["story"]["dots"].append(node(pred, args, "control", phase=phase))
            things.append(bad)
        nested = deepcopy(clean)
        nested["window"]["story"]["dots"][0]["motive"] = "invented"
        self.rejects(things + [nested])

    def test_policy_scope_cycles_and_mixed_actors(self):
        bad = [
            request(self.house, self.lib, p)
            for p in [
                dict(self.priority, scope="house"),
                dict(self.priority, actor="writer"),
                policy(self.house, [["x", "x"]]),
                policy(self.house, [["A", "x"]]),
                policy(self.house, [["x", "y"], ["y", "z"], ["z", "x"]]),
                policy(self.house, [["x", "y"], ["x", "y"]]),
            ]
        ]
        bad.extend(
            [
                fit([], self.lib),
                fit([self.house, self.house], self.lib),
                fit([self.house, dict(self.week, scope="house")], self.lib),
                fit([self.week, dict(self.wed, scope="another")], self.lib),
            ]
        )
        self.rejects(bad)

    def test_malformed_relations(self):
        self.rejects(
            [
                request(add(self.house, *fs), self.lib, policy(self.house))
                for fs in [
                    [("met", "writer", "house_sold")],
                    [("leaves_unmet", "A", "house_sold")],
                    [("actor", "other")],
                    [("establishes", "outside", "x")],
                    [("goal_requires", "other", "relocate", "x")],
                    [("goal_requires", "writer", "x", "x")],
                    [("goal_requires", "writer", "relocate", "house_sold")],
                    [("goal_requires", "writer", "house_sold", "relocate")],
                    [("establishes", "B", "relocate")],
                    [("met", "writer", "relocate")],
                    [("goal_requires", "writer", "relocate", "?x")],
                    [("met", "writer", "A")],
                ]
            ]
        )

    def test_malformed_defaults_and_inconsistent_inventory(self):
        lib = self.trip["library"]
        (spec,) = lib["defaults"]
        bad = [
            request(self.week, dict(lib, defaults=[dict(spec, **change)]))
            for change in (
                {"properties": []},
                {"circumstances": []},
                {"source": ""},
                {"properties": ["A"]},
                {"property": "invented_cost"},
                {"properties": [spec["property"]]},
                {"properties": ["long_travel", "long_travel"]},
                {"choice": "A"},
            )
        ]
        missing = deepcopy(self.house)
        missing["story"]["inventory"] = []
        bad += [fit([missing], self.lib), request(self.week, dict(lib, defaults=[spec, spec]))]
        self.rejects(bad)

    def test_existing_narratives_unchanged_by_inactive_default(self):
        from cases import PROGRAMS

        ws = [window(k, "control", revised=False) for k in PROGRAMS]
        rs = execute([request(w, l) for w in ws for l in (self.lib, self.trip["library"])])
        self.assertEqual(len(ws), 162)
        for raw, enriched in zip(rs[::2], rs[1::2], strict=True):
            self.assertEqual(raw["decision"], enriched["decision"])
            self.assertEqual(raw["view"]["steps"], enriched["view"]["steps"])
        self.assertEqual(sum(t["supplied"] for row in rs[1::2] for t in row["view"]["properties"]), 8)

    def test_prospect_requires_separate_setting_and_negative_rival(self):
        w = example("ride-try")["windows"][0]
        both = add(omit(w, "leaves_unmet"), ("may_establish", "A", "ride_available"))
        gap = [
            omit(w, pred) for pred in ("pursue_chance", "may_establish", "goal_requires", "leaves_unmet")
        ]
        rows = execute([request(x, self.lib) for x in [w, swap(w), both, *gap]])
        self.assertEqual([r["decision"]["result"]["kept"] for r in rows[:2]], [["B"], ["A"]])
        self.assertEqual(rows[2]["decision"]["result"]["state"], "tie")
        self.assertTrue(all(r["decision"]["result"]["state"] == "noReason" for r in rows[3:]))
        self.assertEqual(rows[0]["view"]["effects"][0]["effects"], [["A", False], ["B", None]])
        self.assertEqual(rows[0]["view"]["paths"][0]["steps"][-1]["ruleId"], "u_only_prospect")
        self.assertEqual(rows[0]["decision"]["leadingEvidence"], [["travel_by_car", "conditional"]])
        self.rejects(
            [
                request(changed, self.lib)
                for changed in [
                    add(w, ("establishes", "B", "ride_available")),
                    add(w, ("leaves_unmet", "B", "ride_available")),
                    add(omit(w, "pursue_chance"), ("pursue_chance", "writer", "travel_by_car")),
                ]
            ]
        )

    def test_transfer_without_changing_the_rule(self):
        # A standby request offers a chance of admission. It does not secure a seat.
        w = add(
            frame(self.house),
            ("has_goal", "writer", "enter"),
            ("unmet", "writer", "enter"),
            ("may_establish", "A", "enter"),
            ("leaves_unmet", "B", "enter"),
        )
        w["story"]["context"].append(node("pursue_chance", ["writer", "enter"], "control", kind="setting"))
        rows = outcomes([w, omit(w, "pursue_chance")], self.lib)
        self.assertEqual([r["kept"] for r in rows], [["A"], ["A", "B"]])

    def test_reversal_is_separate_from_matching_the_drive(self):
        job = example("easter")
        (w,) = job["windows"]
        (report,) = execute([job])
        p = report["solutions"][0]["policy"]
        no_after = deepcopy(w)
        s = no_after["story"]
        s["dots"] = [x for x in s["dots"] if x["phase"] != "after"]
        s["inventory"] = None
        s["targets"] = [x for x in s["targets"] if x != "later_feeling"]
        full, shortened, rival = execute(
            [request(x, self.lib, p, "explain") for x in (w, no_after, alternative(w))]
        )
        self.assertEqual(full["assessment"]["forecast"], shortened["assessment"]["forecast"])
        self.assertEqual(full["assessment"]["forecast"], rival["assessment"]["forecast"])
        self.assertEqual(rival["shifts"], [])
        (extra,) = full["shifts"]
        readings = (full["withoutPolicy"], full["withPolicy"], extra)
        self.assertEqual([len(x["coverage"]["connected"]) for x in readings], [2, 3, 4])
        self.assertEqual([x["actionExplained"] for x in readings], [False, True, True])
        self.assertEqual([x["allEventsExplained"] for x in readings], [False, False, True])
        self.assertEqual(extra["hypotheses"][-1]["atom"]["pred"], "salience_shift")
        self.assertNotIn("salience_shift", str(full["assessment"]["forecast"]))

    def test_action_and_event_evidence_are_independent(self):
        no_access = dict(self.house, access="requireKnown")
        rs = execute(
            [
                request(no_access, self.lib, op="explain"),
                request(self.week, self.trip["library"], self.priority, "explain"),
            ]
        )
        conditional, weekend = [r["withPolicy"] for r in rs]
        self.assertTrue(conditional["coverage"]["complete"])
        self.assertFalse(conditional["actionExplained"])
        self.assertTrue(weekend["actionExplained"])
        self.assertFalse(weekend["allEventsExplained"])
        self.assertEqual(rs[1]["outcomes"][0]["status"], "unmodeled")

    def test_later_outcome_checks_only_the_recorded_option_direct_effect(self):
        def later(w, name):
            out = deepcopy(w)
            s = out["story"]
            event = node("later_outcome", ["writer", name], "control/new_observation", phase="after")
            s["dots"].append(event)
            s["targets"].append("later_outcome")
            s["inventory"] = None
            return out

        w = example("ride-try")["windows"][0]
        jobs = [
            later(self.house, "house_sold"),
            later(self.house, "relocate"),
            later(alternative(self.house), "house_sold"),
            later(w, "ride_available"),
        ]
        rs = execute([request(x, self.lib, op="explain") for x in jobs])
        self.assertEqual(
            [r["outcomes"][0]["status"] for r in rs], ["expected", "unmodeled", "unexpected", "possible"]
        )
        self.assertTrue(all(x["assessment"]["forecast"] == rs[0]["assessment"]["forecast"] for x in rs[:3]))
        self.assertTrue(all(not x["withPolicy"]["allEventsExplained"] for x in rs))

    def test_exception_blocks_only_the_named_default_and_option(self):
        def protected(key):
            return add(self.wed, ("has_property", key, "protected_recovery_time"))

        direct = add(protected("A"), ("has_property", "A", "time_opportunity_cost"))
        rs = execute(
            [
                request(w, self.trip["library"], self.priority)
                for w in (protected("A"), protected("B"), direct)
            ]
        )
        self.assertEqual([r["decision"]["result"]["kept"] for r in rs], [["A"], ["B"], ["B"]])
        self.assertEqual(
            [sum(st["ruleId"] == "u_joint_property" for st in r["view"]["steps"]) for r in rs], [0, 1, 0]
        )
        self.assertTrue(rs[0]["view"]["properties"][0]["defeatedBy"])
        self.assertTrue(rs[-1]["view"]["properties"][0]["supplied"])

    def test_validation_keeps_only_known_fields_and_roles(self):
        clean = request(self.house, self.lib)
        self.rejects(
            [
                dict(clean, op="score"),
                dict(clean, op="validate"),
                request(add(self.house, ("has_goal", "writer", "B")), self.lib),
                request(add(self.house, ("has_property", "B", "A")), self.lib),
            ]
        )
        jobs = [dict(op="validate", window=w, library=self.lib) for w in (self.house, self.week)]
        self.assertEqual(execute(jobs), [{"id": "H100696.1"}, {"id": "Sai8xi5.1"}])

    def test_knowledge_packet_is_blind(self):
        import knowledge as m

        self.assertNotIn("actual_action", str(m.knowledge_job()))
        self.assertNotIn("writer_and_mother", str(m.knowledge_job()))

    def test_default_challenge_catches_a_missing_exception(self):
        import knowledge as m

        proposed = self.trip["library"]["defaults"]
        passed = m.check_default(proposed)
        self.assertTrue(passed["requiresDomainReview"])
        self.assertEqual(passed["changedPreviouslyCoded"], [])
        with self.assertRaisesRegex(ValueError, "schedule or exception"):
            m.check_default([dict(proposed[0], exceptions=[])])
        with self.assertRaisesRegex(ValueError, "schedule or exception"):
            m.check_default([dict(proposed[0], circumstances=["early_work", "heavy_workload"])])


if __name__ == "__main__":
    unittest.main(verbosity=2)
