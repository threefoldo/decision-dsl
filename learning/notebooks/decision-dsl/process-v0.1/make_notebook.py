"""Build 01_reading_and_reasoning.ipynb: the process-v0.1 design shown on real cases from process tests 01 and 02.

The IPIP program shown is the frozen test-02 program for respondent 817029, shortened to the lines its predictions
use (the 10 hidden statements, their partners' ratings, and the country groups). The builder checks that the
shortened program gives exactly the frozen program's answers. The donation program is the frozen test-01 program.
"""
import json
import re
import subprocess
from pathlib import Path

import nbformat as nbf

HERE = Path(__file__).resolve().parent
T1, T2 = HERE.parent / 'process-test-01', HERE.parent / 'process-test-02'
RUNNER = HERE.parents[3] / 'lib/representation/search-v0.4/run.rkt'
ROW, CID = 817029, '4365'


def run(text):
    return json.loads(subprocess.run(['racket', str(RUNNER)], input=text, capture_output=True, text=True).stdout)


def shortened(row):
    full = (T2 / 'programs' / 'H1' / f'{row}.dsl').read_text()
    hidden = [l for l in full.splitlines() if '(relation ' in l]
    partners = {re.search(r'\(partner (".*?")\)', l).group(1) for l in hidden}
    rated = [l for l in full.splitlines() if l.startswith('  (thing ') and '(rating ' in l and re.match(r'  \(thing (".*?")', l).group(1) in partners]
    groups = [re.sub(r'\(people (\d+)\) ', r'(people \1)\n    ', l) for l in full.splitlines() if l.startswith('  (group ')]
    head, tail = full.split('  (thing ', 1)[0], full[full.index('  (try '):]
    text = head + '\n'.join(rated) + '\n' + '\n'.join(hidden) + '\n' + '\n'.join(groups) + '\n' + tail
    a = [d['answer'] for d in run(full)['decisions']]
    b = [d['answer'] for d in run(text)['decisions']]
    assert a == b, (a, b)
    return text.strip()


