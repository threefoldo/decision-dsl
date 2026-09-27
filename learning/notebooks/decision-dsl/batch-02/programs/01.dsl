(decision odd-one-out
  (uses everyday-v3)
  (asks "Which object is the least similar to the other two?")
  (options ostrich vase robe)
  (thing ostrich        (kind animal)          (living yes) (natural yes) (edible no)  (powered no)  (size large)  (place outdoors))
  (thing vase           (kind container)       (living no)  (natural no)  (edible no)  (powered no)  (size medium) (place home))
  (thing robe           (kind clothing)        (living no)  (natural no)  (edible no)  (powered no)  (size medium) (place home))
  (group "the other 54 people shown the same three objects"
    (picked ostrich 14) (picked vase 15) (picked robe 25))
  (try odd-on-a-salient-feature
       least-shared-features
       side-with-the-group)
  (answer-with (first-rule-that-answers))
  (predict once))
