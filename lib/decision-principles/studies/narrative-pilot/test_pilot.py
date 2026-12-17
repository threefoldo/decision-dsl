"""Structural controls for the pilot. Test fixtures are never used as evidence."""
import csv
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import audit
import pilot
import reader


class PilotChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sample, cls.cases, cls.factors, cls.answers = map(audit.read, ["sample","cases","factors","choices"])
        cls.forward = json.loads((audit.HERE/"forward.json").read_text())
        with (audit.HERE/"reader-form.psv").open() as f:
            cls.form = list(csv.DictReader(f,delimiter="|"))

    def test_inputs_are_only_source_and_codes(self):
        for k,f in self.factors.items():
            labels, factors, problem = pilot.inputs(self.sample[k],f)
            self.assertEqual((labels,factors,problem),tuple(self.forward[k][n] for n in ("labels","factors","problem")))
            self.assertEqual(pilot.inputs(dict(self.sample[k],status="pending"),dict(f,observed="B")),
                             (labels,factors,problem))
            for extra in ("observed","choice","situation","decision","after","status","question","access"):
                self.assertNotIn('"'+extra+'":',json.dumps([factors,problem]))
            self.assertEqual([o["key"] for o in factors["options"]], [o["key"] for o in problem["plans"]])

    def test_scorer_gets_completed_comparisons_only(self):
        get = Path.read_bytes
        def guarded(path):
            if path.name in ("choices.psv","answers.sha256","scores.json","second.jsonl"):
                raise AssertionError(path.name)
            return get(path)
        with patch.object(Path,"read_bytes",guarded), patch.object(audit,"read",wraps=audit.read) as read:
            result = pilot.predict(self.sample,self.factors,None)
            self.assertEqual(result,self.forward)
            read.assert_not_called()
        self.assertEqual(set(json.loads((audit.HERE/"scores.json").read_text())),set(self.answers))
        self.assertEqual(len(set(result)-set(self.answers)),17)

    def test_reader_form_has_no_coding(self):
        focus = {k for k in self.answers if self.cases[k]["access"]=="confirmed" or
                 self.forward[k]["tests"]["original"]["goals"]["state"]=="single"}
        self.assertEqual(focus,{r["key"] for r in self.form})
        self.assertEqual(len(focus),11)
        self.assertTrue(all(not r[n] for r in self.form for n in reader.FIELDS))
        with self.assertRaises(ValueError):
            list(reader.compare(self.form))

    def test_same_subset_baselines(self):
        scores = json.loads((audit.HERE/"scores.json").read_text())
        decisive = {k for k in scores if scores[k]["fit"] in {"single","contrary"}}
        directed = {k for k in scores if scores[k]["grade"] in {"alignedOnly","rivalOnly"}}
        self.assertEqual(decisive,{"E06","E11","R06","A08"})
        self.assertEqual(directed,{"E16","A07"})
        self.assertEqual(sum(scores[k]["fit"]=="single" for k in decisive),3)
        self.assertEqual(sum(scores[k]["grade"]=="alignedOnly" for k in directed),0)
        self.assertTrue(all(self.answers[k]["position"]=="1" for k in decisive))
        self.assertTrue(all(self.answers[k]["position"]=="2" for k in directed))
        confirmed = [self.forward[k]["tests"]["original"] for k in scores
                     if self.cases[k]["access"]=="confirmed"]
        self.assertEqual(sum(bool(r["goals"]["goals"]) for r in confirmed),2)
        self.assertTrue(all(not r["standards"]["tests"] for r in confirmed))

    def test_reader_controls(self):
        # Exercise validation against copies of the existing codes, never a second reading.
        rows = []
        for r in self.form:
            k = r["key"]
            c = self.cases[k]
            row = {name:self.factors[k][name] for name in reader.FIELDS[5:]}
            row.update(key=k,first=c["first"],second=c["second"],completed=self.answers[k]["line"],
                       accessOne="-",accessTwo="-")
            rows.append(row)
        issues = dict(reader.compare(rows))
        self.assertEqual(sum("access" in diff for diff in issues.values()),7)
        self.assertTrue(all(set(diff)<={"access"} for diff in issues.values()))
        self.assertEqual(next(reader.compare([dict(rows[0],**dict.fromkeys(reader.FIELDS,"-"))]+rows[1:]))[1],["pair"])
        for broken in (rows[:-1],rows+[rows[0]],[dict(rows[0],purpose="99999")]+rows[1:],
                       [dict(rows[0],cues="invalid")]+rows[1:],[dict(rows[0],answer="A")]+rows[1:]):
            with self.assertRaises(ValueError):
                list(reader.compare(broken))


if __name__=="__main__":
    unittest.main()
