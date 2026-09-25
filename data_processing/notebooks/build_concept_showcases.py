"""Build four concept DSL lessons; --execute retains fresh offline SolveIt outputs.

Rebuilding replaces the authored notebooks. Notebook edits run live through %%racket;
the .concept files are the published starting specimens, not hidden execution inputs.
"""
import argparse
import hashlib
from pathlib import Path
from pprint import pformat
from textwrap import dedent

import nbformat as nb

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "learning/notebooks/decision-dsl/concepts-v0.1"
RUNTIME = ROOT / "lib/representation/concepts-v0.1"


def md(text):
    return nb.v4.new_markdown_cell(dedent(text).strip())


def code(text):
    return nb.v4.new_code_cell(dedent(text).strip())


def intro(title, question, evidence):
    return md(f"""
    # {title}

    **19 September 2026 · concepts-v0.1 · executable candidate DSL.**
    {question}

    {evidence}

    This implements a bounded part of [concept design 0.1](../../../../CONCEPT-MODEL.md)
    in a separate candidate language. Frozen choice-r10 and R01 remain unchanged. The
    new keywords below have a real parser/evaluator; they are not supported r10 forms.
    The [candidate grammar](../../../../lib/representation/concepts-v0.1/GRAMMAR.md)
    specifies the shared operation contracts and limits.
    The displayed DSL is the complete model that runs. Python only transports results and
    draws figures. Read the example first, predict, then run and edit it.
    """)


def setup():
    paths = [RUNTIME / name for name in ["core.rkt", "run.rkt", "GRAMMAR.md"]]
    paths.append(ROOT / "data_processing/notebooks/concept_showcase.py")
    paths.append(ROOT / "learning/reference/Concept operations/SOURCES.json")
    hashes = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    usage = md("""
    Use **SolveIt (GPT-5.6)** and **Restart Kernel and Run All** in this checkout. Python,
    matplotlib, and Racket are required. Replay is offline. The native `%%racket` cell sends
    its visible text to the pinned candidate reader; `--source model_source` retains that
    live text, including edits, for subsequent experiments. Run from that cell downward
    after editing the DSL. A `.concept` file alongside the notebook supplies its original
    specimen but is not secretly reloaded during execution.

    Empty `%prompt` cells display usage and make no model call. To ask, insert `%%prompt`
    on the first line and your question below. SolveIt sends preceding live cells and text
    outputs, including unsaved edits, to `gpt-5.6-sol`; it does not send figure pixels.
    Rerun changed calculations before asking. `%context` previews the context; `%solveit`
    reports the connection. The JupyterLab command **SolveIt: Connect current notebook**
    can reconnect the extension. Registration, empty prompts, and context handling were
    tested locally; the browser connection and live model backend were not tested.
    Clear populated questions before another offline Run All. Replies are discussion,
    not source evidence. All worked explanations below are available without a model.
    """)
    source = dedent("""
    from pathlib import Path
    import hashlib, inspect, platform, shutil, subprocess, sys
    from importlib.metadata import version
    import matplotlib.pyplot as plt
    import numpy as np

    here = Path.cwd().resolve()
    ROOT = next((p for p in (here, *here.parents)
                 if (p / "lib/representation/concepts-v0.1/core.rkt").is_file()), None)
    if ROOT is None:
        raise RuntimeError("Open this notebook inside the decision-dsl checkout.")
    if not shutil.which("racket"):
        raise RuntimeError("Racket is required for these DSL operations.")
    if get_ipython().find_cell_magic("racket") is None or get_ipython().find_line_magic("prompt") is None:
        raise RuntimeError("Select the installed SolveIt (GPT-5.6) kernel and restart.")
    """).strip() + "\nSOURCE_SHA256 = " + pformat(hashes, width=110, sort_dicts=False) + "\n" + dedent("""
    for relative, expected in SOURCE_SHA256.items():
        path = ROOT / relative
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise RuntimeError(f"Candidate dependency changed: {relative}; review and rebuild this snapshot.")
    sys.path.insert(0, str(ROOT / "data_processing/notebooks"))
    from concept_showcase import run_source, result_of, show, show_results, edited, table
    plt.rcParams.update({"figure.dpi": 110, "font.size": 11,
                         "axes.spines.top": False, "axes.spines.right": False})
    print("Python", platform.python_version(), "| matplotlib", version("matplotlib"), "| numpy", version("numpy"))
    print(subprocess.check_output(["racket", "--version"], text=True).strip())
    print("Pinned DSL: concepts-v0.1 | SolveIt backend:", dialog.CFG["backend"], "| no live model call")
    print("SolveIt adapter SHA256:", hashlib.sha256(Path(inspect.getfile(type(dialog))).read_bytes()).hexdigest())
    """).strip()
    return [usage, code(source)], hashes


