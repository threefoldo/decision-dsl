(decision odd-one-out
  (uses everyday-v4)
  (asks "Which object is the least similar to the other two?")
  (options pinball bok-choy fire)
  (thing pinball        (kind game-machine)    (living no)  (natural no)  (edible no)  (powered yes) (size large)  (place arcade))
  (thing bok-choy       (kind food)            (living no)  (natural yes) (edible yes) (powered no)  (size small)  (place home))
  (thing fire           (kind phenomenon)      (living no)  (natural yes) (edible no)  (powered no)  (size medium) (place outdoors))
  (group "the other 41 people shown the same three objects (each person's first response)"
    (picked pinball 7) (picked bok-choy 29) (picked fire 5))
  (try odd-on-a-salient-feature
       least-shared-features
       side-with-the-group)
  (answer-with (first-rule-that-answers))
  (predict once))
