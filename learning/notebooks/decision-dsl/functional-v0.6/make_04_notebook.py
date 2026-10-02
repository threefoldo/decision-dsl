"""Build 04_progress.ipynb: where functional-v0.6 stands after notebooks 01-03, before more samples (2026-10-02).
Notebooks 01-03 are left as they were. No outcome is read.

    python3 discover.py programs && python3 make_04_notebook.py && \
        jupyter nbconvert --to notebook --execute --inplace 04_progress.ipynb
"""
from pathlib import Path

import nbformat as nbf

HERE = Path(__file__).resolve().parent


def program(set_name, cid):
    return (HERE / 'data' / set_name / 'programs' / f'{cid}.dsl').read_text().strip()


def build():
    M, C = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
    cells = [
        M('# functional-v0.6 · 04 · progress so far, before more samples\n\n'
          '**2026-10-02 · design [functional-v0.6/DESIGN.md](../../../../design/functional-v0.6/DESIGN.md) §13–§15 · '
          'runs `data/discovery-run*` · no outcome is read**\n\n'
          'One place for what notebooks 01–03 each show in part: what has been extracted, what the library and '
          'runtime hold, what the five discovery runs accepted and why each acceptance was undone, which decisions '
          'still fail, and what comes next.'),
        C('from pathlib import Path\nimport sys, json, re, glob, subprocess\nfrom collections import Counter\n'
          "HERE = next(p for p in (Path.cwd(), *Path.cwd().parents, Path.cwd() / 'learning/notebooks/decision-dsl/functional-v0.6')\n"
          "            if (p / 'view.py').is_file() and p.name == 'functional-v0.6')\n"
          'sys.path.insert(0, str(HERE))\nfrom view import *\n'
          "D = HERE / 'data'\n"
          "final = json.loads((D / 'discovery-run-3' / 'final.json').read_text())"),

        M('## 1. What has been extracted\n\n40 decisions, each taken through three agents (evidence → functions → '
          'observations), with the manager\'s choices logged. The discovery set\'s first two steps were done in v0.5 '
          'and reused.'),
        C("K = ['events', 'states', 'beliefs', 'preferences', 'habits', 'biases', 'goals', 'relations', 'actions']\n"
          "load = lambda d: [json.loads(l) for f in sorted(glob.glob(str(d) + '/*.jsonl')) for l in open(f)]\n"
          "rows = []\n"
          "for s, dirs in SETDIRS.items():\n"
          "    O = load(dirs['case'])\n"
          "    obs = Counter(); st = Counter()\n"
          "    for r in O:\n"
          "        for k in K: obs[k] += len(r.get(k) or [])\n"
          "        for k, v in (r.get('statements') or {}).items(): st[k] += len(v)\n"
          "    rows.append([s, len(O), sum(len(r['evidence']) for r in load(dirs['evidence'])), sum(len(r['functions']) for r in load(dirs['functions'])),\n"
          "                 ', '.join(f'{k} {obs[k]}' for k in K), ', '.join(f'{k} {v}' for k, v in st.items())])\n"
          "table(['set', 'decisions', 'evidence items', 'functions', 'observations by kind', 'statements by kind'], rows)\n"
          "md(f\"Manager decisions logged: {sum(1 for _ in open(HERE / 'decisions.jsonl'))} in v0.6 (plus {sum(1 for _ in open(HERE.parent / 'functional-v0.5' / 'decisions.jsonl'))} in v0.5 for the discovery set's first steps).\")"),
        M('No extraction agent has recorded a **bias** yet, and goals and relations are rare. Events dominate. '
          'Statements hold what the person said they chose, why, and what they thought of the charity; rules never '
          'read them, but they decide which chains agree.'),

        M('## 2. What the library and runtime hold'),
        C("lib = RUNTIME / 'library'\n"
          "rows = []\n"
          "for f in sorted(lib.glob('*.dsl')):\n"
          "    t = f.read_text()\n"
          "    n = lambda w: len(re.findall(r'\\(' + w + r' [\\w-]+', t))\n"
          "    rows.append([f.stem, n('rule'), n('define-concept'), n('predicate'), n('option'), len(re.findall(r'\\(fact ', t))])\n"
          "table(['layer', 'rules', 'concepts', 'predicates', 'options', 'domain facts'], rows)\n"
          "out = subprocess.run([sys.executable, str(RUNTIME / 'tests' / 'run_tests.py')], capture_output=True, text=True).stdout\n"
          "md('Runtime conformance tests: ' + out.strip().splitlines()[-1])"),
        M('The 45 rules are v0.5\'s, carried over. The discovered layer is **empty**: each rule discovery accepted '
          'was later removed (§3).'),

        M('## 3. Five discovery runs, from the same starting library\n\nEach row is a run of `discover.py` after one '
          'change. "Held-out" is the 20 decisions discovery never saw: of the chains the accepted rule takes part in, '
          'how many reach the choice the person stated, and how many reach a different one.'),
        C("runs = [('01', 'discovery-run', 'first run: rule extension, then concepts', 'removed: its chain in 4814 rests on an offer made after the person had chosen'),\n"
          "        ('01', 'discovery-run-concepts', 'concepts only', 'not kept: both held-out chains contradict'),\n"
          "        ('02', 'discovery-run-2', '+ repairs must be clean, 14/6 validate split, 8 vocabulary merges', 'removed: swaps \"requires a property\" for \"moved by a need\"'),\n"
          "        ('03', 'discovery-run-3-types-only', '+ argument types', 'not kept: the swap orphans the rule\\'s exception'),\n"
          "        ('03', 'discovery-run-3', '+ a swap must keep the rule\\'s exceptions', '—')]\n"
          "rows = []\n"
          "for nb, d, change, fate in runs:\n"
          "    r = json.loads((D / d / 'report.json').read_text())\n"
          "    a = r['accepted'][0] if r['accepted'] else None\n"
          "    h = a.get('heldout', {}) if a else {}\n"
          "    rows.append([nb, d, change, a['name'] if a else 'nothing accepted', f\"{h.get('consistent')} / {h.get('contradicts')}\" if a else '—', fate])\n"
          "table(['notebook', 'run', 'what changed', 'accepted', 'held-out chains: agree / contradict', 'what happened to it'], rows)"),
        M('**Reading the table.** Four runs accepted a rule, and the held-out decisions rejected all four: 4/2, 0/2, '
          '0/10, 0/10. Each fix to the engine was made so that the engine itself would reject what the held-out set had '
          'rejected. The last run accepts nothing. On 20 decisions that is the correct result, because the one '
          'decision it had to work on (8302, §5) has no repair that generalises.'),

        M('## 4. Decisions still failing\n\n"Explained" = some chain reaches the stated choice. "Clean" = such a chain '
          'uses nothing said after the choice and does not rest on the choice\'s own words.'),
        C("rows = []\n"
          "for s in ('discovery', 'heldout'):\n"
          "    st = {c: x for c, x in final[s].items() if x.get('stated')}\n"
          "    rows.append([s, len(final[s]), len(st), sum(x['explained'] for x in st.values()), sum(x['explained_clean'] for x in st.values()),\n"
          "                 ', '.join(c for c, x in st.items() if not x['explained']) or '—',\n"
          "                 ', '.join(c for c, x in st.items() if x['explained'] and not x['explained_clean']) or '—'])\n"
          "table(['set', 'decisions', 'with a stated choice', 'explained', 'by a clean chain', 'not explained', 'explained, not clean'], rows)\n"
          "rows = []\n"
          "for s in ('discovery', 'heldout'):\n"
          "    for c, x in final[s].items():\n"
          "        if x.get('stated') and not x['explained_clean']:\n"
          "            rows.append([s, c, ', '.join(x['stated']), '; '.join(sorted({f'{o} ({v})' for o, v, _ in x['fires']}))])\n"
          "table(['set', 'decision', 'stated choice', 'what the chains reach'], rows)"),
        M('Five decisions with a stated choice are not explained cleanly. Three of them (4814, 10055, 10225) are '
          'reached only by "give nothing", from rules that rule gifts out. Discovery works only on failures in its '
          'propose fold, and of these only **8302** fell there.'),

        M('## 5. The one failure discovery had: 8302\n\n### 5.1 What was said'),
        C("conversation('8302')"),
        M('### 5.2 The program and its chains'),
        C(f'%%dsl r8302\n{program("discovery", "8302")}'),
        C("chains(r8302)"),
        M('**Reading 8302.** The person first refused at **turn 6** ("No. Not at this time."), before saying anything '
          'about themselves. Everything that could explain the refusal came later: "The struggle is real" (turn 8), '
          '"I also donate from time to time. Just not doing it right now." (turn 10). So the two chains that reach '
          '"give nothing" both rest on what was said after the choice, and no chain can be clean. No rule or concept '
          'can repair that, which is why run 3b correctly accepts nothing.\n\n'
          'One question this raises for the definition of "clean": when a person refuses first and gives the reason '
          'right after, as here, the later words may still be the reason they refused, not something that came after it.'),

        M('## 6. What the progress shows, and the next step\n\n'
          '| finding | evidence | next |\n|---|---|---|\n'
          '| the pipeline and engine work end to end | §1–§3: 40 decisions extracted, programs run, failures found, candidates scored and checked | — |\n'
          '| the engine now rejects what the held-out set rejected | §3: four accepted rules, all undone; run 3b accepts nothing | — |\n'
          '| too few failures to learn from | §4: one failure in the propose fold; the 6-decision validate fold never caught a bad rule | **more samples**: the 20 held-out decisions join discovery (40, split propose/validate), and a fresh 20 are drawn as the new held-out set |\n'
          '| "clean" may be too strict when the reason follows the refusal | §5: 8302 refused at turn 6, said why at turns 8 and 10 | your call: count words said right after the first refusal, when they answer it, as part of the choice |\n'
          '| the starting library over-reaches "give nothing" | §4: 4814, 10055, 10225 | more failures of this shape give discovery something to repair |\n'
          '| some kinds are never extracted | §1: bias 0, goals and relations rare | watch whether the new 20 add them; if not, the extraction instructions need examples |'),
    ]
    nb = nbf.v4.new_notebook(cells=cells, metadata={'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}})
    nbf.write(nb, HERE / '04_progress.ipynb')


if __name__ == '__main__':
    build()