def representation(name):
    cell = code("%%racket --runner ../../../../lib/representation/concepts-v0.1/run.rkt --source model_source --result execution\n"
                + (BASE / f"{name}.concept").read_text())
    cell.metadata["tags"] = ["case-representation"]
    return cell


def final_review(text):
    return md("""
    ## Codex evaluation against the original text

    **Same-author review, 19 September 2026.** Grammar scope: concepts-v0.1 only;
    source fidelity and implementation behavior are different claims.
    """ + "\n\n" + dedent(text).strip())


def color():
    cells = [intro("Color: a structured domain and a partial description",
        "When can an incomplete color observation still establish that something is red?",
        "Source: *Reasoning with Concepts*, chapter 2, pp. 14–15: hue is circular, and hue, saturation, and brightness jointly describe color. This **theoretical control** supplies authored boundaries and a toy metric; it is not calibrated color science.")]
    common, hashes = setup(); cells += common
    cells += [md("""
    ## The case before the syntax

    Surface A has hue 359°, saturation 0.7, brightness 0.5. Surface B differs only in hue,
    at 1°. Surface C has A's hue and brightness but an unobserved saturation. Surface D's
    hue is only known to lie on the arc 350° through 0° to 10°.

    The model covers chromatic surfaces under fixed viewing conditions: saturation 0.2–1,
    brightness 0.2–0.8, with every combination allowed. Its teaching red region is hue
    345° through 0° to 15°, saturation at least 0.4, and brightness 0.3–0.7, all inclusive.
    Predict which of the four surfaces must be red. Unknown saturation has no default value.

    A **dimension** names a quality and its value structure; a **domain** gives the dimensions
    that jointly represent one quality. A **property** is a region in one domain. A **class
    concept** can use that property as a membership requirement. An **instance** is an
    attributed description, not the physical surface itself.

    Suggested question: “Why is hue circular while saturation is an interval?”
    """), code("%prompt"), md("""
    ## Read and execute the DSL

    `(circle 360)` gives hue its topology. The following `180` is an explicit distance scale:
    the largest angular separation maps to one. `(domain color ...)` groups the three
    dimensions; `basis` records why. `(space ...)` declares their shared product space.
    `(box ...)` restricts coordinates jointly; `(arc 345 15)` crosses the notation's seam.
    `(concept red-surface class red ...)` makes the red property a class requirement.
    `?` preserves all admissible values. `revise` adds evidence to a new description while
    retaining the original. Queries consume these actual definitions.

    The declared comparison geometry uses scaled circular/linear gaps, Euclidean distance
    within color, and explicit weights of 1/3. This metric is an authored teaching choice;
    merely knowing dimensions would not justify it.
    """), representation("color"), code("show_results(execution)"), md("""
    **Worked reading:** A and B are included, C is unresolved, and D is included despite its
    inexact hue. In C, saturation 0.2 is an outside witness while 0.7 is inside. The later
    measurement makes `measured` included without changing `missing`. The next cell exposes
    witnesses and the actual domain contribution to distance.
    """), code("""
    show(result_of(execution, "missing-red"))
    show(result_of(execution, "separation"))
    red = result_of(execution, "red-region")["boxes"][0]["hue"]
    hues = [result_of(execution, key)["possible"]["hue"][0][0] for key in ["west-red", "east-red"]]
    fig, ax = plt.subplots(figsize=(6, 4), subplot_kw={"projection": "polar"})
    theta = np.linspace(0, 2*np.pi, 361)
    ax.plot(theta, np.ones_like(theta), color="#bcc6d0")
    for lo, hi in red:
        ax.plot(np.deg2rad(np.linspace(lo, hi, 60)), np.ones(60), color="#c8473e", lw=7)
    ax.scatter(np.deg2rad(hues), [0.94, 1.06], color="#263c55", zorder=4)
    ax.set_yticks([]); ax.set_ylim(0, 1.25)
    ax.set_xticks(np.deg2rad([0, 90, 180, 270])); ax.set_xticklabels(["0° = 360°", "90°", "180°", "270°"])
    ax.tick_params(axis="x", pad=12)
    ax.set_title(f"DSL red region and hue observations {hues}", pad=24)
    plt.show()
    """), md("""
    The readings are 2° apart around the circle; their scaled color distance is about 0.006415.
    Raw subtraction would give 358°, a coordinate mistake. The figure offsets markers radially
    for visibility; their radii do not encode saturation.

    ## Break the interpretation, then repair it

    Predict what happens if saturation is zero. This restricted model cannot represent an
    achromatic state. Silently clipping it to 0.2 would conceal the scope error. Predict also
    what remains possible if the domain metric is unavailable.
    Suggested question: “Which calculations need a metric, and which need only a region?”
    """), code("%prompt"), code("""
    # Expected rejection stays visible; the notebook continues.
    invalid = edited(model_source, "(saturation (one 0.7))", "(saturation (one 0))")
    show_results(run_source(invalid))
    no_metric = edited(model_source, "(metric euclidean)", "(metric none)")
    limited = run_source(no_metric)
    table(["Query", "With geometry unavailable"],
          [[key, result_of(limited, key)["status"]] for key in ["west-red", "missing-red", "separation"]])
    """), md("""
    **Feedback:** zero saturation is rejected; a fuller color model would represent hue as
    inapplicable for achromatic states. Removing the metric leaves membership assessments
    intact but makes distance unavailable. The DSL makes this missing information visible.

    **Edit the DSL:** change surface C's hue from 359 to 90, leaving saturation unknown.
    Run the DSL cell and all cells below it. C becomes excluded because every completion
    fails the hue condition. To isolate only this change, the following counterfactual edits
    the live captured model and runs the same parser/evaluator.
    """), code("""
    before = '(values (hue (one 359)) (saturation ?) (brightness (one 0.5)))'
    after = '(values (hue (one 90)) (saturation ?) (brightness (one 0.5)))'
    changed = run_source(edited(model_source, before, after))
    show(result_of(changed, "missing-red"))
    """), md("""
    A typed record plus a circular comparison function is an adequate alternative. The DSL
    adds one reusable interpretation with checked references, explicit domains, region queries,
    and retained evidence. It does not remove the work of justifying a color model.

    ## Question scratchpad

    Explain why “unresolved,” “outside this model,” and “inconsistent” are different.
    For a transfer exercise, change the red saturation threshold from 0.4 to 0.8. The exact
    0.7 observations become excluded; the original missing-saturation case stays unresolved.
    """), code("%prompt"), final_review("""
    The [book chapter](../../../reference/Reasoning%20with%20Concepts/Conceptual%20Spaces%20as%20a%20Framework.pdf)
    supplies the circular hue example and integral color-domain distinction (pp. 14–15).
    The DSL preserves both, plus the design proposal's separation of a property, class,
    and partial instance. Its region and evidence-refinement operations are explicit and
    reusable rather than a predicate name followed by explanatory prose.

    The rectangular chromatic bounds, red cutoffs, exact exemplars, dimension scales, and
    Euclidean comparison are authored additions. The book's fuller color geometry is omitted;
    no empirically calibrated metric or general convexity claim is established. The candidate
    preserves that limitation by rejecting out-of-scope values and reporting missing geometry.
    It has no general inapplicability construct, so achromatic color remains a named gap.

    These examples contain no human choice, preferences, or decision policy to recover.
    Execution shows exact region assessment and circular comparison for the stated model.
    The useful gain over an unstructured label is inspectable meaning and composition;
    superiority over typed records and psychological validity remain unproved. Generalizing
    requires justified joint color geometry and explicit coordinate applicability.
    """)]
    return cells, hashes


