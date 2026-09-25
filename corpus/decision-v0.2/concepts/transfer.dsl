(decision-model
 conserved-volume
 (version "decision-v0.2")
 (dimension
  volume
  "Volume of this liquid, nonnegative and additive under the stated idealization"
  (ratio (mL 1 0) (L 1000 0)))
 (process
  transfer
  (conserves volume)
  (requires no-loss no-addition same-material same-temperature same-pressure)
  (warrant "Authored ideal conservation model motivated by the book's pouring example, chapter 2 p.14")
  (unimplemented
   height
   (requires "A vessel-geometry model, volume, and vessel state")
   (laws geometry-dependent)
   (effect world-process-prediction)
   (preserves process-evidence)
   (warrant "Height prediction is meaningful, but this candidate supplies no vessel geometry")))
 (bind before (value volume 250 mL))
 (query original before)
 (query converted (call convert before (label L)))
 (query
  prediction
  (call
   predict
   transfer
   before
   (conditions
    (no-loss yes)
    (no-addition yes)
    (same-material yes)
    (same-temperature yes)
    (same-pressure yes))))
 (query
  missing-condition
  (call
   predict
   transfer
   before
   (conditions
    (no-loss ?)
    (no-addition yes)
    (same-material yes)
    (same-temperature yes)
    (same-pressure yes))))
 (query
  leaking-transfer
  (call
   predict
   transfer
   before
   (conditions
    (no-loss no)
    (no-addition yes)
    (same-material yes)
    (same-temperature yes)
    (same-pressure yes))))
 (query new-height (call height transfer before))
 (query
  laundering-prediction
  (call
   convert
   (call
    predict
    transfer
    before
    (conditions
     (no-loss yes)
     (no-addition yes)
     (same-material yes)
     (same-temperature yes)
     (same-pressure yes)))
   (label L)))
 (query original-after-prediction before))
