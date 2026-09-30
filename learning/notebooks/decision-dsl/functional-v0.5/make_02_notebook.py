"""Build 02_statements_and_reasons.ipynb (2026-09-30): functional-v0.5 as it stands, shown on real conversations. No outcome is read.

    python make_02_notebook.py && jupyter nbconvert --to notebook --execute --inplace 02_statements_and_reasons.ipynb
"""
from pathlib import Path

import nbformat as nbf

HERE = Path(__file__).resolve().parent
PILOT = HERE


def program(cid):
    return (HERE / 'data' / 'programs' / f'{cid}.dsl').read_text().strip()


def build():
    M, C = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
    cells = [
        M('# functional-v0.5 · 02 · statements, events and reasons\n\n'
          '**2026-09-30 · design [functional-v0.5/DESIGN.md](../../../../design/functional-v0.5/DESIGN.md) · runtime '
          '`lib/representation/functional-v0.5` · agents `.claude/agents/decision-*.md` · data and extraction in this '
          'folder (`data/`, `CASE.md`, `build.py`, `decisions.jsonl`) · no outcome is read**\n\n'
          'In each conversation a persuader asks a persuadee to give part of a $2 task payment to Save the Children. '
          'Part 1 follows one person through every step: what they said, what four agents extracted, the program, the '
          'chains the search found, and what the manager (Claude) decided. Part 2 shows a refusal more briefly. Parts 3 '
          'to 5 show the shared rules, the runtime, and all 20 people.'),
        C('from pathlib import Path\nimport sys, json, subprocess\n'
          "HERE = next(p for p in (Path.cwd(), *Path.cwd().parents, Path.cwd() / 'learning/notebooks/decision-dsl/functional-v0.5')\n"
          "            if (p / 'view.py').is_file() and p.name == 'functional-v0.5')\n"
          'sys.path.insert(0, str(HERE))\nfrom view import *'),

        M('## Progress\n\n'
          'What changed since notebook 01 (which is kept as it was). Newest first.\n\n'
          '| date | what you said | what changed | where it shows below |\n|---|---|---|---|\n'
          '| 2026-09-30 | "Don\'t create a new version every time to solve a problem; merge it to v0.5." "Any progress should '
          'be reflected in notebooks." | the later fixes merged into this version; progress goes in a new notebook, and existing notebooks are left as they were | this notebook |\n'
          '| 2026-09-30 | on the six proposed rules: "both are statements, not rules … suspection is also a kind of statement, '
          'that\'s the reason not to donate … \'feel good\' is a state" | statements of four kinds: choice (with who made it), '
          'reason, judgment, claim; stated reasons need no rule; feelings are states; belief is only a view of the world in '
          'general; wants stay preferences | 1.4 (statements table), 5 (what explains each choice) |\n'
          '| 2026-09-30 | "At least one event missing in the program: \'cancelled the monthly donation\', \'because having a baby\'" '
          '| every stated event is recorded (`stopped-giving`, `life-event`); the causes a person gives are linked '
          '(`because`); every quote is used or set aside, and checked | 1.4 (events, because column) |\n'
          '| 2026-09-30 | "The extraction still contains only category, \'fact\'" | case knowledge written by kind in the '
          'program and in the extraction | 1.4, 1.5 |\n'
          '| 2026-09-30 | "the display of conversations is not easy to read" | conversation as a compact table, one row per '
          'exchange | 1.1 |\n'
          '| 2026-09-29 | "There should not use anything like \'reason for\', or \'reason against\' … Create one agent for each '
          'task" | no pro/con layer; one agent per pipeline step; Claude as manager | 1.6, 1.8 |'),
        M('## 1. One person from start to end: conversation 18704\n\n### 1.1 What was said\n\n'
          'One row per turn. The persuadee, who decides, is in the right column.'),
        C("conversation('18704')"),
        M('### 1.2 Steps 1–2 · agent `decision-evidence` (no library)\n\n'
          'Every item quotes the words exactly, at the turn they were said, including positions the person later '
          'reversed ("Maybe, not right now." at turn 10).'),
        C("step('18704', 'evidence')"),
        M('### 1.3 Step 3 · agent `decision-function` (no library)\n\n'
          'What each part of the evidence did in the decision: roles, not factors. A reading the words leave open is '
          'marked hypothesis.'),
        C("step('18704', 'functions')"),
        M('### 1.4 Step 4 · agent `decision-case-knowledge` (sees the library)\n\n'
          '**Statements first:** a participant\'s own declaration about this decision (a choice, by the person or the '
          'persuader; a reason given for a choice; a judgment of the recipient or gift; a claim) is taken as said, and '
          'no rule derives or reads it. Everything else goes in one list per kind: **events** (happened; fixed), '
          '**states** (how the person is, including every feeling), **beliefs** (views of the world in general), '
          '**preferences** (rankings and wants), **habits**, **biases**. The cause a person gives for an item is linked '
          'to it (`because`).'),
        C("step('18704', 'case')"),
        M('### 1.5 The program\n\n'
          'Assembled from step 4 by code, one section per kind. Each item is written as its kind (`event`, `state`, '
          '`belief`, `preference`, `habit`, `bias`) with its words and turn, and the runtime rejects an item written '
          'as the wrong kind. The rules and the task\'s options come from the library it `uses`.'),
        C(f'%%dsl r18704\n{program("18704")}'),
        M('### 1.6 Step 6 · the chains the search found\n\n'
          'Each chain is a sequence of rule firings from facts to a choice. Chains to different options may both hold: '
          'here "Maybe, not right now." (turn 10) leads to **nothing**, and the past monthly gift (turn 8) leads to **$1** '
          '(wants children helped → a small gift serves that); the persuader\'s "even the little amount" (turn 11) '
          'gives a chain to \\$1 under one reading of it. No '
          'rule weighs them. A chain whose choice contradicts the binding statement fails.'),
        C("chains(r18704, option='give-nothing')"),
        C("chains(r18704, only='consistent')"),
        M('### 1.7 Step 7 · agent `decision-trace-review`\n\n'
          'The review reads every chain against the words (right thing, right time, right kind) and lists what the '
          'manager must decide. It changes nothing.'),
        C("step('18704', 'review')"),
        M('### 1.8 The manager\'s decisions\n\n'
          'Claude decides what the agents could not: ambiguities between steps (sending an item back for one '
          'revision when needed), and which of the chains that agree with the statement explains the choice. Each '
          'decision is recorded with its reason.'),
        C("decisions('18704')"),

        M('## 2. A refusal: conversation 18311\n\n'
          'Here the manager sent one item back: the evidence agent had left out the persuader\'s answer "over a decade." '
          '(turn 11), so a question the person asked looked unanswered. The revision added it, and the function '
          'agent marked the question resolved.'),
        C("conversation('18311')"),
        C(f'%%dsl r18311\n{program("18311")}'),
        C("chains(r18311, only='consistent')"),
        C("decisions('18311')"),

        M('## 3. The shared library\n\n'
          'Universal knowledge in three layers. **Global** `general-v11`: rules that name no domain, person or '
          'situation. **Domain** `giving-v4`: kinds of goal. **Scenario** `pfg-donation-v4`: this task\'s options and '
          'world facts. Extraction never writes any of it.\n\n'
          'Every rule concludes something with content: what the person can pay, what goal they want served, what the '
          'options are to them, what they will not take. Choice rules read only such conclusions, never a raw fact, so '
          'every chain has at least two steps.'),
        C("library_rules('general-v11')"),
        C("layer('giving-v4')"),
        C("layer('pfg-donation-v4')"),

        M('## 4. The runtime\n\n'
          'What each chain reports, beyond its steps:\n\n'
          '| field | meaning |\n|---|---|\n'
          '| `status` | agrees with the binding statement (the latest), contradicts it, or conflicts with an approval |\n'
          '| `assumes` | readings the words leave open that the chain needs; copies of one sentence count as one reading |\n'
          '| `open_with` | other options the same things said also reach: the chain does not pick between them |\n'
          '| `said_after_the_choice` | **events** after the person first stated the choice: they cannot have led to it |\n'
          '| `voiced_after_the_choice` | states, beliefs, preferences voiced after it: possibly held before |\n'
          '| `from_a_statement` | facts taken from the words of a statement: a choice cannot explain itself |\n\n'
          'Conditions a rule may use: a fact pattern; `(no ...)`; `(all-others ?o PRED)` ("every other option is '
          'PRED"); `(later A B)` (unused by v11). The conformance tests:'),
        C("out = subprocess.run([sys.executable, str(RUNTIME / 'tests' / 'run_tests.py')], capture_output=True, text=True).stdout\n"
          "rows = [l.split(' ', 2)[1:] for l in out.splitlines() if l.startswith(('pass ', 'FAIL '))]\n"
          "table(['test', 'what it checks'], [[n, w] for n, w in rows])\n"
          "md(out.splitlines()[-1])"),

        M('## 5. All 20 people: what explains each choice\n\n'
          'The person\'s **own reason** (a reason statement linked to the choice), a **chain** from their other case '
          'knowledge (resting on no hypothesis, no event after the choice, and not on the statement\'s own words), '
          '**both**, or **neither**.'),
        C("rows = json.loads((HERE / 'data' / 'explained.json').read_text())\n"
          "table(['person', 'choice', 'explained by', 'their reasons', 'a chain'],\n"
          "      [[r['id'], r['choice'], r['by'], '<br>'.join(r.get('reasons', [])), '<br>'.join(r.get('chains', [])[:2])] for r in rows])\n"
          "from collections import Counter\n"
          "table(['explained by', 'people'], sorted(Counter(r['by'] for r in rows).items(), key=lambda x: -x[1]))"),
        M('## 6. What is left\n\n'
          'Your answers of 2026-09-30 settled the six proposed rules: what the people said is recorded as their '
          'statements, and no rule was added. What remains:\n\n'
          '| # | what the person said | what the program does now | what would change it |\n|---|---|---|---|\n'
          '| 1 | 4814: "I feel good about this." (12), "20 cents for now agreed" (14) | "feel good" is a state, but the '
          'library has no predicate for a feeling, so it is a gap; the choice has no stated reason and no chain | a '
          'state predicate for feelings (for example `(feels person good gift)`) |\n'
          '| 2 | 18083: "I don\'t know if it would actually go to a foundation" (16), then "I\'d be willing to donate $1" (18) '
          '| the doubt is a judgment; nothing said explains the \\$1 | nothing to add unless the words give a reason |\n'
          '| 3 | 14596: "Ok that looks real to me" (6) withdraws the doubt at turn 4 | the withdrawal cannot be recorded, '
          'so the turn-4 judgment stands | a way to record that a judgment was withdrawn |\n'
          '| 4 | 8302: "Just not doing it right now." | read as a deferral of this request (a hypothesis); the paused-habit '
          'reading is a different kind and cannot be its alternative | alternatives across kinds, or accept |'),
    ]
    nb = nbf.v4.new_notebook(cells=cells, metadata={'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}})
    nbf.write(nb, HERE / '02_statements_and_reasons.ipynb')


if __name__ == '__main__':
    build()
