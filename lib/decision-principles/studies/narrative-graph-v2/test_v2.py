#!/usr/bin/env python3
"""Automated test suite for DecisionDSL v2 (NarrativeGraph universal rules & 20-case study)."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import evaluate as ev


class NarrativeGraphV2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kb = ev.load_kb()
        cls.cases = {c["id"]: c for c in ev.load_cases()}
        cls.rules = json.loads(ev.lean_run("--rules"))
        cls.summary = ev.run_experiment(write_summary=False)

    def test_constant_rule_count_and_domain_purity(self):
        self.assertEqual(len(self.rules), 18)
        forbidden = {
            "Easter", "Thanksgiving", "soda", "water", "charity", "party",
            "commute", "video", "sick", "walk", "delivery", "no_regrets",
            "printer", "cyclist", "divorce", "hug", "costume",
        }
        for r in self.rules:
            for atom in r["premises"] + r["conclusions"]:
                self.assertNotIn(atom["pred"], forbidden, r["id"])
                for arg in atom["args"]:
                    self.assertNotIn(arg, forbidden, r["id"])

    def test_zero_control_failures_across_all_20_cases(self):
        self.assertEqual(self.summary["total_cases"], 20)
        self.assertEqual(self.summary["total_lean_evaluations"], 120)
        for name, count in self.summary["control_failures"].items():
            self.assertEqual(count, 0, f"Control failed: {name}")

    def test_batch2_generalization_and_all_six_datasets(self):
        self.assertEqual(set(self.summary["by_dataset"].keys()),
                         {"HappyDB", "PersuasionForGood", "Scruples",
                          "Stack Exchange", "Reddit SHP", "Amazon"})
        b1 = self.summary["by_batch"]["batch1"]
        b2 = self.summary["by_batch"]["batch2"]
        self.assertEqual(b1["cases"], 8)
        self.assertEqual(b2["cases"], 12)
        self.assertEqual(b1["bridged_closed"], 8)
        # In batch2, 11/12 close with 0 or 1 bridge; 1/12 is the null control SHP-R03
        self.assertEqual(b2["bridged_closed"], 11)
        self.assertEqual(b2["null_open"], 1)
        self.assertGreaterEqual(self.summary["rules_reused_2plus_cases"], 15)

    def test_null_control_shp_r03_never_fabricates_reason(self):
        row = next(r for r in self.summary["cases"] if r["id"] == "SHP-R03")
        self.assertEqual(row["materialized_0hyp"], 0)
        self.assertEqual(row["rules_fired_0hyp"], [])
        self.assertEqual(row["open_0hyp"], ["actual_action"])
        self.assertFalse(row["unopposed"])
        self.assertFalse(row["has_tension"])

    def test_counterfactual_knockout_easter_to_ordinary_weekend(self):
        easter = deepcopy(self.cases["HappyDB-78836"])
        weekend = deepcopy(easter)
        for d in weekend["dots"]:
            if d["atom"]["pred"] == "occasion":
                d["atom"]["args"] = ["ordinary_weekend"]
        r_e, r_w = ev.run_batch([
            {"worldKB": self.kb, "story": easter, "useBridges": False},
            {"worldKB": self.kb, "story": weekend, "useBridges": False},
        ])
        e_preds = {n["atom"]["pred"] for n in r_e["result"]["materialized"]}
        w_preds = {n["atom"]["pred"] for n in r_w["result"]["materialized"]}
        self.assertIn("active_norm", e_preds)
        self.assertIn("expected_behavior", e_preds)
        self.assertIn("tension", e_preds)
        self.assertNotIn("active_norm", w_preds)
        self.assertNotIn("expected_behavior", w_preds)
        self.assertNotIn("tension", w_preds)

    def test_compression_metrics_enforce_bounded_kb_and_multihop_reasoning(self):
        comp = self.summary["compression"]
        # World KB strictly compressed (22 canonical facts shared across 20 curated + 2,000 scale cases)
        self.assertLessEqual(self.summary["world_kb_fact_count"], 22)
        self.assertGreaterEqual(comp["mean_cases_per_used_kb_fact"], 2.0)
        self.assertGreaterEqual(comp["kb_facts_reused_2plus_cases"], 11)
        # Multi-hop reasoning depth (not superficial 1-hop KB lookups)
        self.assertGreaterEqual(comp["mean_max_derivation_depth"], 3.0)

    def test_interpreter_separates_source_support_from_generic_hypotheses(self):
        reqs = [{"worldKB": self.kb, "story": c, "useBridges": False} for c in self.cases.values()]
        raw = ev.lean_run("--interpret-batch", "\n".join(json.dumps(r) for r in reqs) + "\n")
        rows = [json.loads(line) for line in raw.splitlines() if line.strip()]
        self.assertEqual(len(rows), 20)
        for env in rows:
            self.assertTrue(env["ok"], env)
            res = env["result"]
            top = res["interpretations"][0]
            if res["id"] == "SHP-R03":
                self.assertEqual(top["coverage"]["unconnected"], ["actual_action"])
                self.assertEqual(top["coverage"]["events"][0]["status"], "generic")
                self.assertFalse(top["coverage"]["complete"])
            else:
                self.assertIn("actual_action", top["coverage"]["connected"], res["id"])
                self.assertTrue(top["coverage"]["complete"], res["id"])
            for a in top["assumptions"]:
                self.assertEqual(a["kind"], "hypothesis")
            if res["id"] == "SHP-R03":
                self.assertEqual(res["bestTier"], "abductive")
            elif res["id"] in ("HappyDB-114065", "HappyDB-110046", "HappyDB-78466"):
                self.assertEqual(res["bestTier"], "deductive")
                self.assertEqual(top["assumptions"], [])
            elif res["id"] in ("HappyDB-78836", "HappyDB-75932", "PFG-15830", "Scruples-Sad7s15"):
                self.assertEqual(res["bestTier"], "precedence")

    def test_lean_verifies_library_and_rejects_corrupt_rules_and_kb(self):
        # 1. Positive verification of live universalRules + world_kb.json directly in Lean 4
        ok_res = ev.verify_library(self.kb)
        self.assertTrue(ok_res["rules"]["wellFormed"])
        self.assertTrue(ok_res["kb"]["wellFormed"])

        # 2. Lean --verify-kb rejects contradictory promotes+harms, cyclic instance_of,
        #    duplicate KB entry, unbound variable, wrong arity, and wrong phase
        bad_kbs = [
            self.kb + [{"atom": {"pred": "harms", "args": ["healthy_habit", "health_wellbeing"]},
                        "kind": "worldKnowledge", "phase": "before", "source": "bad/contra", "depth": 0}],
            self.kb + [
                {"atom": {"pred": "instance_of", "args": ["X", "Y"]}, "kind": "worldKnowledge", "phase": "before", "source": "bad/c1", "depth": 0},
                {"atom": {"pred": "instance_of", "args": ["Y", "X"]}, "kind": "worldKnowledge", "phase": "before", "source": "bad/c2", "depth": 0},
            ],
            self.kb + [self.kb[0]],
            self.kb + [{"atom": {"pred": "promotes", "args": ["?x", "health_wellbeing"]},
                        "kind": "worldKnowledge", "phase": "before", "source": "bad/var", "depth": 0}],
            self.kb + [{"atom": {"pred": "promotes", "args": ["only_one_arg"]},
                        "kind": "worldKnowledge", "phase": "before", "source": "bad/arity", "depth": 0}],
            self.kb + [{"atom": {"pred": "instance_of", "args": ["joy", "positive_feeling"]},
                        "kind": "worldKnowledge", "phase": "before", "source": "bad/phase", "depth": 0}],
        ]
        for idx, bkb in enumerate(bad_kbs):
            out = json.loads(ev.lean_run("--verify-kb", json.dumps(bkb)))
            self.assertFalse(out["ok"], f"Expected --verify-kb rejection on case {idx}, got {out}")

        # 3. Lean --verify-rules rejects unbound variable, arity typo, domain noun, phase leak, duplicate ID
        bad_rules = [
            self.rules + [{"id": "bad_var", "layer": "derived", "maxPhase": "before", "summary": "",
                           "premises": [{"pred": "actor", "args": ["?p"]}],
                           "conclusions": [{"pred": "has_goal", "args": ["?p", "?unbound"]}]}],
            self.rules + [{"id": "bad_arity", "layer": "derived", "maxPhase": "before", "summary": "",
                           "premises": [{"pred": "actor", "args": ["?p"]}, {"pred": "option", "args": ["?a"]}],
                           "conclusions": [{"pred": "pro_reason", "args": ["?p", "?a"]}]}],
            self.rules + [{"id": "bad_domain", "layer": "commonSense", "maxPhase": "before", "summary": "",
                           "premises": [{"pred": "occasion", "args": ["Easter"]}],
                           "conclusions": [{"pred": "active_norm", "args": ["Easter", "gather_with_family_in_person"]}]}],
            self.rules + [{"id": "bad_phase", "layer": "derived", "maxPhase": "before", "summary": "",
                           "premises": [{"pred": "later_feeling", "args": ["?p", "?f"]}, {"pred": "option", "args": ["?a"]}],
                           "conclusions": [{"pred": "pro_reason", "args": ["?p", "?a", "?f"]}]}],
            self.rules + [self.rules[0]],
        ]
        for idx, br in enumerate(bad_rules):
            out = json.loads(ev.lean_run("--verify-rules", json.dumps(br)))
            self.assertFalse(out["ok"], f"Expected --verify-rules rejection on case {idx}, got {out}")

    def test_cases_md_in_sync_and_no_abstract_kb_category_leaks_into_reasons(self):
        import render_cases as rc
        rendered = rc.build_cases_markdown()
        self.assertEqual(rendered, rc.CASES_MD.read_text(),
                         "CASES.md is stale; regenerate with render_cases.py")
        # Every pro_reason / con_reason must refer to an actual story option, never an abstract KB category
        kb_cats = {n["atom"]["args"][0] for n in self.kb if n["atom"]["pred"] in ("promotes", "harms")}
        reqs = [{"worldKB": self.kb, "story": c, "useBridges": True} for c in self.cases.values()]
        for env in ev.run_batch(reqs):
            res = env["result"]
            for m in res["materialized"]:
                if m["atom"]["pred"] in ("pro_reason", "con_reason"):
                    opt = m["atom"]["args"][1]
                    self.assertNotIn(opt, kb_cats, f"{res['id']}: KB category {opt} leaked into {m['atom']}")

    def test_validator_rejects_motive_leakage_and_phase_violations(self):
        base = deepcopy(self.cases["HappyDB-78836"])

        # 1. Smuggled derived predicate `pro_reason` inside raw dots
        bad_pred = deepcopy(base)
        bad_pred["dots"].append({
            "atom": {"pred": "pro_reason", "args": ["writer", "drive_home", "love"]},
            "kind": "storyFact", "phase": "before", "source": "bad/1", "depth": 0,
        })
        # 2. Smuggled `.hypothesis` inside raw dots
        bad_hyp = deepcopy(base)
        bad_hyp["dots"].append({
            "atom": {"pred": "outweighs", "args": ["writer", "a", "b"]},
            "kind": "hypothesis", "phase": "before", "source": "bad/2", "depth": 0,
        })
        # 3. Phase violation: later_feeling placed in `before`
        bad_phase = deepcopy(base)
        for d in bad_phase["dots"]:
            if d["atom"]["pred"] == "later_feeling":
                d["phase"] = "before"
        # 4. Phase violation: actual_action placed in `before`
        bad_act = deepcopy(base)
        for d in bad_act["dots"]:
            if d["atom"]["pred"] == "actual_action":
                d["phase"] = "before"

        for bad in (bad_pred, bad_hyp, bad_phase, bad_act):
            out = json.loads(ev.lean_run("--validate", json.dumps({
                "worldKB": self.kb, "story": bad, "useBridges": False
            })))
            self.assertFalse(out["ok"], f"Expected validation failure, got {out}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
