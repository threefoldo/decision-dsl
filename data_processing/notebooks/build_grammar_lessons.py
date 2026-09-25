"""Build an ordered notebook course for the existing decision-v0.2 grammar."""
import argparse
import hashlib
from pathlib import Path
from textwrap import indent

import nbformat as nb

from grammar_lessons import LESSONS
from grammar_teaching import TEACHING, EXPLANATION_ANSWERS

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "learning/notebooks/decision-dsl/grammar-v0.2"
RUNTIME = ROOT / "lib/representation/decision-v0.2"


def questions_markdown(teaching, keys):
    blocks = []
    for key in keys:
        question = teaching["checks"][key]
        blocks.append(f'**{key.capitalize()}: {question["prompt"]}**\n\n'
                      + '\n'.join(f'- **{letter}.** {answer}' for letter, answer in question["options"].items()))
    return '\n\n'.join(blocks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--lesson", help="Build just the lesson with this two-digit prefix.")
    args = parser.parse_args()
    BASE.mkdir(parents=True, exist_ok=True)
    dependencies = [p for p in sorted(RUNTIME.glob("*")) if p.suffix in [".rkt", ".md"] and p.name != "tests.rkt"]
    dependencies += [ROOT / p for p in [
        "lib/representation/run.rkt", "lib/representation/concepts-v0.2/accounts.rkt",
        "lib/representation/concepts-v0.2/spaces.rkt", "lib/representation/concepts-v0.2/GRAMMAR.md",
        "lib/representation/decision-choice-r10-candidate/signatures.rkt",
        "data_processing/notebooks/grammar_notebook.py", "data_processing/notebooks/grammar_lessons.py",
        "data_processing/notebooks/grammar_teaching.py",
        "data_processing/notebooks/decision_operations.py", "data_processing/notebooks/concept_operations.py"]]
    hashes = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in dependencies}
    for index, lesson in enumerate(LESSONS):
        if args.lesson and not lesson["slug"].startswith(args.lesson + "_"):
            continue
        name = lesson["slug"]
        teaching = TEACHING[index + 1]
        navigation = []
        if index:
            navigation.append(f'[← {index:02d}](./{LESSONS[index - 1]["slug"]}.ipynb)')
        navigation.append('[Course index](README.md)')
        if index + 1 < len(LESSONS):
            navigation.append(f'[{index + 2:02d} →](./{LESSONS[index + 1]["slug"]}.ipynb)')
        intro = (f'# {index + 1:02d} · {lesson["title"]}\n\n'
                 f'**decision-v0.2 · 20 September 2026 · implemented candidate**\n\n'
                 f'**What you will learn:** {teaching["goal"]}\n\n'
                 f'**{lesson["question"]}**\n\n{lesson["situation"]}\n\n'
                 'Read one section at a time. Stop at each question before looking at the outputs or worked answers. '
                 'You can read the saved explanation and results without running anything.\n\n' + ' · '.join(navigation))
        terms = ('### Small reference for this example\n\n| Form | Meaning here |\n|---|---|\n'
                 + '\n'.join(f'| `{form}` | {meaning} |' for form, meaning in lesson["terms"]))
        model_id = 'lesson-' + name.replace('_', '-')
        model = f'(decision-model {model_id} (version "decision-v0.2")\n' + indent(lesson["representation"], '  ') + '\n)'
        cells = [nb.v4.new_markdown_cell(intro),
                 nb.v4.new_markdown_cell('## Understand the idea before the code\n\n' + teaching["explanation"]),
                 nb.v4.new_markdown_cell('## Run the example\n\n'
                     'Select **SolveIt (GPT-5.6)**. Run each code cell with **Shift+Enter**, starting with setup below. '
                     'The `%run` line loads the notebook commands; the `%%racket` line sends the following DSL to its runtime. '
                     'These command lines are notebook controls, not part of the DSL. The example and answer checks work offline. '
                     'Restart & Run All replays the saved lesson, but for studying, pause to answer before continuing.'),
                 nb.v4.new_code_cell(f'%run ../../../../data_processing/notebooks/grammar_notebook.py {name}.ipynb'),
                 nb.v4.new_markdown_cell('### Representation\n\n'
                     'This complete model supplies the meanings and values used below. Running it checks the declarations; '
                     'it does not yet run the queries in the later operations cell. Read the nested forms from the inside out.'),
                 nb.v4.new_code_cell('%%racket --runner ../../../../lib/representation/run.rkt --source model_source --result representation\n' + model,
                                     metadata={"tags": ["case-representation"]}),
                 nb.v4.new_markdown_cell(terms),
                 nb.v4.new_markdown_cell('## Predict before running the operations\n\n'
                     + questions_markdown(teaching, ['prediction'])
                     + '\n\nReplace `?` with **A**, **B** or **C** in the next cell, then run it for feedback. '
                     'The letter can be unquoted: this is an answer form, not Python. '
                     'Checks refer to the stated question, not to any later edits you make to the DSL.'),
                 nb.v4.new_code_cell('%%check_understanding\nprediction = ?', metadata={"tags": ["learner-answer"]}),
                 nb.v4.new_markdown_cell('### Operations\n\n'
                     'Run this cell and compare its output with your prediction. `%%grammar_ops` appends these bindings and queries '
                     'to the live model above. Each output row is named by its `query`. '
                     'An invalid or unsupported result is an intentional example to explain, not a failed notebook.'),
                 nb.v4.new_code_cell('%%grammar_ops\n' + lesson["operations"], metadata={"tags": ["grammar-operations"]})]
        if lesson["trace"]:
            cells.append(nb.v4.new_code_cell('%grammar_trace ' + lesson["trace"]))
        cells.append(nb.v4.new_markdown_cell('## Why that result follows\n\n' + teaching["walk"]))
        cells.append(nb.v4.new_markdown_cell('**Optional question at this point:** add your question after `%prompt` below; '
            'for example, `%prompt Walk me through the operation above and ask me one question about it.` '
            'An empty `%prompt` makes no model call. The worked explanation remains available without dialogue.'))
        cells.append(nb.v4.new_code_cell('%prompt', metadata={"tags": ["learner-dialogue"]}))
        cells.append(nb.v4.new_markdown_cell('## Check the distinction, then transfer it\n\n'
            + questions_markdown(teaching, ['diagnosis', 'transfer'])
            + '\n\nWrite both answers below before trying the edit. If feedback says **Reconsider**, '
              'use its reason to revise your explanation, then try again. A correct letter checks a prediction; '
              'the explanation exercise below checks whether you can account for it.'))
        cells.append(nb.v4.new_code_cell('%%check_understanding\ndiagnosis = ?\ntransfer = ?', metadata={"tags": ["learner-answer"]}))
        cells.append(nb.v4.new_markdown_cell('## Test your prediction by editing the DSL\n\n' + teaching["experiment"]
            + '\n\nChange one thing at a time. After a representation edit, rerun that cell and the operations; '
              'after an operations-only edit, rerun operations. Compare the named output before and after, then restore the original '
              'if continuing with the original questions. Save to keep your edits and outputs.'))
        cells.append(nb.v4.new_markdown_cell('## Explain it without the code\n\n' + teaching["teachback"]
            + '\n\nDouble-click the Markdown cell below and write your explanation before reading the worked answers. '
              'Include an input, the rule that acts on it, and a result; naming the keyword alone is not enough.'))
        cells.append(nb.v4.new_markdown_cell('**My explanation:**\n\n_Write your reasoning here._\n\n'
            '**What changed in my experiment, and why:**\n\n_Write the before/after result and the reason._',
            metadata={"tags": ["learner-response"]}))
        answers = []
        for key, q in teaching["checks"].items():
            answers.append(f'**{key.capitalize()} — {q["correct"]}.** {q["explanations"][q["correct"]]}')
        cells.append(nb.v4.new_markdown_cell('## Worked answers and how to check your explanation\n\n'
            + '\n\n'.join(answers)
            + '\n\n**One possible explanation in ordinary language:**\n\n' + EXPLANATION_ANSWERS[index + 1]
            + '\n\nCompare your explanation with the numbered reasoning in **Why that result follows**. '
              'You should be able to identify the relevant inputs, trace the deciding step, explain the failed alternative, '
              'and account for the changed result after your edit. If a step is missing, revisit that step and try a fresh example '
              'before moving to the next lesson. The answer checker does not grade your prose or certify understanding.'))
        cells.append(nb.v4.new_markdown_cell('**Ask about your own explanation:** use the question cell below, for example '
            '`%prompt Compare my explanation above with the worked example. Point out one gap, then ask me a transfer question.` '
            'You can also insert a question cell anywhere. `%context` previews the live preceding cells and text outputs, including '
            'unsaved edits. Rerun changed calculations so their outputs are current. If context is missing, use `%solveit` and '
            'the JupyterLab command **SolveIt: Connect current notebook**. Dialogue uses `gpt-5.6-sol`; '
            'registration and context handling were checked locally, but a live backend call was not tested.'))
        cells.append(nb.v4.new_code_cell('%prompt', metadata={"tags": ["learner-dialogue"]}))
        sources = lesson["sources"]
        provenance = lesson["source"]
        if sources:
            provenance += ': ' + ', '.join(f'[{Path(p).name}](../../../../{p})' for p in sources)
        cells.append(nb.v4.new_markdown_cell('## Meaning and source boundary\n\n'
            + lesson["boundary"] + '\n\n*Source: ' + provenance + '.*'))
        source_hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in sources}
        notebook = nb.v4.new_notebook(cells=cells, metadata={
            "kernelspec": {"display_name": "SolveIt (GPT-5.6)", "language": "python", "name": "solveit"},
            "language_info": {"name": "python", "version": "3.12"},
            "grammar_snapshot": {"version": "decision-v0.2", "date": "2026-09-20", "lesson": index + 1,
                                 "source_kind": "survey-excerpt" if sources else "authored-control",
                                 "review_mode": "same-author grammar and source comparison; no independent semantic admission",
                                 "teaching_revision": "worked-explanations-and-feedback",
                                 "dependency_sha256": {**hashes, **source_hashes},
                                 "execution_mode": "offline", "live_backend_tested": False}})
        path = BASE / f'{name}.ipynb'
        nb.write(notebook, path)
        if args.execute:
            from nbclient import NotebookClient
            NotebookClient(notebook, timeout=120, kernel_name="solveit",
                           resources={"metadata": {"path": str(BASE)}}).execute()
            nb.write(notebook, path)
        print(path.relative_to(ROOT), 'executed' if args.execute else 'built', flush=True)


if __name__ == "__main__":
    main()
