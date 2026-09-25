(decision-model
 relational-adequacy
 (version "decision-v0.2")
 (dimension
  reserve
  "Duration of expenditure covered by liquid reserves"
  (ratio (months 1 0) (years 12 0)))
 (dimension interruption "Duration of a reference interruption" (ratio (months 1 0) (years 12 0)))
 (domain
  reserves
  (dimensions reserve)
  (basis "Reserve coverage interpreted separately from interruption duration"))
 (domain
  interruptions
  (dimensions interruption)
  (basis "A reference duration; no claim of psychological integrality with reserves"))
 (relation
  covers
  (at-least reserves reserve interruptions interruption)
  (warrant
   "Authored alignment: both base quantities denote durations in the same stipulated month convention; coverage is at least interruption"))
 (bind reference (value interruption 4 months))
 (bind adequate (call specialize covers reference))
 (bind observed (value reserve (interval 3 5) months))
 (bind
  refined
  (call
   refine
   adequate
   observed
   (text "Hypothetical accepted evidence: these reserves cover the reference interruption")))
 (bind longer (call specialize covers (value interruption 6 months)))
 (query property adequate)
 (query low (call assess adequate (value reserve 2 months)))
 (query boundary (call assess adequate (value reserve 4 months)))
 (query partial (call assess adequate observed))
 (query refined refined)
 (query refined-assessment (call assess adequate refined))
 (query new-context (call assess longer observed))
 (query original-after-context-change observed)
 (query
  contradictory-refinement
  (call
   assess
   adequate
   (call refine adequate (value reserve 2 months) (text "Contradictory accepted claim"))))
 (query unit-aligned (call assess adequate (value reserve 1/3 years)))
 (query unlicensed-cross-quality (call compare (value reserve 4 months) reference))
 (query wrong-subject (call assess adequate reference))
 (query financial-satisfaction (call satisfied adequate observed)))
