"""Build and replay the chapter notebooks. Regeneration overwrites authored notebook edits."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import statistics
import subprocess
import sys

import nbformat as nb
from nbclient import NotebookClient

import coverage_cases_dq  # registers authored chapter records
import coverage_cases_td
import coverage_cases_rwc
from coverage_cases_common import CASES

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "learning/notebooks/decision-dsl/theory-coverage"
REF = ROOT / "learning/reference"
DATE = "2026-09-22"
BOOKS = {
    "DQ": ("Decision Quality", "decision-quality", 16, "2016"),
    "TD": ("Thinking and Deciding", "thinking-and-deciding", 20, "fourth edition, copyright 2008"),
    "RWC": ("Reasoning with Concepts", "reasoning-with-concepts", 11, "2026"),
}
MIME = "application/vnd.decision-dsl.execution+json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def link(path, folder):
    return os.path.relpath(path, folder).replace(os.sep, "/")


def dependencies():
    paths = [ROOT / "lib/representation/run.rkt"]
    paths += [p for p in sorted((ROOT / "lib/representation/decision-v0.2").glob("*"))
              if p.suffix in {".rkt", ".md"} and p.name != "tests.rkt"]
    paths += [ROOT / x for x in [
        "lib/representation/concepts-v0.2/accounts.rkt",
        "lib/representation/concepts-v0.2/spaces.rkt",
        "lib/representation/concepts-v0.2/GRAMMAR.md",
        "lib/representation/decision-choice-r10-candidate/signatures.rkt",
        "data_processing/notebooks/theory_coverage.py",
    ]]
    return {str(p.relative_to(ROOT)): digest(p) for p in paths}


def enrich(case):
    c = dict(case)
    book, directory, _, edition = BOOKS[c["book"]]
    manifest = json.loads((REF / book / "SOURCES.json").read_text())
    chapter = next(x for x in manifest["chapters"] if x["chapter"] == c["chapter"])
    c.update(title=chapter["title"], book_title=book, edition=edition,
             id=f'{c["book"]}-{c["chapter"]:02d}')
    slug = re.sub(r"[^a-z0-9]+", "_", c["title"].lower()).strip("_")
    c["notebook"] = f'{directory}/{c["chapter"]:02d}_{slug}.ipynb'
    if c["book"] == "DQ":
        source = next(x for x in manifest["acquired_sources"] if x["local_path"].endswith(".epub"))
        c["source"] = source["local_path"]
        c["internal_member"] = chapter["epub_member"]
    else:
        c["source"] = chapter["local_path"]
    c["source_sha256"] = digest(ROOT / c["source"])
    c["program_sha256"] = hashlib.sha256(c["program"].strip().encode()).hexdigest()
    for i, requirement in enumerate(c["requirements"], 1):
        requirement["id"] = f'{c["id"]}.R{i}'
    return c


def build_notebook(c, hashes):
    path = BASE / c["notebook"]
    path.parent.mkdir(parents=True, exist_ok=True)
    source = f'[{c["book_title"]}, {c["edition"]}](<{link(ROOT/c["source"], path.parent)}>)'
    source += f' — {c["source_location"]}.'
    if c.get("internal_member"):
        source += f' EPUB member `{c["internal_member"]}`; chapter/section locators, not inferred print pages.'
    setup = f'''from pathlib import Path
import sys
root = next((p for p in (Path.cwd(), *Path.cwd().parents)
             if (p / "lib/representation/decision-v0.2/GRAMMAR.md").is_file()), None)
if root is None:
    raise RuntimeError("Open this notebook inside the decision-dsl checkout; saved results remain readable without it.")
sys.path.insert(0, str(root / "data_processing/notebooks"))
from theory_coverage import initialize
initialize({c['notebook']!r})'''
    source_kind = ("Source-grounded book example, deliberately limited to the stated fragment"
                   if c["kind"] == "book-example-fragment" else "Authored theoretical control motivated by the chapter")
    cells = [
        nb.v4.new_markdown_cell(
            f'# {c["book_title"]} · Chapter {c["chapter"]}: {c["title"]}\n\n'
            f'**Question:** {c["question"]}\n\n'
            f'**Snapshot:** decision-v0.2 · {DATE} · chapter coverage probe, not an admitted complete case.\n\n'
            'The project asks whether this DSL can preserve the books’ concepts and reasoning problems. '
            'This notebook tests the chapter requirements named below against a fixed runtime. '
            'A successful example supports those requirements only; it is not a verdict on every claim or exercise in the chapter.\n\n'
            f'[All chapter notebooks](../README.md) · [Coverage findings](<{link(REF/"CHAPTER-COVERAGE-REPORT.md",path.parent)}>)'),
        nb.v4.new_markdown_cell(
            f'## The source problem\n\n{c["account"]}\n\n'
            f'**Evidence type:** {source_kind}.\n\n**Source:** {source}\n\n'
            'This is a paraphrased source account. Added teaching assumptions are identified above; '
            'unknown source facts and meaning lost by the program are distinguished in the final review.'),
        nb.v4.new_markdown_cell(
            '## Run and question the example\n\n'
            'Select **SolveIt (GPT-5.6)** and run cells in order with Shift+Enter. The example uses Python/IPython '
            'for notebook transport and the installed Racket interpreter for DSL semantics. Python 3.12 and Racket '
            'were used for the saved run. A standard Python kernel also executes the lesson; dialogue is then explicitly unavailable. '
            'No network or model call is required for Restart & Run All. The setup verifies the frozen local dependencies.\n\n'
            'You can insert a question cell anywhere after setup: `%prompt Explain the distinction above.` '
            'Empty `%prompt` cells make no model call. In SolveIt, `%context` shows live preceding cells and text outputs, '
            'including unsaved edits; rerun changed calculations and save to preserve them. If needed, use `%solveit` and '
            '**SolveIt: Connect current notebook** in JupyterLab. Dialogue uses `gpt-5.6-sol`; registration, empty-command safety, '
            'and context selection were checked locally, but no live model answer was tested or used as evaluation evidence.'),
        nb.v4.new_code_cell(setup, metadata={"tags": ["setup"]}),
        nb.v4.new_markdown_cell(
            f'## Predict first\n\n{c["prediction"]}\n\n'
            'Write your prediction in the Markdown cell, then run the program. Optional question: '
            '`%prompt Ask me to justify my prediction without revealing the answer.`'),
        nb.v4.new_markdown_cell('**My prediction and reason:**\n\n_Write an expected result and the assumption that makes it follow._',
                                metadata={"tags": ["learner-response"]}),
        nb.v4.new_code_cell('%prompt', metadata={"tags": ["learner-dialogue"]}),
        nb.v4.new_markdown_cell(
            '## The complete attempted program\n\n'
            '`dimension` defines a quality and its licensed operations; `bind` names an interpreted value. '
            '`decision` contains locally scoped content and alternatives; its `policy` supplies a rule or explicitly leaves it unknown. '
            '`query` names an output, and `(call operation receiver ...)` asks that receiver’s interpretation to perform it. '
            'Read nested expressions from the inside out. `%` commands belong to the notebook, not the DSL.\n\n'
            'This cell is the executable source of truth. Queries requesting absent operations are **failed-program probes**, '
            'not new grammar keywords or proposed implementations. Working results and failures are shown together. '
            'An outer `ok` means an operation completed; its value can still say unresolved or boundary-unavailable.'),
        nb.v4.new_code_cell('%%dsl\n' + c["program"], metadata={"tags": ["case-representation", "attempted-program", "dsl-base"]}),
        nb.v4.new_markdown_cell('## Read the result\n\n' + c["walk"] + '\n\n'
            'The failure diagnosis comes from the stated source requirement, the fixed grammar and operation contracts, '
            'and the result together. One unsupported operation name alone does not prove that no equivalent composition exists.'),
    ]
    if c["trace_query"]:
        cells += [nb.v4.new_markdown_cell('The trace below shows which interpretation owns the successful operation and what it requires. '
                                        'These declared contracts are inspectable assumptions, not mathematical proofs.'),
                  nb.v4.new_code_cell(f'trace(execution, {c["trace_query"]!r})')]
    if c["baseline_code"]:
        cells += [nb.v4.new_markdown_cell('### External reference calculation\n\n'
                    'This Python cell calculates the explicitly described source values or theoretical control. '
                    'It is separate from the DSL and does **not** supply missing DSL operations. Its inputs are visible; '
                    'editing the DSL does not silently update this independent reference.'),
                  nb.v4.new_code_cell(c["baseline_code"], metadata={"tags": ["external-reference"]})]
    old, new = c["variation"]
    cells += [
        nb.v4.new_markdown_cell(
            '## Change one premise\n\n'
            f'The next cell replaces `{old}` with `{new}` in the live program above and executes the changed program. '
            'Predict which named outputs should change and which should stay fixed before running it. '
            'This is a labeled counterfactual, not an edit to what the book reports.\n\n'
            'Edit the replacement to try another value, or edit the main DSL and rerun it. The replacement must match exactly once; '
            'a mismatch fails visibly instead of executing stale source. Both forms use the same frozen interpreter.'),
        nb.v4.new_code_cell(
            f'variant_source = change_once(program, {old!r}, {new!r})\n'
            'variant_execution = run_program(variant_source)\nshow_execution(variant_execution)',
            metadata={"tags": ["counterfactual", "dsl-variation"]}),
        nb.v4.new_markdown_cell('**Worked feedback:** ' + c["feedback"] + '\n\n'
            'Restore the original main cell to replay the source-bound snapshot. Repairing malformed input can repair execution; '
            'it does not repair a missing semantic contract. Grammar changes are deliberately deferred until this review is complete.'),
        nb.v4.new_markdown_cell('## Compare a simpler representation\n\n' + c["baseline"] + '\n\n'
            'Explain which relationship would survive in that alternative and which extra operation still needs justification. '
            'Keeping the current DSL fragment is acceptable if its loss is explicit; extending a shared contract requires a separate design review.'),
        nb.v4.new_markdown_cell('## Check your understanding\n\n'
            'In your own words, identify one input, the operation that uses it, and the returned meaning. '
            'Then identify one missing relationship that could change a conclusion even if the program still parses. '
            'Compare your explanation with **Read the result**, **Worked feedback**, and the source-based review below.\n\n'
            '**My explanation:** _Write here._\n\n'
            '**My changed input and observed result:** _Write here._\n\n'
            '**What this does not establish:** _Write here._', metadata={"tags": ["learner-response"]}),
        nb.v4.new_markdown_cell('Optional question: `%prompt Challenge my explanation against the source account above. '
                                'Separate a runtime result from a semantic coverage claim.` You may also ask about an earlier cell.'),
        nb.v4.new_code_cell('%prompt', metadata={"tags": ["learner-dialogue"]}),
    ]
    table = '| Requirement tested | Assessment | DSL evidence | Limit or missing meaning |\n|---|---|---|---|\n'
    table += '\n'.join(f'| {r["id"]}: {r["meaning"]} | **{r["verdict"]}** | {r["mapping"]} | {r["gap"]} |'
                       for r in c["requirements"])
    cells.append(nb.v4.new_markdown_cell(
        '## Codex evaluation against the original text\n\n'
        f'**Review scope:** {c["source_location"]}; fixed decision-v0.2 and its included concept/content contracts; '
        f'{DATE}. This is a same-author review: Codex authored both the specimen and this assessment. '
        'No independent case admission or full-chapter coverage is claimed.\n\n'
        + c["review"] + '\n\n' + table + '\n\n'
        '**How it performs:** saved outputs report actual interpreter behavior for the original and the changed input. '
        'Elapsed time includes one Racket process startup and is a local execution observation, not a throughput benchmark. '
        'No human choice prediction, calibration study, or comparison of cognitive models was performed. '
        'These judgments concern the explicit requirements above; other chapter claims and exercises remain untested. '
        'Stored prose, a suggestive identifier, an external Python calculation, and a passing parser are not substitutes for preserved DSL meaning. '
        'After changing the source account, program or contracts, reassess affected rows.'))
    notebook = nb.v4.new_notebook(cells=cells, metadata={
        "kernelspec": {"name": "solveit", "display_name": "SolveIt (GPT-5.6)", "language": "python"},
        "language_info": {"name": "python", "version": "3.12"},
        "theory_coverage": {
            "id": c["id"], "version": "decision-v0.2", "date": DATE,
            "source_kind": c["kind"], "source_location": c["source_location"],
            "source_sha256": {c["source"]: c["source_sha256"]},
            "dependency_sha256": hashes, "program_sha256": c["program_sha256"],
            "review_mode": "same-author source-based review of named requirements, not full chapter admission",
        },
    })
    nb.write(notebook, path)
    return path


def execute_notebook(path):
    notebook = nb.read(path, as_version=4)
    client = NotebookClient(notebook, timeout=120, kernel_name="solveit",
                            resources={"metadata": {"path": str(path.parent)}})
    client.execute()
    nb.write(notebook, path)
    runs = {}
    for cell in notebook.cells:
        tags = cell.metadata.get("tags", [])
        for tag, name in [("dsl-base", "base"), ("dsl-variation", "variant")]:
            if tag in tags:
                evidence = [o.get("data", {}).get(MIME) for o in cell.get("outputs", [])]
                evidence = [e for e in evidence if e is not None]
                if len(evidence) != 1:
                    raise RuntimeError(f"Missing actual execution evidence: {path} {name}")
                runs[name] = evidence[0]
    if runs["base"]["result"]["status"] != "ok":
        raise RuntimeError(f"Unintended rejected base program: {path}: {runs['base']}")
    return {"id": notebook.metadata.theory_coverage.id, "notebook": str(path.relative_to(BASE)), **runs}


def write_index(cases):
    intro = '''# Chapter-by-chapter DSL coverage

These 47 notebooks evaluate **decision-v0.2** against selected requirements from every numbered chapter of the three foundation books. Each shows the source idea, a complete editable DSL probe, actual outputs, a changed-input experiment, worked explanations, and Codex's source-based review.

Start with [DQ 8: a calculation that works but loses the tree](decision-quality/08_sound_reasoning.ipynb), [Baron 14: attributes are not interchangeable utilities](thinking-and-deciding/14_decision_analysis_and_values.ipynb), and [RWC 2: domains govern operations](reasoning-with-concepts/02_conceptual_spaces_as_a_framework.ipynb). For a major missing capability, try [RWC 8: analogy](reasoning-with-concepts/08_analogies.ipynb).

Read the source account and predict the result before executing. Select **SolveIt (GPT-5.6)** and Restart & Run All to replay offline. Edit the visible DSL or counterfactual replacement, rerun, and compare with the worked explanation. `%prompt` supports optional live questions; empty question cells make no model calls. All teaching cells and outputs remain visible.

**Coverage means preserving a stated requirement, not obtaining an `ok` status.** A row may be represented while another essential row is missing. Many programs are explicitly inadequate book-case fragments. Authored controls test stipulated meanings and do not count as natural case evidence. Missing-operation calls are diagnostic failed attempts, not added keywords. The grammar stays unchanged.

The [coverage report](../../../reference/CHAPTER-COVERAGE-REPORT.md) separates working semantics, missing semantics, source uncertainties, and functional performance. [coverage.json](coverage.json) records the authored source-to-requirement assessments; [execution-results.json](execution-results.json) retains actual program results and timings; [FROZEN-BASELINE.json](FROZEN-BASELINE.json) pins contracts and sources. These files are evidence companions, not required reading for an individual notebook.

For comparison without opening all notebooks, use the [chapter matrix](CHAPTER-MATRIX.md) and [trace to the 26 framework families](FRAMEWORK-TRACE.md). The [requirement CSV](coverage.csv) is available for filtering; it contains assessments, not automatically generated pass scores.

The review is same-author and selective: all chapters are represented in the study, but not every claim, concept, exercise, or book problem has been inventoried. It does not establish “most concepts/problems covered,” universal expressiveness, or human prediction accuracy.
'''
    for key, (book, _, _, edition) in BOOKS.items():
        intro += f'\n## {book} ({edition})\n\n| Chapter | Executable question |\n|---|---|\n'
        for c in cases:
            if c["book"] == key:
                intro += f'| [{c["chapter"]}. {c["title"]}]({c["notebook"]}) | {c["question"]} |\n'
    intro += '''
## Reproduction

Normal use needs no regeneration. To rebuild and replay all notebooks from the authored review records, run from the repository root:

```bash
python data_processing/notebooks/build_theory_coverage.py --execute --workers 3
python data_processing/notebooks/validate_theory_coverage.py
```

Regeneration overwrites notebook edits. Runtime hashes are checked before execution; a changed DSL requires a new review rather than silent replay of old verdicts. Missing source files leave the embedded account readable but prevent direct source re-review. Python reference calculations are labeled separately and never credited as DSL implementation.
'''
    (BASE / "README.md").write_text(intro)


def write_matrix(cases):
    text = '# What each chapter probe preserves and loses\n\n'
    text += ('This is a compact view of the same-author notebook reviews. “Preserved” describes the stated fragment, '
             'not a whole-chapter pass. The notebooks retain the complete source boundary, outputs and counterexamples. '
             'A book fragment and an authored theoretical control provide different kinds of evidence.\n')
    for key, (book, _, _, _) in BOOKS.items():
        text += f'\n## {book}\n\n| Notebook | Evidence | Preserved in the probe | Missing, partial or disputed |\n|---|---|---|---|\n'
        for c in cases:
            if c['book'] != key:
                continue
            represented = [r['meaning'] for r in c['requirements'] if r['verdict'] == 'represented']
            losses = [r['meaning'] + ': ' + r['gap'] for r in c['requirements'] if r['verdict'] != 'represented']
            evidence = 'Book fragment' if c['kind']=='book-example-fragment' else 'Authored control'
            text += (f'| [{c["chapter"]}. {c["title"]}]({c["notebook"]}) | {evidence} | '
                     + '; '.join(represented or ['Only a partial encoding; see review']) + ' | ' + '; '.join(losses) + ' |\n')
    (BASE/'CHAPTER-MATRIX.md').write_text(text)
    trace = ('# Trace from framework families to chapter evidence\n\n'
             'The [scope checklist](../../../reference/DSL-COVERAGE-CHECKLIST.md) supplies the 26 family meanings. '
             'Links below show where each family is challenged; they do not mark any family fully covered. '
             'One probe may challenge several families, and repeated examples are not independent evidence.\n\n'
             '| Family | Chapter probes |\n|---|---|\n')
    for family in sorted({f for c in cases for f in c['families']}):
        refs = ', '.join(f'[{c["id"]}]({c["notebook"]})' for c in cases if family in c['families'])
        trace += f'| {family} | {refs} |\n'
    (BASE/'FRAMEWORK-TRACE.md').write_text(trace)
    with (BASE/'coverage.csv').open('w',newline='') as stream:
        fields=['requirement_id','book','chapter','title','source_kind','source_location','families',
                'requirement','assessment','dsl_evidence','limit','notebook']
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
        for c in cases:
            for r in c['requirements']:
                writer.writerow(dict(requirement_id=r['id'],book=c['book_title'],chapter=c['chapter'],
                    title=c['title'],source_kind=c['kind'],source_location=c['source_location'],
                    families=' '.join(c['families']),requirement=r['meaning'],assessment=r['verdict'],
                    dsl_evidence=r['mapping'],limit=r['gap'],notebook=c['notebook']))


def write_report(cases, runs):
    times = [r[part]["elapsed_seconds"] for r in runs for part in ("base", "variant")]
    timing = (f'{len(runs)} chapter notebooks were executed in fresh SolveIt kernels, with {len(times)} actual DSL invocations '
              f'(original plus counterfactual). Median process time was {statistics.median(times):.3f} s; '
              f'range {min(times):.3f}–{max(times):.3f} s. These runs used concurrent notebook workers and include '
              'Racket startup, so they are local replay observations, not algorithm throughput or a fair performance comparison.'
              if runs else 'Execution has not yet been recorded. Do not treat generated notebooks as executed evidence.')
    text = f'''# Book chapter coverage of Decision DSL v0.2

Reviewed {DATE}. **The current DSL has useful semantic building blocks, but this review finds major gaps before the book-based target can be called covered.** All 47 chapters have [executable notebook probes](../notebooks/decision-dsl/theory-coverage/README.md). Each has a source account, fixed-version program, changed-input experiment, retained results, and a completed same-author semantic review. The [chapter matrix](../notebooks/decision-dsl/theory-coverage/CHAPTER-MATRIX.md) provides a compact comparison; the [framework trace](../notebooks/decision-dsl/theory-coverage/FRAMEWORK-TRACE.md) connects probes to all 26 candidate families.

The review freezes the implemented decision-v0.2 package, its concept accounts, fixed content library and runner. Exact source and runtime hashes are in the [baseline manifest](../notebooks/decision-dsl/theory-coverage/FROZEN-BASELINE.json). No language definitions or runtime modules were changed. This is a chapter-complete study with a **selective requirement inventory**, not exhaustive coverage of every chapter, every concept, or every problem. No book-level coverage percentage or independent case admission is claimed.

## What works in the probes

| Capability | Evidence | Boundary |
|---|---|---|
| Scoped beliefs, preferences, reasons, adoption and occurrences | [DQ 1](../notebooks/decision-dsl/theory-coverage/decision-quality/01_the_power_of_decisions.ipynb), [DQ 9](../notebooks/decision-dsl/theory-coverage/decision-quality/09_commitment_to_action.ipynb) | Storing a belief or returning a committed response does not assert its truth or execution |
| Interpreted quantities, scale identity and licensed operations | [Baron 13](../notebooks/decision-dsl/theory-coverage/thinking-and-deciding/13_utility_measurement.ipynb), [RWC 2](../notebooks/decision-dsl/theory-coverage/reasoning-with-concepts/02_conceptual_spaces_as_a_framework.ipynb) | An account supports only its declared operations; a number or unit label supplies no other meaning |
| Finite complete probability tables and lookup | [DQ 6](../notebooks/decision-dsl/theory-coverage/decision-quality/06_relevant_and_reliable_information.ipynb), [Baron 5](../notebooks/decision-dsl/theory-coverage/thinking-and-deciding/05_normative_theory_of_probability.ipynb) | Normalization works; event structure and conditionalization remain limited |
| Explicit ordered rules and unknown-stops behavior | [DQ 2](../notebooks/decision-dsl/theory-coverage/decision-quality/02_the_requirements_for_decision_quality.ipynb), [Baron 7](../notebooks/decision-dsl/theory-coverage/thinking-and-deciding/07_hypothesis_testing.ipynb) | A supplied rule executes; its appropriateness, discovery and justification are separate |
| Binary weighted arithmetic via affine interpolation | [DQ 8](../notebooks/decision-dsl/theory-coverage/decision-quality/08_sound_reasoning.ipynb), [Baron 10](../notebooks/decision-dsl/theory-coverage/thinking-and-deciding/10_normative_theory_of_choice_under_uncertainty.ipynb) | Compiling one weighted mean does not preserve a probability tree or implement general expected-utility choice |
| Exact finite regions and qualitative defaults | [RWC 3](../notebooks/decision-dsl/theory-coverage/reasoning-with-concepts/03_lexical_entailment_in_conceptual_spaces.ipynb), [RWC 5](../notebooks/decision-dsl/theory-coverage/reasoning-with-concepts/05_reasoning_based_on_expectations.ipynb) | Inclusion, specificity and observation precedence work; general induction and graded expectation learning do not follow |

## What is missing or only partially preserved

| Book | Main losses exposed | Consequence for the first milestone |
|---|---|---|
| Decision Quality | Structured frames and decision hierarchies; composed strategies; elicited tradeoffs; time/risk transforms; contingent decision trees; joint authority; dialogue, agendas and learning | The six labels and a final score do not preserve the framework's relationships and operations. Representing a scalar result is often easier than representing how it was obtained. |
| Thinking and Deciding | Search over possibilities/evidence/goals; event algebra and Bayes updating; elicitation and scale alignment; multiattribute dependencies; prospect-theory weighting; obligations, allocations and joint incentives; recurring temporal policies | Supplied comparisons and rules work, but several book problems lose their central meaning in current DSL fragments. External reference calculations are not counted as DSL coverage. |
| Reasoning with Concepts | Graded typicality/diagnosticity; full generic semantics and contrast classes; convex induction; general relations and analogy; covariance/PCA, coherence, essence beliefs and learning | Bounded spaces and defaults are useful foundations, but cannot stand in for the book's wider inference account. Some source formulas also retain unresolved review concerns. |

The source-to-requirement trace and reasons for each assessment are in [coverage.json](../notebooks/decision-dsl/theory-coverage/coverage.json) and beside each program. `represented` applies only to the specified requirement under the stated control/source boundary; `partially represented` identifies lost distinctions; `not represented` describes the attempted specimen and the audited contract gap; `source unresolved` reserves disputed or insufficient source support. An unsupported call alone is not an impossibility proof: equivalent compositions and simpler typed-data accounts are considered in the notebook reviews.

## Accepted programs that still lose important meaning

- [Baron 17](../notebooks/decision-dsl/theory-coverage/thinking-and-deciding/17_fairness_and_justice.ipynb): an allocation record can total eleven units when the task has ten, because records do not enforce allocation feasibility.
- [Baron 20](../notebooks/decision-dsl/theory-coverage/thinking-and-deciding/20_risk.ipynb): a ratio-valued probability accepts 1.20. A bounded measured account rejects that value but lacks the desired ratio/difference operations. A coherent operation-bearing probability account is still needed.
- [Baron 14](../notebooks/decision-dsl/theory-coverage/thinking-and-deciding/14_decision_analysis_and_values.ipynb): a changed raw price leaves the separately stored utility unchanged because the utility function is absent.
- [RWC 8](../notebooks/decision-dsl/theory-coverage/reasoning-with-concepts/08_analogies.ipynb): named part/whole fields accept a relation-breaking substitution because no part–whole semantics are enforced.
- [DQ 12](../notebooks/decision-dsl/theory-coverage/decision-quality/12_achieving_quality_in_strategic_decisions.ipynb): changing the adoption stage does not violate any modeled dialogue sequence, because stage names alone do not encode that sequence.

These are semantic-modeling gaps in the chosen accounts, not necessarily violations of their existing implementation contracts. Keeping them visible is more informative than counting accepted programs.

## Language features this review does not justify

This study does not establish a theory-backed need for every operator in the existing fixed library. Specialized vocabulary such as `smoke`, `visit` and `sibling-of`, and the detailed `autonomy`/institutional `validity` qualifications, are not substantively challenged here. They remain unreviewed extensions in this evidence set, not proven unnecessary or approved for removal. Likewise, this study does not exercise every geometric account or law. Coverage of the selected book requirements and justification of the entire language vocabulary are separate questions.

## Functional performance and evidence limits

{timing}

Working examples include Michael's rounded 328 versus 334 comparison and its 338 sensitivity variant, Amoco's projected 60 and 56 values, a noncompensatory threshold, unchanged fictional treatment after a probability update, circular hue comparison, and default revision. Intentional query failures and rejected malformed variants are retained as results. Mathematical checks compare selected numerical outputs with independent calculations; these checks do not generate semantic verdicts.

No human choice prediction, calibration, sample-generalization experiment, cognitive-model comparison, or training effect was measured. Authored controls cannot establish natural-case fidelity. Complete book examples with omitted relationships are labeled fragments, including the elective, house, office, Robin, public-good, generic and analogy specimens. Source omissions are distinguished from information the book supplied but the DSL lost.

## Bounded design questions to resolve next

1. How should frames, composed courses of action, conditional outcomes, information boundaries and decision stages relate without becoming opaque labels?
2. What shared contracts connect measurements to elicited values, align utility scales, condition probabilities, and apply time/risk transformations while preserving their assumptions?
3. Which relation and learning objects are necessary for analogy, generic contrast classes, induction and covariance-based conceptual accounts?
4. How should group authority, allocations, joint consequences and recurrent decision processes be represented beyond person-scoped fixed actions?

These are proposals for semantic review, not implemented grammar changes. The [framework checklist](DSL-COVERAGE-CHECKLIST.md) remains the boundary. Its 26 families are linked to this evidence but are not declared fully reviewed or covered. Freeze a complete eligible concept/problem inventory and its admission criteria before claiming that “most” of any book is represented.
'''
    (REF / "CHAPTER-COVERAGE-REPORT.md").write_text(text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()
    if args.workers < 1 or args.workers > 4:
        parser.error("Use one to four independent notebook workers.")
    for key, (_, _, count, _) in BOOKS.items():
        assert sorted(c["chapter"] for c in CASES if c["book"] == key) == list(range(1,count+1))
    cases = [enrich(c) for c in CASES]
    hashes = dependencies()
    BASE.mkdir(parents=True, exist_ok=True)
    paths = [build_notebook(c, hashes) for c in cases]
    baseline = {"version": "decision-v0.2", "date": DATE, "dependency_sha256": hashes,
                "sources": {c["source"]: c["source_sha256"] for c in cases},
                "racket_version": subprocess.run(["racket", "--version"], text=True, capture_output=True, check=True).stdout.strip(),
                "python_version": sys.version.split()[0],
                "notebook_kernel": "solveit", "concurrent_notebook_workers": args.workers,
                "dialogue": "Empty prompt and context adapter checked without a live backend request",
                "review": "same-author; selective requirements in all numbered chapters; not independent semantic admission"}
    (BASE / "FROZEN-BASELINE.json").write_text(json.dumps(baseline,indent=2,ensure_ascii=False)+'\n')
    ledger = [{k:v for k,v in c.items() if k not in {"program","variation","baseline_code"}} for c in cases]
    (BASE / "coverage.json").write_text(json.dumps(ledger,indent=2,ensure_ascii=False)+'\n')
    write_index(cases)
    write_matrix(cases)
    runs = []
    if args.execute:
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = {pool.submit(execute_notebook,p):p for p in paths}
            for future in as_completed(futures):
                row = future.result()
                runs.append(row)
                print(f'Executed {row["id"]}: original + counterfactual', flush=True)
        order = {c["id"]:i for i,c in enumerate(cases)}
        runs.sort(key=lambda r:order[r["id"]])
    (BASE / "execution-results.json").write_text(json.dumps(runs,indent=2,ensure_ascii=False)+'\n')
    write_report(cases,runs)
    print(f'Built {len(cases)} notebooks; {sum(len(c["requirements"]) for c in cases)} individually reviewed requirements; {len(runs)} notebooks executed.')


if __name__ == "__main__":
    main()
