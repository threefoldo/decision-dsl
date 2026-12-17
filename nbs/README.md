# DecisionDSL Console Notebooks

This directory is the workspace root for Ratchet Console notebooks (`/notebooks`, stored as `.rnb.json` working copies alongside append-only PostgreSQL cell records).

[Open 1216-family-visit in Ratchet](https://ratchet.reasonrig.com/notebooks/project/decision-dsl?file=1216-family-visit.rnb.json). One family visit shows exactly what the case supplies and what the library computes. Follow the generated `visit` record, the shared rules, the separate scoring key and the lesson's own helpers. [Local file](1216-family-visit.rnb.json) · [Lean program](../design/context-and-process/FamilyVisit.lean) · [Replay and code origins](../design/context-and-process/README.md#replay-the-family-visit)

[Open 1215-decision-dsl-design in Ratchet](https://ratchet.reasonrig.com/notebooks/project/decision-dsl?file=1215-decision-dsl-design.rnb.json). It follows [1215-lean-representation](1215-lean-representation.rnb.json). Trace one family visit from the source through four layers of Lean, then test whether a past habit justifies a condition on giving. The [reading copy](../design/context-and-process/notebook.html#compare) lets you change the circumstances and the scoring key separately.

The sidebar opens each local file directly. From a directory preview, choose **Open notebook**. In the editor, choose **Restart & Run All**. In both lessons each Shell cell contains editable Lean 4 between its first and last lines. Save changes before rerunning cells that reuse earlier definitions. The design notebook has its own [local file](1215-decision-dsl-design.rnb.json), [Lean program](../design/context-and-process/DesignLesson.lean) and [replay instructions](../design/context-and-process/README.md#replay-the-design-lesson).

Ratchet opens a notebook by project and filename. New files can omit the top-level `id` and `rev`. Ratchet assigns them on save. Preserve an existing notebook's ID and the IDs of individual cells.

Historical Jupyter notebooks remain preserved under `learning/notebooks/decision-dsl/`.
