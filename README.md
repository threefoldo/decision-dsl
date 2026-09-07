# Controllable AI-assisted research: samples from decision-dsl

This is a small extraction from my `llm-research` project: a research methodology, a notebook assistant, and two original research notebooks. I developed these while researching how to represent decisions. The recurring problem was keeping an agent's detailed work connected to the research question, while keeping enough of that work understandable to steer it.

The method combines autonomous research loops with explicit evidence gates and notebook checkpoints for human understanding. An agent can investigate a bounded question; a researcher can ask for an example, inspect its assumptions, change it, and redirect the work. These samples expose those mechanisms without including the complete research project.

## Start with the examples

| Original notebook | What to inspect | What runs locally |
| --- | --- | --- |
| [94 · Why does a numeric answer not prove a continuous DecisionProgram?](learning/notebooks/decision-dsl/94_numeric_answer_boundary.ipynb) | A published interest-rate decision does not reveal the complete decision rule. Three assistant checkpoints ask for prediction, explanation, and a counterexample. | Notebook setup and prompt-context capture; live assistant responses are optional. The semantic representation is explanatory text, not an executable economic model. |
| [1235 · A runnable chronology is not a represented act](learning/notebooks/decision-dsl/workflow-v2/1235_DT093_semantic_acceptance.ipynb) | A representation of Ford's pardon of Nixon parses successfully but omits the granting act and other required meaning. The notebook preserves the rejected specimen and its review. | The frozen parser, representation queries, and acceptance gate. Change the two labeled review claims: the recorded missing meanings still prevent acceptance. |

These are separate historical research artifacts, not a reconstructed transcript of a single agent session. Notebook 1235's judgments are preserved review inputs; rerunning its gate does not independently verify those judgments. The notebooks retain their original content and outputs.

## The supporting method and tool

- **Omega-factory research framework:** the [operating model](meta/operating_model.md), [human-directed round](framework/orchestrator/ROUND.md), and [agent loop](framework/orchestrator/LOOP.md) separate the research question, execution, evidence checking, and human review.
- **Six original agent skills:** [decompose, design nulls, run measurements, verify, synthesize, and triage feedback](framework/skills/README.md). They define procedures and output contracts for bounded investigation.
- **Evidence gate:** [gate_eval.py](framework/orchestrator/gate_eval.py) computes verdicts from recorded evidence and rules. Its existing self-test exercises rejection, repeated evidence, conflict, and other gate behavior. It does not establish the truth of submitted evidence or calibrate scientific confidence.
- **Notebook assistant:** [solveit.rkt](learning/notebooks/decision-dsl/solveit.rkt) passes saved cells preceding a question to an assistant and inserts a managed response cell. Generated code remains unexecuted for review. The [design note](learning/notebooks/decision-dsl/SOLVEIT.md) describes context selection and response handling.

The general evidence evaluator and notebook 1235's case-specific acceptance gate are different mechanisms. Both are included as original samples; they are not wired together into a new end-to-end application here.

## Run the extraction

The verified environment uses Python 3.12, Racket 9.2, and the IRacket Jupyter kernel. Install Racket and ZeroMQ first (`libzmq5` on Debian/Ubuntu), then:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-demo.txt
raco pkg install iracket
raco iracket install
python scripts/verify_demo.py
```

The verifier checks extraction hashes, runs the original evaluator self-test and notebook-assistant tests, and executes both notebooks in fresh kernels inside a temporary copy. It forces offline assistant mode, requires no model credentials, and leaves the extracted notebooks unchanged. Passing verifies execution and the recorded gate behavior, not the scientific adequacy of the DSL.

To explore the notebooks yourself:

```bash
SOLVEIT_OFFLINE=1 jupyter lab
```

Open either notebook from the table and select the **Racket** kernel. Notebook 1235 supports executable edits without an assistant. In notebook 94, offline prompts show that context capture works; they do not generate answers.

For live dialogue in notebook 94, the adapter uses an installed, authenticated **Claude CLI**. Start Jupyter with `SOLVEIT_OFFLINE` unset, save notebook edits before running a prompt, and reload the notebook when the adapter reports an inserted cell. The CLI receives preceding notebook content and is invoked with read-only repository tools. Live responses can vary and are not part of the offline verification. Keep an editable copy if you want to retain the extracted originals byte-for-byte.

## Extraction boundaries and provenance

[extraction-manifest.json](extraction-manifest.json) lists every copied file and its SHA-256. All listed files are unchanged copies from the `llm-research` working tree on September 7, 2026. This README, installation requirements, and verifier are new packaging. Original paths are retained so notebook imports and frozen dependency checks work.

The framework documents are selected research contracts. Their references to other research lines, the sibling `citations` repository, ledgers, and human briefing skills describe the original environment; those materials are outside this extraction. The full autonomous runtime is not bundled. The historical evidence schema uses `claim_id`, while the evaluator's fixtures use a `claims` list; these snapshots should not be treated as an integrated ingestion API.

The examples remain in their original decision-research domain. No biomedical example or domain-validation claim is included.

## Influences

The approach draws on [The Omega Project / AutoMath](https://github.com/the-omega-institute/automath), [Solveit](https://solve.it.com/), and my years of using [nbdev](https://nbdev.fast.ai/) for notebook-based development. “Omega-factory” is the local research framework's name. The files here are extracted from my implementation and research artifacts; those influences are credited separately.
