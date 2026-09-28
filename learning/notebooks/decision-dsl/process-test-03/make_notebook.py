"""Build 00_progress_and_pipeline.ipynb: where process test 03 stands, the pipeline walked through on one real
conversation (1154, generated in wave 3), and what the 160 programs so far look like. Reads no outcome.

    python make_notebook.py && jupyter nbconvert --to notebook --execute --inplace 00_progress_and_pipeline.ipynb
"""
from pathlib import Path

import nbformat as nbf

import view

HERE = Path(__file__).resolve().parent
CID = '1154'


def build():
    rec = view.record(CID)
    program = rec['program'].strip()
    variant = program.replace('  (try explicit-refusal-wins\n', '  (try explicit-refusal-wins\n       habitual-donors-continue\n')
    assert variant != program
    M, C = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
    cells = [
        M('# Process test 03: progress, the extraction pipeline, and what the programs look like\n\n'
          '**2026-09-28 · design process-v0.1, [DISCUSSION.md §5](../../../../design/process-v0.1/DISCUSSION.md) · '
          'grammar v0.4 · no outcome is read in this notebook**\n\n'
          'Three parts: (1) how far the run has got and why two waves were thrown away; (2) one real conversation '
          'taken through every step, ending in the DSL program and what the runtime finds in it; (3) the same '
          'counts over all 160 programs so far, and the decision that is holding up the rest.'),
        C('from pathlib import Path\nimport sys\n'
          "HERE = next(p for p in (Path.cwd(), *Path.cwd().parents, Path.cwd() / 'learning/notebooks/decision-dsl/process-test-03')\n"
          "            if (p / 'view.py').is_file())\n"
          'sys.path.insert(0, str(HERE))\nfrom view import *'),
        M('## 1. Where the run stands'),
        C('progress()'),
        M('## 2. One conversation, every step\n\n'
          f'Conversation **{CID}**, as generated in wave 3 by a subagent that saw only this conversation (and 7 '
          'others in its batch), the instructions, the library and the fact vocabulary. What the person actually did '
          'is not known to the subagent, and is not shown here.\n\n'
          '### Step 1: the source\n\nThe persuader\'s turns are in the middle column; the persuadee\'s turns are '
          'numbered, because the evidence cites them by number.'),
        C(f"rec = record('{CID}')\nconversation('{CID}')"),
        M('### Step 2: the evidence matrix\n\n'
          'Every item quotes the persuadee exactly, from the numbered turn. `collect.py` checks each quote against that '
          'turn. Eight types are checked; a type with nothing in the conversation is listed as `unknown` rather than '
          'filled in.\n\nThe same words may appear twice under different types: "No thank you." is a refusal (E2) '
          'and also an **exception** (E10), because this person says they give every year and still says no here.'),
        C('evidence(rec)'),
        M('### Step 3: the functional specification\n\n'
          'What each part of the evidence *did* in the decision, written **before** the subagent reads the rule '
          'library, so the functions come from the conversation and not from the rules on offer. Note F3: giving '
          'every year elsewhere is this person\'s **reason not to give here**.'),
        C('functions(rec)'),
        M('### Step 4: the computational interpretation\n\n'
          'Now the library is read. For each function: which fact values it sets, which library rules turn those '
          'facts into the option the function favours, and where that is not possible (a **gap**).\n\n'
          'F3 is the instructive row. The fact is plainly `prior-giving = regular-donor`. The only rule that reads '
          'that fact is `habitual-donors-continue`, and it says regular donors **donate**, the opposite of what F3 '
          'says. The subagent records the fact as it is, leaves the rule out, and records a **rule gap**. It does '
          'not bend the fact to make a rule fit.'),
        C('interpretation(rec)'),
        M('What-ifs, written from the functions: change one fact, and say what the functions expect.'),
        C('whatifs(rec)'),
        M('### Step 5: the DSL program\n\n'
          'Facts with the quoted words, the options, the group rate, and the rules in the search space, ordered by the '
          'functions\' relations (F1, the flat refusal, overrides the rest). The next cell is DSL only; it runs in '
          'Racket, grammar v0.4.'),
        C(f'%%dsl donation_1154\n{program}'),
        C('show(donation_1154)'),
        M('### Step 6: execution is a search\n\n'
          'The runtime looks for every path from the facts, through a listed rule, to each option.'),
        C('%%dsl reach_nothing\n(explain donation (observed give-nothing))'),
        C('show(reach_nothing)'),
        C('%%dsl reach_donate\n(explain donation (observed donate))'),
        C('show(reach_donate)'),
        M('### Step 7: trace each path back to the evidence\n\n'
          'Each fact a path uses is traced to the function that set it, and labelled by what that function rests on: '
          '**evidence**, **hypothesis**, **gap**, **no function** (a fact no function asked for), or **aggregate** '
          '(the group rate, not about this person). A path is only as strong as its weakest fact.'),
        C('paths(rec)'),
        M('### What the rule gap means, run\n\n'
          'Put `habitual-donors-continue` into the search space, as a program that ignored F3 would. The same '
          'regular-donor fact now opens a path to **donate**: the person\'s stated reason for saying no becomes a '
          'route to yes. This is why step 4 leaves the rule out and records the gap instead.'),
        C(f'%%dsl donation_1154\n{variant}'),
        C('%%dsl reach_donate_variant\n(explain donation (observed donate))'),
        C('show(reach_donate_variant)'),
        M('## 3. The pipeline in one table\n\n'
          '| Step | Who | Produces | In 1154 |\n|---|---|---|---|\n'
          '| 1. collect the evidence | Claude | the conversation, the task, the options | 10 persuadee turns |\n'
          '| 2. evidence matrix | Claude | quoted items, typed; missing types `unknown` | 12 items; cross-case unknown |\n'
          '| 3. functional specification | Claude, **without the library** | what each part did; favours; relations | 4 functions, all favour give-nothing |\n'
          '| 4. computational interpretation | Claude | facts + library rules per function; gaps | 1 rule gap (F3), 1 vocabulary + 1 rule gap (F4) |\n'
          '| 5. DSL program | Claude | grammar v0.4 program | the `%%dsl` cell above |\n'
          '| 6. execute | runtime | prediction; paths to each option | give-nothing, 4 paths; donate only by the group rate |\n'
          '| 7. compare | code | each path labelled by what it rests on | prediction rests on evidence |\n\n'
          'The DSL grammar is unchanged: everything new happens before the program exists (steps 2–4) or after it '
          'runs (step 7). The skills `.claude/skills/decision-*` hold steps 1–7 for any decision; '
          '`data/claude/INSTRUCTIONS.md` is the version for this donation task.'),
        M('## 4. All 160 programs so far\n\nThe same checks and labels as in section 2, over every program of wave 3.'),
        C('overview()'),
        M('### The decision holding up the rest\n\n'
          'The what-ifs almost always agree with the executed program. In 1154: "if the money worry were absent, '
          'the functions expect give-nothing". The subagent wrote that **after** reading the library and choosing '
          '`explicit-refusal-wins` as the first rule, which answers give-nothing whatever the money worry is. So '
          'the expectation could be worked out from the program it was about to write, and the check could hardly '
          'fail.\n\n'
          '- **A (recommended):** write the what-ifs in step 3, from the functions alone, before the library is read; '
          'step 4 translates each into a field and value. A disagreement then means the library cannot carry the '
          'account, or the translation went wrong. Costs regenerating these 160.\n'
          '- **B:** keep the order, and report this check as uninformative; the path labels and gaps above do not '
          'depend on the what-ifs.'),
    ]
    nb = nbf.v4.new_notebook(cells=cells, metadata={'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}})
    nbf.write(nb, HERE / '00_progress_and_pipeline.ipynb')


if __name__ == '__main__':
    build()
