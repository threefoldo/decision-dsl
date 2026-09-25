(decision-model
 concept-composition
 (version "decision-v0.2")
 (dimension hue "Circular hue" (angular 360 degree))
 (dimension saturation "Ordered chromatic coordinate" (ordered 0.2 1 index))
 (dimension brightness "Ordered brightness coordinate" (ordered 0.2 0.8 index))
 (dimension sweetness "Ordered sweetness; no metric supplied" (ordered 0 1 index))
 (dimension roundness "Ordered shape; no metric supplied" (ordered 0 1 index))
 (domain
  color
  (dimensions hue saturation brightness)
  (basis "Integral color; chromatic product approximation"))
 (domain taste (dimensions sweetness) (basis "Stipulated separable quality"))
 (domain shape (dimensions roundness) (basis "Stipulated separable quality"))
 (space fruits (domains color taste shape) (regions finite-boxes))
 (property green color (in fruits) (box (hue (arc 80 140))))
 (property purple color (in fruits) (box (hue (arc 270 300))))
 (bind
  banana-boundary
  (region fruits (box (hue (arc 40 100)) (sweetness (interval 0.4 1)) (roundness (interval 0.1 0.3)))))
 (concept
  banana-template
  (in fruits)
  (boundary banana-boundary)
  (parents)
  (typical)
  (basis "Authored class template, not a complete botanical kind"))
 (bind green-banana (call intersect banana-template green))
 (bind purple-and-template (call intersect banana-template purple))
 (bind either-color (call union green purple))
 (bind shape-and-taste (call project banana-template (labels shape taste)))
 (bind purple-variant (call intersect shape-and-taste purple))
 (bind
  green-sample
  (description
   fruits
   (about "green slender sample" "t0" "authored fixture")
   (claims)
   (values
    (hue (one 90))
    (saturation (one 0.7))
    (brightness (one 0.5))
    (sweetness (one 0.7))
    (roundness (one 0.2)))))
 (bind
  purple-sample
  (description
   fruits
   (about "imagined purple slender sample" "t0" "counterfactual fixture")
   (claims)
   (values
    (hue (one 285))
    (saturation (one 0.7))
    (brightness (one 0.5))
    (sweetness (one 0.7))
    (roundness (one 0.2)))))
 (bind
  middle-color
  (description
   fruits
   (about "intermediate hue sample" "t0" "authored near miss")
   (claims)
   (values
    (hue (one 210))
    (saturation (one 0.7))
    (brightness (one 0.5))
    (sweetness (one 0.7))
    (roundness (one 0.2)))))
 (query intersection-region green-banana)
 (query green-member (call assess green-banana green-sample))
 (query specialization (call subset green-banana banana-template))
 (query empty-intersection purple-and-template)
 (query failed-conjunction (call assess purple-and-template purple-sample))
 (query projected-region shape-and-taste)
 (query purple-repaired (call assess purple-variant purple-sample))
 (query changed-class (call subset purple-variant banana-template))
 (query disjunctive-member (call assess either-color purple-sample))
 (query hull-error (call assess either-color middle-color))
 (query observations-preserved (call assess banana-template purple-sample)))