def fruit():
    cells = [intro("Fruit: prototypes, similarity, and changing attention",
        "How can the same apple be more similar to a tomato in one context and a date in another?",
        "Source: *Reasoning with Concepts*, chapter 2, pp. 23–26, uses fruit domains, prototypes, and the apple/tomato/date comparison under a dessert context. The numerical coordinates and weights here are **theoretical controls**, not source measurements.")]
    common, hashes = setup(); cells += common
    cells += [md("""
    ## The case and the distinction

    The apple reference has sweetness 0.6 and roundness 0.9. The tomato has sweetness 0.2
    and the same roundness; the date has sweetness 0.9 and roundness 0.3. Their hues are
    0°, 5°, and 30° respectively, with saturation 0.7 and brightness 0.5 throughout.

    In an appearance context, color and shape each have weight 2 and taste weight 0.1.
    In a dessert context, taste has weight 4 and color and shape each weight 0.1.
    Predict which fruit is closer to the apple reference in each context. Nothing about
    the fruit changes when attention changes.

    A **prototype** is a characteristic reference description. It need not be an observed
    object or a hard membership boundary. An attributed APPLE identification is yet another
    claim. We will preserve all three meanings separately.
    Suggested question: “Why doesn't being far from the prototype make an apple a non-apple?”
    """), code("%prompt"), md("""
    ## The complete representation

    The three color dimensions form one domain; taste and shape are separate one-dimensional
    teaching projections. All metric scales are explicitly stipulated. `apple` has unknown
    necessary boundary `?`, a typical sweetness property, and an authored prototype.
    `dessert-sample` is instead a class defined by the sweet region.

    `distance` sums weighted domain distances. Inside each domain it uses the Euclidean
    combination of scaled coordinate gaps; hue uses shortest circular separation. Every
    domain and dimension weight is supplied. This comparison is not a utility, probability,
    preference, or the book's full numerical measure of typicality.
    """), representation("fruit"), code("show_results(execution)"), code("""
    contexts = ["appearance", "dessert"]
    fig, ax = plt.subplots(figsize=(7, 4))
    positions = np.arange(2)
    for offset, item, label in [(-0.18, "tomato", "Tomato"), (0.18, "date", "Date")]:
        values = [result_of(execution, f"{item}-{ctx}")["distance"] for ctx in contexts]
        ax.bar(positions + offset, values, width=0.36, label=label)
    ax.set_xticks(positions, ["Appearance context", "Dessert context"])
    ax.set_ylabel("Distance to authored apple prototype (lower is closer)")
    ax.legend(); fig.tight_layout(); plt.show()
    table(["Context / fruit", "Domain", "Distance within domain", "Weight", "Contribution"],
          [[key, d["domain"], round(d["within-distance"], 4), d["weight"], round(d["contribution"], 4)]
           for key in ["tomato-appearance", "date-appearance", "tomato-dessert", "date-dessert"]
           for d in result_of(execution, key)["domains"]])
    """), md("""
    **Feedback:** appearance gives about 0.0721 for tomato versus 1.4225 for date. Dessert
    gives 1.6016 versus 1.2696, reversing the ranking. For tomato, the sweetness gap of 0.4
    contributes only 0.04 in appearance but 1.6 in dessert. These are comparisons *within*
    each context; absolute distances across contexts have differently weighted scales.

    The atypical apple is sour in this fixture, with sweetness 0.3. Its attributed APPLE
    membership is retained, geometric APPLE classification is unavailable, and the sweet
    dessert class excludes it. Its observed sweetness defeats the typical sweet expectation.
    Those results answer different questions without filling the missing APPLE boundary.

    ## Make a controlled change

    **Predict:** lower only the dessert taste weight from 4 to 0.1. Which domain contributions
    change? Should the apple's observed sweetness or attributed category change?
    Suggested question: “Where does context enter the calculation, and where must it not enter?”
    """), code("%prompt"), code("""
    # EDIT this weight. The replacement is applied to the live DSL, then parsed again.
    new_taste_weight = 0.1
    changed_source = edited(model_source, "(color 0.1) (taste 4) (shape 0.1)",
                            f"(color 0.1) (taste {new_taste_weight}) (shape 0.1)")
    changed = run_source(changed_source)
    table(["Query", "Original", "Changed context"],
          [[key, result_of(execution, key).get("distance", result_of(execution, key)["status"]),
            result_of(changed, key).get("distance", result_of(changed, key)["status"])]
           for key in ["tomato-dessert", "date-dessert", "attributed-apple", "recipe-class"]])
    """), md("""
    **Feedback:** with taste weight 0.1, tomato is closer again. The category claim and recipe
    class result stay unchanged. Context weights do not rewrite coordinates or hard boundaries.

    A plausible bad representation would put sweetness and hue restrictions inside one taste
    property. That crosses the declared domain boundary. The candidate rejects it. Another
    tempting shortcut is to fill unobserved sweetness with the prototype; the candidate instead
    reports that distance cannot be determined.
    """), code("""
    bad_property = edited(model_source,
        "(property sweet taste (box (sweetness (interval 0.6 1))))",
        "(property sweet taste (box (sweetness (interval 0.6 1)) (hue (arc 0 15))))")
    show_results(run_source(bad_property))
    missing = run_source(edited(model_source, "(sweetness (one 0.2))", "(sweetness ?)"))
    show(result_of(missing, "tomato-dessert"))
    """), md("""
    An ordinary weighted-distance function over typed records can reproduce this example.
    The DSL makes the domain grouping, metric assumptions, prototype role, evidence, and
    context reusable and checked. A single uninterpreted embedding would not expose these
    distinctions by itself.

    ## Question scratchpad

    Change the atypical apple's sweetness from 0.3 to 0.8 in the DSL. Predict before rerunning:
    dessert membership becomes included and the sweetness expectation becomes confirmed;
    the source's APPLE identification remains. Explain why this is not evidence that the
    geometric APPLE boundary has been learned.
    """), code("%prompt"), final_review("""
    The [original chapter](../../../reference/Reasoning%20with%20Concepts/Conceptual%20Spaces%20as%20a%20Framework.pdf)
    describes fruit across domains (p. 23), prototypes that can be partial (p. 24), and
    context-dependent apple/tomato/date comparisons (p. 26). The example preserves the
    distinction between a concept's characteristic information and attention during comparison.

    All coordinates, metric scales, and salience values are authored additions chosen to make
    the mechanism inspectable. The interval treatment of sweetness and roundness is explicitly
    stipulated here, unlike the earlier foundation notebook's uncalibrated ordered scales.
    Ripeness, size, fuller texture, cross-domain covariance, and empirical calibration are absent.
    The DSL supports partial prototypes but returns unresolved for distance without complete
    required coordinates. It does not silently complete them.

    The atypical-apple fixture adds a source classification and an observation; it is not a
    natural specimen from an experiment. Preserving membership as attributed, keeping a
    necessary boundary unavailable, and letting observation defeat expectation avoids turning
    typicality into necessity. The numerical reversal is implementation evidence for a chosen
    metric, not a replication of psychological similarity or evidence of a food preference.
    No choice policy, utility trade-off, or adopted decision is represented by these comparisons.
    Typed records remain adequate; grounded calibration is required for stronger claims.
    """)]
    return cells, hashes


