(decision odd-one-out
  (uses everyday-v1)
  (asks "Which object is the least similar to the other two?")
  (choose-from possum stamp sweeper)
  (knows possum  (kind animal)        (living yes) (natural yes) (edible no) (powered no) (size medium) (place outdoors))
  (knows stamp   (kind office-item)   (living no)  (natural no)  (edible no) (powered no) (size small)  (place office))
  (knows sweeper (kind cleaning-tool) (living no)  (natural no)  (edible no) (powered no) (size medium) (place home))
  (group "the other 67 people shown the same three objects"
    (picked possum 53) (picked stamp 8) (picked sweeper 6))
  (try least-shared-features
       side-with-the-group)
  (answer-with (first-rule-that-answers)))
