"""End-to-end CaseTrace batching, resume and fault isolation."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import batch_runs as batch
import case_runs


def example(source):
    return dict(source=source, evidenceRef=source+"/1", cues=["breakdown"], stated=[],
                signal=None, basis="assumed", signalRef="", pressureRef="",
                options=[dict(key="A", routes=["restore"], pressure=None),
                         dict(key="B", routes=["rest"], pressure=None)])


class BatchTests(unittest.TestCase):
    def test_full_matches_unmodified_driver(self):
        rows = [c["request"] for c in case_runs.cases(include_new=True)]
        self.assertEqual(len(rows), 122)
        self.assertEqual([r["result"] for r in batch.run(rows, size=47)], case_runs.run(rows))

    def test_isolate_data_errors_and_resume_cli(self):
        good = dict(factors=example("s1"), observed="A")
        malformed = [dict(good, observed="Z"), dict(good, observed=None), dict(good, extra=1)]
        bad = dict(good, factors=dict(good["factors"], cues=["invalid"]))
        lines = [good, bad, good, *malformed, bad]
        raw = b"".join(json.dumps(row).encode()+b"\n" for row in lines)
        raw += b'\xff\n{\n{"a":1,"a":2}\n' + json.dumps(good).encode()
        with tempfile.TemporaryDirectory() as cache:
            cmd = [sys.executable, str(batch.HERE/"batch_runs.py"), "--cache", cache, "--size", "6"]
            first = subprocess.run(cmd, input=raw, capture_output=True)
            second = subprocess.run(cmd, input=raw, capture_output=True)
            self.assertEqual((first.returncode, second.returncode), (2, 2), first.stderr)
            self.assertEqual(first.stdout, second.stdout)
            self.assertIn(b"8 rejected", first.stderr)
            rows = [json.loads(line) for line in first.stdout.splitlines()]
            self.assertEqual([r["line"] for r in rows], list(range(1, 12)))
            self.assertEqual([r["line"] for r in rows if "result" in r], [1, 3, 11])
            self.assertEqual(rows[0]["result"], rows[10]["result"])

    def test_interrupt_corruption_and_version_change(self):
        inputs = [example(k) for k in ("first", "repeated", "repeated", "last")]
        with tempfile.TemporaryDirectory() as name:
            cache = Path(name)
            def go(rows=inputs):
                return list(batch.run(rows, "forward", 2, cache))

            original = batch.invoke
            with patch.object(batch, "invoke", wraps=original) as invoke:
                partial = batch.run(inputs, "forward", 2, cache)
                self.assertEqual(next(partial)["line"], 1)
                partial.close()
                self.assertEqual(invoke.call_count, 1)
                old = go()
                self.assertEqual(invoke.call_count, 2)
                self.assertEqual(go(), old)
                self.assertEqual(invoke.call_count, 2)
                next(cache.glob("*.cache")).write_bytes(b"truncated")
                self.assertEqual(go(), old)
                self.assertEqual(invoke.call_count, 3)
                revised = deepcopy(inputs)
                revised[-1]["cues"] = []
                self.assertNotEqual(go(revised)[-1], old[-1])
                self.assertEqual(invoke.call_count, 4)
                with patch.object(batch, "fingerprint", return_value="another library"):
                    self.assertEqual(go(), old)
                self.assertEqual(invoke.call_count, 6)

    def test_forward_boundary(self):
        good = example("α")
        bad = dict(good, stated=["unknownGoal"])
        inputs = [good, bad, dict(good, observed="A"), dict(good, pressureRef="x"),
                  dict(good, source="\ud800"), dict(good, options=good["options"]*2), good]
        rows = list(batch.run(inputs, "forward"))
        self.assertEqual([r["line"] for r in rows if "result" in r], [1, 7])
        scored = list(batch.run([dict(factors=good, observed=k) for k in "AB"], "score"))
        self.assertEqual([r["result"]["fit"] for r in scored], ["single", "contrary"])
        for r in scored:
            self.assertEqual(r["result"]["forward"], rows[0]["result"])

    def test_infrastructure_failures_stop(self):
        row = batch.validate(example("test"), "forward")
        for code, out, err in [(1, "", "uncaught exception: internal error"),
                               (-9, "", ""), (0, "", ""), (0, '{"source":"other"}', "")]:
            with patch.object(batch, "invoke", return_value=subprocess.CompletedProcess([], code, out, err)):
                with self.assertRaises(RuntimeError):
                    batch.compute([row], "forward")


if __name__ == "__main__":
    unittest.main()