def composition():
    cells = [intro("Composition: intersection, union, projection, and specialization",
        "How do existing property regions produce a new class, and when does a proposed combination change the original meaning?",
        "Source: Bechberger and Kühnberger, *A Comprehensive Implementation of Conceptual Spaces* (2018), §2.3 and §4, discusses region operations with fruit examples. This **theoretical control** uses its own crisp boundaries and exact set operations; it does not reproduce the paper's fuzzy model or data.")]
    common, hashes = setup(); cells += common
    cells += [md("""
    ## Green bananas and an imagined purple variant

    Our deliberately restricted `banana-template` class admits hue 40°–100°, sweetness
    0.4–1, and roundness 0.1–0.3. Green covers hue 80°–140°; purple covers 270°–300°.
    Other color coordinates stay within the explicitly restricted chromatic space.
    These cutoffs define a teaching class, not biological BANANA membership.

    Predict: a hue-90 sample can satisfy both green and the template. A hue-285 sample
    cannot satisfy purple and that same template simultaneously. To design a purple variant,
    we must explicitly forget the template's color restriction before adding purple.

    A **property** occupies one domain. A **class concept** can constrain several domains.
    **Intersection** requires both regions; **union** admits either; **projection** forgets
    constraints on unselected domains; **subset** tests whether every member of one region
    also belongs to another. These operations need boundaries, not a similarity metric.
    Suggested question: “What meaning would be lost by replacing an empty intersection with a best guess?”
    """), code("%prompt"), md("""
    ## Compose the regions in the DSL

    The `derive` declarations name classes made with shared `and`, `or`, and `project`
    operators. Projection keeps **whole domains**. Its result is stored as a cylinder in the
    same space: forgotten coordinates become unrestricted, so later intersection is explicit.
    It changes a region, not any observation in an instance description.

    Unknown geometry remains unknown (`?` scale and `metric none` for the relevant domains).
    This does not block crisp set membership. An unknown *boundary*, in contrast, would block
    these operations; the evaluator will not invent it.
    """), representation("composition"), code("show_results(execution)"), code("""
    from matplotlib.patches import Rectangle
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    for ax, query, title in zip(axes, ["intersection-region", "projected-region"],
                                ["Green ∩ template", "Template projected onto shape and taste"]):
        for box in result_of(execution, query)["boxes"]:
            for hlo, hhi in box["hue"]:
                for rlo, rhi in box["roundness"]:
                    ax.add_patch(Rectangle((hlo, rlo), hhi-hlo, rhi-rlo, alpha=0.35, color="#468a67"))
        ax.set(xlim=(0, 360), ylim=(0, 1), xlabel="Hue coordinate (degrees)", title=title)
        ax.set_xticks([0, 90, 180, 270, 360])
    axes[0].set_ylabel("Roundness")
    fig.suptitle("Slice at sweetness 0.7; regions come from DSL query outputs")
    fig.tight_layout(); plt.show()
    show(result_of(execution, "empty-intersection"))
    show(result_of(execution, "changed-class"))
    """), md("""
    **Feedback:** green ∩ template restricts hue to 80°–100°, so it is a subset of the template.
    Purple ∩ template is empty. Projection retains taste and shape but releases color; the
    resulting purple variant admits the hue-285 sample. It is **not a subset** of the original
    class, and the evaluator returns a counterexample. This is a deliberate change of meaning,
    not a proof that the original class always allowed purple members.

    Union also matters: green OR purple admits either color. It excludes the hue-210 near miss.
    Replacing those two regions with their bounding interval would add members that neither
    original region allowed. The runtime keeps the disjunction rather than smoothing it away.

    ## Change a boundary and inspect the result

    Predict what happens if the green region starts at 95° instead of 80°. The hue-90 sample
    should be excluded, even though the green class still intersects the template.
    Suggested question: “Why is a nonempty class different from this sample being a member?”
    """), code("%prompt"), code("""
    # EDIT the boundary; execute the same live DSL through the same shared evaluator.
    green_start = 95
    changed = run_source(edited(model_source, "(hue (arc 80 140))", f"(hue (arc {green_start} 140))"))
    show(result_of(changed, "intersection-region"))
    show(result_of(changed, "green-member"))
    """), md("""
    **Feedback:** the new intersection covers 95°–100°; the sample at 90° is excluded.
    The minimum repair depends on intent: keep the definition and accept exclusion, or revise
    the intended green boundary with evidence. Moving the sample or its category label merely
    to make the example pass would conceal a representational change.

    A malformed projection below requests a dimension (`roundness`) where the operator needs
    a domain (`shape`). The rejection protects the model's declared domain decomposition.
    """), code("""
    attempted = edited(model_source, "(project banana-template shape taste)",
                       "(project banana-template roundness taste)")
    show_results(run_source(attempted))
    """), md("""
    Typed unions of boxes and ordinary set functions can express the same operations. The DSL
    adds shared names, domain checks, and executable compositions. Keeping only predicate names
    would leave these boundaries and inclusion relationships outside the representation.

    ## Question scratchpad

    Change the purple sample's roundness from 0.2 to 0.8. Predict: the purple property still
    holds, but the projected shape-and-taste class and purple variant exclude it. Projection
    forgot color, not shape. Explain why this does not test whether real purple bananas exist.
    """), code("%prompt"), final_review("""
    The [primary paper](https://ceur-ws.org/Vol-2090/paper4.pdf) motivates fruit-based
    intersection, union, projection, and inclusion operations (§2.3, PDF pp. 5–6);
    [the archived PDF](../../../reference/Concept%20operations/Bechberger-Kuehnberger-2018.pdf)
    preserves the inspected source. Its fuzzy regions, approximation repairs, and specific
    example parameters are not implemented here. This notebook instead declares exact crisp
    set semantics and its own numerical controls.

    The DSL preserves the logical distinction between satisfying two conditions, satisfying
    either, and removing a condition. The failed purple intersection stays empty; projection
    exposes the necessary change to the template rather than hiding it. Subset results concern
    these specified regions, not the lexical or biological identity of a fruit kind. The class
    name `banana-template` deliberately avoids claiming a complete natural-kind definition.

    The example omits fuzzy membership, learned covariance, general curved regions, and the
    source implementation's star-shaped approximations. A disconnected union is permitted as
    a disjunctive class here; no natural-concept convexity claim follows. No decision alternatives,
    preference, or action policy are in the source operation examples represented here.
    The operations are useful and exact for this grammar's finite box unions. Their advantage
    over ordinary typed region records is shared authoring and validation, not greater
    representational power established by these controls. Natural-category use needs grounded
    boundaries and an explicit decision about crisp versus fuzzy semantics.
    """)]
    return cells, hashes


