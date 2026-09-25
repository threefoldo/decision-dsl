"""Author the conceptual-foundation lesson; --execute saves a fresh offline run.

Rebuilding replaces the authored notebook. Edit the notebook directly for experiments;
edit this file only when revising the published lesson.
"""
import argparse
import hashlib
import json
from pathlib import Path
from pprint import pformat
from textwrap import dedent

import nbformat as nb

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / "learning/notebooks/decision-dsl/02_conceptual_foundation.ipynb"


def build():
    cells = []

    def md(text):
        cells.append(nb.v4.new_markdown_cell(dedent(text).strip()))

    def code(text):
        cells.append(nb.v4.new_code_cell(dedent(text).strip()))

    md("""
    # Why concepts need dimensions and domains

    **Concept design 0.1 · 19 September 2026 · executable semantic demonstration.**

    A red object at hue 359° and another at 1° are only 2° apart. A list of numbers does
    not tell us that. Likewise, “two months of reserves” does not tell us whether a household
    has enough: enough for *which interruption*? The missing information is the structure of
    the qualities and the concepts built from them.

    This notebook demonstrates the proposed foundation for Decision DSL, inspired by
    Gärdenfors and Osta-Vélez's *Reasoning with Concepts* (2026), chapter 2, pp. 14–26.
    Work through **color → fruit → financial coverage**. You will be able to distinguish a
    dimension from a domain, a property from a concept, and a conceptual assessment from a
    decision. You will also see why missing information sometimes permits a definite answer.

    The records and Python calculations below make [design 0.1](../../../CONCEPT-MODEL.md)
    executable for these examples. They are teaching implementations, not new DSL syntax or
    an extension of the frozen choice-r10 runtime. Their scope is rectangular possibility sets,
    unions of intervals, conjunctions, and one cross-domain inequality. They do not implement
    arbitrary regions, calibrated psychological similarity, or concept learning.
    """)
    md("""
    ## Run, edit, and ask

    Select **SolveIt (GPT-5.6)**, then **Restart Kernel and Run All**. The saved notebook runs
    offline in this checkout with Python, matplotlib, and Racket. All model questions are empty;
    running an empty `%prompt` only displays usage. Essential assumptions and source excerpts
    are included here; linked documents provide provenance.

    At each experiment, predict the result, edit the indicated values, and run that cell and
    the following cells. Use Run All after changing shared definitions. Default worked answers
    describe the original values; an intentional edit may change them.

    To ask at any point, insert a code cell beginning with `%%prompt`, write your question on
    the following line, and run it. The installed adapter uses **live preceding cells**, including
    unsaved edits and displayed text outputs, through the JupyterLab extension. It does not send
    figure pixels, and outputs may be stale until rerun. `%context` previews that context;
    `%solveit` reports the connection. If needed, use **SolveIt: Connect current notebook** in
    the Command Palette. The adapter refuses a populated question without valid live context.
    A populated question calls the configured model; clear it before another offline Run All.

    This release tests registration, empty prompts, and context selection using a local fixture.
    Headless replay does not test a browser connection or make a live backend call. Model replies
    are discussion, not source evidence.
    """)
    code("""
    from pathlib import Path
    import copy, hashlib, inspect, json, math, platform, shutil, subprocess
    from importlib.metadata import version
    from html import escape
    from pprint import pformat
    import matplotlib.pyplot as plt
    import numpy as np
    from IPython.display import HTML, Markdown, display

    here = Path.cwd().resolve()
    ROOT = next((p for p in (here, *here.parents)
                 if (p / "CONCEPT-MODEL.md").is_file()), None)
    if ROOT is None:
        raise RuntimeError("Open this notebook inside the decision-dsl checkout.")
    if get_ipython().find_line_magic("prompt") is None:
        raise RuntimeError("Select the installed SolveIt (GPT-5.6) kernel, then restart and run all.")

    def table(headers, rows):
        def row(items, tag):
            return "<tr>" + "".join(f"<{tag}>{escape(str(x))}</{tag}>" for x in items) + "</tr>"
        display(HTML("<table>" + row(headers, "th") + "".join(row(r, "td") for r in rows) + "</table>"))

    def show(record):
        print(pformat(record, width=100, sort_dicts=False, compact=True))

    plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False,
                         "axes.spines.right": False, "font.size": 11})
    adapter_path = Path(inspect.getfile(type(dialog)))
    print("Python", platform.python_version(), "| matplotlib", version("matplotlib"),
          "| numpy", version("numpy"))
    print("Native SolveIt commands registered; configured backend:", dialog.CFG["backend"])
    print("Adapter SHA256:", hashlib.sha256(adapter_path.read_bytes()).hexdigest())
    print("Live backend not contacted by this notebook's saved cells.")
    """)
    md("""
    ## Start with the gap in the current design

    The current grammar really does have a dimension declaration:

    ```scheme
    (dimension ID Unit Phrase)
    ```

    In the existing P0001 program, the relevant fragment is:

    ```scheme
    (dimension coverage month "months of essential spending")
    (define reserve (quantity 2 month))
    (define interruption (quantity 4 month))
    (define reserve-covers (>= (ref reserve) (ref interruption)))
    ```

    This can compare quantities. It supplies neither a value topology for a dimension nor
    integral domains, reusable property regions, or structured concepts. Adding a predicate
    called `red` would leave its internal meaning outside the representation.

    A **dimension** is a distinguishable quality, with an interpretation and whatever value
    structure is justified. A **domain** groups dimensions that jointly represent one quality:
    the book treats hue, saturation, and brightness as integral dimensions of color (pp. 14–15).
    “Integral” means joint representation in the stated model. It does not mean correlated in
    a dataset, or merely belonging to the same topic.

    **Predict before running:** if hue 359° is almost red, can hue 1° be far away merely because
    its written number is much smaller? Suggested question for the empty cell:
    `%%prompt` followed by “What information is missing from a dimension name and unit?”
    """)
    code("%prompt")
    code("""
    # EDIT: two hue readings. These are angles, not a full perceptual color metric.
    hue_a, hue_b = 359, 1
    def angular_separation(a, b):
        difference = abs((a % 360) - (b % 360))
        return min(difference, 360 - difference)

    table(["Operation", "Result in degrees"], [
        ["Treat the printed coordinates as linear numbers", abs(hue_a - hue_b)],
        ["Use the declared circular structure", angular_separation(hue_a, hue_b)],
    ])
    fig, ax = plt.subplots(figsize=(6, 3.8), subplot_kw={"projection": "polar"})
    theta = np.linspace(0, 2*np.pi, 361)
    ax.plot(theta, np.ones_like(theta), color="#bcc6d0")
    ax.plot(np.deg2rad(np.linspace(-15, 15, 80)), np.ones(80), color="#cf453c", lw=7)
    ax.scatter(np.deg2rad([hue_a % 360, hue_b % 360]), [0.92, 1.08], color="#243c5a", zorder=3)
    ax.set_ylim(0, 1.25); ax.set_yticks([])
    ax.set_xticks(np.deg2rad([0, 90, 180, 270]))
    ax.set_xticklabels(["0° = 360°", "90°", "180°", "270°"])
    ax.tick_params(axis="x", pad=12)
    ax.set_title(f"Hue readings: {hue_a}° and {hue_b}°\\nRed arc: 345° through 0° to 15°", pad=20)
    plt.show()
    """)
    md("""
    **Feedback:** the original readings give 358° under linear subtraction and 2° around the
    circle. The linear operation is an illustrative mistake one can make with unstructured
    numbers; choice-r10 does not itself claim to calculate hue distance. The minimum repair is
    to declare the cyclic value structure and use it in comparisons. A metric over *all colors*
    would require more evidence.

    ## Make the six objects concrete

    The book represents a property as a region within a domain, and a kind concept through
    regions across domains together with their covariation (p. 22). Our **conceptual-space
    description** specifies which domains can be combined and which comparisons are available.
    An **instance description** locates one referent in that space, with an attribution and time.

    The next cell constructs all six objects. The numerical color boundaries are authored
    teaching controls, not measurements from the book. We restrict attention to chromatic
    surfaces under a fixed observer and viewing condition: saturation 0.2–1, brightness 0.2–0.8.
    Every combination inside these bounds is admitted by this toy model. The book's fuller
    color geometry has additional structure; this box is not a model of all human color vision.

    Intervals below are closed. Hue 360° aliases 0°; splitting an arc into two intervals does
    not create two perceptual regions. `None` means unobserved, so every admissible value remains
    possible. An empty list means conflicting constraints leave no possible value. No interval
    is a probability distribution.
    """)
    code("""
    dimensions = {
        "hue": {"quality": "hue under fixed viewing conditions", "unit": "degree",
                "structure": "circle; 360 aliases 0", "values": [(0, 360)]},
        "saturation": {"quality": "saturation in the teaching model", "unit": "index",
                       "structure": "ordered", "values": [(0.2, 1)]},
        "brightness": {"quality": "brightness in the teaching model", "unit": "index",
                       "structure": "ordered", "values": [(0.2, 0.8)]},
    }
    domains = {"color": {
        "dimensions": ["hue", "saturation", "brightness"],
        "integrality_basis": "book ch. 2; bounds and product approximation authored here",
        "joint_states": "product of the restricted coordinate ranges",
    }}
    space = {"id": "chromatic-surface-v0.1", "domains": ["color"],
             "scope": "fixed observer and viewing conditions",
             "admissibility": "restricted product; achromatic states outside scope",
             "comparisons": {"hue": "angular separation", "full_color_metric": None}}
    properties = {"teaching-red": {
        "domain": "color",
        "region": {"hue": [(0, 15), (345, 360)],
                   "saturation": [(0.4, 1)], "brightness": [(0.3, 0.7)]},
        "basis": "authored boundary; not an empirical definition of red",
    }}
    red_class = {"id": "red-surface", "category": "task class", "space": space["id"],
                 "required_properties": ["teaching-red"], "prototype": None,
                 "cross_domain_relationships": []}

    def exact(value):
        return [(value, value)]

    def color_instance(name, hue=359, saturation=0.7, brightness=0.5):
        return {"referent": name, "time": "demonstration t0", "space": space["id"],
                "attribution": "constructed control", "coordinates": {
                    "hue": None if hue is None else exact(hue % 360),
                    "saturation": None if saturation is None else exact(saturation),
                    "brightness": None if brightness is None else exact(brightness)},
                "inferred_expectations": []}

    red_sample = color_instance("surface-A")
    for label, record in [("Dimensions", dimensions), ("Domain", domains),
                          ("Space", space), ("Property", properties),
                          ("Object concept", red_class), ("Instance", red_sample)]:
        print("\\n" + label); show(record)
    """)
    md("""
    ## Assess a partial instance without filling in missing values

    First expand an unknown coordinate to its permitted values. Check that the description is
    applicable and consistent. Then compare the possible values with the property region:

    * **Included:** every admissible completion satisfies the property.
    * **Excluded:** no completion satisfies it.
    * **Unresolved:** some do and some do not.

    An empty possibility set is **inconsistent**, never included by vacuous logic. A coordinate
    outside the declared domain reports **outside-model**. For this restricted color model,
    saturation zero is outside scope; a fuller achromatic model would mark hue inapplicable.
    Neither state is the same as an unobserved hue.

    The implementation handles finite unions of closed intervals exactly, without testing only
    a few grid points. It combines coordinate results as a conjunction because this particular
    property is a product region and the instance supplies a product of possible values.
    It cannot perform that shortcut for arbitrary dependent coordinates.
    """)
    code("""
    def merged(intervals):
        result = []
        for low, high in sorted(intervals):
            if low > high:
                raise ValueError("Use [] for an empty possibility set, not reversed endpoints.")
            if result and low <= result[-1][1]:
                result[-1] = (result[-1][0], max(high, result[-1][1]))
            else:
                result.append((low, high))
        return result

    def interval_status(possible, region):
        possible, region = merged(possible), merged(region)
        if not possible:
            return "inconsistent"
        if all(any(a <= lo and hi <= b for a, b in region) for lo, hi in possible):
            return "included"
        if not any(max(lo, a) <= min(hi, b) for lo, hi in possible for a, b in region):
            return "excluded"
        return "unresolved"

    def conjunction(statuses):
        for decisive in ["inconsistent", "outside-model", "excluded", "unresolved"]:
            if decisive in statuses:
                return decisive
        return "included"

    def assess_property(instance, property_name):
        prop = properties[property_name]
        trace = []
        for dim in domains[prop["domain"]]["dimensions"]:
            observed = instance["coordinates"].get(dim)
            possible = dimensions[dim]["values"] if observed is None else observed
            valid = interval_status(possible, dimensions[dim]["values"])
            region = prop["region"].get(dim, dimensions[dim]["values"])
            status = ("inconsistent" if valid == "inconsistent" else
                      "outside-model" if valid != "included" else interval_status(possible, region))
            trace.append({"dimension": dim, "information": "unobserved" if observed is None else "supplied",
                          "possible": possible, "region": region, "status": status})
        return {"property": property_name, "domain": prop["domain"],
                "status": conjunction([step["status"] for step in trace]), "trace": trace}

    assessment = assess_property(red_sample, "teaching-red")
    table(["Dimension", "Possible values", "Property region", "Result"],
          [[t["dimension"], t["possible"], t["region"], t["status"]] for t in assessment["trace"]])
    print("Surface-A is", assessment["status"], "in teaching-red.")
    """)
    md("""
    **Follow one value:** surface-A supplies hue 359°. It lies in the allowed hue circle and in
    the red interval [345, 360]. Saturation 0.7 and brightness 0.5 also satisfy their boundaries,
    so every completion of this exact description is red.

    **Predict:** unknown saturation might be 0.2 or 0.7. Should the result be false, true, or
    unresolved? What if hue alone is 90°? Edit `trial` below and rerun. Then try the shared
    red-region saturation lower bound, currently 0.4, and rerun from its definition.
    """)
    code("""
    # EDIT this instance; None means unobserved, never a prototype-filled value.
    trial = color_instance("editable surface", hue=359, saturation=None, brightness=0.5)
    seam_arc = color_instance("hue known only within 350° through 0° to 10°")
    seam_arc["coordinates"]["hue"] = [(350, 360), (0, 10)]
    contradictory = color_instance("incompatible hue reports")
    contradictory["coordinates"]["hue"] = []
    color_cases = [trial, color_instance("other side of seam", hue=1),
                   color_instance("closed boundary", hue=345, saturation=0.4, brightness=0.3),
                   color_instance("green hue", hue=90), seam_arc,
                   color_instance("unknown hue", hue=None),
                   color_instance("achromatic input", saturation=0), contradictory]
    table(["Instance", "Coordinates", "teaching-red"],
          [[x["referent"], x["coordinates"], assess_property(x, "teaching-red")["status"]]
           for x in color_cases])
    """)
    md("""
    **Feedback:** unknown saturation gives unresolved; hue 90° excludes the instance even if
    saturation is unknown. The seam-crossing arc is entirely inside the red region, so an
    inexact description can still establish membership. Zero saturation gives outside-model;
    incompatible hue constraints give inconsistent. These are different semantic outcomes.

    ## A fruit category crosses domains

    A property stays within one domain. A concept may combine properties across domains.
    Here we stipulate separable one-dimensional sweetness and firmness domains in addition to
    color. Their 0–1 scales have order; we have not calibrated a joint similarity metric.
    Integrality is an explicit modeling commitment, not something inferred from this table.

    All samples below are already stipulated to be fruit. Define a **dessert-sample task class**:
    teaching-red, sweetness at least 0.6, and firmness between 0.4 and 0.8. This is a recipe
    criterion, not a scientific definition of FRUIT or APPLE, and not a complete food-safety
    assessment. The earlier color property is reused without redefining its meaning.

    **Predict:** if two fruits have the same color but sweetness 0.8 and 0.2, will they receive
    the same classification? Suggested question: “Why is sweet-and-firm a cross-domain concept
    here rather than a single property?”
    """)
    code("%prompt")
    code("""
    for dim in ["sweetness", "firmness"]:
        dimensions[dim] = {"quality": dim + " in the recipe model", "unit": "index",
                           "structure": "ordered; equal psychological intervals not established",
                           "values": [(0, 1)]}
        domains[dim] = {"dimensions": [dim], "integrality_basis": "separability stipulated for lesson",
                        "joint_states": "one-dimensional interval"}
    properties.update({
        "sweet-for-recipe": {"domain": "sweetness", "region": {"sweetness": [(0.6, 1)]},
                             "basis": "authored recipe"},
        "firm-for-recipe": {"domain": "firmness", "region": {"firmness": [(0.4, 0.8)]},
                            "basis": "authored recipe"},
    })
    fruit_space = {"id": "fruit-recipe-v0.1", "domains": ["color", "sweetness", "firmness"],
                   "admissibility": "product; already-identified fruit under fixed conditions",
                   "comparisons": {"full_metric": None},
                   "alignment": "color coordinates reuse chromatic-surface-v0.1"}
    dessert = {"id": "dessert-sample", "category": "task class", "space": fruit_space["id"],
               "required_properties": ["teaching-red", "sweet-for-recipe", "firm-for-recipe"],
               "cross_domain_relationships": [], "prototype": None}

    def fruit(name, hue, sweetness, firmness=0.6):
        x = color_instance(name, hue)
        x["space"] = fruit_space["id"]
        x["coordinates"].update({"sweetness": None if sweetness is None else exact(sweetness),
                                 "firmness": None if firmness is None else exact(firmness)})
        return x

    def assess_recipe(instance):
        # Only the declared aligned fruit space is accepted by this teaching operation.
        if instance["space"] != dessert["space"]:
            return {"status": "alignment-gap", "properties": []}
        parts = [assess_property(instance, name) for name in dessert["required_properties"]]
        return {"status": conjunction([p["status"] for p in parts]), "properties": parts}

    show(fruit_space); show(dessert)
    samples = [fruit("A", 359, 0.8), fruit("B", 90, 0.8),
               fruit("C", 359, 0.2), fruit("D", 359, None)]
    table(["Fruit", "Color property", "Sweet property", "Firm property", "Dessert class"],
          [[x["referent"], *[p["status"] for p in assess_recipe(x)["properties"]],
            assess_recipe(x)["status"]] for x in samples])
    """)
    md("""
    **Feedback:** A is included; B fails color; C fails sweetness; D is unresolved because
    sweetness is missing. The concept assessment preserves which domain supplied the reason.

    The book's APPLE example is richer: color, taste, ripeness, texture, size, and shape can
    covary (p. 23, figure 2.4). It does not provide calibrated boundaries or a covariance matrix
    here. A typical association can support a defeasible expectation—one that allows exceptions.
    It cannot silently become a necessary membership rule.

    The next authored control makes that distinction visible. A source in the fixture identifies
    a green, sweet apple. A deliberately simplified “green suggests sour” expectation is recorded
    separately. The observed sweetness remains 0.8; neither the expectation nor the red recipe
    boundary gets to revoke the source's identification. No geometric APPLE classifier is claimed.
    """)
    code("""
    apple_concept = {
        "id": "APPLE", "category": "kind (book example)",
        "domains_discussed_by_source": ["color", "taste", "ripeness", "texture", "size", "shape"],
        "necessary_membership_boundary": None, "calibrated_prototype": None,
        "characteristic_relationships": "qualitative covariation; numeric coefficients unavailable",
    }
    green_apple = fruit("fixture's green apple", hue=90, sweetness=0.8)
    green_apple["attributed_category"] = {"concept": "APPLE", "source": "authored fixture identification"}
    green_apple["inferred_expectations"] = [{
        "claim": "sour taste", "basis": "illustrative green→sour default",
        "force": "defeasible", "status": "not substituted for observed sweetness"}]
    show(apple_concept); show(green_apple)
    table(["Question", "Answer"], [
        ["Source identifies it as", green_apple["attributed_category"]["concept"]],
        ["Geometric APPLE membership", "boundary unavailable"],
        ["Observed sweetness", green_apple["coordinates"]["sweetness"]],
        ["Dessert-sample membership", assess_recipe(green_apple)["status"]],
    ])
    """)
    md("""
    **Try a transfer:** change the green apple's hue to 359° in the preceding cell and rerun.
    Dessert membership should change, while the attributed APPLE claim stays the same. If a
    task makes sweetness more salient, that changes an available *similarity comparison*, not
    this recipe's hard color requirement. We cannot calculate the book's context-sensitive
    similarity from these ordinal scales without supplying an additional justified metric.

    ## “Enough reserves” is a region defined by a relationship

    The local SATFIN question asks whether the respondent is pretty well satisfied, more or
    less satisfied, or not satisfied with their family's present financial situation. The
    P0001 source record says **survey row only**, **no observed process steps**, and no
    source-grounded rule mapping this respondent's profile to an answer. The original survey
    PDF was not independently re-audited for this lesson; this source boundary comes from the
    local case and question snapshots.

    The following complete circumstance fixture was already authored for the existing P0001
    policy. It is explicitly a hypothesis, not something observed in the respondent's answers:
    """)
    generated = json.loads((ROOT / "learning/notebooks/decision-dsl/data/P0001-generated.json").read_text())
    code("hypothetical_circumstances = " + pformat(generated, width=100, sort_dicts=False)
         + "\nshow(hypothetical_circumstances)")
    md("""
    The fixture mentions the longest remembered interruption, but supplies no event history.
    Four months is a given reference benchmark; we do not reconstruct a memory. The target
    respondent answer is held out and is never loaded by this notebook.

    Define two qualities: **reserve coverage** in months of essential spending at a fixed
    spending basis, and **reference interruption duration** in months for a selected event.
    Sharing a unit does not make them the same dimension. We provisionally assign them to
    separate one-dimensional domains; this case does not establish psychological integrality.
    “Finance” alone would be a topic label, not evidence for a domain.

    The class **reserve-adequate-for-reference** contains pairs satisfying reserve ≥ reference.
    Both separate coordinate ranges can include every nonnegative value, yet many pairs are
    excluded. The diagonal relationship is indispensable. It is a class of situations, not a
    validated natural kind called “financial security.”
    """)
    code("""
    finance_dimensions = {
        "reserve": {"quality": "reserve coverage at fixed essential-spending basis",
                    "unit": "month", "values": "nonnegative durations", "structure": "ordered"},
        "reference": {"quality": "duration of selected reference interruption",
                      "unit": "month", "values": "nonnegative durations", "structure": "ordered"},
    }
    finance_domains = {name: {"dimensions": [name], "basis": "provisional separability"}
                       for name in finance_dimensions}
    finance_space = {"id": "coverage-reference-v0.1", "domains": list(finance_domains),
                     "admissibility": "all nonnegative duration pairs on the declared bases",
                     "comparisons": "duration order only; no psychological metric"}
    coverage_class = {"id": "reserve-adequate-for-reference", "category": "task class",
                      "space": finance_space["id"], "required_properties": [],
                      "necessary_relationship": {"left": "reserve", "operator": ">=", "right": "reference"},
                      "prototype": None}
    coverage_instance = {
        "referent": "P0001 hypothetical circumstances", "time": "illustrative assessment t0",
        "attribution": hypothetical_circumstances["basis"], "space": finance_space["id"],
        "coordinates": {"reserve": (hypothetical_circumstances["reserve_months"],) * 2,
                        "reference": (hypothetical_circumstances["interruption_months"],) * 2},
        "inferred_expectations": [],
    }
    show(finance_dimensions); show(finance_domains); show(finance_space)
    show(coverage_class); show(coverage_instance)
    """)
    md("""
    **Predict:** reserve [3, 5] and reference 4 admit both adequate and inadequate pairs. An
    answer requires unresolvedness, not a guessed midpoint. But reserves [1, 3] are inadequate
    for *every* completion. Suggested question: “Why can't independent reserve and interruption
    ranges express the adequate class?”

    For a rectangular possibility set, all pairs satisfy reserve ≥ reference exactly when
    the minimum reserve is at least the maximum reference. No pair satisfies it when the
    maximum reserve is below the minimum reference. Otherwise both outcomes are possible.
    `None` here expands to [0, ∞): finite nonnegative durations with no known upper bound.
    Infinity is a bound, not an observed duration. `()` represents an empty set from conflicting
    constraints. Coupled observations would require a joint possibility region instead.
    """)
    code("%prompt")
    code("""
    def assess_coverage(instance):
        if instance["space"] != coverage_class["space"]:
            return {"status": "alignment-gap", "reason": "different coordinate interpretation"}
        raw = instance["coordinates"]
        if any(raw[name] == () for name in ["reserve", "reference"]):
            return {"status": "inconsistent", "reason": "no admissible completion"}
        bounds = {name: (0, math.inf) if raw[name] is None else raw[name]
                  for name in ["reserve", "reference"]}
        if any(len(pair) != 2 or not all(isinstance(v, (int, float)) and not math.isnan(v) for v in pair)
               or not 0 <= pair[0] <= pair[1] or not math.isfinite(pair[0])
               for pair in bounds.values()):
            return {"status": "outside-model", "reason": "expected nonnegative ordered duration bounds"}
        relation = coverage_class["necessary_relationship"]
        if relation["operator"] != ">=":
            raise ValueError("This teaching evaluator implements >= only.")
        rlo, rhi = bounds[relation["left"]]
        ilo, ihi = bounds[relation["right"]]
        status = ("included" if rlo >= ihi else "excluded" if rhi < ilo else "unresolved")
        return {"status": status, "possible": bounds,
                "all_pairs_pass": rlo >= ihi, "no_pair_passes": rhi < ilo}

    def financial_instance(reserve, reference):
        x = copy.deepcopy(coverage_instance)
        x["coordinates"] = {"reserve": reserve, "reference": reference}
        return x

    # EDIT these possibilities, then run this cell and the policy experiment below.
    reserve_possible, reference_possible = (3, 5), (4, 4)
    edited_finance = financial_instance(reserve_possible, reference_possible)
    show(assess_coverage(edited_finance))
    trials = [("original 2 versus 4", (2, 2), (4, 4)),
              ("equality is sufficient", (4, 4), (4, 4)),
              ("known shortfall", (1, 3), (4, 4)),
              ("uncertain across boundary", (3, 5), (4, 4)),
              ("unknown reserve", None, (4, 4)),
              ("unknown reserve, zero reference", None, (0, 0)),
              ("unknown reference", (2, 2), None),
              ("conflicting reserve constraints", (), (4, 4))]
    table(["Situation", "Reserve possibilities", "Reference possibilities", "Assessment"],
          [[name, r, i, assess_coverage(financial_instance(r, i))["status"]] for name, r, i in trials])

    fig, ax = plt.subplots(figsize=(6.5, 4.5))
    x = np.linspace(0, 7, 100)
    ax.fill_between(x, 0, x, color="#cce8d8", label="reserve ≥ reference")
    ax.fill_between(x, x, 7, color="#f3e1da", label="reserve < reference")
    ax.plot(x, x, color="#34735b", lw=2)
    for name, r, i in trials[:3]:
        ax.plot(r, [i[0], i[0]], "o-", lw=3, label=name)
    current = assess_coverage(edited_finance)
    if ("possible" in current
            and all(current["possible"][name][0] <= 7 for name in ["reserve", "reference"])):
        from matplotlib.patches import Rectangle
        r, i = [tuple(min(v, 7) for v in current["possible"][name])
                for name in ["reserve", "reference"]]
        ax.add_patch(Rectangle((r[0], i[0]), r[1]-r[0], i[1]-i[0],
                              facecolor="#7352a5", edgecolor="#7352a5", alpha=0.3))
        ax.plot([r[0], r[1], r[1], r[0], r[0]], [i[0], i[0], i[1], i[1], i[0]],
                "o-", color="#7352a5", lw=2, label="editable possibility set (visible portion)")
    ax.set(xlim=(0, 7), ylim=(0, 7), xlabel="Reserve coverage (months)",
           ylabel="Reference interruption (months)",
           title="Editable assessment: " + current["status"] + " (view: 0–7 months)")
    ax.legend(fontsize=8, loc="upper left"); fig.tight_layout(); plt.show()
    """)
    md("""
    **Feedback:** [3, 5] versus 4 is unresolved; [1, 3] versus 4 is excluded. Missing reserves
    with reference zero are included because the entire nonnegative range satisfies the
    condition. The current r10 scalar calculation returns unknown for a missing operand;
    the extra conclusion comes from the proposed explicit admissible-value semantics.

    Two exact reports—2 months and 5 months—are not automatically the interval [2, 5]. Keep
    their separate attributions. If someone asserts both as simultaneous constraints under the
    same interpretation, their intersection is empty, hence inconsistent. An interval would add
    unsupported intermediate possibilities and conceal the disagreement.

    ## The concept assessment does not choose the answer

    The existing authored policy first checks essential bills. If unpaid, it chooses
    *not satisfied* and stops; if payment status is unknown, it stops unresolved. If paid,
    adequate reserves lead to *pretty well satisfied*, inadequate reserves to *more or less
    satisfied*, and missing comparison information to unresolved. These are authored priority
    and answer-mapping commitments. They do not follow from the meaning of “adequate.”

    The teaching policy below applies that mapping to the new assessment, with an explicit
    unresolved outcome for inconsistent, misaligned, or out-of-scope inputs. Its trace records
    the checks actually made. This models the proposed interface; the subsequent cell runs
    the existing Racket program separately.
    """)
    code("""
    def proposed_policy(bills_paid, instance):
        if bills_paid is not None and type(bills_paid) is not bool:
            raise ValueError("Bill payment must be True, False, or None.")
        trace = [{"check": "essential bills paid", "value": bills_paid}]
        if bills_paid is None:
            answer = "unresolved"
        elif bills_paid is False:
            answer = "not-satisfied"
        else:
            assessment = assess_coverage(instance)
            trace.append({"check": coverage_class["id"], "assessment": assessment})
            answer = {"included": "pretty-well", "excluded": "more-or-less"}.get(
                assessment["status"], "unresolved")
        return {"answer": answer, "trace": trace + [{"select-and-stop": answer}]}

    # EDIT: keep the same finances and change only the bill-payment proposition.
    bills_paid = True
    show(proposed_policy(bills_paid, edited_finance))
    table(["Bill status", "Answer", "Coverage assessed?"], [
        [paid, result["answer"], any(s.get("check") == coverage_class["id"] for s in result["trace"])]
        for paid in [True, False, None]
        for result in [proposed_policy(paid, edited_finance)]])
    """)
    md("""
    **Try it:** change reserves to (5, 5), keep reference (4, 4), and rerun from the financial
    experiment. With paid bills the answer becomes pretty-well. Then set `bills_paid = False`.
    The policy stops at bills and never evaluates coverage. The concept has the same boundary;
    its relevance to the decision depends on policy.

    The next check invokes the existing P0001 Racket program, which uses the scalar r10 forms
    shown earlier. It checks two exact cases and one missing-value case; no interval is passed
    to r10. It prints the actual baseline trace and compares the proposed calculation. Matching
    exact cases shows continuity for those inputs, not general runtime equivalence.
    """)
    code("""
    if shutil.which("racket") is None:
        raise RuntimeError("Install Racket to reproduce the existing-runtime comparison.")
    print(subprocess.check_output(["racket", "--version"], text=True).strip())
    program = ROOT / "learning/notebooks/decision-dsl/programs/P0001.rkt"

    def run_existing(reserve, reference):
        request = {"root": str(ROOT), "overrides": {"essential_bills_paid": True,
                   "reserve_months": reserve, "interruption_months": reference}}
        run = subprocess.run(["racket", str(program)], input=json.dumps(request),
                             text=True, capture_output=True, check=True, timeout=30)
        if run.stderr:
            raise RuntimeError(run.stderr)
        return json.loads(run.stdout)

    baseline = run_existing(2, 4)
    show({"existing_program": "P0001.rkt", "answer": baseline["answer"], "trace": baseline["trace"]})
    comparisons = []
    for r, i in [(2, 4), (5, 4), (None, 0)]:
        current = run_existing(r, i)
        proposed = proposed_policy(True, financial_instance(None if r is None else (r, r), (i, i)))
        comparisons.append([r, i, current["answer"], proposed["answer"]])
    table(["Reserve", "Reference", "Existing r10 + Racket policy", "Proposed semantic demonstration"], comparisons)
    """)
    md("""
    ## What is necessary, and what remains a choice?

    We need explicit quality meanings, domain boundaries, regions, relationships, and evidence
    status to support the distinctions demonstrated here. A particular serialization or a new
    DSL keyword does not follow from that need.

    | Response | What it provides | What remains outside the model |
    | --- | --- | --- |
    | Keep r10 and add named predicates | Existing programs keep working; explicit scalar rules can be added | Domain structure and region meaning remain in external prose or functions |
    | Typed records plus ordinary functions, as here | Inspectable meanings; reusable regions; exact checks for this bounded scope | Shared validation, general region operations, calibrated comparisons, and authoring ergonomics |
    | Add these semantic objects to a future DSL version | Could make the same contracts uniformly authorable and inspectable | Requires grammar design, migration, source cases, and runtime conformance evidence |

    Typed records with explicit functions are the simplest adequate alternative for this lesson.
    The proposal argues for representing these distinctions, not for a unique syntax. The
    current runtime remains useful for existing scalar policies. A new grammar should earn its
    cost by making these meanings reusable without hiding them in predicates.

    ## Your next experiment and question scratchpad

    Try one change at a time, predict first, and inspect the intermediate assessment:

    1. In the color trial, keep saturation unknown and change hue to 90°. **Expected:** excluded;
       the hue condition alone rules out red. Restore hue 359° to recover unresolvedness.
    2. Change the shared sweet-for-recipe boundary from 0.6 to 0.9 and rerun from that definition.
       **Expected:** fruit A becomes excluded; its measured sweetness and APPLE claims do not change.
    3. Set reserve possibilities to (4, 6), reference to (4, 4). **Expected:** included even though
       the reserve is not exact. Raise reference to (5, 5): unresolved.
    4. Consider an emergency-food policy that ignores color. **Expected:** it needs a different
       task class or decision rule; increasing sweetness salience does not erase a hard recipe
       constraint. Explain which object you would revise before writing code.

    Suggested fidelity question: “Which financial facts and decision steps here come from the
    survey, and which were authored? What could the same outputs never establish?”
    Use the empty cell for this or any question. Refresh the source comparison below if you
    change the semantic commitments, rather than treating its original conclusions as new evidence.
    """)
    code("%prompt")

    sources = [
        "CONCEPT-MODEL.md", "design/concepts-v0.1/EXAMPLES.md",
        "learning/reference/Reasoning with Concepts/Conceptual Spaces as a Framework.pdf",
        "lib/representation/decision-choice-r10-candidate/GRAMMAR.md",
        "lib/representation/decision-choice-r10-candidate/core.rkt",
        "lib/representation/decision-choice-r10-candidate/signatures.rkt",
        "lib/representation/r01-process-trace.rkt",
        "learning/notebooks/decision-dsl/programs/P0001.rkt",
        "learning/notebooks/decision-dsl/data/P0001-generated.json",
        "learning/notebooks/decision-dsl/data/satfin-question.json",
        "corpus/R01/round-01/process-records/P0001.json",
        "corpus/R01/round-01/cases/P0001.json",
    ]
    hashes = {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in sources}
    # Execute this guard near setup, before any external runtime is loaded.
    guard = nb.v4.new_code_cell(
        "# Source snapshot guard; editing the teaching records does not alter these files.\n"
        "SOURCE_SHA256 = " + pformat(hashes, width=110, sort_dicts=False) + "\n"
        "changed = [name for name, expected in SOURCE_SHA256.items()\n"
        "           if not (ROOT / name).is_file()\n"
        "           or hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != expected]\n"
        "if changed:\n"
        "    raise RuntimeError('Source snapshot changed; review and rebuild the lesson: ' + ', '.join(changed))\n"
        "print('Source snapshot verified: design 0.1, book chapter, r10 runtime and P0001 inputs.')"
    )
    cells.insert(3, guard)
    md("""
    ## Codex evaluation against the original text

    **19 September 2026 · same-author source comparison.** Scope: chapter 2 of Gärdenfors and
    Osta-Vélez, *Reasoning with Concepts* (MIT Press, 2026), especially pp. 14–15 and 21–26;
    concept design 0.1 and its examples; the local P0001 process and hypothetical-input records;
    the frozen choice-r10 grammar and existing Racket policy. This evaluates the representations,
    not the respondent's decision quality. The notebook contains no new DSL grammar. Source
    hashes are preserved above and in notebook metadata; runtime package versions are in setup.

    **Color.** The representation preserves cyclic hue, the distinction between a dimension and
    an integral domain, and a property as a region of that domain. It shows why a linear numeric
    interpretation fails at the seam. The saturation/brightness box and red boundaries are
    authored additions. They replace the book's fuller color space with a restricted teaching
    model and do not establish perceptual calibration, global convexity, or a metric for color.
    The restricted model reports achromatic inputs outside scope instead of misclassifying them.
    Before generalizing, it needs admissible joint geometry and explicit inapplicable coordinates.

    **Fruit.** The book distinguishes kinds from classes (pp. 21–22), represents APPLE across
    domains with covariation (p. 23), and allows partial prototypes (p. 24). The recipe example
    preserves the compositional distinction by reusing a color property and adding separate
    sweetness and firmness properties. Its exact thresholds, separability assumptions, and
    green→sour default are teaching additions. The partial APPLE record preserves the existence
    of characteristic relationships while leaving boundaries, coefficients, and prototype values
    unavailable. It omits detailed ripeness, size, and shape coordinates; this is not a full APPLE
    model. The fixture's source identification is maintained as an attributed claim, not proven by
    measurements. Treating its sour expectation as a universal rule would change the meaning.

    **Financial coverage.** The source survey supplies no reserves, interruption history, or
    reasoning trace. Those facts and the satisfaction policy belong to the explicitly authored
    P0001 hypothesis. The representation preserves its given 2-versus-4 comparison, equality as
    sufficient coverage, bill priority, three answer alternatives, and unresolved information.
    It neither selects a remembered event nor establishes the respondent's preference, subjective
    satisfaction, or actual choice process. Separate domains and possibility-set reasoning are
    proposal additions. The reserve ≥ reference relation is exact for the declared class; reducing
    it to separate independent bounds would lose meaning. Matching current-runtime answers on
    two exact fixtures verifies only those cases. The missing-reserve/zero-reference difference
    deliberately exposes added semantics, rather than claiming compatibility already exists.

    **Precision and useful scope.** Regions make a predicate's boundary inspectable; domain-specific
    reasons survive into a decision trace; missing, inconsistent, inapplicable, typical, and required
    information are not interchangeable. The examples justify those distinctions for these
    operations. Typed records and explicit functions can preserve the same meaning and are the
    adequate baseline demonstrated here. No empirical cognitive validity, complete theory coverage,
    new runtime implementation, or unique DSL advantage has been established. The book defines a
    conceptual space with a metric (p. 23); our incomplete space descriptions explicitly preserve a
    missing metric and therefore cannot perform its full similarity reasoning. A future grammar
    must retain these qualifications and be tested on source-grounded cases before replacing r10.

    Sources: [chapter 2 PDF](../../reference/Reasoning%20with%20Concepts/Conceptual%20Spaces%20as%20a%20Framework.pdf),
    [semantic proposal](../../../CONCEPT-MODEL.md),
    [specified examples](../../../design/concepts-v0.1/EXAMPLES.md),
    [r10 grammar](../../../lib/representation/decision-choice-r10-candidate/GRAMMAR.md),
    [P0001 source boundary](../../../corpus/R01/round-01/process-records/P0001.json),
    [hypothetical circumstances](data/P0001-generated.json), and
    [executed Racket policy](programs/P0001.rkt).
    """)
    notebook = nb.v4.new_notebook(cells=cells, metadata={
        "kernelspec": {"display_name": "SolveIt (GPT-5.6)", "language": "python", "name": "solveit"},
        "language_info": {"name": "python"},
        "concept_snapshot": {"design": "0.1", "date": "2026-09-19", "source_sha256": hashes,
                             "scope": "semantic demonstration; no grammar or runtime promotion"},
    })
    nb.validate(notebook)
    return notebook


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    notebook = build()
    DEST.parent.mkdir(parents=True, exist_ok=True)
    nb.write(notebook, DEST)
    if args.execute:
        from nbclient import NotebookClient
        client = NotebookClient(notebook, timeout=120, kernel_name="solveit",
                                resources={"metadata": {"path": str(DEST.parent)}})
        client.execute()
        notebook.metadata["concept_snapshot"]["execution"] = {
            "kernel": "solveit", "mode": "fresh kernel; offline",
            "populated_model_prompts": 0,
            "live_model_connection_tested": False,
        }
        nb.validate(notebook)
        nb.write(notebook, DEST)
    print(DEST.relative_to(ROOT))


if __name__ == "__main__":
    main()
