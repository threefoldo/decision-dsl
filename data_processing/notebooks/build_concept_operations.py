"""Build compact concept representations and operation notebooks; --execute saves outputs."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

import nbformat as nb

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "learning/notebooks/decision-dsl/concepts-v0.2"
RUNTIME = ROOT / "lib/representation/concepts-v0.2"

# Racket reads and formats the actual model. Python only selects presentation forms.
FORMAT = r'''
(require json racket/pretty (file "lib/representation/concepts-v0.2/core.rkt"))
(define options (string->jsexpr (vector-ref (current-command-line-arguments) 0)))
(define model (read-model))
(define forms (cdddr model))
(define (named? form key)
  (member (symbol->string (second form)) (hash-ref options key)))
(define (operation? form)
  (or (eq? (first form) 'query)
      (and (eq? (first form) 'bind) (list? (third form)) (eq? (first (third form)) 'call))))
(define declarations (filter (lambda (f) (and (not (operation? f)) (not (named? f 'omit)))) forms))
(define operations (filter (lambda (f) (and (operation? f)
  (or (not (eq? (first f) 'query)) (named? f 'queries)))) forms))
(parameterize ([pretty-print-columns 96])
  (write-json (hash 'representation (pretty-format (append (take model 3) declarations) #:mode 'write)
                    'operations (string-join (map (lambda (f) (pretty-format f #:mode 'write)) operations) "\n"))))
'''

# title, specimen, one essential explanation, source boundary, displayed queries, omitted declarations
LESSONS = [
    ("06_color_regions", "Color regions", "color",
     "A red property owns assessment and refinement; an explicit geometry compares colors. Unknown saturation leaves redness unresolved until a measurement restricts it.",
     "Authored coordinates and boundaries; Reasoning with Concepts, ch. 2, pp. 14–15.",
     ["west-red", "east-red", "separation", "missing-red", "arc-red", "measured-red", "retained-description"], []),
    ("07_fruit_similarity", "Fruit similarity", "fruit",
     "Geometry combines licensed dimension gaps using explicit salience weights. Similarity to an apple prototype, attributed APPLE membership, and characteristic sweetness are separate operations.",
     "Authored coordinates and weights; Reasoning with Concepts, ch. 2, pp. 23–26.",
     ["tomato-appearance", "date-appearance", "tomato-dessert", "date-dessert", "atypical-distance", "attributed-apple", "geometric-apple", "recipe-class", "sweetness-expectation"], []),
    ("08_concept_composition", "Concept composition", "composition",
     "Regions support intersection, exact union, projection and subset. Forgetting the banana template's color permits an imagined purple variant; the new region is no longer a subtype of the original template.",
     "Authored crisp regions inspired by Bechberger and Kühnberger (2018), §§2.3 and 4; not a fuzzy-model replication.",
     ["intersection-region", "green-member", "specialization", "empty-intersection", "failed-conjunction", "projected-region", "purple-repaired", "changed-class", "disjunctive-member", "hull-error"], []),
    ("09_bird_expectations", "Bird expectations", "birds",
     "Attributed category inclusion is transitive. More specific defaults override ancestors; observations can defeat expectations. Refining conflicting observations preserves an empty information state.",
     "Authored individuals and explicit specificity policy; Reasoning with Concepts, ch. 3, pp. 39–40, and ch. 5, pp. 67, 70–71.",
     ["bird-default", "penguin-default", "remains-bird", "remains-animal", "geometric-membership", "observation-defeats-default", "observed-still-bird", "conflicting-evidence", "original-unchanged"], []),
    ("01_hue_operations", "Hue operations", "hue",
     "Circular hue licenses gap, rotation and shortest-arc midpoint. The color domain governs applicability: an achromatic hue is inapplicable, while an unmeasured chromatic hue is unknown. Projection records discarded dimensions.",
     "Authored operation examples; Reasoning with Concepts, ch. 2, pp. 14–16.",
     ["gap", "midpoint", "rotated-gap", "antipodes", "ambiguous-composition", "achromatic", "missing-hue", "invalid-joint-state", "color-mix"], ["grade"]),
    ("02_affine_temperature", "Temperature positions and changes", "temperature",
     "An affine account distinguishes positions from changes. Difference, shift and interpolation preserve meaning under unit conversion; addition or ratios of positions are not supplied.",
     "Authored affine example from concept proposal 0.2; not a worked example in the book.",
     ["change-C", "change-F", "position-F", "shift", "interpolate-then-convert", "convert-then-interpolate", "add-positions", "shift-by-position", "thermal-mixture"], ["time"]),
    ("03_volume_process", "Volume conservation", "transfer",
     "The transfer model predicts conserved volume only when all prerequisites hold. A prediction is not an occurrence. Height has an explicit semantic contract but no geometry implementation.",
     "Authored quantity and process conditions; pouring motivates the distinction in Reasoning with Concepts, ch. 2, p. 14.",
     ["converted", "prediction", "missing-condition", "leaking-transfer", "new-height", "original-after-prediction"], []),
    ("04_apple_expectations", "Apple expectations", "apple",
     "A concept's color–taste association supports a qualitative sourness expectation. A sweet observation defeats that expectation while preserving the attributed APPLE category and original observations.",
     "Authored instance and later observation; Reasoning with Concepts, ch. 5, §5.4.3, pp. 71–72.",
     ["expectation", "revised-expectation", "original-expectation", "conflicting-observation", "unsupported-probability"], []),
    ("05_contextual_properties", "Contextual reserve properties", "reserves",
     "An explicit duration alignment generates adequacy properties. Assessment of [3,5] against four months is unresolved; accepted evidence refines it to [4,5]. A six-month context changes the property, not the observed reserves.",
     "Authored theoretical control from proposal 0.2; no observed financial case or decision policy.",
     ["low", "boundary", "partial", "refined", "refined-assessment", "new-context", "original-after-context-change", "contradictory-refinement", "unit-aligned", "unlicensed-cross-quality"], []),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    dependencies = [*sorted(RUNTIME.glob("*.rkt")), RUNTIME / "GRAMMAR.md",
                    ROOT / "data_processing/notebooks/concept_operations.py",
                    ROOT / "design/concepts-v0.2/SOURCES.json",
                    ROOT / "learning/reference/Concept operations/SOURCES.json"]
    dependencies += [ROOT / "learning/reference/Reasoning with Concepts" / name
                     for name in ["Conceptual Spaces as a Framework.pdf", "c002200_9780262053419.pdf", "c003300_9780262053419.pdf"]]
    dependencies.append(ROOT / "learning/reference/Concept operations/Bechberger-Kuehnberger-2018.pdf")
    dependencies = [p for p in dependencies if p.name not in {"tests.rkt", "sample-tests.rkt"}]
    hashes = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in dependencies}
    for name, title, specimen, explanation, source, queries, omit in LESSONS:
        formatted = subprocess.run(["racket", "-e", FORMAT, json.dumps({"queries": queries, "omit": omit})],
                                   input=(BASE / f"{specimen}.concept").read_text(), text=True,
                                   capture_output=True, check=True, cwd=ROOT)
        forms = json.loads(formatted.stdout)
        cells = [
            nb.v4.new_markdown_cell(f"# {title}\n\n**concepts-v0.2 · 20 September 2026.** {explanation}\n\n"
                                   f"*Source: {source}*\n\nRun all with **SolveIt (GPT-5.6)**. Edit the DSL and rerun from the representation cell."),
            nb.v4.new_code_cell(f"%run ../../../../data_processing/notebooks/concept_operations.py {name}.ipynb"),
            nb.v4.new_markdown_cell("## Concept representation"),
            nb.v4.new_code_cell("%%racket --runner ../../../../lib/representation/concepts-v0.2/run.rkt --source model_source --result representation\n"
                                + forms["representation"], metadata={"tags": ["case-representation"]}),
            nb.v4.new_markdown_cell("## Operations"),
            nb.v4.new_code_cell("%%concept_ops\n" + forms["operations"], metadata={"tags": ["concept-operations"]}),
        ]
        notebook = nb.v4.new_notebook(cells=cells, metadata={
            "kernelspec": {"display_name": "SolveIt (GPT-5.6)", "language": "python", "name": "solveit"},
            "language_info": {"name": "python", "version": "3.12"},
            "concept_snapshot": {"version": "concepts-v0.2", "date": "2026-09-20", "specimen": specimen,
                                 "maturity": "bounded candidate; authored control", "dependency_sha256": hashes,
                                 "execution_mode": "offline", "live_backend_tested": False,
                                 "source_review": "design/concepts-v0.2/NOTEBOOK-REVIEWS.md"},
        })
        path = BASE / f"{name}.ipynb"
        nb.write(notebook, path)
        if args.execute:
            from nbclient import NotebookClient
            NotebookClient(notebook, timeout=120, kernel_name="solveit",
                           resources={"metadata": {"path": str(BASE)}}).execute()
            nb.write(notebook, path)
        print(path.relative_to(ROOT), "executed" if args.execute else "built", flush=True)


if __name__ == "__main__":
    main()
