"""Check the output of build_pages.py against the saved study records."""
import gzip
import json
import unittest
import yaml
from collections import Counter, defaultdict
from html import unescape
from html.parser import HTMLParser
import re
import subprocess
from unittest.mock import patch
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
        names.update(f"case-{row[0]}.html" for row in research.pdata("interaction","new.psv")[1:])
        self.assertEqual(len(names), 122)
        donations = {f"case-pfg-{r[0]}.html" for r in research.pdata("persuasion-pilot","cases.psv")[1:]}
        self.assertEqual(len(donations),19)
        followup = {f"case-pfg-{r[0]}.html" for r in research.pdata("persuasion-50","cases.psv")[1:]}
        self.assertEqual(len(followup),50)
        self.assertTrue(donations.isdisjoint(followup))
        final = {f"case-pfg-{r[0]}.html" for file in ("development.psv","reserve.psv")
                 for r in research.pdata("persuasion-final",file)[1:]}
        self.assertEqual(len(final),438)
        self.assertTrue(final.isdisjoint(donations | followup))
        transfer = {f"case-transfer-{row[0]}.html" for row in research.pdata("standards-transfer","cases.psv")[1:]}
        priority = {f"case-priority-{row[0]}.html" for row in research.pdata("priority-transfer","cases.psv")[1:]}
        rivals = {f"case-rivals-{row[0]}.html" for row in research.pdata("rival-motives","cases.psv")[1:]}
        pairs = {f"case-follow-{row[0]}.html" for row in research.pdata("follow-through","cases.psv")[1:]}
        narrative = {f"case-narrative-{row[0]}.html" for row in research.pdata("narrative-pilot","cases.psv")[1:]}
        reviewed = {f"case-review-{row[0]}.html" for row in research.pdata("narrative-review","cases.psv")[1:]}
        every_case = names | donations | followup | final | transfer | priority | rivals | pairs | narrative | reviewed
        episodes = {f"case-narrativegraph-{row[0]}.html" for folder in ("narrative-graph-v2-1","narrative-graph-v2-1/stress")
                    for row in research.pdata(folder,"stories.psv")[1:]}
        self.assertEqual(len(episodes), 139)
        self.assertTrue(episodes.isdisjoint(every_case))
        every_case.update(episodes)
        self.assertEqual(every_case, {p for p in self.pages if p.startswith("case-")})
        self.assertEqual(every_case, {p for p in self.pages["cases.html"].links if p.startswith("case-")})
        for page in ("cases.html","experiments.html"):
            self.assertIn(f"{len(every_case)} case records",(SITE/page).read_text())
        for name in names:
            self.assertIn(name, self.pages["cases.html"].links)
            for key in ("reconstruction", "motives", "gaps", "interaction"):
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

    def test_program_before_reasoning_on_every_case(self):
        import verification
        verified, notes, summary = verification.data()
        by_page = {r["page"]: r for r in verified.values()}
        self.assertEqual(len(by_page), 406)
        self.assertEqual(set(by_page), {n for n, doc in self.pages.items() if "verification" in doc.ids})
        first_result = ["derivation", "reasoning", "goals", "runs", "rivals", "rules", "sequence"]
        for name, doc in self.pages.items():
            if not name.startswith(("case-", "sequence-time-")):
                continue
            self.assertEqual(doc.ids.count("program"), 1, name)
            self.assertLess(doc.ids.index("problem"), doc.ids.index("program"), name)
            before = min(doc.ids.index(anchor) for anchor in first_result if anchor in doc.ids)
            self.assertLess(doc.ids.index("program"), before, name)
            html = (SITE / name).read_text()
            raw = unescape(html.split('id="program">', 1)[1].split("<pre><code>", 1)[1].split("</code></pre>", 1)[0])
            self.assertNotRegex(raw, r'"(observed|recorded|answers?|position|fit|kept|actual|predictions?|verdict|chains)"\s*:', name)
            if name.startswith(("case-follow-", "sequence-time-")):
                self.assertTrue(all(json.loads(line) for line in raw.splitlines()), name)
            else:
                program = json.loads(raw)
                if "options" in program:
                    case_runs.translated_request(program, None)
            if name not in by_page:
                continue
            row = by_page[name]
            self.assertEqual(program, row["factors"], name)
            self.assertLess(before, doc.ids.index("verification"), name)
            body = html.split('<section id="verification">', 1)[1].split("</section>", 1)[0]
            for value in (row["baseline"]["kept"], row["candidate"]["kept"]):
                self.assertIn(research.e(research.kept(value)), body)
            self.assertIn("verification.html#trial", doc.links)
            self.assertIn("#case", doc.links)
            self.assertIn("--program " + row["case"], body)
            self.assertIn("--case " + row["case"], body)
            if row["case"] in notes:
                for field in ("finding", "probe"):
                    self.assertIn(research.e(notes[row["case"]][field]), body)
            if row["score"] is None:
                self.assertIn("Unscored", body)
        self.assertEqual(sum(summary["scopes"]["baseline"].values()), len(verified))

    def test_repair_starts_with_an_unscored_program_on_every_case(self):
        import repair
        records, summary, _ = repair.data()
        expected = {row["review"]["page"] for row in records.values()}
        self.assertEqual({k for k, p in self.pages.items() if "attempts" in p.ids}, expected)
        self.assertEqual(len(expected), 406)
        self.assertEqual(summary["failed"], 282)
        order = ["problem", "program", "verification", "attempts", "repair-input", "repair-run", "repair-result"]
        revisions = Counter()
        for k, row in records.items():
            name = row["review"]["page"]
            doc = self.pages[name]
            self.assertEqual([x for x in doc.ids if x in order], order, name)
            self.assertIn(name + "#attempts", self.pages["repair.html"].links)
            self.assertIn("#attempts", doc.links)
            self.assertIn("repair.html", doc.links)
            html = (SITE / name).read_text().split('<section id="attempts">', 1)[1].split("</section>", 1)[0]
            program = unescape(html.split('id="repair-input">', 1)[1].split("<pre><code>", 1)[1]
                               .split("</code></pre>", 1)[0])
            self.assertNotRegex(program, r'"(observed|recorded|answers?|position|fit|kept|actual|predictions?|verdict|chains)"\s*:', k)
            self.assertEqual(json.loads(program), row["program"], k)
            edits = repair.input_changes(row)
            revisions["evidence"] += bool(edits[0])
            revisions["routes"] += bool(edits[1])
            revisions["changed"] += any(edits)
            self.assertEqual("repair-edits" in doc.ids, any(edits), k)
            if any(edits):
                self.assertLess(doc.ids.index("repair-edits"), doc.ids.index("repair-input"))
            self.assertEqual("Change facts only" in html, bool(edits[0]), k)
            self.assertEqual("Change routes only" in html, bool(edits[1]), k)
            self.assertEqual("Change both" in html, all(edits), k)
            self.assertIn("--program " + k, html)
            self.assertIn("--case " + k, html)
            self.assertIn("--forward", html)
            self.assertIn("challenge.py&quot; --forward", html)
            if row["later"]["groups"]:
                self.assertIn("repair.html#tradeoffs", doc.links)
                for trial in row["later"]["trials"]:
                    self.assertIn(repair.describe(trial), html)
            self.assertIn(repair.describe(row["test"]["full"]), html)
            if row["score"]["observed"] is None:
                self.assertIn("Unscored", html)
                self.assertNotIn("--compare", html)
            else:
                self.assertLess(html.index("--forward"), html.index("--compare " + row["score"]["observed"]))
            if row["review"]["question"]:
                self.assertIn(research.e(row["review"]["question"]), html)
            if row["review"]["collision"]:
                self.assertTrue(any(records[r]["score"]["observed"] != row["score"]["observed"] and
                                    records[r]["review"]["page"] + "#attempts" in doc.links
                                    for r in row["review"]["collision"]["cases"]), k)
        self.assertEqual(revisions, summary["data"])

    def test_property_comparisons(self):
        import properties

        records, summary = properties.data()
        report = self.pages["properties.html"]
        expected = {v["page"] for v in records.values()}
        self.assertEqual(len(expected), 406)
        self.assertEqual({k for k, p in self.pages.items() if "properties" in p.ids}, expected)
        self.assertEqual(summary["changed"], 63)
        self.assertEqual(sum(len(v["contrasts"]) for v in records.values()), 101)
        self.assertEqual(summary["parity"]["trials"], 32886)
        for path in ("index.html", "guide.html", "verification.html", "repair.html", "cases.html",
                     "experiments.html", "run-properties.html"):
            self.assertIn("properties.html", self.pages[path].links, path)
        for k, v in records.items():
            page = v["page"]
            doc = self.pages[page]
            self.assertIn(page + "#properties", report.links)
            self.assertIn("#properties", doc.links)
            order = ["problem", "program", "verification", "attempts", "properties", "property-input",
                     "property-run", "property-result", "property-score"]
            self.assertEqual([s for s in doc.ids if s in order], order, page)
            html = (SITE / page).read_text().split('<section id="properties">', 1)[1].split("</section>", 1)[0]
            raw = unescape(html.split('id="property-input">', 1)[1].split("<pre><code>", 1)[1]
                           .split("</code></pre>", 1)[0])
            self.assertEqual(json.loads(raw), v["program"], k)
            self.assertNotRegex(raw, r'"(observed|answers?|recorded|fit|kept|verdict|motives|goals|chains)"\s*:', k)
            self.assertIn("--program " + k, html)
            self.assertIn("--inspect bounded", html)
            self.assertIn(properties.reasoning(v), html)
            self.assertIn(properties.changes_table(v), html)
            for setting in properties.changed(v):
                self.assertIn(setting + "=", html)
            for setting in v["contrasts"]:
                self.assertIn(properties.differences(v, setting), html)
            record = v["scores"]["primary"]
            if record:
                self.assertLess(html.index("--forward"), html.index("--compare " + record["observed"]))
            else:
                self.assertIn("Unscored", html)
                self.assertNotIn("--compare", html)
        example = (SITE / "case-pfg-15830.html").read_text().split('<section id="properties">')[1]
        for text in ("Wait to check this offer", "G fails", "K passes", "prioritizePlans=false",
                     "considerPlans=false", "Opposing reasons", "K · Match"):
            self.assertIn(text, example)
        report_html = (SITE / "properties.html").read_text()
        for text in ("32,886", "63 of 406", "Eligibility unknown", "Nothing qualifies", "Only eligible option"):
            self.assertIn(text, report_html)
        self.assertIn("case-pfg-15830.html#turn-15849", report.links)
        self.assertIn("case-pfg-15830.html#turn-15851", report.links)

    def test_repair_report(self):
        for name in ("index.html", "cases.html", "guide.html", "experiments.html", "verification.html",
                     "run-repair.html"):
            self.assertIn("repair.html", self.pages[name].links)
        page = (SITE / "repair.html").read_text()
        for text in ("oneLeader", "exhausted", "3,669", "6,561", "30 decisions", "Retrospective experiment",
                     "Reproduce the comparison", "No fitting reason", "Other possible fits"):
            self.assertIn(text, page)
        attempt = (SITE / "case-pfg-15830.html").read_text().split('<section id="attempts">', 1)[1]
        self.assertIn('href="#turn-15849"', attempt)
        edits = attempt.split('id="repair-input"', 1)[0]
        self.assertIn("<code>sourceDoubt</code>", edits)
        self.assertIn("<code>screenClaims</code>", edits)
        self.assertIn("The recorded action was K", attempt)
        self.assertIn("currentCheck", attempt)
        self.assertIn("Lost match", (SITE / "case-narrative-E06.html").read_text())
        block = page.split('<section id="tradeoffs">', 1)[1].split("</section>",1)[0]
        for key in ("2244","2501","17466","18872"):
            self.assertIn("case-pfg-"+key+".html#attempts",block)
        self.assertIn("the first position was to give",block)

    def test_verification_report(self):
        import verification
        cases, notes, summary = verification.data()
        self.assertEqual(len(notes), 39)
        self.assertEqual(summary["scopes"]["baseline"]["unscored"], 46)
        self.assertEqual(set(summary["byDataset"]),
                         {"PersuasionForGood", "HappyDB", "Scruples", "Stack Exchange", "Reddit SHP", "Amazon"})
        page = self.pages["verification.html"]
        for r in cases.values():
            self.assertIn(r["page"], page.links)
            self.assertIn(r["page"] + "#verification", page.links)
        for name in ("index.html", "cases.html", "guide.html", "experiments.html"):
            self.assertIn("verification.html", self.pages[name].links)
        text = (SITE / "verification.html").read_text()
        self.assertIn("19 gave and 13 kept", text)
        self.assertIn("sameProgram", text)
        self.assertIn("noNewVote", text)
        self.assertIn("noRepair", text)
        self.assertLess(text.index("--forward"), text.index("--compare"))

    def test_pre_choice_input_comparisons(self):
        import verification
        cases = verification.data()[0]
        affected = [r for r in cases.values() if "earlier" in r]
        self.assertEqual(len(affected), 7)
        for row in affected:
            page = row["page"]
            self.assertIn(page + "#evidence-check", self.pages["verification.html"].links)
            early = row["earlier"]
            html = (SITE / page).read_text().split('id="evidence-check">')[1].split("</section>")[0]
            raw = unescape(html.split("<pre><code>")[1].split("</code></pre>")[0])
            self.assertEqual(json.loads(raw), early["program"])
            self.assertLess(html.index("<pre>"), html.index("Abduction.generate"))
            self.assertLess(html.index("Abduction.generate"), html.index("recorded donation"))
            for turn, speaker, _ in early["references"]:
                self.assertIn(">" + turn + "<", html)
                self.assertIn("Fundraiser" if speaker == "P" else "Recipient", html)
            self.assertIn("donations.py --case " + row["case"], html)
        self.assertEqual(cases["PFG-18538"]["earlier"]["grades"],
                         dict(neither="rivalOnly", room="noAnchor", peer="bothSides", both="alignedOnly"))
        self.assertEqual(cases["PFG-744"]["earlier"]["grades"]["both"], "rivalOnly")

    def test_donation_cases(self):
        folder = research.STUDIES / "persuasion-pilot"
        predicted = research.load(folder/"forward.json")
        scores = research.load(folder/"scores.json")
        rows = research.pdata("persuasion-pilot","cases.psv")[1:]
        edits = {r[0]:r[1:] for r in research.pdata("persuasion-pilot","eligibility.psv")[1:]}
        self.assertEqual(set(edits),{"8676"})
        counts = Counter()
        for row, p, s in zip(rows,predicted,scores,strict=True):
            root, title, through, stop, offer, menu, cue, signal, situation, note = row
            if root in edits:
                offer,menu,situation,note = edits[root]
            counts[menu,s["fit"]] += 1
            name = f"case-pfg-{root}.html"
            for index in ("cases.html","run-persuasion.html"):
                self.assertIn(name,self.pages[index].links)
            html = (SITE/name).read_text()
            header = html.split('id="case">',1)[1].split("</header>",1)[0]
            for text in ("Problem statement", title, situation, "Recorded decision", "PFG-"+root,
                         "through utterance "+through, "$"+format(float(s["amount"]),".2f")):
                self.assertIn(research.e(text),header)
            self.assertNotIn("<details",header)
            for anchor in ("inputs","reasoning","checks","replay"):
                self.assertIn('href="#case"',html.split(f'id="{anchor}">')[1].split("</section>")[0])
            self.assertIn(research.e(note),html)
            self.assertNotIn("observed",p["factors"])
            self.assertEqual(s["observed"],"G" if float(s["amount"])>0 else "K")
            self.assertEqual(p["trace"]["source"],"PFG-"+root)
            self.assertIn(research.e(json.dumps(p["factors"])),html)
            self.assertIn("Lean kept "+research.kept(p["trace"]["kept"]),html)
            self.assertEqual(p["tests"]["noEvidence"],["G","K"])
            self.assertEqual(set(p["trace"]["kept"]),set(p["tests"]["reverse"]))
        self.assertEqual([counts["explicit",x] for x in ("single","contrary","open")],[0,2,2])
        self.assertEqual([counts["request",x] for x in ("single","contrary","open")],[2,0,2])
        self.assertEqual(sum(n for (k,_),n in counts.items() if k=="control"),11)

    def test_donation_followup(self):
        folder = research.STUDIES / "persuasion-50"
        rows = research.pdata("persuasion-50","cases.psv")[1:]
        queue = research.pdata("persuasion-50","queue.psv")[1:]
        self.assertEqual(len(queue),412)
        self.assertEqual([r[0] for r in rows],[r[0] for r in queue[:50]])
        counts = research.load(folder/"counts.json")
        self.assertEqual(counts["explicit"]["both"],dict(single=2,contrary=2,open=4))
        self.assertEqual(counts["request"]["both"],dict(single=1,open=18))
        self.assertEqual(counts["control"],dict(n=23))
        changes = set()
        for row,p,s in zip(rows,research.load(folder/"forward.json"),research.load(folder/"scores.json"),strict=True):
            root, title, through, stop, offer, menu, cue, signal, situation, note = row
            name = f"case-pfg-{root}.html"
            for index in ("cases.html","run-persuasion50.html"):
                self.assertIn(name,self.pages[index].links)
            html = (SITE/name).read_text()
            header = html.split('id="case">',1)[1].split("</header>",1)[0]
            for value in ("Problem statement",title,situation,"Recorded decision","PFG-"+root,
                          "through utterance "+through,"unit unclear" if root=="19922" else "$"+format(float(s["amount"]),".2f")):
                self.assertIn(research.e(value),header)
            self.assertNotIn("<details",header)
            for anchor in ("inputs","reasoning","checks","reserve","replay"):
                self.assertIn('href="#case"',html.split(f'id="{anchor}">')[1].split("</section>")[0])
            self.assertIn(research.e(note),html)
            self.assertIn(research.e(json.dumps(p["input"])),html)
            self.assertIn("Both changes · "+research.kept(p["revised"]["both"]),html)
            self.assertEqual(p["trace"]["kept"],p["revised"]["original"])
            self.assertEqual(p["input"]["source"],"PFG-"+root)
            self.assertNotIn("observed",p["input"])
            self.assertNotIn("amount",p["input"])
            if menu!="control" and p["trace"]["kept"]!=p["revised"]["both"]:
                changes.add(root)
                self.assertEqual(s["tests"]["both"]["fit"],"open")
        self.assertEqual(changes,{"17466","1959","8220","18784","16166"})

    def test_donation_inventory_and_final_runs(self):
        folder = research.STUDIES/"persuasion-final"
        cases,preds,cohorts,inventory = research.final_cases(folder)
        self.assertEqual(len(inventory),1017)
        self.assertEqual(Counter(r["split"] for r in inventory.values()),{"development":938,"reserve":79})
        self.assertEqual(len({r["component"] for r in inventory.values()}),337)
        self.assertFalse({r["component"] for r in inventory.values() if r["split"]=="reserve"} &
                         {r["component"] for r in inventory.values() if r["split"]=="development"})
        self.assertEqual(sum(r["original"]=="True" for r in inventory.values()),9)
        self.assertEqual(sum(r["firstHit"]!="-" for r in inventory.values()),481)
        expected = set()
        for root,r in inventory.items():
            if r["cohort"]=="screened-out":
                self.assertEqual((r["decision"],r["firstHit"]),("-","-"))
            else:
                expected.add(f"case-pfg-{root}.html")
                self.assertEqual(r["decision"],"PFG-"+root)
        self.assertEqual(len(expected),507)
        self.assertEqual(expected,{k for k in self.pages["pfg-inventory.html"].links if k.startswith("case-pfg-")})
        scores = research.load(folder/"scores.json")
        counts = research.load(folder/"counts.json")
        self.assertEqual(len(cases),438)
        self.assertEqual(counts["reserve"]["eligible"]["refined"],dict(single=7,contrary=5,open=25))
        self.assertEqual(counts["development"]["eligible"]["refined"],dict(single=37,contrary=23,open=151))
        self.assertEqual(set(counts["reserve"]["eligible"]["changed"]),{"10700","5947","6730","2350"})
        for key in ("development-miss","reserve-miss"):
            self.assertEqual(counts[key]["total"],10)
            self.assertEqual(counts[key]["eligible"]["refined"],{"open":1})
        totals = Counter()
        for c,p,s in zip(cases,preds,scores,strict=True):
            k = c["root"]
            name = f"case-pfg-{k}.html"
            self.assertIn(name,self.pages["cases.html"].links)
            self.assertIn(name,self.pages["run-persuasionfinal.html"].links)
            self.assertEqual(c["cohort"],inventory[k]["cohort"])
            self.assertEqual(s["root"],k)
            self.assertEqual(p["deliveryInput"]["source"],"PFG-"+k)
            self.assertNotIn("observed",p["deliveryInput"])
            self.assertNotIn("amount",p["deliveryInput"])
            self.assertEqual(p["deliveryInput"]["evidence"],c["evidence"])
            self.assertEqual(p["delivery"]["equal"],["G","K"])
            html = (SITE/name).read_text()
            header = html.split('id="case">',1)[1].split("</header>",1)[0]
            for value in (c["title"],"Problem statement",c["situation"],"Recorded decision","PFG-"+k,
                          "through utterance "+c["through"],"unit unclear" if float(s["amount"])>2 else "$"+format(float(s["amount"]),".2f")):
                self.assertIn(research.e(value),header)
            for anchor in ("inputs","reasoning","checks","reserve","delivery","replay"):
                self.assertIn('href="#case"',html.split(f'id="{anchor}">')[1].split("</section>")[0])
            self.assertIn("Refined result · "+research.kept(p["delivery"]["refined"]),html)
            self.assertIn(research.e(json.dumps(p["deliveryInput"])),html)
            for ref in ("deliveryRef","floorRef","offer"):
                if c[ref]!="-":
                    self.assertLessEqual(int(c[ref]),int(c["through"]))
            totals[c["cohort"],c["menu"]]+=1
        for (cohort,menu),n in totals.items():
            self.assertEqual(counts[cohort][menu]["n"],n)

    def test_narrative_coverage(self):
        import narrative
        sample,review,cases,choices = map(narrative.data, ("sample","review","cases","choices"))
        results = research.load(narrative.BASE/"summary.json")
        audit = research.load(narrative.BASE/"audit.json")
        page = (SITE/"run-narrative.html").read_text()
        self.assertEqual(sample.keys(),review.keys())
        self.assertEqual(sample.keys(),audit.keys())
        self.assertEqual(len({r["group"] for r in sample.values()}),90)
        self.assertEqual((len(cases),len(choices)),(43,26))
        self.assertEqual(sum(results["inventories"].values()),145200)
        self.assertEqual(sum(v["splits"]["reserve"] for v in results["splits"].values()),2129)
        self.assertEqual(sum(v["candidates"]["queued"] for v in results["splits"].values()),1328)
        for prefix in "ERA":
            self.assertEqual(Counter(r["screen"] for k,r in sample.items() if k.startswith(prefix)),
                             {"hit":20, "miss":10})
        self.assertEqual(Counter(r["state"] for r in audit.values()),
                         {"both":30,"neither":11,"primaryOnly":4,"secondOnly":22,"unusable":23})
        self.assertEqual(sum(r.get("sameActions",False) for r in audit.values()),4)
        for k,s in sample.items():
            self.assertIn(research.e(s["source"]), page)
            self.assertIn(research.e(review[k]["note"]),page)
            self.assertIn(research.e(narrative.comparison(audit[k])),page)
            self.assertEqual(k in choices, review[k]["status"] == "reported")
            self.assertEqual(k in cases, review[k]["status"] in ("reported","pending"))
            if s["url"] != "-":
                self.assertIn(s["url"], self.pages["run-narrative.html"].links)
                self.assertIn(s["license"],page)

    def test_narrative_decisions_and_limits(self):
        import narrative
        sample,cases,choices = map(narrative.data, ("sample","cases","choices"))
        forecasts = research.load(narrative.BASE/"forward.json")
        scores = research.load(narrative.BASE/"scores.json")
        self.assertEqual(cases.keys(), forecasts.keys())
        self.assertEqual(choices.keys(),scores.keys())
        confirmed = {k for k in scores if cases[k]["access"]=="confirmed"}
        self.assertEqual(confirmed,{"E08","E09","R03","R15","A06","A10","A13"})
        self.assertTrue(all(scores[k]["fit"]=="open" and scores[k]["grade"]=="noAnchor" for k in confirmed))
        self.assertEqual(Counter(r["fit"] for r in scores.values()),{"single":3,"contrary":1,"open":22})
        self.assertEqual(Counter(r["grade"] for r in scores.values()),{"noAnchor":21,"bothSides":3,"rivalOnly":2})
        self.check_comparison_pages("narrative", "pilot.py", sample, cases, choices, forecasts, scores)

    def test_review_pages(self):
        import narrative_review as view
        sample, review, cases, choices, alignment = map(view.data, ("sample","review","cases","choices","alignment"))
        forecasts, scores, comparisons = [research.load(view.BASE/(name+".json"))
                                          for name in ("forward","scores","comparisons")]
        self.assertEqual((len(sample),len(cases),len(choices)),(123,49,20))
        self.assertEqual(set(sample),set(review))
        self.assertEqual(set(cases),set(alignment))
        self.assertEqual(set(cases),set(forecasts))
        self.assertEqual(set(choices),set(scores))
        report = (SITE/"run-review.html").read_text()
        self.assertIn("run-review.html#result",self.pages["index.html"].links)
        self.assertIn("agreement", self.pages["run-review.html"].ids)
        self.assertIn("studies/narrative-review/agreement.py", report)
        self.assertIn("At least one invalid", report)
        self.assertIn("Same completed pair", report)
        self.assertEqual(sum(row["n"] for row in research.load(view.BASE/"agreement.json").values()),len(sample))
        for k, source in sample.items():
            self.assertIn(research.e(source["source"]),report)
            self.assertIn(research.e(review[k]["note"]),report)
            if source["url"] != "-":
                self.assertIn(source["url"], self.pages["run-review.html"].links)
            if k not in cases:
                self.assertNotIn(f"case-review-{k}.html",self.pages)
                continue
            html = (SITE/f"case-review-{k}.html").read_text()
            self.assertIn("Access lines", html)
            self.assertIn(research.e(alignment[k]["note"]), html)
            self.assertIn(research.e(view.expected(comparisons[k])), html)
            for seed in ("1703","1704"):
                for mode, label in view.ARMS:
                    self.assertIn(label+" · "+seed, html)
                    self.assertIn(research.e(view.reading(comparisons[k][seed][mode])), html)
        self.check_comparison_pages("review", "replay.py", sample, cases, choices, forecasts, scores)

    def test_goal_coverage_across_rounds(self):
        import narrative
        import narrative_review as view
        report = (SITE/"run-review.html").read_text().split('id="coverage">')[1].split('<h3')[0]
        self.assertIn('<td data-label="Pilot"><div><a href=', report)
        self.assertIn('<td data-label="New round"><div><a href=', report)
        expected = {
            "narrative": {"unmarked": ["R03","R15","A13"], "uncoded": ["E09","A06"], "open": ["E08","A10"]},
            "review": {"unmarked": ["E71","R55","A43","A45"], "uncoded": ["E39","R54","R61","R79"],
                       "unknown": ["E63","A31"], "contrary": ["A41"]},
        }
        for name, study in (("narrative", narrative), ("review", view)):
            cases, factors = map(study.data, ("cases","factors"))
            forecasts, scores = [research.load(study.BASE/(n+".json")) for n in ("forward","scores")]
            groups = view.coverage(cases, factors, forecasts, scores)
            self.assertEqual({g: sorted(keys) for g, keys in groups.items()},
                             {g: sorted(keys) for g, keys in expected[name].items()})
            for k, c in cases.items():
                self.assertEqual(report.count(f'case-{name}-{k}.html#inputs'),
                                 int(k in scores and c["access"] == "confirmed"))
                page = (SITE/f"case-{name}-{k}.html").read_text()
                self.assertEqual("No purpose line marked." in page, factors[k]["purpose"] == "-")
                self.assertEqual("assigned no matching goal code" in page,
                                 factors[k]["purpose"] != "-" and not forecasts[k]["factors"]["stated"])

    def test_source_challenges(self):
        import narrative_review as view
        rows = view.data("sensitivity")
        self.assertEqual(len(rows),11)
        for k, row in rows.items():
            name = f"case-narrative-{k}.html"
            self.assertIn(name+"#sensitivity", self.pages["run-review.html"].links)
            body = (SITE/name).read_text().split('<section id="sensitivity">')[1].split('</section>')[0]
            self.assertIn('href="#case"',body)
            for s in ("A = ", "B = ", row["discrepancy"], row["sourceCheck"], "sensitivity.py --case "+k):
                self.assertIn(research.e(s),body)
            if row["add"]!="-":
                self.assertIn(research.e(row["alternative"]),body)
        for k, _, _, _, _, reason in research.pdata("narrative-review","challenges.psv")[1:]:
            name = f"case-review-{k}.html"
            self.assertIn(name+"#sensitivity", self.pages["run-review.html"].links)
            body = (SITE/name).read_text().split('<section id="sensitivity">')[1].split('</section>')[0]
            self.assertIn('href="#case"',body)
            for s in ("A = ", "B = ", reason, "inspect_round.py --case "+k):
                self.assertIn(research.e(s),body)

    def check_comparison_pages(self, study, script, sample, cases, choices, forecasts, scores):
        for k,c in cases.items():
            name = f"case-{study}-{k}.html"
            for source in ("cases.html",f"run-{study}.html"):
                self.assertIn(name,self.pages[source].links)
            html = (SITE/name).read_text()
            header = html.split('id="case">',1)[1].split("</header>",1)[0]
            self.assertNotIn("<details",header)
            self.assertIn("<h2>Problem statement</h2>",header)
            for value in (sample[k]["source"],c["question"],c["situation"]):
                self.assertIn(research.e(value),header)
            self.assertIn(research.e(c["limit"]),html)
            if c["after"]!="-":
                self.assertIn("What happened afterward",header)
                self.assertIn(research.e(c["after"]),header)
            if k in choices:
                self.assertIn(research.e(choices[k]["decision"]),header)
                self.assertEqual(forecasts[k]["labels"][scores[k]["observed"]],int(choices[k]["position"]))
                self.assertIn("Changing only the answer",html)
            else:
                self.assertIn("Unresolved",header)
                self.assertNotIn("Changing only the answer",html)
                self.assertIn("Unscored",html)
            for section in ("inputs","goals","standards","challenge","replay"):
                content = html.split(f'<section id="{section}">',1)[1].split("</section>",1)[0]
                self.assertIn('href="#case"',content)
                for key,pos in forecasts[k]["labels"].items():
                    label = c["one" if pos==1 else "two"]
                    self.assertIn(f"{key} = {research.e(label)}",content)
            self.assertIn(script+" --case "+k,html)
            self.assertNotIn('"observed"',json.dumps(forecasts[k]))
            for check in ("equal","empty","missing"):
                test = forecasts[k]["tests"][check]
                self.assertEqual(test["goals"]["state"],"open")
                self.assertEqual(test["standards"]["directions"],[])

    def test_follow_up_choices(self):
        base = research.FOLLOW
        cases = research.load(base/"social.json")
        counts = research.load(base/"counts.json")
        self.assertEqual(counts["social"]["final"],{"none":4,"many":2})
        self.assertEqual(counts["renewed"]["final"],{"none":3,"many":2})
        self.assertEqual(counts["social"]["separate"],0)
        self.assertEqual(len(cases),8)
        for k,row in cases.items():
            page = "case-follow-"+k+".html"
            for src in ("cases.html","run-follow.html"):
                self.assertIn(page,self.pages[src].links)
            html = (SITE/page).read_text()
            self.assertTrue({"case","problem","inputs","rules","result","earlier","replay"}<=set(self.pages[page].ids))
            problem = html.split('id="problem"',1)[1].split("</div>",1)[0]
            for f in ("situation","next"):
                self.assertIn(research.e(row["case"][f]),problem)
            for ep,a in zip(row["rounds"],row["request"]["answers"]):
                self.assertNotIn("observed",json.dumps(ep["input"]))
                for p in ep["options"]:
                    self.assertIn(research.e(p["action"]),problem if p["id"]==a else html)
            r = row["result"]
            self.assertEqual(r["creditedRemaining"],r["strict"]["finalRules" if r["comparable"] else "initial"])
        example = cases["Sak03jb"]["result"]
        self.assertEqual(example["strict"]["initial"],["skipEvent","stayIn"])
        self.assertEqual(example["strict"]["finalRules"],[])
        self.assertIn("avoidPerson",example["includingTies"]["finalRules"])
        self.assertFalse(cases["Sad9bpa"]["result"]["comparable"])
        self.assertFalse(cases["Sa6pu2x"]["result"]["comparable"])

    def test_timing_sequences(self):
        base = research.FOLLOW
        with gzip.open(base/"timing.json.gz","rt") as f:
            people = json.load(f)
        self.assertEqual(len(people),183)
        self.assertEqual(sum(len(v["rounds"]) for v in people.values()),2028)
        self.assertEqual(Counter(len(v["result"]["strict"]["finalRules"]) for v in people.values()),
                         {0:177,1:4,2:2})
        correct = baseline = tested = 0
        for pid,row in people.items():
            page = "sequence-time-"+pid+".html"
            self.assertIn(page,self.pages["run-follow.html"].links)
            self.assertTrue({"problem","sequence","scores","replay"}<=set(self.pages[page].ids))
            html = (SITE/page).read_text()
            for trial in row["rounds"]:
                self.assertIn(research.e(research.time_offer(trial)),html)
            for trial,step in zip(row["rounds"][1:],row["result"]["strict"]["steps"]):
                if len(step["before"])==1:
                    tested+=1
                    correct+=trial["rules"][step["before"][0]][2]==trial["actual"]
                    baseline+=trial["actual"]=="L"
                    break
        self.assertEqual((tested,correct,baseline),(160,45,115))
        steps = people["100"]["result"]["strict"]["steps"]
        self.assertEqual(steps[0]["remaining"],["presentBias"])
        self.assertEqual(steps[8]["removed"],["presentBias"])
        self.assertTrue(all(not s["remaining"] for s in steps[8:]))

    def test_rival_motives(self):
        data = research.load(research.RIVALS/"results.json")
        diag = research.load(research.RIVALS/"diagnostics.json")
        counts = research.load(research.RIVALS/"counts.json")
        self.assertEqual((len(data),len({r["case"]["source"] for r in data.values()})),(13,12))
        self.assertEqual(counts["grade"],dict(match=6,open=7))
        self.assertEqual(counts["contextOnly"],dict(match=4,rival=1,open=8))
        self.assertEqual(counts["ifAvailable"],dict(match=8,rival=1,open=4))
        self.assertEqual(counts["sameChoice"],3)
        self.assertEqual(len(diag["pairs"]),28)
        self.assertEqual(sum(bool(p["opposite"]) for p in diag["core"]),5)
        overlap = next(p for p in diag["core"] if not p["opposite"])
        self.assertEqual((overlap["left"],overlap["right"]),("solitude","avoidPerson"))
        tests = {c["probe"]:c for c in overlap["oneSided"]}
        self.assertEqual((tests["visitor"]["onlyRight"],tests["guest"]["onlyLeft"]),(["Y"],["Y"]))
        same = dict(dict(diag["matrix"])["same"])
        self.assertTrue(all(same[h]==["X"] for h in ("solitude","avoidPerson","recovery","obligation")))
        for k,row in data.items():
            c = row["case"]
            name = "case-rivals-"+k+".html"
            self.assertIn(name,self.pages["cases.html"].links)
            self.assertIn(name,self.pages["run-rivals.html"].links)
            html = (SITE/name).read_text()
            header = html.split('id="case">')[1].split("</header>")[0]
            self.assertNotIn("<details",header)
            for text in ("Problem statement","Recorded decision",research.transfer_source(c["source"]),
                         c["question"],c["situation"],c["a"],c["b"]):
                self.assertIn(research.e(text),header,k)
            if c["after"]!="-":
                self.assertIn(research.e(c["after"]),header)
            for anchor in ("inputs","rivals","result","distinguish","earlier","replay"):
                body = html.split(f'id="{anchor}">')[1].split("</section>")[0]
                for text in ('href="#case"',"A = ","B = "):
                    self.assertIn(text,body,k)
            self.assertIn(research.e(json.dumps(row,indent=2)),html,k)
            self.assertIn("replay.py --case "+k,html)
            self.assertNotIn("observed",json.dumps(row["trial"]["problem"]))
            self.assertEqual(row["trial"]["observed"],row["base"]["observed"])
            ps = row["run"]["forward"]["analysis"]["predictions"]
            self.assertEqual({p["aim"] for p in ps},set(research.AIMS))
            self.assertTrue(all(clue["basis"] in {"context","reported"} for p in ps for clue in p["clues"]))
        for k,aim in [("H122244","solitude"),("Saudzqv","avoidPerson"),("S9y2das","recovery"),
                      ("Saxm5jc","discreetExchange"),("Saecete","obligation"),("Saecete2","honesty")]:
            self.assertEqual(data[k]["run"]["forward"]["analysis"]["evidence"]["contributing"],[aim])
        self.assertEqual(data["H122244"]["run"]["contextOnly"],"open")
        self.assertEqual(data["H124166"]["run"]["ifAvailable"],"rival")
        self.assertEqual(data["Saed9lq"]["run"]["ifAvailable"],"open")
        self.assertEqual(data["Saav0l0"]["run"]["forward"]["analysis"]["evidence"]["state"],"conflict")

    def test_consequence_study(self):
        rows = research.load(research.CHAINS/"results.json")
        counts = research.load(research.CHAINS/"counts.json")
        effects = research.load(research.EFFECTS/"results.json")
        priorities = research.load(research.PRIORITY/"results.json")
        self.assertEqual(set(rows),{k for k,r in effects.items() if r["criteria"]})
        self.assertEqual((len(rows),sum(bool(v) for v in rows.values()),sum(map(len,rows.values()))),(11,8,10))
        self.assertEqual(counts["via"],{"recorded":2,"rival":4,"neither":4})
        self.assertEqual(counts["grade"],{"open":10})
        self.assertEqual(counts["combinations"],752)
        self.assertEqual(sum(counts["reuse"].values()),21)
        for k,tests in rows.items():
            prefix = "case-transfer-" if priorities[k]["cohort"]=="earlier" else "case-priority-"
            name = prefix+k+".html"
            self.assertIn(name+"#consequences",self.pages["run-consequences.html"].links)
            html = (SITE/name).read_text()
            body = html.split('id="consequences">')[1].split("</section>")[0]
            for text in ('href="#case"',"A = ","B = "):
                self.assertIn(text,body,k)
            self.assertIn("chains.py --case "+k,html)
            if not tests:
                self.assertIn("no immediate effect fixed",body)
                continue
            for text in ("def derive","def propagate","def sufficientSets",research.e(json.dumps(tests,indent=2))):
                self.assertIn(text,body,k)
            for t in tests:
                self.assertIn(research.e(t["criterion"]),body,k)
                self.assertNotIn("observed",json.dumps(t["trial"]["input"]))
                self.assertEqual(t["trial"]["observed"],effects[k]["trial"]["observed"])
                f = t["run"]["forward"]
                self.assertEqual(f["full"]["robust"],[])
                self.assertEqual(f["direct"]["robust"],effects[k]["run"]["forward"]["report"]["robust"])
                self.assertEqual(len(f["broken"]),len(f["steps"]))
                for step in f["steps"]:
                    self.assertIn(research.e(research.CONDITIONS[step["requires"]]),body,k)
        study = rows["Sagdkvu"][0]["run"]["forward"]
        self.assertEqual(study["direct"]["robust"],["A"])
        self.assertEqual(study["routeOnly"]["robust"],[])
        self.assertTrue(all(not s["robust"] for _,s in study["broken"]))
        self.assertEqual(len(dict(study["via"])["A"][0]),3)
        self.assertEqual(dict(study["via"])["B"],[])
        self.assertEqual(rows["Saiy2tk"],[])

    def test_effectiveness_study(self):
        rows = research.load(research.EFFECTS/"results.json")
        counts = research.load(research.EFFECTS/"counts.json")
        priorities = research.load(research.PRIORITY/"results.json")
        self.assertEqual(set(rows),set(priorities))
        self.assertEqual(len(rows),67)
        self.assertEqual((counts["stable"],counts["opens"],counts["reversed"],counts["noGoals"]),(7,22,2,5))
        self.assertEqual(sum(len(r["run"]["forward"]["changes"]) for r in rows.values()),130)
        reviewed = set()
        for k,r in rows.items():
            p = priorities[k]
            f = r["run"]["forward"]
            name = ("case-transfer-" if p["cohort"]=="earlier" else "case-priority-")+k+".html"
            self.assertIn(name+"#effectiveness",self.pages["run-effectiveness.html"].links)
            html = (SITE/name).read_text()
            body = html.split('id="effectiveness">')[1].split("</section>")[0]
            for value in ('href="#case"',"A = ","B = ","def compareEffects","def sufficient",
                          research.e(json.dumps(r,indent=2)),research.effect_change(f)):
                self.assertIn(value,body,k)
            self.assertIn("effectiveness/replay.py --case "+k,html)
            self.assertEqual(f["reference"]["result"],p["run"]["forward"]["source"])
            self.assertEqual(r["trial"]["observed"],p["input"]["observed"])
            self.assertNotIn("observed",json.dumps(r["trial"]["input"]))
            if "report" in f:
                reviewed.add(k)
                self.assertEqual(f["actorOnly"]["robust"],[])
                self.assertIn("What else would have to be true?",body)
                for c in r["criteria"].values():
                    self.assertIn(research.e(c["criterion"]),body)
                    self.assertIn(research.e(c["basis"]),body)
        self.assertEqual(reviewed,{k for k,r in priorities.items() if r["run"]["forward"]["unranked"]["state"]=="conflict"})
        reports = {k:rows[k]["run"]["forward"]["report"] for k in reviewed}
        self.assertEqual((len(reports),sum(len(t["worlds"]) for t in reports.values())),(11,64))
        self.assertEqual({k for k,r in reports.items() if r["robust"]},{"Sagdkvu"})
        self.assertEqual({k for k,r in reports.items() if not any(v for _,v in r["missing"])},
                         {"Saiy2tk","Saw5k19","Sb95acf"})
        self.assertEqual(dict(reports["Sa7kj8e"]["missing"])["B"],[[[{"key":"A","goal":"security"},False]]])
        self.assertEqual(len(reports["Sa7kj8e"]["worlds"]),8)
        self.assertEqual(rows["Sa7kj8e"]["run"]["grade"],"open")
        self.assertEqual(rows["Sagdkvu"]["run"]["grade"],"match")

    def test_priority_study(self):
        data = research.load(research.PRIORITY/"results.json")
        cases = {r[0]:r for r in research.pdata("priority-transfer","cases.psv")[1:]}
        rejected = research.pdata("priority-transfer","review.psv")[1:]
        sample = research.pdata("priority-transfer","sample.psv")[1:]
        study = (SITE/"run-priority.html").read_text()
        self.assertEqual((len(data),len(cases),len(rejected)),(67,10,24))
        self.assertEqual({r[0] for r in sample},set(cases)|{r[0] for r in rejected})
        for k,_,reason in rejected:
            self.assertIn(research.transfer_source(k),study)
            self.assertIn(research.e(reason),study)
        for k,row in data.items():
            name = ("case-priority-" if k in cases else "case-transfer-")+k+".html"
            self.assertIn(name+"#priority",self.pages["run-priority.html"].links)
            self.assertIn(name,self.pages["cases.html"].links)
            html = (SITE/name).read_text()
            body = html.split('id="priority">')[1].split("</section>")[0]
            for text in ('href="#case"',"A = ","B = ","def resolve","def witnesses",
                         research.PRIORITY_GRADE[row["run"]["grade"]]):
                self.assertIn(text,body,k)
            self.assertIn(research.e(json.dumps(row,indent=2)),html)
            self.assertIn("priority.py --case "+k,html)
            self.assertNotIn("observed",row["input"]["problem"])
            if k in cases:
                header = html.split('id="case">')[1].split("</header>")[0]
                for text in ("Problem statement","Recorded decision",research.transfer_source(k),*cases[k][2:6]):
                    self.assertIn(research.e(text),header,k)
                self.assertNotIn("<details",header)
                self.assertEqual(row["input"]["observed"],row["comparison"]["trial"]["observed"])
        f = {k:r["run"]["forward"] for k,r in data.items()}
        self.assertEqual(sum(r["unranked"]["state"]=="conflict" for r in f.values()),11)
        self.assertEqual(sum(r["source"]["state"]=="conflict" for r in f.values()),9)
        self.assertEqual({k for k,r in f.items() if r["edges"]},{"Sa7kj8e","Sagdkvu"})
        for k in ("Sa7kj8e","Sagdkvu"):
            self.assertEqual(f[k]["source"]["kept"],[data[k]["input"]["observed"]])
            self.assertEqual(f[k]["remove"][0][1]["state"],"conflict")
            self.assertNotIn(data[k]["input"]["observed"],f[k]["reverse"]["kept"])
        self.assertEqual(data["Sa7kj8e"]["shared"]["run"]["grade"],"rival")
        self.assertEqual(data["Sagdkvu"]["shared"]["run"]["forward"]["edges"],[])
        self.assertEqual(f["Saw5k19"]["source"]["state"],"conflict")
        self.assertEqual(f["Saiy2tk"]["source"]["state"],"conflict")
        self.assertEqual(f["Saiy2tk"]["statedFirst"]["kept"],["B"])
        self.assertEqual(f["Saiy2tk"]["routineFirst"]["state"],"conflict")
        self.assertEqual({k:list(map(len,sets)) for k,sets in f["Saiy2tk"]["extra"]},{"A":[2],"B":[1,1]})

    def test_transfer_study(self):
        folder = research.TRANSFER
        data = research.load(folder/"results.json")
        counts = research.load(folder/"counts.json")
        cases = {r[0]:r for r in research.pdata("standards-transfer","cases.psv")[1:]}
        records = research.pdata("standards-transfer","sample.psv")[1:]+research.pdata("standards-transfer","extra.psv")[1:]
        excluded = research.pdata("standards-transfer","review.psv")[1:]
        self.assertEqual((len(records),len(data),len(excluded)),(99,57,42))
        self.assertEqual({r[0] for r in records},set(data)|{r[0] for r in excluded})
        self.assertEqual(counts["all"]["grade"],dict(alignedOnly=9,rivalOnly=4,bothSides=1,noAnchor=43))
        self.assertEqual(counts["all"]["base"],dict(single=26,contrary=3,open=28))
        self.assertEqual(counts["H"]["explicit"]["n"],1)
        self.assertEqual(counts["S"]["explicit"]["n"],26)
        study = (SITE/"run-transfer.html").read_text()
        self.assertIn("Which principles had evidence in each source?",study)
        for k,v in data.items():
            if v["result"]["forward"]["tests"]:
                self.assertIn("case-transfer-"+k+".html#standards",self.pages["run-transfer.html"].links)
        for k,status,reason in excluded:
            self.assertIn(research.e(reason),study)
            self.assertIn(research.transfer_source(k),study)
        for k,r in data.items():
            name = "case-transfer-"+k+".html"
            self.assertIn(name,self.pages["cases.html"].links)
            self.assertIn(name,self.pages["run-transfer.html"].links)
            html = (SITE/name).read_text()
            header = html.split('id="case">')[1].split("</header>")[0]
            self.assertNotIn("<details",header)
            for value in ["Problem statement","Recorded decision",research.transfer_source(k),*cases[k][2:6]]:
                self.assertIn(research.e(value),header,k)
            if cases[k][6]!="-":
                self.assertIn(research.e(cases[k][6]),header)
            for anchor in ("factors","goals","standards","challenge","replay"):
                body = html.split(f'id="{anchor}">')[1].split("</section>")[0]
                for value in ('href="#case"','A = ','B = '):
                    self.assertIn(value,body,k)
            self.assertIn(research.e(json.dumps(r,indent=2)),html)
            self.assertIn("--case "+k,html)
            self.assertEqual(r["base"]["observed"],r["trial"]["observed"])
            self.assertEqual(set(r["trial"]["problem"]),{"plans","evidence"})
            self.assertNotIn("observed",r["base"]["factors"])
            self.assertEqual(r["result"]["forward"]["directions"],list(dict.fromkeys(
                t["kept"][0] for t in r["result"]["forward"]["tests"]
                if t["status"]=="conditional" and len(t["kept"])==1)))
        conflict = data["Saiy2tk"]["result"]["forward"]
        self.assertEqual((conflict["first"],conflict["reverse"]),(["A"],["B"]))
        self.assertEqual(dict(conflict["without"]),dict(routine=["B"],sharedBurden=["A"],othersDecline=["A"]))
        self.assertEqual(data["H81255"]["result"]["grade"],"rivalOnly")
        self.assertEqual(data["Sahq2ns"]["result"]["grade"],"noAnchor")
        self.assertEqual(data["Sb4ut3x"]["result"]["grade"],"alignedOnly")
        self.assertTrue(all(not kept for signal,kept in data["Sb4ut3x"]["result"]["forward"]["without"]))

    def test_five_principles(self):
        folder = research.STUDIES/"persuasion-principles"
        cases = research.load(folder/"results.json")
        base = research.load(research.STUDIES/"persuasion-reconstruction/results.json")
        totals = research.load(folder/"counts.json")
        self.assertEqual(cases.keys(),base.keys())
        self.assertEqual(totals["all"]["full"],dict(alignedOnly=86,bothSides=46,rivalOnly=37,noAnchor=116))
        self.assertEqual(totals["gaps"]["full"],dict(alignedOnly=2,bothSides=2,noAnchor=12))
        self.assertEqual(len(totals["all"]["first"]),7)
        self.assertEqual(len(totals["all"]["rival"]),4)
        self.assertEqual({name for name,page in self.pages.items()
                          if name.startswith("case-pfg-") and "standards" in page.ids},
                         {f"case-pfg-{k}.html" for k in cases})
        for k,case in cases.items():
            name = f"case-pfg-{k}.html"
            self.assertIn(name+"#standards",self.pages["run-standards.html"].links)
            html = (SITE/name).read_text()
            self.assertLess(html.index('id="problem"'),html.index('id="standards"'))
            run = html.split('id="standards">')[1].split("</section>")[0]
            full = case["full"]
            self.assertEqual(full["baseline"],base[k]["full"]["directions"])
            self.assertEqual(set(full["combined"]),set(full["baseline"]) | set(full["additional"]))
            self.assertEqual(set(full["additional"]),{r["kept"][0] for r in full["tests"]
                             if r["status"]=="conditional" and len(r["kept"])==1})
            for text in ('href="#case"',"G = give","K = keep","run-standards.html#lean","--case "+k,
                         research.e(json.dumps(case["request"],indent=2)),research.e(json.dumps(full,indent=2))):
                self.assertIn(text,run,k)
            for x in case["observations"]:
                self.assertIn(research.e(x["detail"]),run,k)
        for k in ("6504","15205"):
            self.assertEqual(cases[k]["full"]["recorded"],"bothSides")
        for s in ("advice","adviceAsked"):
            self.assertEqual(dict(cases["2894"]["full"]["without"])[s],[])
            self.assertEqual(dict(cases["4794"]["full"]["without"])[s],["G"])
        for k in ("13863","14851","3794","16850"):
            self.assertEqual(cases[k]["full"]["combined"],[])
        for k in ("15413","8344"):
            self.assertEqual([r["kept"] for r in cases[k]["full"]["tests"]
                              if r["status"]=="sensitivity"],[["K"]])
            self.assertEqual(cases[k]["full"]["additional"],[])

    def test_donation_reconstructions(self):
        folder = research.STUDIES/"persuasion-reconstruction"
        cases = research.load(folder/"results.json")
        counts = research.load(folder/"counts.json")
        self.assertEqual(len(cases),285)
        self.assertEqual(counts["reserveOpen"]["full"],
                         dict(alignedOnly=5, bothSides=2, rivalOnly=2, noAnchor=16))
        self.assertEqual(counts["all"]["different"],36)
        self.assertEqual({name for name, page in self.pages.items()
                          if name.startswith("case-pfg-") and "reconstruction" in page.ids},
                         {f"case-pfg-{k}.html" for k in cases})
        for k,c in cases.items():
            name = f"case-pfg-{k}.html"
            self.assertIn(name+"#reconstruction",self.pages["run-abduction.html"].links)
            html = (SITE/name).read_text()
            self.assertLess(html.index('id="problem"'),html.index('id="reconstruction"'))
            run = html.split('id="reconstruction">')[1].split("</section>")[0]
            req = c["request"]
            self.assertEqual(set(req["situation"]),{"facts","menu"})
            self.assertEqual("Different records" in run, bool(req["position"] and req["position"]!=req["recorded"]))
            for text in ('href="#case"',"G = give","K = keep","Earlier clues only","Include disclosure reasons",
                         "run-abduction.html#lean", "--case "+k, research.e(json.dumps(req,indent=2)),
                         research.e(json.dumps(c["full"],indent=2))):
                self.assertIn(text,run,k)
            for x in c["items"]+c["context"]:
                self.assertIn(research.e(x["detail"]),run,k)
        reviews = research.pdata("persuasion-reconstruction","gaps.psv")[1:]
        self.assertEqual(len(reviews),16)
        for root,turn,factor,detail in reviews:
            html = (SITE/f"case-pfg-{root}.html").read_text()
            self.assertIn(research.e(detail),html)
            self.assertIn(research.e(research.FOLLOW_UP[factor]),html)
            self.assertEqual(cases[root]["full"]["recorded"],"noAnchor")
        self.assertEqual(cases["6730"]["full"]["position"],"alignedOnly")
        self.assertEqual(cases["6730"]["full"]["recorded"],"rivalOnly")
        self.assertEqual(cases["18372"]["full"]["recorded"],"bothSides")
        self.assertEqual(cases["14810"]["old"],"open")
        self.assertEqual(cases["14810"]["full"]["recorded"],"alignedOnly")
        self.assertEqual(cases["5947"]["full"]["chains"][0]["anchors"],["need","pooling"])

    def test_donation_walkthrough(self):
        import pfg_trace as trace
        sources = trace.conversations()
        self.assertIn("15830", sources)
        self.assertEqual({name for name, doc in self.pages.items() if "derivation" in doc.ids},
                         {f"case-pfg-{k}.html" for k in sources})
        html = (SITE / "case-pfg-15830.html").read_text()
        stages = ["conversation", "representation", "derivation", "comparison", "verification", "rerun"]
        offsets = [html.index(f'<section id="{key}">') for key in stages]
        self.assertEqual(offsets, sorted(offsets))
        self.assertLess(offsets[-1], html.index('id="standards"'))
        source, representation, rules, check, feedback, commands = [
            html[pos:].split("</section>",1)[0] for pos in offsets]
        self.assertNotIn("<details", source)
        turns = sources["15830"]
        self.assertEqual([r["turn"] for r in turns], list(map(str, range(15830,15852))))
        self.assertIn("Original conversation" if "text" in turns[0] else "Conversation in paraphrase", source)
        for r in turns:
            t = r["turn"]
            row = source.split(f'id="turn-{t}">')[1].split("</li>",1)[0]
            self.assertIn("<strong>" + {"R":"Recipient","P":"Fundraiser"}[r["speaker"]] + "</strong>", row)
            self.assertTrue("<p>"+research.e(r.get("text",r["paraphrase"]))+"</p>" in row, t)
            if r["codingNote"]:
                self.assertIn(f'href="#input-{t}"',row)
                self.assertIn(f'href="#turn-{t}"',representation)
                self.assertIn(research.e(r["codingNote"]),representation)
        self.assertLess(source.index('id="turn-15850"'),source.index('class="pfg-cut"'))
        self.assertLess(source.index('class="pfg-cut"'),source.index('id="turn-15851"'))
        raw = [json.loads(unescape(block)) for block in re.findall(
            r"<pre><code>(.*?)</code></pre>",representation,re.S)]
        self.assertEqual(len(raw),3)
        original, early, full = raw
        self.assertEqual(original["cues"],["recipientNeed"])
        self.assertEqual(early["situation"]["facts"],["need","verifyFirst"])
        self.assertEqual(early["evidence"]["signals"],[])
        self.assertEqual(dict(early,evidence=dict(early["evidence"],signals=["unverified"])),full)
        for data in raw:
            self.assertFalse(set(data) & {"observed","recorded","amount","position","chains","directions"})
        for term in ("suggests","serves","predict","Abduction.generate","Standards.supplement",
                     "Standards.tests","chooseByRequirement","Abduction.directions","combined"):
            self.assertIn(term,rules)
        self.assertIn("Opposite choice",check)
        self.assertIn("Both actions survive",check)
        self.assertIn('id="early-check"', rules)
        self.assertIn("No row uses the reply", rules)
        self.assertIn('href="#turn-15849"', feedback)
        self.assertIn("case-pfg-13782.html", feedback)
        self.assertIn("19 gave and 13 kept", feedback)
        self.assertIn("Before the reply, remove verifyFirst", commands)
        self.assertLess(commands.index("--forward"),commands.index("--score"))
        self.assertIn("CaseTrace.lean --forward",commands)
        self.assertIn("DonationTrace.lean --forward",commands)
        self.assertIn("DonationTrace.lean --score",commands)

    def test_donation_reader_without_archive(self):
        import pfg_trace as trace
        import pfg_reader as reader
        with patch.object(trace, "ARCHIVE", research.HERE/"no-such-archive.zip"), patch.dict(trace.os.environ, clear=True):
            turns = trace.conversations()["15830"]
        self.assertTrue(all("text" not in r for r in turns))
        case = next(c for c in research.final_cases(research.STUDIES/"persuasion-final")[0] if c["root"]=="15830")
        rec = research.load(research.STUDIES/"persuasion-reconstruction/results.json")["15830"]
        header = reader.source(case,turns,"K",rec,"Development","cases.html")
        self.assertIn("Conversation in paraphrase",header)
        self.assertNotIn("Original conversation",header)
        self.assertIn(research.e(turns[-1]["paraphrase"]),header)
        with self.assertRaisesRegex(ValueError,"speaker"):
            trace.validate_turns([*turns[:-1],dict(turns[-1],speaker="P")],case,rec)

    def test_answer_free_reconstruction_matches_both_studies(self):
        import pfg_trace as trace
        cases = research.load(research.STUDIES/"persuasion-reconstruction/results.json")
        standards = research.load(research.STUDIES/"persuasion-principles/results.json")
        rows = {}
        for k,rec in cases.items():
            rec["standards"] = standards[k]
            for phase in ("early","full"):
                rows[k,phase] = trace.inputs(rec,phase=="early")
        for (k,phase),result in zip(rows,trace.lean(rows.values()),strict=True):
            prior = cases[k]["before" if phase=="early" else "full"]
            self.assertEqual(result["chains"],prior["chains"],k)
            self.assertEqual(result["baseline"],prior["directions"],k)
            for field in ("baseline","signals","tests","additional","combined"):
                self.assertEqual(result[field],standards[k][phase][field],(k,phase,field))
            self.assertFalse({"recorded","position"} & set(result))
        data = rows["15830","full"]
        changes = dict(trace.removals(data))
        outputs = dict(zip(changes,trace.lean(changes.values()),strict=True))
        self.assertEqual(outputs["need"]["combined"],["K"])
        self.assertEqual(outputs["verifyFirst"]["combined"],["G"])
        self.assertEqual(outputs["unverified"]["additional"],[])
        self.assertEqual(outputs["unverified"]["combined"],["K","G"])
        self.assertEqual(outputs["need + verifyFirst"]["combined"],[])
        earlier = dict(trace.removals(rows["15830","early"]))
        self.assertTrue(all(x["evidence"]["signals"] == [] for x in earlier.values()))
        before = dict(zip(earlier, trace.lean(earlier.values()), strict=True))
        self.assertEqual({k: r["combined"] for k, r in before.items()},
                         {"need": ["K"], "verifyFirst": ["G"], "need + verifyFirst": []})
        scores = trace.lean([dict(result=dict(keys=["G","K"],combined=out),position="K",recorded=a)
                             for out in (["K"],["K","G"]) for a in ("K","G")],"--score")
        self.assertEqual([r["recorded"] for r in scores],["alignedOnly","rivalOnly","bothSides","bothSides"])
        self.assertEqual([r["position"] for r in scores],["alignedOnly","alignedOnly","bothSides","bothSides"])
        for invalid in (dict(data,recorded="K"), dict(data,evidence=dict(data["evidence"],position="K"))):
            with self.assertRaises(subprocess.CalledProcessError) as caught:
                trace.lean([invalid])
            self.assertIn("expected only",caught.exception.stderr)

    def test_problem_statements_and_run_context(self):
        problems = case_runs.records(research.HERE / "problems.psv")
        index = (SITE / "cases.html").read_text()
        for case in case_runs.cases(include_new=True):
            ident = case["request"]["factors"]["source"]
            question, situation, decision, after, discussion = case["problem"] or problems[ident]
            html = (SITE / f"case-{ident}.html").read_text()
            header = html.split('id="case">', 1)[1].split("</header>", 1)[0]
            self.assertNotIn("<details", header)
            self.assertIn("<h2>Problem statement</h2>", header)
            self.assertTrue(situation.strip() and decision.strip(), ident)
            for value in (ident, question, situation, decision):
                self.assertIn(research.e(value), header, ident)
                self.assertIn(research.e(value), index, ident)
            self.assertEqual(bool(discussion), case["group"] == "original" and len(ident) != 5)
            if discussion:
                self.assertIn(discussion, header)
                self.assertIn("Editor’s recommendation", header)
                self.assertIn("Discussion outcome", header)
            if after:
                self.assertIn(f"<dd>{research.e(after)}</dd>", header)
            for name in ("reconstruction", "motives", "gaps", "interaction"):
                run = html.split(f'<section id="{name}">', 1)[1].split("</section>", 1)[0]
                self.assertIn('href="#case"', run)
                for key, action in case["labels"].items():
                    self.assertIn(f"{key} = {research.e(action)}", run)
            for text in (case["audit"], case["clue"]):
                self.assertIn(research.e(text), html)

    def test_case_outputs(self):
        cases = list(case_runs.cases(include_new=True))
        questions = case_runs.records(research.HERE / "problems.psv")
        outputs = case_runs.run(c["request"] for c in cases)
        for case, out in zip(cases, outputs, strict=True):
            ident = out["source"]
            html = (SITE / f"case-{ident}.html").read_text()
            self.assertIn(f'<h1>{research.e((case["problem"] or questions[ident])[0])}</h1>', html)
            anchors = ["case", "problem", "inputs", "runs", "reconstruction", "motives", "gaps", "interaction", "replay"]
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
        rows = [c["request"] for c in case_runs.cases(include_new=True)]
        outputs = case_runs.run(rows + [dict(x, observed="B") for x in rows])
        for a,b in zip(outputs[:len(rows)],outputs[len(rows):],strict=True):
            for key in ("suggests","serves","candidates","motives","interaction"):
                self.assertEqual(a[key],b[key])
            if a["source"] == "78836":
                def presence_score(row):
                    return next(t for t in row["interactionScores"]["actualAccess"] if t["priority"] == "presence")
                self.assertEqual(presence_score(a)["fit"], "single")
                self.assertEqual(presence_score(b)["fit"], "contrary")
                self.assertTrue(presence_score(a)["distinguishes"])
            for key in ("pair","full"):
                self.assertEqual([x["prediction"] for x in a[key]["readings"]],
                                 [x["prediction"] for x in b[key]["readings"]])
            for x,y in zip(a["gaps"],b["gaps"],strict=True):
                self.assertEqual(x["before"],y["before"])
                for t,u in zip(x["tests"],y["tests"],strict=True):
                    for key in ("criterion","favor","avoid","challenges"):
                        self.assertEqual(t[key],u[key])
        self.assertNotEqual(outputs[0]["pair"],outputs[len(rows)]["pair"])

    def test_interaction_replay_and_order(self):
        saved = research.json_rows("interaction")
        self.assertEqual(len(saved), 29)
        cases = [c for c in case_runs.cases(include_new=True) if c["social"]]
        def swap(xs):
            return [xs[1], xs[0], *xs[2:]]
        requests = []
        for c in cases:
            f = c["request"]["factors"]
            scenario = f["interaction"]
            swapped = dict(f, options=swap(f["options"]),
                           interaction=dict(scenario, plans=swap(scenario["plans"])))
            requests.append(case_runs.translated_request(swapped,"A"))
        def normalized(t):
            return {**t, "features":sorted(t["features"]), "before":sorted(t["before"]),
                    **{k:{**t[k], "alwaysAvailable":sorted(t[k]["alwaysAvailable"]),
                          "feasible":sorted(t[k]["feasible"]),
                          "results":[dict(r, possible=sorted(r["possible"]), guaranteed=sorted(r["guaranteed"]))
                                     for r in t[k]["results"]]} for k in ["after","ifAvailable"]}}
        for case,out in zip(cases,case_runs.run(requests), strict=True):
            ident = out["source"]
            expected = saved.pop(ident)
            self.assertEqual(normalized(out["interaction"]), normalized(expected["trace"]), ident)
            self.assertEqual(out["interactionScores"], expected["scores"], ident)
            html = (SITE/f"case-{ident}.html").read_text().split('id="interaction">')[1].split("</section>")[0]
            for value in case["social"].values():
                self.assertIn(research.e(value), html)
            self.assertIn(f"case-{ident}.html#interaction",self.pages["run-interaction.html"].links)
            for row in out["interactionScores"]["actualAccess"]:
                if not out["interaction"]["after"]["alwaysChoice"]:
                    self.assertFalse(row["distinguishes"])
        self.assertFalse(saved)

    def test_comparison_with_equal_opportunities(self):
        factors = next(c["request"]["factors"] for c in case_runs.cases()
                       if c["request"]["factors"]["source"] == "78836")
        data = factors["interaction"]
        a, b, c = data["plans"]
        def with_rival(rival):
            return case_runs.translated_request(dict(factors,interaction=dict(data, plans=[a,b,rival])), "A")
        with self.assertRaises(ValueError):
            with_rival(dict(c, preferred=True))
        with self.assertRaises(ValueError):
            case_runs.translated_request(dict(factors, interaction=dict(data, priority="presence")), "A")
        # A rival given the same opportunities must be retained even if its label differs.
        equal, missing = case_runs.run([with_rival(dict(a,key=c["key"])),
                                        with_rival(dict(c,available=True,channel=None))])
        for case in (equal, missing):
            result = next(r for r in case["interaction"]["after"]["results"] if r["priority"] == "presence")
            self.assertEqual(result["possible"], ["A","C"])
        self.assertEqual(equal["interaction"]["after"]["results"][1]["guaranteed"],["A","C"])
        self.assertEqual(missing["interaction"]["after"]["results"][1]["guaranteed"],["A"])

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
