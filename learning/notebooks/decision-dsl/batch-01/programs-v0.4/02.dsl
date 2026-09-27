(decision odd-one-out
  (uses everyday-v4)
  (asks "Which object is the least similar to the other two?")
  (options possum stamp sweeper)
  (thing possum  (kind animal)        (living yes) (natural yes) (edible no) (powered no) (size medium) (place outdoors))
  (thing stamp   (kind office-item)   (living no)  (natural no)  (edible no) (powered no) (size small)  (place office))
  (thing sweeper (kind cleaning-tool) (living no)  (natural no)  (edible no) (powered no) (size medium) (place home))
  (group "the other 67 people shown the same three objects"
    (picked possum 53) (picked stamp 8) (picked sweeper 6))
  (try least-shared-features
       side-with-the-group)
  (answer-with (first-rule-that-answers))
  (predict once))