def birds():
    cells = [intro("Birds: category inheritance and defeasible expectations",
        "When we learn that a bird is a penguin, why can the flight expectation change while its bird membership remains?",
        "Source: *Reasoning with Concepts*, chapter 3 pp. 39–40 and chapter 5 pp. 67, 70–71, distinguishes lexical inclusion from expectations that can be revised. The individual observations below are **theoretical controls**; the operational default policy is an explicit candidate simplification.")]
    common, hashes = setup(); cells += common
    cells += [md("""
    ## One category claim, two possible additions of evidence

    Initially a source identifies animal A as a bird. Flight capability and possession of wings
    are unobserved. The model has a typical flying expectation for BIRD. In one branch, later
    evidence identifies the same animal as a penguin; PENGUIN has the opposite flight expectation.
    In a separate branch, direct observation records inability to fly without specifying a subtype.

    Predict the effect on the expectation, the observation, and the category claim in each branch.
    The source does not give geometric necessary-and-sufficient boundaries for BIRD or PENGUIN;
    those boundaries remain `?`. Nominal yes/no qualities have finite possible values and no metric.
    Locomotion and morphology are restricted single-quality domains in this teaching model.

    Suggested question: “What is the difference between ‘birds typically fly’ and a definition
    that makes flight necessary for being a bird?”
    """), code("%prompt"), md("""
    ## Keep required, typical, and observed information separate

    `(parents animal)` states lexical inclusion. `(typical (flying yes))` records an expectation,
    not a required boundary or probability. `(claims bird)` preserves the fixture's attributed
    identification. `is-a` follows the parent links; `assess` asks about geometric membership.
    These are deliberately different operations.

    `expect` selects applicable defaults and lets a strictly more specific kind override an
    ancestor for the same property. Incomparable conflicting defaults stay unresolved. It then
    checks observations separately and reports whether they confirm or defeat the expectation.
    The default never writes into observed coordinates. `revise` adds evidence to a new
    description of the same referent at the same object time, keeping the old description intact.
    """), representation("birds"), code("show_results(execution)"), code("""
    table(["Description", "Expected flight", "Observed flight", "Result"],
          [[label, r["expected"], r["observed"], r["status"]]
           for label, key in [("Initial bird", "bird-default"), ("Identified penguin", "penguin-default"),
                              ("Direct observation, subtype unknown", "observation-defeats-default")]
           for r in [result_of(execution, key)]])
    show(result_of(execution, "penguin-default"))
    show(result_of(execution, "remains-animal"))
    show(result_of(execution, "revised-description"))
    """), md("""
    **Worked trace:** the initial claim activates BIRD's flying=yes default. Adding PENGUIN
    activates flying=no from the more specific kind, which displaces the BIRD default. Flight
    remains **unobserved**; the result is an expectation. The category path PENGUIN → BIRD →
    ANIMAL remains available. Geometric membership still reports boundary-unavailable.

    In the observation branch, flying=no defeats the BIRD expectation without revoking the
    source's bird identification. A contradictory exact report creates inconsistent coordinate
    evidence. It does not widen the description to “yes or no,” and the earlier report remains
    visible in the evidence history. `is-a` reports category attribution, not independent proof
    that every other observation is correct.

    ## A failed representation changes the meaning

    Predict what happens if we replace BIRD's unknown boundary with `flying` as a hard condition.
    The injured or otherwise nonflying bird would be excluded geometrically despite the source's
    identification. That is a semantic error in this model, even though the syntax parses.
    Suggested question: “Why can't a parser determine whether a typical trait was wrongly made necessary?”
    """), code("%prompt"), code("""
    attempted = edited(model_source, "(concept bird kind ?", "(concept bird kind flying")
    attempted = edited(attempted, "(query observed-still-bird (is-a observed bird))",
                       "(query observed-still-bird (is-a observed bird)) (query wrong-boundary (assess observed bird))")
    failed = run_source(attempted)
    table(["Question in the attempted model", "Result"],
          [[key, result_of(failed, key)["status"]] for key in ["observed-still-bird", "wrong-boundary"]])
    # Minimum repair: restore the unsupported necessary boundary to ?, retain the typical rule.
    repaired = run_source(edited(attempted, "(concept bird kind flying", "(concept bird kind ?"))
    table(["After repair", "Result"],
          [[key, result_of(repaired, key)["status"]] for key in ["observed-still-bird", "wrong-boundary"]])
    """), md("""
    **Feedback:** the attempted model retains the attribution but produces geometric exclusion.
    Restoring `?` reports that the necessary boundary is unavailable. It fixes an invented
    definition; it does not infer a replacement boundary from one counterexample.

    Now change the observation to flying=yes. Predict that the original bird expectation is
    confirmed; the separate penguin branch should stay unchanged.
    """), code("""
    changed = run_source(edited(model_source,
        '(claims) (values (flight-capability (one no))))',
        '(claims) (values (flight-capability (one yes))))'))
    show(result_of(changed, "observation-defeats-default"))
    show(result_of(changed, "penguin-default"))
    """), md("""
    A taxonomy plus explicit default rules and attributed records is an adequate alternative.
    Plain inheritance of every trait as a necessary fact would lose defeasibility. The candidate
    uses the same property and instance objects as geometric examples while keeping its missing
    kind geometry explicit. It does not claim all conceptual reasoning reduces to distances.

    ## Question scratchpad

    Explain why a source identification can survive an atypical observation, and why that is
    different from proving the source infallible. For a transfer, add two incomparable kinds
    with opposite defaults to one description: the expectation should be unresolved rather
    than decided by whichever declaration appears last.
    """), code("%prompt"), final_review("""
    [Chapter 3](../../../reference/Reasoning%20with%20Concepts/c002200_9780262053419.pdf), pp. 39–40,
    contrasts bird/animal inclusion with defeasible bird/flight reasoning. [Chapter 5](../../../reference/Reasoning%20with%20Concepts/c003300_9780262053419.pdf),
    pp. 67 and 70–71, explains expectation revision after learning an ostrich or penguin subtype.
    The representation preserves the relevant distinction and the direction of the penguin update.

    The named individual, binary coordinate encoding, evidence branches, and default-resolution
    algorithm are authored additions. The book describes a richer prototype shift and reordering
    of expectations; the candidate implements only explicit property defaults with subtype
    precedence and separate observation checks. It omits numeric typicality, the rest of the
    expectation ordering, and learned covariance. No complete BIRD geometry is supplied by these
    passages, so the unknown boundary is missing source information, not a discarded known rule.

    The failed hard-flight boundary changes the source meaning and is corrected locally. The
    preserved category claim remains attributed, not independently verified. Contradictory reports
    are retained as inconsistency rather than converted to ignorance. There is no source-stated
    decision, preference, selected action, or causal mechanism to reconstruct in this example.
    The candidate faithfully illustrates this bounded logical distinction; it is not a complete
    implementation or empirical test of the book's expectation theory. Stronger claims require
    richer source-grounded concept descriptions and an independently reviewed inference account.
    """)]
    return cells, hashes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    specs = [("01_color_regions.ipynb", color), ("02_fruit_similarity.ipynb", fruit),
             ("03_concept_composition.ipynb", composition), ("04_birds_expectations.ipynb", birds)]
    for filename, build in specs:
        cells, hashes = build()
        notebook = nb.v4.new_notebook(cells=cells, metadata={
            "kernelspec": {"display_name": "SolveIt (GPT-5.6)", "language": "python", "name": "solveit"},
            "language_info": {"name": "python"},
            "concept_snapshot": {"date": "2026-09-19", "grammar": "concepts-v0.1",
                                 "maturity": "executable candidate; no R01 migration", "dependency_sha256": hashes},
        })
        path = BASE / filename
        nb.write(notebook, path)
        if args.execute:
            from nbclient import NotebookClient
            NotebookClient(notebook, timeout=120, kernel_name="solveit",
                           resources={"metadata": {"path": str(BASE)}}).execute()
            notebook.metadata.concept_snapshot["execution"] = {
                "mode": "fresh kernel; offline", "populated_model_prompts": 0,
                "live_model_connection_tested": False,
            }
            nb.validate(notebook)
            nb.write(notebook, path)
        print(path.relative_to(ROOT), flush=True)


if __name__ == "__main__":
    main()