def build():
    ipip = shortened(ROW)
    actual = json.loads((T2 / 'data' / 'outcomes.json').read_text())[str(ROW)]
    statements = json.loads((T2 / 'data' / 'statements.json').read_text())
    labels = [re.search(r'\(thing (".*?")', l).group(1) for l in ipip.splitlines() if '(relation ' in l]
    observed = ' '.join(str(actual[{v: k for k, v in statements.items()}[json.loads(l)]]) for l in labels)
    donation = (T1 / 'programs' / 'H2' / f'{CID}.dsl').read_text().strip()
    cells = []
    md = lambda t: cells.append(nbf.v4.new_markdown_cell(t.strip()))
    code = lambda t: cells.append(nbf.v4.new_code_cell(t.strip()))

    md('''
# An LLM reads, a DSL program reasons: two tests on real people

**Design process-v0.1 · grammar search-v0.4 · 2026-09-27**

**The results.**

| Test | What the LLM read | The DSL hypothesis | Correct on new people |
|---|---|---|---|
| IPIP questionnaire, 300 people × 10 hidden answers | what the 50 statements mean: each one's partner statement, same or opposite | answer as the partner was answered (mirrored if opposite) | **1,275 of 3,000**, against 914 for the country baseline |
| PersuasionForGood, 196 people | what each persuadee said about donating, with quotes | a hedged or lowered promise is not kept | 112 of 196, against 111 for "everyone donates" |

The same process gave a clear yes and a clear no. This notebook walks through one real case from each test.

**The process** ([DESIGN.md](../../../../design/process-v0.1/DESIGN.md)):
1. an LLM turns text into facts, each quoting its evidence verbatim;
2. a DSL program combines those facts with library rules that carry sources;
3. the program is frozen, and only then is the outcome read;
4. the hypothesis is scored on many people against a baseline.

The roles, and what a match does and does not show, are discussed in
[DISCUSSION.md](../../../../design/process-v0.1/DISCUSSION.md).
''')
    md('''
**How this notebook works.** Use the SolveIt (GPT-5.6) kernel and run the cells in order. A cell that starts with
`%%dsl NAME` holds only DSL. It runs in Racket, and the result is kept as `NAME`. Every other code cell is Python that
loads the frozen test data and displays it. Nothing here calls an LLM; the readings were made and frozen during the
tests.
''')
    code('''
from pathlib import Path
import sys
HERE = next(p for p in (Path.cwd(), *Path.cwd().parents, Path.cwd() / 'learning/notebooks/decision-dsl/process-v0.1')
            if (p / 'showcase.py').is_file())
sys.path.insert(0, str(HERE))
from showcase import *
''')
    md(f'''
## 1. One respondent, ten hidden answers

Respondent {ROW}, from the US, rated 40 of the 50 IPIP statements; the program sees those. Ten statements, two per
trait, are hidden, and the program predicts them. This respondent is **one of the clearest cases** among the 300. It
was chosen to show the mechanism; the average gain is shown in section 2.

### Step 1: the LLM's reading

The LLM saw only the 50 statement texts, no one's answers. For each statement it named the one other statement whose
answer should predict it, and whether the two mean the same or the opposite. It had to copy the partner's text
exactly, which was checked automatically.
''')
    code(f'ipip_readings({ROW})')
    md('''
### Step 2: the program

Each hidden statement becomes a `thing` with its `relation` and `partner`, as the LLM read them. The partners carry
the respondent's own ratings. The library rule `use-the-related-statement` mirrors an opposite partner's rating on the
1–5 scale, and copies a same-meaning partner's rating. The country group is the fallback.

This is the frozen test program, shortened to the lines its predictions use. The full program also lists the 30
other visible answers, and it gives the same ten answers; the notebook builder checks this.
''')
    code('%%dsl person\n' + ipip)
    code('show(person)')
    md('### Step 3: what the respondent actually answered')
    code(f'ipip_outcome({ROW}, person)')
    md('''
**Two items, end to end:**
- **"I feel comfortable around people."**
  - Partner: "I am quiet around strangers.", read as its **opposite**. This respondent rated it 4.
  - On the 1–5 scale, 4 mirrors to 2, so the program predicts **2**. The respondent answered **2**.
  - The country group's most common answer was 4.
- **"I am easily disturbed."**
  - Partner: "I get upset easily.", read as the **same meaning**, and rated 4. The program predicts **4**.
  - The respondent answered **2**: a miss.

### Step 4: searching the misses

After the outcome, `explain` runs every candidate for each item, here the related statement and the group. It
reports which reached the actual answer, and labels each as the prediction's rule or an alternative hypothesis.
''')
    code(f'%%dsl search\n(explain self-description (observed {observed}))')
    code('show(search)')
    md('''
For "I am easily disturbed", the group reaches the respondent's 2, and the related statement does not. The search
labels the group an **alternative hypothesis**: it can produce the answer, but it is not what the program predicted.
The search does not decide which one the person used. Both remain possible explanations, as DISCUSSION.md §2 notes.
''')
    md('''
## 2. All 300 respondents

The same reading, rule and baseline, applied to 300 respondents drawn with a seed; 10 hidden answers each. The plan
and pass mark were written before any answer was loaded. The programs were frozen and committed before any hidden
answer was read.
''')
    code('ipip_all()')
    md('''
- **Pass mark met.** The related statement gains 1.2 exact answers out of 10 per person, with a 95% interval of
  0.96 to 1.45.
- **Not everyone gains.** For 67 of the 300 the group did better, and for 55 the two tied. Respondent 817029 (+6)
  is near the top of the range; one respondent reached +8.
- **Same meaning versus opposite.** Same-meaning partners matched exactly 47% of the time, opposite partners 39%.
  People mirror a reversed statement less faithfully than they copy a same-meaning one.
''')
    md(f'''
## 3. The contrast: a promise in a chat

PersuasionForGood: an online worker is persuaded to give part of their task payment to Save the Children, and later
does or does not. Here the LLM read what the persuadee said.
''')
    code(f"donation_reading('{CID}')")
    md('''
The reading is right: this is a firm promise, quoted exactly, with no lowered amount. The frozen test program applies
the tested rule (H2) to these facts:
''')
    code('%%dsl promise\n' + donation)
    code('show(promise)')
    code(f"md(f'**What the persuadee did:** {{donation_outcome(\"{CID}\")}}.')")
    code("%%dsl promise_search\n(explain donation (observed give-nothing))")
    code('show(promise_search)')
    md('''
**No path.** Both candidates were evaluated, and neither gives *give-nothing*. The reading was accurate, and the
program ran as written. The words just did not carry the choice. Across all 196:
''')
    code('donation_all()')
    md('''
A firm promise was kept 92 of 160 times (57.5%), the same as the base rate (111 of 196, 57%). Hedged promises did
not do much worse: 17 of 33 (52%).

## 4. What made the difference

| | Questionnaire | Donation chat |
|---|---|---|
| Reading quality | relations agree with the published IPIP keys 50 of 50, in both runs | the two runs agree on 187 of 196 |
| What the words are about | the same trait the hidden answer measures | a statement of intent, before a separate act |
| Result on new people | supported | not supported |

- **The pipeline was not the difference.** The reading was reliable in both tests, and the programs ran exactly as
  written.
- **The words were.** A person's answer to a statement with the same or opposite meaning predicts their answer. A
  promise in a chat did not predict whether they donated.

**Two limits.**
- **The questionnaire is the easy case.** Its statements were written in pairs to measure the same traits, so the LLM
  mostly recovered structure the questionnaire's authors built in.
- **A match is not the process.** A matching program is one candidate that the evidence has not ruled out.
  [DISCUSSION.md](../../../../design/process-v0.1/DISCUSSION.md) sets out how rival programs could be run against each
  other, on the recorded answers where they disagree, to narrow the candidates.
''')
    nb = nbf.v4.new_notebook()
    nb['cells'] = cells
    nb['metadata'] = {'kernelspec': {'display_name': 'SolveIt (GPT-5.6)', 'language': 'python', 'name': 'solveit'},
                      'language_info': {'name': 'python'}}
    nbf.write(nb, HERE / '01_reading_and_reasoning.ipynb')


if __name__ == '__main__':
    build()
    print('wrote 01_reading_and_reasoning.ipynb')
