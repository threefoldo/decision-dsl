"""Verification tests for DecisionPrinciples.V1.LayeredContext and the 406-case study."""
from __future__ import annotations

import gzip
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import unittest

HERE = Path(__file__).resolve().parent
LIB = HERE.parents[1]
LAKE = shutil.which("lake") or str(Path.home() / ".elan" / "bin" / "lake")


def compact(obj) -> str:
    return json.dumps(obj, allow_nan=False, sort_keys=True, separators=(",", ":"))


def sha256(obj) -> str:
    return hashlib.sha256(compact(obj).encode()).hexdigest()


class LayeredContextTests(unittest.TestCase):
    def test_lean_build_and_axiom_audit(self) -> None:
        build = subprocess.run(
            [LAKE, "build", "DecisionPrinciples.V1.LayeredContext"],
            cwd=LIB,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(build.returncode, 0, build.stderr + build.stdout)

        check = subprocess.run(
            [LAKE, "env", "lean", "studies/layered-context-v1/Check.lean"],
            cwd=LIB,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(check.returncode, 0, check.stderr + check.stdout)
        self.assertNotIn("sorryAx", check.stdout)
        self.assertIn("activeClaims_excludes_non_earlier", check.stdout)
        self.assertIn("observed_dominates_priors", check.stdout)
        self.assertIn("equal_tier_conflict_preserved", check.stdout)

    def test_summary_controls_zero_failures(self) -> None:
        summary = json.loads((HERE / "summary.json").read_text())
        self.assertEqual(summary["totalCases"], 406)
        self.assertEqual(summary["scoredCases"], 360)
        self.assertEqual(summary["unscoredCases"], 46)
        ctrl = summary["controls"]
        self.assertEqual(ctrl["casesChecked"], 406)
        self.assertEqual(ctrl["policiesPerCase"], 5)
        self.assertEqual(ctrl["optionReversalFailures"], 0)
        self.assertEqual(ctrl["keyRenameFailures"], 0)
        self.assertEqual(ctrl["postCutoffFailures"], 0)
        self.assertEqual(ctrl["strictHierarchyFailures"], 0)
        self.assertEqual(ctrl["speakerBoundaryFailures"], 0)

    def test_frozen_digests_and_strict_purity(self) -> None:
        with gzip.open(HERE / "contexts.jsonl.gz", "rt") as f:
            ctxs = {r["case"]: r for r in (json.loads(l) for l in f)}
        with gzip.open(HERE / "forecasts.jsonl.gz", "rt") as f:
            fcs = {r["case"]: r for r in (json.loads(l) for l in f)}
        with gzip.open(HERE / "scores.jsonl.gz", "rt") as f:
            scs = {r["case"]: r for r in (json.loads(l) for l in f)}

        self.assertEqual(len(ctxs), 406)
        self.assertEqual(len(fcs), 406)
        self.assertEqual(len(scs), 406)

        for cid, fc in fcs.items():
            self.assertEqual(fc["contextDigest"], ctxs[cid]["digest"])
            self.assertEqual(fc["contextDigest"], sha256(ctxs[cid]["context"]))
            self.assertEqual(fc["forecastDigest"], sha256(fc["forecasts"]))
            self.assertEqual(scs[cid]["forecastDigest"], fc["forecastDigest"])
            # Strict policy (index 0) must NEVER emit priorVotes
            strict_fc = fc["forecasts"][0]
            self.assertEqual(strict_fc["mode"], "strict")
            self.assertEqual(strict_fc["priorVotes"], [])

    def test_anchor_case_properties(self) -> None:
        summary = json.loads((HERE / "summary.json").read_text())
        spots = summary["spotChecks"]
        # PFG-15830: open in strict, conflict in domain/soft, K in ordered (prior-backed only)
        pfg = {x["policy"]: x for x in spots["PFG-15830"]["layered"]}
        self.assertEqual(pfg["1_strict_observed"]["state"], "noReason")
        self.assertEqual(pfg["2_domain_equal"]["state"], "conflict")
        self.assertEqual(pfg["3_priors_soft"]["state"], "conflict")
        self.assertEqual(pfg["4_priors_ordered"]["kept"], ["K"])
        self.assertEqual(pfg["4_priors_ordered"]["observedVotes"], [])
        self.assertTrue(len(pfg["4_priors_ordered"]["priorVotes"]) >= 2)
        self.assertTrue(len(pfg["4_priors_ordered"]["policyEdges"]) >= 1)

        # Satp2to: required B across all policies
        sat = {x["policy"]: x for x in spots["Satp2to"]["layered"]}
        self.assertEqual(sat["1_strict_observed"]["state"], "required")
        self.assertEqual(sat["1_strict_observed"]["kept"], ["B"])

        # Samkcf2: open without third-party norms, flips to A (Wait) only when third-party norms enabled
        sam = {x["policy"]: x for x in spots["Samkcf2"]["layered"]}
        self.assertEqual(sam["1_strict_observed"]["state"], "noReason")
        self.assertEqual(sam["4_priors_ordered"]["state"], "noReason")
        self.assertEqual(sam["5_priors_plus_third_party"]["kept"], ["A"])

        # H82998: A observed-only across all policies
        h82 = {x["policy"]: x for x in spots["H82998"]["layered"]}
        self.assertEqual(h82["1_strict_observed"]["kept"], ["A"])


if __name__ == "__main__":
    unittest.main()
