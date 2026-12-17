"""Check the output of build_pages.py against the saved study records."""
import gzip
import json
import re
import unittest
import yaml
from collections import Counter, defaultdict
from html import unescape
from html.parser import HTMLParser
from urllib.parse import urlsplit

import research
import case_runs

SITE = research.HERE / "own" / "site"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = []
        self.links = []
        self.tags = Counter()
        self.feed(path.read_text())
        self.close()

    def handle_starttag(self, tag, attrs):
        props = dict(attrs)
        self.tags[tag] += 1
        if "id" in props:
            self.ids.append(props["id"])
        if "href" in props:
            self.links.append(props["href"])


class PublishedPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {p.name: Page(p) for p in SITE.glob("*.html")}

    def test_project_registry(self):
        root = research.ROOT
        config = yaml.safe_load((research.HERE / "project.yaml").read_text())
        index = yaml.safe_load((root / "library/index.v1.yaml").read_text())
        local = {x["id"]: root / x["file"] for x in index["entries"]
                 if not x["file"].startswith("skills/")}
        for path in local.values():
            self.assertTrue(path.is_file(), path)
        self.assertEqual({p for p in local.values() if p.name == "SKILL.md"},
                         set((root / ".claude/skills").glob("*/SKILL.md")))
        for entry in index["entries"]:
            path = local.get(entry["id"])
            if path and path.name == "SKILL.md":
                contents = path.read_text()
                spec = yaml.safe_load(contents.split("---", 2)[1])
                self.assertEqual(spec["name"], entry["id"])
                self.assertEqual(spec["metadata"]["version"], entry["version"])
                for ref in re.findall(r"\]\(([^):]+)\)", contents):
                    self.assertTrue((path.parent / ref).is_file(), ref)
        for proc in config["work"]["processes"].values():
            self.assertIn(proc["index"], local)
            self.assertTrue((root / proc["dir"]).is_dir())
            self.assertTrue((root / proc["runs"]).is_dir())

    def test_navigation(self):
        edges = defaultdict(set)
        for name, doc in self.pages.items():
            self.assertEqual(doc.tags["h1"], 1, name)
            self.assertEqual(doc.tags["script"], 0, name)
            self.assertEqual(len(doc.ids), len(set(doc.ids)), name)
            for href in doc.links:
                url = urlsplit(href)
                if url.scheme or url.netloc or url.path.startswith("/"):
                    continue
                dest = url.path or name
                self.assertTrue((SITE / dest).is_file(), (name, href))
                if url.fragment:
                    self.assertIn(url.fragment, self.pages[dest].ids, (name, href))
                if dest.endswith(".html"):
                    edges[name].add(dest)
        seen = set()
        pending = ["index.html"]
        while pending:
            name = pending.pop()
            if name not in seen:
                seen.add(name)
                pending.extend(edges[name])
        self.assertEqual(seen, set(self.pages))
        for item in research.load(SITE / "nav.json"):
            self.assertIn(item["path"], seen)

    def test_experiments(self):
        for key, guide in research.GUIDES.items():
            name = f"run-{key}.html"
            self.assertIn(name, self.pages["experiments.html"].links)
            self.assertTrue({"lean", "result", "replay"}.issubset(self.pages[name].ids), key)
            html = (SITE / name).read_text()
            for field in ("question", "input", "example", "result", "limit", "file"):
                self.assertIn(research.e(guide[field]), html, (key, field))

    def test_cases(self):
        rows = research.pdata("reconstruction-100", "cases.psv")[1:]
        names = {f"case-{row[0]}.html" for row in rows}
        self.assertEqual(len(names), 100)
        every_case = names.copy()
        episodes = {f"case-narrativegraph-{row[0]}.html" for folder in ("narrative-graph-v2-1","narrative-graph-v2-1/stress")
                    for row in research.pdata(folder,"stories.psv")[1:]}
        self.assertEqual(len(episodes), 139)
        self.assertTrue(episodes.isdisjoint(every_case))
        every_case.update(episodes)
        self.assertEqual(every_case, {p for p in self.pages if p.startswith("case-")})
        self.assertEqual(every_case, {p for p in self.pages["cases.html"].links if p.startswith("case-")})
        for name in names:
            self.assertIn(name, self.pages["cases.html"].links)
            for key in ("reconstruction", "motives", "gaps"):
                self.assertIn(key, self.pages[name].ids)
                self.assertIn(f"run-{key}.html#lean", self.pages[name].links)
                self.assertIn(f"run-{key}.html#replay", self.pages[name].links)

    def test_narrativegraph_evidence_and_replay(self):
        indexed = research.json_rows("narrative-graph-v2-1","ledger.jsonl")
        for folder in ("narrative-graph-v2-1","narrative-graph-v2-1/stress"):
            for key,actor,window,situation,a,b,proposed,decision,after,events in research.pdata(folder,"stories.psv")[1:]:
                name = f"case-narrativegraph-{key}.html"
                html = (SITE/name).read_text()
                record = indexed[key]
                self.assertIn("run-narrativegraph.html#result",self.pages[name].links)
                self.assertIn("#problem",self.pages[name].links)
                for text in (situation,decision,"A = "+a,"B = "+b,"show.py "+key):
                    self.assertIn(research.e(text),html,key)
                if after != "-":
                    self.assertIn(research.e(after),html,key)
                first = html.split('id="program">',1)[1].split("<pre><code>",1)[1].split("</code></pre>",1)[0]
                p = json.loads(unescape(first))
                self.assertEqual(p["id"],key)
                self.assertTrue(all(n["phase"] == "before" for n in p["dots"]+p["context"]))
                self.assertFalse(p["bridges"] or p["inventory"] or p["targets"])
                self.assertEqual(html.count("<h3>Interpretation "), record["candidates"])
                for event in record["events"]:
                    for rule in event["rules"]:
                        self.assertIn(rule,html,key)
        self.assertIn("case-narrativegraph-Sai8xi5.1.html",self.pages["case-narrativegraph-Sai8xi5.3.html"].links)
        self.assertIn("case-narrativegraph-H100011.1.html",self.pages["run-narrativegraph.html"].links)

    def test_case_outputs(self):
        cases = list(case_runs.cases())
        questions = case_runs.records(research.HERE / "problems.psv")
        outputs = case_runs.run(c["request"] for c in cases)
        for case, out in zip(cases, outputs, strict=True):
            ident = out["source"]
            html = (SITE / f"case-{ident}.html").read_text()
            self.assertIn(f'<h1>{research.e(questions[ident][0])}</h1>', html)
            anchors = ["case", "inputs", "runs", "reconstruction", "motives", "gaps", "replay"]
            positions = [html.index(f'id="{anchor}"') for anchor in anchors]
            self.assertEqual(positions, sorted(positions))
            for item in [case["request"], out]:
                self.assertIn(research.code(json.dumps(item, ensure_ascii=False, indent=2)), html, ident)
            self.assertNotIn("LEDGER.md",html)

    def test_lean_matches_library_portions_of_archives(self):
        pair, motives, gaps = [research.json_rows(k+"-100") for k in ("reconstruction", "motives", "gaps")]
        cases = list(case_runs.cases())
        outputs = case_runs.run(c["request"] for c in cases)
        for case, out in zip(cases, outputs, strict=True):
            ident = out["source"]
            def labels(keys):
                return [case["labels"][k] for k in keys]
            def orders(pred):
                return {order:labels(kept) for order,kept in pred.items()}
            with self.subTest(case=ident):
                a = pair[ident]
                self.assertEqual(out["pair"]["leaders"], a["leaders"])
                for x,y in zip(out["pair"]["readings"], a["readings"], strict=True):
                    self.assertEqual((x["goal"],x["fit"],x["grade"],labels(x["prediction"])),
                                     (y["end"],y["fit"],y["grade"],[v.removeprefix("?") for v in y["prediction"]]))
                if a["challenge"]:
                    for fit, key in [("single","stillUnique"), ("narrow","narrowed")]:
                        self.assertEqual([r["goal"] for r in out["full"]["readings"]
                                          if r["goal"] in a["leaders"] and r["fit"] == fit], a["challenge"][key])
                b = motives[ident]
                self.assertEqual(out["suggestsMotive"], b["signalCandidates"])
                self.assertEqual(out["candidates"], [s["motive"] for s in b["scenarios"]])
                for x,y in zip(out["motives"], b["scenarios"], strict=True):
                    self.assertEqual(orders(x["predictions"]), y["predictions"])
                    self.assertEqual([p["path"] for p in x["paths"]
                                      if p["option"] == "A" and p["support"] != "conjectured"], y["supported"])
                    for sub,orig in zip(x["through"],y["through"],strict=True):
                        self.assertEqual((sub["goal"],orders(sub["predictions"])), (orig["goal"],orig["predictions"]))
                for x,y in zip(out["gaps"], gaps[ident]["searches"], strict=True):
                    self.assertEqual((x["objective"],x["state"],labels(x["before"])),
                                     (y["objective"],y["state"],y["before"]))
                    tests = [t for t in y["tests"] if "pathway" in t["criterion"]]
                    for test in x["tests"]:
                        for k in ("favor", "avoid"):
                            test[k] = labels(test[k])
                        for edit in test["challenges"]:
                            edit["rival"] = case["labels"][edit["rival"]]
                            edit["prediction"] = labels(edit["prediction"])
                    self.assertEqual(x["tests"], tests)

    def test_observation_is_scored_after_prediction(self):
        rows = [c["request"] for c in case_runs.cases()]
        outputs = case_runs.run(rows + [dict(x, observed="B") for x in rows])
        for a,b in zip(outputs[:len(rows)],outputs[len(rows):],strict=True):
            for key in ("suggests","serves","candidates","motives"):
                self.assertEqual(a[key],b[key])
            for key in ("pair","full"):
                self.assertEqual([x["prediction"] for x in a[key]["readings"]],
                                 [x["prediction"] for x in b[key]["readings"]])
            for x,y in zip(a["gaps"],b["gaps"],strict=True):
                self.assertEqual(x["before"],y["before"])
                for t,u in zip(x["tests"],y["tests"],strict=True):
                    for key in ("criterion","favor","avoid","challenges"):
                        self.assertEqual(t[key],u[key])
        self.assertNotEqual(outputs[0]["pair"],outputs[len(rows)]["pair"])

    def test_translation_boundary(self):
        factors = next(case_runs.cases())["request"]["factors"]
        for key in ("observed", "explanation", "motive", "prediction"):
            with self.assertRaises(ValueError):
                case_runs.translated_request({**factors, key: "injected"}, "A")
        with self.assertRaises(ValueError):
            case_runs.translated_request(dict(factors, options=[{"key":"A","answer":"A"}]), "A")
        with self.assertRaises(ValueError):
            case_runs.translated_request(dict(factors, evidenceRef="", cues=["distress"]), "A")
        missing = dict(factors, signal=None, signalRef="", cues=[], stated=[])
        result, = case_runs.run([case_runs.translated_request(missing, "A")])
        self.assertEqual(result["candidates"], [])
        self.assertEqual(result["motives"], [])
        self.assertEqual(result["pair"]["leaders"], [])
        self.assertEqual(result["gaps"][0]["state"], "noObjective")

    def test_trial_totals(self):
        for split in ("check", "development"):
            folder = research.STUDIES / "foundations" / split
            totals = defaultdict(Counter)
            with gzip.open(folder / "trials.jsonl.gz", "rt") as f:
                for line in f:
                    row = json.loads(line)
                    for rule, (_, _, pick) in row["rules"].items():
                        result = {"?": "missing", "=": "tie"}.get(
                            pick, "correct" if pick == row["actual"] else "wrong")
                        totals[f'{row["family"]}/{rule}'][result] += 1
            summary = research.load(folder / "summary.json")
            self.assertEqual(dict(totals), summary["rules"], split)
            counts = dict(summary["trials"])
            counts["casino"] = research.load(research.STUDIES / "casino" / split / "summary.json")["dialogues"]
            for key, count in counts.items():
                rendered = sum(doc.tags["details"] for name, doc in self.pages.items()
                               if name.startswith(f"trials-{key}-{split}-"))
                self.assertEqual(rendered, count, (key, split))


if __name__ == "__main__":
    unittest.main()
