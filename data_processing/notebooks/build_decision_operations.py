"""Build the current compact whole-DSL notebooks; --execute records fresh-kernel outputs."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

import nbformat as nb

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "learning/notebooks/decision-dsl/decision-v0.2"
OLD = ROOT / "learning/notebooks/decision-dsl/concepts-v0.2"
RUNTIME = ROOT / "lib/representation/decision-v0.2"

# Racket reads/forms the actual DSL; Python does no semantic translation or policy execution.
FORMAT = r'''
(require json racket/pretty (file "lib/representation/decision-v0.2/core.rkt"))
(define model (read-model))
(define profile? (equal? (vector-ref (current-command-line-arguments) 0) "profile"))
(define selected '(income16 adults satisfaction))
(define (keep? f)
  (or (not profile?)
      (match f
        [`(dimension ,id ,_ ...) (member id selected)]
        [`(bind ,id ,_) (member id '(observed-income16 observed-adults profile))]
        [`(query ,id ,_) (member id '(income-category income-order income-ratio resolution offered-answers))]
        [_ #t])))
(define forms
  (for/list ([f (cdddr model)] #:when (keep? f))
    (match f
      [`(bind profile (record (source ,s) ,fields ...)) #:when profile?
       `(bind profile (record (source ,s) ,@(filter (lambda(x)(member (car x) selected)) fields)))]
      [_ f])))
(define representation (filter (lambda(f)(not (eq? (car f) 'query))) forms))
(define queries (filter (lambda(f)(eq? (car f) 'query)) forms))
(parameterize ([pretty-print-columns 100])
  (write-json (hash 'representation (pretty-format (append (take model 3) representation) #:mode 'write)
                    'operations (string-join (map (lambda(f)(pretty-format f #:mode 'write))
                      (if profile? (append queries '((query absent-field (call view profile (label adults))))) queries)) "\n"))))
'''

LESSONS = [
    ("10_survey_profile", "Interpreted survey data", "survey/P0001.dsl",
     "Income brackets support ordering, while missing household size retains its survey tag. The offered answers have explicit meanings; absent process evidence leaves resolution unknown.",
     "GSS P0001 excerpt: two of its 20 source fields. All 30 complete profiles are in corpus/decision-v0.2/survey.", "profile"),
    ("11_satfin_policy", "An explicit financial satisfaction policy", "controls/satfin-hypothesis.dsl",
     "Domains interpret household circumstances; a coverage relation supplies the adequacy judgment. An ordered policy maps those judgments to meaningful alternatives. Unknown guards stop resolution. Computation does not assert adoption.",
     "Existing P0001-generated.json policy hypothesis and hypothetical circumstances; no observed reasoning or answer is used.", "full"),
    ("12_action_scope", "Actions, beliefs and commitments", "controls/action-scope.dsl",
     "A directive retains speaker, actor and activity. An event nested inside a belief is absent from reported occurrences. A committed response can be queried without executing it or resolving the choice.",
     "Authored scope control for the retained decision content library; not a natural decision case.", "full"),
    ("13_typed_uncertainty", "Quality, uncertainty and arithmetic", "controls/typed-uncertainty.dsl",
     "Decision content uses interpreted quantities. Difference preserves the change role across units; a finite distribution recognizes equivalent measurements as the same state. Neither measurement nor probability supplies a choice policy.",
     "Authored mathematical control; reserve support and probability masses are stipulated.", "full"),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    dependencies = [p for p in sorted(RUNTIME.glob("*")) if p.suffix in [".rkt", ".md"] and p.name != "tests.rkt"]
    dependencies += [ROOT / p for p in [
        "lib/representation/run.rkt", "lib/representation/concepts-v0.2/accounts.rkt",
        "lib/representation/concepts-v0.2/spaces.rkt", "lib/representation/concepts-v0.2/GRAMMAR.md",
        "lib/representation/decision-choice-r10-candidate/signatures.rkt",
        "data_processing/notebooks/decision_operations.py", "data_processing/notebooks/concept_operations.py",
        "design/decision-v0.2/REVIEW.md",
        "corpus/decision-v0.2/manifest.json", "learning/notebooks/decision-dsl/data/P0001-generated.json",
        "learning/notebooks/decision-dsl/data/satfin-question.json"]]
    hashes = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in dependencies}
    manifest = json.loads((ROOT / "corpus/decision-v0.2/manifest.json").read_text())
    hashes = {**manifest["source_sha256"], **manifest["runtime_sha256"], **hashes}

    def save(name, intro, representation, operations, source_hashes=None):
        cells = [nb.v4.new_markdown_cell(intro),
                 nb.v4.new_code_cell(f"%run ../../../../data_processing/notebooks/decision_operations.py {name}.ipynb"),
                 nb.v4.new_markdown_cell("## Representation"),
                 nb.v4.new_code_cell("%%racket --runner ../../../../lib/representation/run.rkt --source model_source --result representation\n"
                                     + representation, metadata={"tags": ["case-representation"]}),
                 nb.v4.new_markdown_cell("## Operations"),
                 nb.v4.new_code_cell("%%decision_ops\n" + operations, metadata={"tags": ["decision-operations"]})]
        notebook = nb.v4.new_notebook(cells=cells, metadata={
            "kernelspec": {"display_name": "SolveIt (GPT-5.6)", "language": "python", "name": "solveit"},
            "language_info": {"name": "python", "version": "3.12"},
            "decision_snapshot": {"version": "decision-v0.2", "date": "2026-09-20",
                                  "dependency_sha256": {**(source_hashes or {}), **hashes},
                                  "execution_mode": "offline", "live_backend_tested": False,
                                  "review": "design/decision-v0.2/REVIEW.md"}})
        path = BASE / f"{name}.ipynb"
        nb.write(notebook, path)
        if args.execute:
            from nbclient import NotebookClient
            NotebookClient(notebook, timeout=120, kernel_name="solveit",
                           resources={"metadata": {"path": str(BASE)}}).execute()
            nb.write(notebook, path)
        print(path.relative_to(ROOT), "executed" if args.execute else "built", flush=True)

    for path in sorted(OLD.glob("*.ipynb")):
        previous = nb.read(path, as_version=4)
        intro = previous.cells[0].source.replace("concepts-v0.2", "decision-v0.2")
        representation = previous.cells[3].source.split("\n", 1)[1]
        representation = representation.replace("(concept-model", "(decision-model", 1).replace('"concepts-v0.2"', '"decision-v0.2"', 1)
        operations = previous.cells[5].source.split("\n", 1)[1]
        source_hashes = previous.metadata["concept_snapshot"]["dependency_sha256"]
        save(path.stem, intro, representation, operations, source_hashes)
    for name, title, relative, explanation, source, mode in LESSONS:
        specimen = ROOT / "corpus/decision-v0.2" / relative
        run = subprocess.run(["racket", "-e", FORMAT, mode], input=specimen.read_text(),
                             text=True, capture_output=True, check=True, cwd=ROOT)
        forms = json.loads(run.stdout)
        intro = f"# {title}\n\n**decision-v0.2 · 20 September 2026.** {explanation}\n\n*Source: {source}*\n\nRun all with **SolveIt (GPT-5.6)**. Edit the DSL and rerun from the representation cell."
        save(name, intro, forms["representation"], forms["operations"],
             {str(specimen.relative_to(ROOT)): hashlib.sha256(specimen.read_bytes()).hexdigest()})


if __name__ == "__main__":
    main()
