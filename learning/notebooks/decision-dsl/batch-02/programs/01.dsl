(decision odd-one-out
  (uses everyday-v4)
  (asks "Which object is the least similar to the other two?")
  (options snowman ottoman remote-control)
  (thing snowman        (kind figure)          (living no)  (natural no)  (edible no)  (powered no)  (size large)  (place outdoors))
  (thing ottoman        (kind furniture)       (living no)  (natural no)  (edible no)  (powered no)  (size medium) (place home))
  (thing remote-control (kind device)          (living no)  (natural no)  (edible no)  (powered yes) (size small)  (place home))
  (group "the other 36 people shown the same three objects (each person's first response)"
    (picked snowman 34) (picked ottoman 0) (picked remote-control 2))
  (try odd-on-a-salient-feature
       least-shared-features
       side-with-the-group)
  (answer-with (first-rule-that-answers))
  (predict once))
