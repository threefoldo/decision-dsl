# Cross-dataset explanations for decision-principles 1.0.0

The later [mood-repair reconstruction](../../RECONSTRUCTION.md#two-applications) revisits the coffee-shop example and its original inspection assumption.

The study uses three datasets outside the Psych-101, CaSiNo and donation studies. The everyday and purchase examples are retrospective reconstructions. In a separate Wikipedia check, the recorded vote labels were withheld while the reason statements were interpreted. All the decision logic runs in Lean. [Evidence and source locators](01-evidence.md) · [Worked choices and counterfactuals](Cases.lean)

| Recorded choice | Reason that supports the choice | Change that tests the reasoning |
|---|---|---|
| A HappyDB writer went into the coffee shop | The writer wanted to see which doughnuts looked fresh. Given that inspection required going inside, the route follows. | If both routes afford inspection, this reason leaves both open. Even when it identifies the route, it leaves eating in versus takeaway open. |
| A HappyDB writer requested snuggling over TV or Xbox | The writer explicitly wanted quality time with their husband. Ranking snuggling first on that stated aim reconstructs the request. | Giving all three activities the same value for connection leaves a three-way tie. |
| An Amazon reviewer replaced a thin charger | More battery capacity helped, extra thickness hurt, and the larger unit still fit the intended bag. Giving fit priority and then favoring capacity reconstructs replacement. | Prioritize thinness or make the new unit too large, and the same program selects the old one. |
| An Amazon reviewer bought a stand but carried it selectively | Hands-free support served long typing sessions, while carrying the stand added weight. The benefit of ownership and the benefit of carrying it on a particular outing differ. | When an outing requires the stand, leaving it behind loses a benefit. Weight alone no longer establishes that leaving it behind dominates. |
| Two Wikipedia editors took opposite positions on one biography | One cited local broadcast appearances. The other required international prominence and judged it lacking. The threshold and the assessment belong to the editor. | Under an international threshold, missing evidence leaves the recommendation open. It takes a negative judgment to derive deletion. |
| A daughter asked one parent for homework help | The choice and rival are recorded. The narrator gives no comparative reason. | Both remain possible. An explanation based on expertise, availability or trust would need evidence specific to her case. |

### Masked vote reconstruction

After inspecting discussion 100000001, we took the first two vote records in archive order in each discussion from 100000002 through 100000011. One discussion supplied only one vote, yielding 19 recommendations across ten discussions. A Ruby adapter exposed only IDs and clauses of the voter's rationale. It suppressed clauses containing explicit action words such as keep, delete or redirect, and withheld labels, other speakers, and discussion outcomes. Some fragments still signaled an implicit stance or policy cue. Codex read those fragments, entered a grounds category for every voter, then ran the Lean selector before opening the labels. This is a check on reconstruction from expressed reasons. There is no claim of inferring the vote from evidence available before the editor spoke. [Mask and scorer](afd.rb) · [Fixed case coding and rule](AfD.lean)

| First-pass result | Count |
|---|---:|
| Exact match to the dataset's recorded recommendation | 6 |
| Different exact label | 2 |
| Left open | 11 |
| All selected votes | 19 |

The eight determinate conclusions included seven removals and one retention. The two mismatches were ordinary deletion versus the dataset's speedy-deletion label. Three actual redirects remained open. As context, an always-delete answer would match 12 of the 19 exact labels, including five of the eight cases where the rule gave a direction. Selecting cases with strong rationales and counting only those matches would overstate performance. These ten consecutive discussions and their repeated topics limit generalization. [All predictions and outcomes](afd-results.tsv)

### A gap that justified a new rule

Rejecting the status quo can leave open how to implement the decision. Vote 400000056 mentioned a missing claim of notability. That can explain wanting removal, while its brief rationale leaves the procedure open. Vote 400000085 explicitly invoked the G1 criterion and reported tagging the article. That supplies an additional premise for speedy removal. A third voter, 400000039, saw no need for a standalone article yet discussed merging or redirecting it in the full text. [Wikipedia's G1 criterion](https://en.wikipedia.org/wiki/Wikipedia:Criteria_for_speedy_deletion#G1)

Version 1 adds `compatibleOptions`. Starting from an offered menu, each stated consideration rules out implementations it explicitly contradicts. Unknowns remain possible. Lean proves this membership property for every candidate and any list of considerations. Applied to HappyDB 29865, the desire to inspect the display can eliminate the drive-through, but going inside still permits either takeaway or eating in. The later takeaway order is observed separately. These two uses were developed after the first-pass Wikipedia scores were recorded. They establish the operation's behavior on the examples, and the original scores above stand. [Rule and theorem](../../DecisionPrinciples/PartialChoice.lean) · [Both applications](Cases.lean)

### Reproduce

From the library directory, build with the pinned Lean toolchain. Then run the checks and, with Ruby and unzip installed, compare the replay against the saved results. Set `AFD_ZIP` to the path to the original ConvoKit `wiki-articles-for-deletion-corpus.zip`. The adapter verifies its SHA-256 before reading records.

```sh
lake build
lake env lean studies/cross-dataset-v1/Cases.lean
ruby studies/cross-dataset-v1/afd.rb mask "$AFD_ZIP"
ruby studies/cross-dataset-v1/afd.rb score "$AFD_ZIP" | diff - studies/cross-dataset-v1/afd-results.tsv
```

The worked cases and their known premises are portable. The qualitative selection and coding were performed by the same assistant. Their interpretation has not received independent human review.
