(decision odd-one-out
  (uses everyday-v3)
  (asks "Which object is the least similar to the other two?")
  (options bok-choy pinball fire)
  (thing bok-choy       (kind food)            (living no)  (natural yes) (edible yes) (powered no)  (size small)  (place home))
  (thing pinball        (kind game-machine)    (living no)  (natural no)  (edible no)  (powered yes) (size large)  (place arcade))
  (thing fire           (kind phenomenon)      (living no)  (natural yes) (edible no)  (powered no)  (size medium) (place outdoors))
  (group "the other 63 people shown the same three objects"
    (picked bok-choy 44) (picked pinball 12) (picked fire 7))
  (try odd-on-a-salient-feature
       least-shared-features
       side-with-the-group)
  (answer-with (first-rule-that-answers))
  (predict once))
