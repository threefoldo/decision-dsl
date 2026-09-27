(decision odd-one-out
  (uses everyday-v1)
  (asks "Which object is the least similar to the other two?")
  (choose-from squirrel mulch calculator)
  (knows squirrel   (kind animal)          (living yes) (natural yes) (edible no) (powered no)  (size small)  (place outdoors))
  (knows mulch      (kind garden-material) (living no)  (natural yes) (edible no) (powered no)  (size medium) (place outdoors))
  (knows calculator (kind device)          (living no)  (natural no)  (edible no) (powered yes) (size small)  (place office))
  (group "the other 61 people shown the same three objects"
    (picked calculator 53) (picked squirrel 8) (picked mulch 0))
  (try least-shared-features
       side-with-the-group)
  (answer-with (first-rule-that-answers)))
