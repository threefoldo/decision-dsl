"""Build the P0001 review notebook. Run with --execute to retain fresh SolveIt outputs."""
import argparse
import hashlib
import json
from pathlib import Path
from textwrap import dedent

import nbformat as nb

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "learning/notebooks/decision-dsl"
DEST = BASE / "r01-samples/P0001-verify.ipynb"


def markdown(text):
    return nb.v4.new_markdown_cell(dedent(text).strip())


def code(text):
    return nb.v4.new_code_cell(dedent(text).strip())


def build():
    question = json.loads((BASE / "data/satfin-question.json").read_text())["question"]
    cells = [
        markdown("""
        # R01 · P0001: read the reasoning in the execution trace

        **2026-09-16 · authored policy hypothesis · choice-r10-candidate + native Racket.**
        Can we read the proposed reasoning, inspect the code that implements it, and see the same
        steps in the actual execution? This notebook makes that comparison for one GSS respondent.
        The execution trace is the program's reasoning process. The prose below is the intended
        process against which we test that trace.

        Use the global **SolveIt (GPT-5.6)** kernel and **Restart Kernel and Run All**. Racket and
        the local checkout are required. Execution is offline; no model calls are made. For questions,
        insert a cell anywhere with `%%prompt` on its first line and your question below it. The
        installed JupyterLab SolveIt extension supplies the preceding live cells to `gpt-5.6-sol`.
        This notebook contains no test-only prompt or context cells.
        """),
        markdown(f"""
        ## Question and answer choices

        **2021 General Social Survey, SATFIN, United States.** The local question snapshot cites
        physical page 233 of the 2021 GSS codebook.

        > {question['text']}

        | Code | Questionnaire answer | Program answer |
        | --- | --- | --- |
        | 1 | Pretty well satisfied | `pretty-well` |
        | 2 | More or less satisfied | `more-or-less` |
        | 3 | Not satisfied at all | `not-satisfied` |

        `unresolved` is the program's missing-information result, not a fourth questionnaire answer.
        The actual respondent answer appears after execution, and is never sent to Racket.
        """),
        code("""
        from pathlib import Path
        import json, sys
        from IPython.display import Markdown, display

        here = Path.cwd().resolve()
        ROOT = next((p for p in (here, *here.parents)
                     if (p / "corpus/R01").is_dir()
                     and (p / "lib/representation/r01-process-trace.rkt").is_file()), None)
        if ROOT is None:
            raise RuntimeError(f"Open this notebook inside the decision-dsl checkout; current directory: {here}")
        if get_ipython().find_cell_magic("racket") is None:
            raise RuntimeError("Select the installed SolveIt kernel to run native %%racket cells.")
        sys.path.insert(0, str(ROOT / "data_processing/notebooks"))
        from r01_review import show_persona, show_trace, compare_trace, show_trials, run_same_cell, table

        DATA = ROOT / "learning/notebooks/decision-dsl/data"
        case = json.loads((ROOT / "corpus/R01/round-01/cases/P0001.json").read_text())
        generated = json.loads((DATA / "P0001-generated.json").read_text())
        questionnaire = json.loads((DATA / "satfin-question.json").read_text())
        run_request = json.dumps({"root": str(ROOT)})
        print("Loaded P0001 inputs from", ROOT)
        """),
        markdown("""
        ## Persona: what the survey actually supplies

        P0001 is a **68-year-old married male respondent**, working full time, with a bachelor's
        degree and recorded total family income of **$60,000–$74,999**. He reports that losing his
        job is not too likely, finding an equally good job is not easy, and his financial situation
        has stayed the same. These are survey reports; they do not establish savings or bill payments.

        All available background fields and missing values follow. The source supplies **no causal
        explanation, think-aloud account, reserve balance, or interruption history**. The complete
        background is loaded into the program; age and sex label the respondent. The current policy
        does not infer a decision from demographics. Its decision inputs are the explicit hypothetical
        circumstances in the next section.
        """),
        code('show_persona(case, questionnaire["field_labels"])'),
        markdown("""
        ## Added circumstances and proposed reasoning

        The existing `P0001-generated.json` is labeled **hypothesis: illustrative policy probe**.
        It supplies three circumstances, none observed in this GSS row:

        | Program input | Meaning | Baseline value | Evidence status |
        | --- | --- | --- | --- |
        | `essential_bills_paid` | Essential household expenses are currently covered | true | authored hypothesis |
        | `reserve_months` | Reserves expressed as months of essential spending | 2 | authored hypothesis |
        | `interruption_months` | Reference duration of a harmful income interruption | 4 | authored hypothesis |

        The earlier generated account calls the interruption the longest remembered harmful
        interruption. There is no event history from which to compute that maximum. This program
        uses the supplied four-month benchmark; it does not reconstruct a memory.

        **Intended reasoning, in priority order:**

        1. **R1 — current essentials first.** If essential bills are unpaid, choose *not satisfied*
           and stop without evaluating reserves. If bill-payment status is unknown, stop unresolved.
           If bills are paid, continue to R2.
        2. **R2 — ability to withstand the reference interruption.** Compare reserve months with
           interruption months. Equal coverage is sufficient (`>=`). If reserves cover it, choose
           *pretty well satisfied* and stop. If either quantity is unknown, stop unresolved.
        3. **R3 — current needs met, but insufficient buffer.** If bills are paid and reserves fall
           short, choose *more or less satisfied* and stop.

        **Baseline test description, written before the execution below:** bills are paid, so
        continue. Two months of reserves do not cover a four-month interruption. Select
        *more or less satisfied* and stop. The expected route is R1 → R2 → R3.

        These are proposed policies, not a quotation or recovered account from the respondent.
        """),
        code("""
        table(["Loaded hypothetical input", "Value"],
              [(key, generated[key]) for key in
               ("essential_bills_paid", "reserve_months", "interruption_months")])
        print("Provenance:", generated["status"], "—", generated["basis"])
        """),
        markdown("""
        ## Essential executable decision code

        The next cell is the actual editable Racket program. The `decision` block uses the frozen
        r10 grammar for named inputs, quantities, predicates, and alternatives. The `cond` below it
        implements the proposed rule order in native Racket. **r10 does not itself provide a choice
        resolver**; no new DSL keyword is being implied. The `?` option bodies retain the missing
        semantic representation of the satisfaction categories; their meanings remain in the
        questionnaire above.

        `check!` evaluates the named r10 expression and records the value it returns. `choose!`
        records the selected label and terminates this path. Their shared helper loads data and
        records events; every branch that decides the answer is visible below. The trace contains
        only executed steps, in execution order. It is not a separate LLM explanation.

        The cell reads the external JSON inputs. The retained Python value `decision_source` is
        captured from this live Racket cell so later experiments run exactly the code you executed,
        including unsaved edits. Python only presents and compares the results.
        """),
        code("%%racket --input run_request --source decision_source --result execution\n"
             + (BASE / "programs/P0001.rkt").read_text()),
        code("show_trace(execution)"),
        markdown("""
        ## Compare the test description with the executed reasoning

        The expectation below is a separate test specification. It is not passed to the program
        and is not constructed from its output. The comparison checks order, rule, operation,
        actual expanded operands, evaluated value, and stopping selection. A matching final label
        with a different route still produces a difference here.
        """),
        code("""
        expected_steps = [
            {"text": "Bills are paid; R1 continues to the reserve check.",
             "event": {"rule": "R1", "operation": "evaluate", "term": "bills-paid",
                       "expression": "#t", "value": True}},
            {"text": "2 months do not cover 4 months; R2 evaluates false.",
             "event": {"rule": "R2", "operation": "evaluate", "term": "reserve-covers",
                       "expression": "(>= (quantity 2 month) (quantity 4 month))", "value": False}},
            {"text": "R3 chooses more-or-less and stops.",
             "event": {"rule": "R3", "operation": "select-and-stop", "answer": "more-or-less"}},
        ]
        trace_matches_description = compare_trace(execution, expected_steps)
        print("Trace matches the stated test:", trace_matches_description)
        """),
        markdown("""
        ## Compare with the actual survey response

        Only now load the separate recorded answer for comparison. A match establishes agreement
        under this hypothetical policy. The author had seen the response during earlier work, so
        this is not a blind prediction experiment even though the answer is excluded from execution.
        """),
        code("""
        heldout = [json.loads(line) for line in
                   (ROOT / "corpus/R01/round-01/answers-heldout.jsonl").read_text().splitlines()]
        human_code = next(row["satfin"] for row in heldout if row["id"] == "P0001")
        labels = {1: "pretty-well", 2: "more-or-less", 3: "not-satisfied"}
        table(["Comparison", "Value"], [
            ("Executed policy answer", execution["answer"]),
            ("Recorded human answer", f"{human_code}: {labels[human_code]}"),
            ("Answer agreement", execution["answer"] == labels[human_code]),
            ("Text/trace agreement", trace_matches_description),
        ])
        """),
        markdown("""
        ## Change a condition and predict the trace

        Edit `overrides` below, then run the cell. The external persona files stay intact. The
        executed Racket cell above is reused automatically; no string replacement or new answer
        formula is involved. After changing the Racket code, rerun that cell before rerunning a trial.

        **Try reserve = 4.** R1 should remain true; the comparison should become `4 >= 4`, true;
        R2 should choose *pretty well satisfied* and stop. R3 should not run. Next try
        `essential_bills_paid = False`: R1 should stop with *not satisfied*, without comparing reserves.
        `None` means a missing input and must remain unknown, not become false or zero.
        """),
        code("""
        overrides = {"reserve_months": 4}  # Edit these circumstances, then run this cell.
        trial = run_same_cell(get_ipython(), decision_source, ROOT, overrides)
        show_trace(trial)
        """),
        markdown("""
        ## Boundary tests for the same process

        These tests check both the answer and the evaluated route. The equality test detects the
        earlier `>`/`>=` discrepancy: two months versus four cannot reveal it, but four versus four
        can. The unpaid-bills test uses ample reserves to check rule priority. Missing reserves must
        not block a decision once unpaid essentials have already determined the result.
        """),
        code("""
        r1 = "R1:evaluate"
        r2 = "R2:evaluate"
        tests = [
            ("Original hypothesis: insufficient buffer", {}, "more-or-less",
             [r1, r2, "R3:select-and-stop"]),
            ("Equal reserves cover the interruption", {"reserve_months": 4}, "pretty-well",
             [r1, r2, "R2:select-and-stop"]),
            ("Unpaid essentials take priority over ample reserves",
             {"essential_bills_paid": False, "reserve_months": 10}, "not-satisfied",
             [r1, "R1:select-and-stop"]),
            ("Missing reserves prevent the coverage decision", {"reserve_months": None}, "unresolved",
             [r1, r2, "R2-missing:select-and-stop"]),
            ("Missing bill-payment status stops first", {"essential_bills_paid": None}, "unresolved",
             [r1, "R1-missing:select-and-stop"]),
            ("Unpaid bills resolve even with missing reserves",
             {"essential_bills_paid": False, "reserve_months": None}, "not-satisfied",
             [r1, "R1:select-and-stop"]),
        ]
        checks = show_trials(get_ipython(), decision_source, ROOT, tests)
        print("Tests whose answers and routes match:", sum(row["matches"] for row in checks), "/", len(checks))
        """),
        markdown("""
        ## Codex evaluation against the original source

        **Source boundary:** the complete P0001 background packet from the 2021 GSS selection, the
        local SATFIN question/codebook snapshot, and the separate observed answer. The survey provides
        no decision-process account. Review: 2026-09-16; Codex is also the author, not an independent
        reviewer. Grammar scope: `choice-r10-candidate`, plus the visible native Racket policy.

        **Preserved:** question, answer labels, recorded background, missingness, and separation of
        comparison answers from executable inputs. The trace exposes the actual predicates, operands,
        order and stopping behavior of this candidate. Equality and unknown handling can be checked
        through meaningful edits.

        **Added:** bill-payment status, reserves, interruption benchmark, their interpretation, and all
        three choice policies are authored hypotheses. No source supports the proposed remembered
        experience, the priority of essentials, or this respondent's use of a coverage threshold.
        Demographics identify the person but do not drive this policy. The r10 option bodies still
        lack a semantic encoding of financial satisfaction; native Racket supplies selection behavior.

        **What the example establishes:** the visible proposed process can be executed and its trace
        compared with a separately stated test description. The original circumstances produce
        *more-or-less*, agreeing with the observed code 2. That does not identify the person's actual
        reasoning: a constant-answer program could match that one answer while failing the changed
        circumstances. The boundary tests challenge execution of the hypothesis, not its human fidelity.

        The simplest adequate implementation of this policy is a short Racket conditional. The r10
        representation contributes named, unit-checked quantities and predicates; this case does not
        establish that it offers a better model of the respondent. Further source-grounded experience
        or reasoning evidence is needed to accept it as a representation of that person.
        """),
    ]
    notebook = nb.v4.new_notebook(cells=cells)
    notebook.metadata.kernelspec = {"display_name": "SolveIt (GPT-5.6)", "language": "python", "name": "solveit"}
    paths = [
        "corpus/R01/round-01/cases/P0001.json",
        "corpus/R01/round-01/answers-heldout.jsonl",
        "learning/notebooks/decision-dsl/data/P0001-generated.json",
        "learning/notebooks/decision-dsl/data/satfin-question.json",
        "lib/representation/r01-process-trace.rkt",
        "lib/representation/decision-choice-r10-candidate/core.rkt",
        "lib/representation/decision-choice-r10-candidate/signatures.rkt",
        "data_processing/notebooks/r01_review.py",
        "learning/notebooks/decision-dsl/programs/P0001.rkt",
    ]
    notebook.metadata["r01_snapshot"] = {
        "version": "visible-process-trace-v1", "date": "2026-09-16",
        "input_and_code_sha256": {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in paths},
        "note": "Provenance snapshot, not a guard against intentional editable code or input changes.",
    }
    notebook.cells[8].metadata["tags"] = ["case-representation", "authored-hypothesis"]
    return notebook


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    notebook = build()
    if args.execute:
        from nbclient import NotebookClient
        NotebookClient(notebook, timeout=90, kernel_name="solveit",
                       resources={"metadata": {"path": str(DEST.parent)}}).execute()
    nb.validate(notebook)
    nb.write(notebook, DEST)
    print(DEST)
