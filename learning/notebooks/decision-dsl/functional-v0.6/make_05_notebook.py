"""Build 05_more_samples.ipynb: reasons that answer the choice, a fresh held-out set, and discovery on 40 decisions
(2026-10-02). Notebooks 01-04 are left as they were. No outcome is read.

    python3 discover.py programs --sets 2 && python3 discover.py baseline --sets 2 --out sets2-baseline
    python3 discover.py run --sets 2 --out discovery-run-4c      # 4 and 4b: before the two fixes to the person check
    python3 make_05_notebook.py && jupyter nbconvert --to notebook --execute --inplace 05_more_samples.ipynb
"""
from pathlib import Path

import nbformat as nbf

HERE = Path(__file__).resolve().parent


def program(set_name, cid):
    return (HERE / 'data' / set_name / 'programs' / f'{cid}.dsl').read_text().strip()


def build():
    M, C = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
    cells = [
        M('# functional-v0.6 · 05 · more samples: 40 decisions to learn from, 20 new ones to test on\n\n'
          '**2026-10-02 · design [functional-v0.6/DESIGN.md](../../../../design/functional-v0.6/DESIGN.md) §16 · runtime '
          'test 57 · engine `discover.py --sets 2` · no outcome is read**\n\n'
          '| what changed since notebook 04 | how |\n|---|---|\n'
          '| your rule: "count the reasons that answer the refusal" | a reason the person gives for their choice, in any turn, counts from the choice (runtime test 57); the extraction instructions ask for such reasons; a pass over the 40 earlier records added 25 |\n'
          '| a bug found on the way | the extraction instructions had listed **no** person predicates since argument types were added: the generator\'s pattern missed `(args ...)`. Fixed, and it now refuses an empty list |\n'
          '| more samples | the 20 decisions held out so far join discovery (40, split 28 to propose from, 12 to validate on); 20 new decisions, drawn from the unread pool (seed 20261004), went through all three extraction agents and are the new held-out set |\n'
          '| a new check in the engine | a rule extension must still read something about the person (runs 4 and 4b, §3) |'),
        C('from pathlib import Path\nimport sys, json, glob\n'
          "HERE = next(p for p in (Path.cwd(), *Path.cwd().parents, Path.cwd() / 'learning/notebooks/decision-dsl/functional-v0.6')\n"
          "            if (p / 'view.py').is_file() and p.name == 'functional-v0.6')\n"
          'sys.path.insert(0, str(HERE))\nfrom view import *\n'
          "D = HERE / 'data'\n"
          "load = lambda p: json.loads((D / p).read_text())"),

        M('## 1. What the reasons rule did, on the 40 earlier decisions, library unchanged\n\n'
          '"Clean" = some chain reaches the stated choice using nothing said after the choice, other than reasons '
          'that answer it, and not resting on the choice\'s own words.'),
        C("old, new = load('discovery-run-3/baseline.json'), load('reasons-baseline/baseline.json')\n"
          "rows = []\n"
          "for s, name in (('discovery', 'first 20 (discovery so far)'), ('heldout', 'second 20 (held out so far)')):\n"
          "    st = [c for c, x in new[s].items() if x.get('stated')]\n"
          "    ch = [c for c in st if new[s][c]['explained_clean'] != old[s][c].get('explained_clean')]\n"
          "    rows.append([name, len(st), sum(old[s][c].get('explained_clean', False) for c in st), sum(new[s][c]['explained_clean'] for c in st), ', '.join(ch) or '—'])\n"
          "table(['decisions', 'with a stated choice', 'clean before', 'clean now', 'changed'], rows)"),
        M('The one change is **8302**, the case notebook 04 ended on. It now has a clean chain through its own reasons:'),
        C(f'%%dsl r8302\n{program("discovery", "8302")}'),
        C("chains(r8302, only='consistent')"),
        M('The reasons added elsewhere went to decisions that already had a clean chain; they now rank first among '
          'its chains, since a chain through a stated reason is the strongest.'),

        M('## 2. The new held-out decisions\n\nTwenty conversations nobody had read, through the three agents: '
          'evidence, functions, observations.'),
        C("K = ['events', 'states', 'beliefs', 'preferences', 'habits', 'biases', 'goals', 'relations', 'actions']\n"
          "O = [json.loads(l) for f in sorted(glob.glob(str(D / 'heldout-2/observations/*.jsonl'))) for l in open(f)]\n"
          "obs = {k: sum(len(r.get(k) or []) for r in O) for k in K}\n"
          "st = {k: sum(len((r.get('statements') or {}).get(k) or []) for r in O) for k in ('choice', 'reason', 'judgment', 'claim')}\n"
          "table(['decisions', 'observations by kind', 'statements by kind', 'new predicates the agents proposed'],\n"
          "      [[len(O), ', '.join(f'{k} {v}' for k, v in obs.items()), ', '.join(f'{k} {v}' for k, v in st.items()), sum(len(r.get('new_predicates') or []) for r in O)]])\n"
          "md(f\"Manager decisions logged for this set and these steps: {sum(1 for l in open(HERE / 'decisions.jsonl') if json.loads(l)['step'] in ('evidence', 'functions', 'observations'))} in all of v0.6 so far.\")"),
        M('Biases appear for the first time (8531: the person takes the persuader\'s "10 cents" as the size of their own '
          'gift, `anchors-on`, marked as a hypothesis). Two conversations have no stated choice: in 19902 the roles are '
          'reversed and the $5 the person mentions is outside the task; in 20771 nobody asks.'),

        M('## 3. Discovery on 40 decisions: three runs\n\nSame starting library and data each time; between runs, the '
          'accepted rule was removed and the engine fixed.'),
        C("base = load('sets2-baseline/baseline.json')\n"
          "rows = []\n"
          "for s, name in (('discovery', '40 to learn from'), ('heldout', '20 new, held out')):\n"
          "    st = {c: x for c, x in base[s].items() if x.get('stated')}\n"
          "    rows.append([name, len(base[s]), len(st), sum(x['explained'] for x in st.values()), sum(x['explained_clean'] for x in st.values()),\n"
          "                 ', '.join(c for c, x in st.items() if not x['explained']) or '—', ', '.join(c for c, x in st.items() if x['explained'] and not x['explained_clean']) or '—'])\n"
          "table(['set', 'decisions', 'with a stated choice', 'explained', 'clean', 'not explained', 'explained, not clean'], rows)\n"
          "r = load('discovery-run-4c/report.json')\n"
          "md(f\"Failures discovery works on are those in the propose fold: **{', '.join(c for c in ('4814', '10055', '10225', '12935', '18083') if c in r['folds']['propose'])}**. \"\n"
          "   f\"4814 and 10225 fell in the validate fold ({', '.join(r['folds']['validate'])}), so no candidate is built for them.\")"),
        C("runs = [('4', 'discovery-run-4', 'the starting engine', 'removed: with the person\\'s want dropped, every option serving any goal \"serves a want\"'),\n"
          "        ('4b', 'discovery-run-4b', '+ a rule extension must read the person', 'removed: the check took `kind-of` (an undeclared domain fact) for a concept'),\n"
          "        ('4c', 'discovery-run-4c', '+ only a defined concept counts as reading the person', 'removed: see §4')]\n"
          "rows = []\n"
          "for n, d, change, fate in runs:\n"
          "    rep = load(f'{d}/report.json')\n"
          "    a = rep['accepted'][0]\n"
          "    rows.append([n, change, f\"`{a['name']}`\", a['says'], f\"{a['validation']['agree']} / {a['validation']['contradict']}\",\n"
          "                 f\"{a['heldout']['fires in']}: {a['heldout']['consistent']} / {a['heldout']['contradicts']}\", fate])\n"
          "table(['run', 'engine', 'accepted', 'what it says', 'validate: agree / contradict', 'new held-out: fires in, agree / contradict', 'what happened'], rows)"),
        M('**Reading the table.** Runs 4 and 4b accepted the same kind of rule: drop the one condition about the person '
          '("wants it served", "values it"), and what is left holds for everyone. Such a rule fires in all 18 new '
          'held-out decisions and agrees with the stated choice barely more often than it contradicts it (20 / 17). '
          'The validate fold (12 decisions) passed both. The engine now rejects 34 such drops before scoring.\n\n'
          'Run 4c accepted something different, and the only rule so far whose chains on held-out decisions mostly '
          'agree (4 / 1).'),

        M('## 4. The run-4c rule, and why it is not a rule\n\n`a-named-request` says "someone present asking for an '
          'option by name has asked for it"; the engine replaced "someone asks for O" by "the person is considering '
          'O". Its chains then say: the person considers giving a little → **someone asked for** giving a little → '
          'take what was asked. Nobody asked. Here is what the "considering" items it starts from are:'),
        C("ev = {}\n"
          "for d in (HERE.parent / 'functional-v0.5/data/evidence', D / 'heldout/evidence', D / 'heldout-2/evidence'):\n"
          "    for f in sorted(Path(d).glob('*.jsonl')):\n"
          "        for l in f.open():\n"
          "            x = json.loads(l); ev[str(x['id'])] = {e['id']: e for e in x['evidence']}\n"
          "final = load('discovery-run-4c/final.json')\n"
          "fired = {c: s for s in final for c, x in final[s].items() if any('a-named-request~via-considers' in rs for _, _, rs in x.get('fires', []))}\n"
          "rows = []\n"
          "for d in ('discovery', 'heldout', 'heldout-2'):\n"
          "    for f in sorted((D / d / 'observations').glob('*.jsonl')):\n"
          "        for l in f.open():\n"
          "            x = json.loads(l)\n"
          "            if x['id'] not in fired: continue\n"
          "            for it in x.get('preferences') or []:\n"
          "                if it['atom'].startswith('(considers person donate-a-little'):\n"
          "                    e = ev[x['id']].get(it.get('evidence'), {})\n"
          "                    stated = ', '.join(c['option'] + ' (' + str(ev[x['id']].get(c['evidence'], {}).get('turn')) + ')' for c in x['statements']['choice'] if c.get('by', 'person') == 'person')\n"
          "                    rows.append([x['id'], 'new held-out' if d == 'heldout-2' else 'discovery', e.get('turn'), e.get('words'), stated])\n"
          "table(['decision', 'set', 'turn', 'the words read as \"considering\"', 'stated choices (turn)'], rows)"),
        M('In most rows the "considering" words are **the choice itself, said tentatively first**: "I am thinking I '
          'may donate a little", "I may be able to donate a small portion", "I would consider $.50", "I think I could '
          'probably send at least 50 cents". A rule from considering to taking explains the choice by its own earlier '
          'hedge, which is why it agrees so often. It is not a reason the person had.\n\n'
          'It also shows the extraction is inconsistent: for 17850 ("maybe I\'ll donate $.50") and 19247 ("How '
          'about .50") I ruled such hedged amounts to be **choices**; other agents wrote similar words as '
          '`considers`. As choices, they would be the choice\'s own words, and no chain could rest on them.'),

        M('## 5. Where things stand'),
        C("rows = []\n"
          "for s, name in (('discovery', '40 to learn from'), ('heldout', '20 new, held out')):\n"
          "    st = {c: x for c, x in base[s].items() if x.get('stated')}\n"
          "    rows.append([name, len(st), sum(x['explained_clean'] for x in st.values()), ', '.join(c for c, x in st.items() if not x['explained_clean']) or '—'])\n"
          "table(['set', 'with a stated choice', 'clean (library as it is: nothing discovered kept)', 'not clean'], rows)"),
        M('| finding | evidence | next |\n|---|---|---|\n'
          '| reasons that answer the choice work as intended | §1: 8302 clean through "The struggle is real" and "Just not doing it right now" | — |\n'
          '| the starting library explains every new held-out decision | §3: 18 of 18 clean | held-out decisions test accepted rules (do their chains agree?), not the library |\n'
          '| discovery\'s failures stay few: 5 of 35 on 40 decisions, 3 of them in the propose fold | §3 | 4814 and 10225 fall in the validate fold and are never worked on; rotate the folds so each failure is proposed from once |\n'
          '| a rule that no longer reads the person passed the validate fold twice | §3: runs 4, 4b | fixed in the engine (34 drops now rejected) |\n'
          '| a substitution can keep a conclusion that no longer fits ("asked for" without an ask) | §4 | the engine has no check for this; the manager caught it. Your call whether the engine should only substitute within a rule whose conclusion does not name the replaced role |\n'
          '| hedged declarations are written two ways | §4: `considers` in 8 decisions, choices in 17850 and 19247 | **your call**: is "I am thinking I may donate a little" a choice (as I ruled for 17850) or a consideration? If a choice, the 16 `considers` items should become choices |'),
    ]
    nb = nbf.v4.new_notebook(cells=cells, metadata={'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}})
    nbf.write(nb, HERE / '05_more_samples.ipynb')


if __name__ == '__main__':
    build()
