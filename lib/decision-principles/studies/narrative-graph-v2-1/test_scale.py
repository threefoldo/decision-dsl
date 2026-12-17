"""Regression tests at the public schema boundary, including both scale adapters."""
import io
import json
from unittest import TestCase, main
from unittest.mock import patch

from coding import ev, index, node, observation, pilot, program, reviewed, translations
from checks import (
    action_status,
    batch,
    canonical,
    checked,
    forward,
    freeze_check,
    replay_candidates,
    request,
)
from select_pilot import check_groups
from sources import reviewed_source, scale_source
import scale2000


def hyp(pred, *args):
    return node(pred, list(args), "test", "hypothesis")


def case(source="", context="", events="D:A"):
    return program(
        "test",
        "control",
        "tests",
        "Ada",
        ["A", "B"],
        "-",
        source.split(),
        context.split(),
        events.split(),
        "test",
    )


class Engine(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kb = ev.load_kb()
        cls.reviews = reviewed()
        cls.generic = [
            hyp("has_goal", "Ada", "personal_fulfillment"),
            hyp("instance_of", "A", "valued_activity"),
        ]

    def infer(self, s):
        (result,) = checked([request(s, self.kb)], True)
        replay_candidates([s], [result], self.kb)
        return result["interpretations"][0]

    def evaluate(self, s, bridges=None):
        return checked([request(s, self.kb, bridges)])[0]

    def reject(self, s, bridges=None, *, kb=None):
        (env,) = batch([request(s, self.kb if kb is None else kb, bridges)])
        self.assertFalse(env["ok"], s["id"])

    def test_generic_pair_replays_but_never_counts(self):
        s = case()
        i = self.infer(s)
        c = i["coverage"]
        self.assertEqual(i["tier"], "abductive")
        self.assertEqual(action_status(c), "generic")
        self.assertFalse(c["complete"])
        self.assertFalse(c["unopposedAction"])
        self.assertEqual(c["unopposedOptions"], [])
        self.assertFalse(self.evaluate(s, self.generic)["coverage"]["connected"])
        self.reject(s, self.generic[:1])
        self.reject(s, self.generic[1:])
        self.reject(s, [self.generic[0], hyp("instance_of", "B", "valued_activity")])
        self.reject(s, [hyp("has_goal", "Ada", "help_others")])
        self.reject(case("g:help_others"), [hyp("instance_of", "A", "altruistic_support")])
        self.reject(case(), [hyp("outweighs", "Bo", "x", "y")])

    def test_only_this_actors_pro_reason(self):
        s = case("A:healthy_habit")
        s["dots"].extend(
            [node("actor", ["Bo"], "source"), node("has_goal", ["Bo", "health_wellbeing"], "source")]
        )
        self.assertEqual(action_status(self.infer(s)["coverage"]), "generic")
        self.assertEqual(self.evaluate(s)["coverage"]["unopposedOptions"], [])
        self.reject(s, [hyp("outweighs", "Bo", "first", "second")])

    def test_competing_reasons_require_a_consistent_resolution(self):
        s = case("g:task_completion A:task_execution A:high_expense A:long_travel")
        partial = hyp("outweighs", "Ada", "task_completion", "monetary_cost")
        unfinished = self.evaluate(s, [partial])["coverage"]
        self.assertFalse(unfinished["complete"])
        self.assertEqual(unfinished["events"][0]["unanswered"], ["travel_burden"])
        solved = self.infer(s)
        self.assertTrue(solved["coverage"]["complete"])
        self.assertEqual(len(solved["assumptions"]), 2)
        self.assertEqual(self.infer(dict(s, dots=s["dots"][::-1]))["assumptions"], solved["assumptions"])
        self.reject(s, [hyp("outweighs", "Ada", "a", "a")])
        self.reject(s, [hyp("outweighs", "Ada", a, b) for a, b in zip("wxyz", "xyzw")])

    def test_inventory_cannot_select_a_candidate(self):
        s = case("g:task_completion A:task_execution A:high_expense")
        baseline = self.infer(s)
        rival = [dict(pred="actual_action", args=["Ada", "B"])]
        self.assertTrue(baseline["coverage"]["complete"])
        for modified in [dict(s, inventory=rival), dict(s, targets=["actual_action"] * 2)]:
            result = self.infer(modified)
            self.assertFalse(result["coverage"]["complete"])
            self.assertEqual(result["coverage"]["events"], baseline["coverage"]["events"])
            for k in ("tier", "label", "assumptions", "rulesFired", "materialized", "steps"):
                self.assertEqual(result[k], baseline[k])

    def test_option_ids_are_not_classes_or_feelings(self):
        for key in ("A", "B", "positive_feeling"):
            s = case("g:health_wellbeing A:healthy_habit", events="D:B")
            s["dots"].append(node("instance_of", ["B", key], "bad"))
            self.reject(s)
        self.reject(case("g:health_wellbeing A:healthy_habit", events="D:A F:B"))
        self.reject(case("o:B"))
        self.reject(case("i:B:positive_feeling"))
        s = case()
        s["context"].append(node("instance_of", ["A", "B"], "test", "assumption"))
        self.reject(s)

    def test_definite_block_and_conflicting_access(self):
        i = self.infer(case("A:blocked g:health_wellbeing A:healthy_habit"))
        self.assertEqual((i["tier"], action_status(i["coverage"])), ("blocked", "blocked"))
        self.assertFalse(i["coverage"]["complete"])
        self.reject(case("A:blocked A:feasible"))
        self.reject(case("A:blocked", "A:feasible"))
        self.reject(case(events="D:A D:B"))
        self.reject(case(events="D:B D:A"))
        self.reject(case(events="P:A R:A:B D:A"))
        self.reject(case(events="P:A P:B D:B"))
        self.reject(case(events="R:A:A D:A"))

    def test_shared_support_is_a_tie_and_retrospective_feeling_is_local(self):
        s = case(
            "g:social_connection A:direct_contact_channel B:direct_contact_channel",
            events="D:A F:felt_good",
        )
        s["dots"].extend(
            [
                node("actor", ["Bo"], "source"),
                node("later_feeling", ["Bo", "felt_good"], "after", phase="after"),
            ]
        )
        c = self.evaluate(s)["coverage"]
        self.assertEqual([e["status"] for e in c["events"]], ["supported", "supported", "unresolved"])
        self.assertFalse(c["complete"])
        self.assertIn("later_feeling", c["unconnected"])
        single = case("g:social_connection A:direct_contact_channel B:direct_contact_channel")
        self.assertEqual(self.evaluate(single)["coverage"]["unopposedOptions"], ["A", "B"])

    def test_missing_inventory_and_repeated_targets(self):
        s = case("g:safety A:safe_action")
        s["targets"] = []
        self.assertTrue(self.infer(s)["coverage"]["complete"])
        s["inventory"] = [{"pred": "actual_action", "args": ["Bo", "A"]}]
        c = self.infer(s)["coverage"]
        self.assertEqual(c["missingEvents"], s["inventory"])
        self.assertTrue(c["unexpectedEvents"])
        self.assertFalse(c["complete"])
        self.assertEqual(forward(self.evaluate(s)), forward(self.evaluate(dict(s, inventory=None))))
        s = case("g:safety A:safe_action", events="D:A F:felt_good")
        s["targets"].append("later_feeling")
        self.assertEqual(self.infer(s)["coverage"]["missingTargets"], ["later_feeling"])
        s = case("g:safety A:safe_action", events="D:A O:unaccounted")
        s["targets"] = ["actual_action"]
        self.assertEqual(self.infer(s)["coverage"]["unconnected"], ["later_outcome"])

    def test_context_cannot_supply_its_own_evidence(self):
        s = case(context="g:safety A:safe_action")
        c = self.infer(s)["coverage"]
        self.assertEqual(action_status(c), "unsupported")
        self.assertFalse(c["complete"])
        self.assertEqual(len(c["context"]), 2)
        s = case("A:safe_action s:other_event", "g:safety")
        c = self.infer(s)["coverage"]
        self.assertEqual(action_status(c), "conditional")
        self.assertIn("detail", [x["atom"]["pred"] for x in c["unusedFacts"]])
        self.reject(case("g:safety", "g:safety"))
        self.reject(case(context="s:future t:later"))

    def test_staged_information_no_answer_leak(self):
        s = case("s:before t:declared", events="D:A O:outcome")
        prior = case("s:before", events="")
        self.assertEqual(forward(self.evaluate(prior)), forward(self.evaluate(s)))
        self.assertFalse(self.evaluate(prior)["coverage"]["complete"])
        self.assertEqual(action_status(self.infer(s)["coverage"]), "generic")
        self.reject(case("s:past", events="D:unknown"))
        illegal = case()
        illegal["dots"].append(node("later_outcome", ["Ada", "yes"], "late"))
        self.reject(illegal)
        self.reject(case(), kb=self.kb + [node("promotes", ["toy", "help"], "  ", "worldKnowledge")])
        s = case()
        s["dots"].append(node("instance_of", ["A", "valued_activity"], "bad"))
        self.reject(s)

    def test_reversal_shares_the_easter_inputs_but_needs_two_distinct_hypotheses(self):
        s = self.reviews["HappyDB-78836"]
        i = self.infer(s)
        self.assertEqual(i["coverage"]["connected"], s["targets"])
        self.assertEqual(len(i["assumptions"]), 2)
        for h in i["assumptions"]:
            tag = "changed_mind" if h["atom"]["pred"] == "outweighs" else "actual_action"
            self.assertEqual(self.evaluate(s, [h])["coverage"]["unconnected"], [tag])
        smaller = [k for k in self.kb if k["source"] != "kb/calendar"]
        c = checked([request(s, smaller, i["assumptions"])])[0]["coverage"]
        self.assertEqual(c["connected"], ["initial_plan"])

    def test_whole_story_has_an_independent_ordered_roster(self):
        a, b = (self.reviews["Scruples-Satp2to" + suffix] for suffix in ("", ".2"))
        request_account = dict(
            id="account",
            worldKB=self.kb,
            episodes=[a, b],
            expected=[dict(id=x["id"], events=x["inventory"]) for x in (a, b)],
        )

        def run(req):
            return json.loads(ev.lean_run("--account", canonical(req)))

        env = run(request_account)
        self.assertTrue(env["ok"])
        self.assertEqual(env["result"]["openEpisodes"], [b["id"]])
        self.assertFalse(env["result"]["complete"])
        for changed_order in ([b, a], [a], [a, a], []):
            self.assertFalse(run(dict(request_account, episodes=changed_order))["ok"])
        self.assertFalse(run(dict(request_account, expected=[]))["ok"])

    def test_multiple_local_interpretations_do_not_merge_priorities(self):
        s = index(pilot(stress=True), "id")["Sai8xi5.3"]
        runs = checked([request(s, self.kb)], True)
        self.assertEqual(replay_candidates([s], runs, self.kb), 2)
        alts = runs[0]["interpretations"]
        self.assertTrue(all(len(i["assumptions"]) == 1 and i["coverage"]["complete"] for i in alts))
        self.assertEqual(
            {i["assumptions"][0]["atom"]["args"][1] for i in alts}, {"time_cost", "travel_burden"}
        )


class Evidence(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.new = index(scale2000.build_2000_cases(), "id")
        cls.old = index(scale2000.archive(), "id")

    def test_source_labels_and_prose_are_separate_from_every_program(self):
        for s in self.new.values():
            t = scale_source(s)
            self.assertEqual(list(t["menu"]), s["options"], s["id"])
            self.assertEqual(t["record"], s["observed"], s["id"])
            self.assertTrue(t["situation"] and t["question"] and all(t["menu"].values()), s["id"])
            delivered = request(s, [])["story"]
            self.assertFalse(
                set(delivered) & {"audit", "situation", "menu", "record", "question", "observed"}
            )
            self.assertEqual(delivered["title"], "")
        for s in reviewed().values():
            self.assertEqual(reviewed_source(s)["record"], observation(s))
        self.assertEqual(scale_source(self.new["E08"])["menu"]["A"], "Skim review and return to work")
        self.assertEqual(scale_source(self.new["PFG-497"])["chatPosition"], "G")

    def test_library_and_archived_inputs_unchanged(self):
        self.assertEqual(freeze_check()["kb"]["kbFacts"], 22)
        self.assertEqual(list(self.old), list(self.new))
        for k, c in self.new.items():
            self.assertEqual(
                (observation(c), c["options"]), (self.old[k]["observed"], self.old[k]["options"])
            )
            self.assertFalse(c["bridges"])
            self.assertTrue(all(n["kind"] == "storyFact" and n["source"] for n in c["dots"]))
            self.assertTrue(all(n["kind"] in ("setting", "assumption") for n in c["context"]))

    def test_retire_projected_pressure_and_preserve_menu_provenance(self):
        affected = [
            c
            for c in self.new.values()
            if c["audit"].get("pressureOrigin") == "test" and c["audit"]["fits"][:2] in ("ny", "yn")
        ]
        self.assertEqual(len(affected), 73)
        for key in ["INT-93638", "R100-73083"]:
            s = self.new[key]
            self.assertFalse(any(d["atom"]["pred"] == "has_property" for d in s["dots"] + s["context"]))
        self.assertIn("later_outcome", self.new["INT-93638"]["targets"])
        self.assertEqual(self.new["INT-93638"]["audit"]["proposed"], "B")
        self.assertEqual(sum(s["dataset"] == "Wikipedia AfD" for s in self.new.values()), 20)
        self.assertEqual(
            sum(
                s["batch"] == "reconstruction-100" and s["audit"]["proposed"] == "B"
                for s in self.new.values()
            ),
            87,
        )

    def test_disclosure_and_costs_stay_separate(self):
        gifts = [s for s in self.new.values() if s["dataset"] == "PersuasionForGood"]
        self.assertEqual(len(gifts), 247)
        for s in gifts:
            self.assertFalse(any("high_expense" in n["atom"]["args"] for n in s["dots"] + s["context"]))
        base = self.new["PFG-15830"]
        cuts = {n["atom"]["args"][-1]: n["phase"] for n in base["dots"]}
        self.assertEqual(cuts["requires_research"], "decision")
        self.assertEqual(cuts["no_time_for_research"], "decision")
        self.assertEqual(cuts["wants_to_learn_more"], "before")
        self.assertNotIn("requires_before", {n["atom"]["pred"] for n in base["dots"]})

    def test_trials_use_settings_and_protect_unseen_groups(self):
        trials = [s for s in self.new.values() if s["id"].startswith("FND-")]
        self.assertEqual(len(trials), 1474)
        self.assertEqual(sum(s["batch"] == "foundations-check" for s in trials), 31)
        for t in trials:
            self.assertNotIn("has_goal", [n["atom"]["pred"] for n in t["dots"]])
            self.assertTrue(all(n["kind"] == "setting" for n in t["context"]))
            self.assertIn(["person", "maximize_reward"], [n["atom"]["args"] for n in t["context"]])
            if t["audit"].get("distribution") in ("incomplete", "inconsistent"):
                self.assertFalse(any("higher_reward" in n["atom"]["args"] for n in t["dots"]))
        self.assertEqual(sum(s["audit"].get("distribution") == "inconsistent" for s in trials), 13)
        self.assertEqual(scale2000.project_foundations(0), [])
        with self.assertRaisesRegex(ValueError, "short 1"):
            scale2000.project_foundations(1475)
        with patch.object(scale2000.gzip, "open", side_effect=lambda *a, **kw: io.StringIO("")):
            with self.assertRaisesRegex(ValueError, "short 2"):
                scale2000.project_foundations(2)

    def test_shared_story_records_and_events(self):
        records = reviewed()
        paired = [c for c in self.new.values() if "reviewedEpisode" in c]
        self.assertEqual(len(paired), 17)
        for row in paired:
            ref = records[row["reviewedEpisode"]]
            for k in ("dots", "targets", "inventory", "context"):
                self.assertEqual(row[k], ref[k])
        self.assertEqual(len(self.new["R100-78836"]["targets"]), 4)
        self.assertNotIn("initial_plan", self.new["R100-75932"]["targets"])
        self.assertNotIn("unmet", [n["atom"]["pred"] for n in records["Scruples-Satp2to.2"]["dots"]])

    def test_disjoint_queues_and_retained_failures(self):
        self.assertEqual(len(check_groups(stress=True)), 92)
        self.assertEqual(len(pilot()), 98)
        self.assertEqual(len(pilot(stress=True)), 41)
        for mode in [False, True]:
            for cases, failures in translations(checklist=mode).values():
                self.assertEqual(len(cases) + len(failures), 98)
                self.assertFalse(set(cases) & set(failures))
                self.assertTrue(all(not s["bridges"] and "inventory" not in s for s in cases.values()))


if __name__ == "__main__":
    main(verbosity=2)
