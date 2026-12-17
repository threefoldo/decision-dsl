"""Source-only checks. No model or reasoning service is needed."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

if __package__:
    from .review import VERSION, audit, check_text, historical_rows, pack, queue, source_job
    from .record import EVENTS, fingerprint, read, require_reviewed, sha, validate
else:
    from review import VERSION, audit, check_text, historical_rows, pack, queue, source_job
    from record import EVENTS, fingerprint, read, require_reviewed, sha, validate


class SourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.release = read(VERSION / "review.json")
        cls.rows = {p.stem: read(p) for p in (VERSION / "records").glob("*.json")}
        cls.phone = cls.rows["H30008.1"]
        cls.house = cls.rows["H100696.1"]

    def test_roster_and_original_occurrences(self):
        stats = audit(list(self.rows.values()), self.release, complete=True)
        self.assertEqual([stats[k] for k in ("sources", "episodes", "claims", "events")], [5, 8, 28, 11])
        events = historical_rows("events.psv") + historical_rows("stress/events.psv")
        menus = historical_rows("stories.psv") + historical_rows("stress/stories.psv")
        pins = historical_rows("queue.psv") + historical_rows("stress/queue.psv")
        codes = {"choice": "D", "feeling": "F", "outcome": "O", "plan": "P", "revision": "R"}
        for key, r in self.rows.items():
            self.assertEqual(r["episode"], key)
            self.assertEqual(r["sourceSha256"], next(x["sha256"] for x in pins if x["key"] == r["source"]))
            (menu,) = [m for m in menus if m["episode"] == key]
            self.assertEqual(menu["actor"], r["actor"])
            for m in r["menu"]:
                self.assertEqual(menu[m["key"]], m["meaning"])
                self.assertEqual(m["origin"] == "proposed", m["key"] == menu["proposed"])
            observed = [
                (":".join([codes[c["field"]], *c["values"]]), *c["span"], c["sha256"])
                for c in r["claims"]
                if c["field"] in EVENTS
            ]
            prior = [
                (e["event"], int(e["start"]), int(e["end"]), e["sha256"])
                for e in events
                if e["episode"] == key
            ]
            self.assertEqual(observed, prior)
        with self.assertRaises(ValueError):
            audit([self.phone], self.release, complete=True)

    def test_pack_uses_character_offsets_and_preserves_claims(self):
        frame = {k: v for k, v in self.phone.items() if k not in ("schema", "claims", "sourceSha256")}
        raw = "写了。 I bought a phone."
        c = dict(time="decision", field="choice", subject="writer", values=["B"], span=[4, 20])
        draft = {"claims": [c]}
        row = pack(frame, draft, raw)
        self.assertEqual(row["claims"], [dict(c, sha256=sha("I bought a phone"))])
        self.assertNotIn("sha256", draft["claims"][0])
        check_text(row, raw)
        with self.assertRaises(ValueError):
            check_text(row, raw + "!")
        with self.assertRaises(ValueError):
            check_text(dict(row, claims=[dict(row["claims"][0], span=[0, 20])]), raw)
        with self.assertRaises(ValueError):
            pack(frame, dict(claims=[dict(c, span=[4, 100])]), raw)
        with self.assertRaises(ValueError):
            pack(frame, dict(claims=[dict(c, sha256="0" * 64)]), raw)
        with self.assertRaises(ValueError):
            require_reviewed(row, self.release)

    def test_plan_and_reversal_are_in_event_order_even_when_the_trip_is_reported_first(self):
        visit = VERSION.parent / "visit-v1"
        row = read(visit / "records/HappyDB-78836.json")
        register = read(visit / "review.json")
        stats = audit([row], register, complete=True)
        self.assertEqual((stats["claims"], stats["events"]), (6, 4))
        (reference,) = [r for r in historical_rows("reviewed.psv") if r["episode"] == row["episode"]]
        self.assertEqual(row["actor"], reference["actor"])
        self.assertEqual([x["meaning"] for x in row["menu"]], [reference["first"], reference["second"]])
        event_codes = {"plan": "P", "revision": "R", "choice": "D", "feeling": "F"}
        events = [c for c in row["claims"] if c["field"] in EVENTS]
        codes = [":".join([event_codes[c["field"]], *c["values"]]) for c in events]
        self.assertEqual(codes, reference["events"].split())
        self.assertLess(events[2]["span"][0], events[0]["span"][0])
        self.assertEqual([c["time"] for c in events], ["before", "decision", "decision", "after"])
        self.assertNotIn("gather_with_family_in_person", str(row))
        for index, value in [(0, ["A"]), (1, ["A", "B"]), (2, ["B"])]:
            bad = deepcopy(row)
            [c for c in bad["claims"] if c["field"] in EVENTS][index]["values"] = value
            with self.assertRaisesRegex(ValueError, "revision"):
                validate(bad)

    def test_occasion_category_needs_an_explicitly_named_occasion(self):
        (choice,) = self.phone["claims"]
        category = dict(choice, time="before", field="occasion_category", values=["fair", "trade_show"])
        named = dict(choice, time="before", field="occasion", values=["fair"])
        validate(dict(self.phone, claims=[category, named, choice]))
        for claims in ([category], [dict(named, values=["writer"])], [dict(named, values=["B"])]):
            with self.assertRaises(ValueError):
                validate(dict(self.phone, claims=claims))

    def test_source_semantics_are_separate_from_hashes(self):
        # Same real passage, a plausible but unreported extra inference.
        (choice,) = self.phone["claims"]
        extra = dict(choice, field="available", time="before")
        altered = dict(self.phone, claims=[choice, extra])
        validate(altered)
        with self.assertRaisesRegex(ValueError, "changed"):
            require_reviewed(altered, self.release)
        self.assertEqual(self.phone["claims"], [choice])
        with self.assertRaisesRegex(ValueError, "inventory"):
            require_reviewed(dict(self.phone, claims=[]), self.release)
        with self.assertRaisesRegex(ValueError, "changed"):
            require_reviewed(dict(self.house, claims=self.house["claims"][1:]), self.release)

    def test_source_contract_rejects_graph_fields_wrong_roles_and_times(self):
        (c,) = self.phone["claims"]
        for item in [
            dict(c, values=["A"]),
            dict(c, subject="other"),
            dict(c, field="priority"),
            dict(c, field="choice", time="before"),
            dict(c, field="motive"),
            dict(c, score=1),
            dict(c, span=[True, 18]),
            dict(c, sha256="bad"),
            dict(c, values=["?x"]),
        ]:
            with self.subTest(item=item), self.assertRaises(ValueError):
                validate(dict(self.phone, claims=[item]))
        for key in ["reviewed", "raw", "policy", "worldKB", "context", "bridges", "explanation"]:
            with self.assertRaises(ValueError):
                validate(dict(self.phone, **{key: []}))
        with self.assertRaises(ValueError):
            validate(dict(self.phone, claims=[c, c]))

    def test_no_promotion_during_validation(self):
        for state in ("pending", "rejected"):
            reg = deepcopy(self.release)
            reg["records"]["H30008.1"]["status"] = state
            before = fingerprint(reg)
            with self.assertRaisesRegex(ValueError, "review required"):
                audit([self.phone], reg)
            self.assertEqual(fingerprint(reg), before)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "duplicate.json"
            path.write_text('{"claims":[],"claims":[]}')
            with self.assertRaises(ValueError):
                read(path)
            path.write_text('{"span":[NaN,5]}')
            with self.assertRaisesRegex(ValueError, "invalid JSON number"):
                read(path)
        reg = deepcopy(self.release)
        reg["records"][self.phone["episode"]]["events"][0][-2] = False
        with self.assertRaisesRegex(ValueError, "inventory mismatch"):
            require_reviewed(self.phone, reg)

    def test_translation_queue_excludes_verdicts(self):
        stats = queue()["checklist"]
        self.assertEqual(
            [
                stats["readings"],
                stats["categories"]["invalid"],
                stats["categories"]["eventMismatch"],
                stats["addedAccessReadings"],
            ],
            [196, 42, 116, 128],
        )
        packet = source_job("H30008.1")
        self.assertTrue(packet["ranges"])
        for forbidden in ("grade", "solutions", "coverage", "interpretations"):
            self.assertNotIn(forbidden, str(packet))


if __name__ == "__main__":
    unittest.main(verbosity=2)
