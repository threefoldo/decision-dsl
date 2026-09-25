(decision-model
 fruit-similarity
 (version "decision-v0.2")
 (dimension hue "Circular hue under fixed viewing conditions" (angular 360 degree))
 (dimension saturation "Authored interval scale" (measured 0.2 1 index))
 (dimension brightness "Authored interval scale" (measured 0.2 0.8 index))
 (dimension sweetness "Authored sweetness interval scale" (measured 0 1 index))
 (dimension roundness "Authored shape interval scale" (measured 0 1 index))
 (domain
  color
  (dimensions hue saturation brightness)
  (basis "Integral color; chromatic product approximation"))
 (domain taste (dimensions sweetness) (basis "One-dimensional teaching projection"))
 (domain shape (dimensions roundness) (basis "One-dimensional teaching projection"))
 (space fruits (domains color taste shape) (regions finite-boxes))
 (property sweet taste (in fruits) (box (sweetness (interval 0.6 1))))
 (concept
  dessert-sample
  (in fruits)
  (boundary sweet)
  (parents)
  (typical)
  (basis "Authored class: sweetness at least 0.6"))
 (concept
  apple
  (in fruits)
  (boundary ?)
  (parents)
  (typical (sweet yes))
  (basis "Attributed APPLE; sweetness is characteristic, not necessary"))
 (bind
  apple-center
  (prototype
   apple
   (source "Authored prototype coordinates")
   (values
    (hue (one 0))
    (saturation (one 0.7))
    (brightness (one 0.5))
    (sweetness (one 0.6))
    (roundness (one 0.9)))))
 (bind
  tomato
  (description
   fruits
   (about "tomato exemplar" "t0" "authored coordinates")
   (claims)
   (values
    (hue (one 5))
    (saturation (one 0.7))
    (brightness (one 0.5))
    (sweetness (one 0.2))
    (roundness (one 0.9)))))
 (bind
  date-fruit
  (description
   fruits
   (about "date exemplar" "t0" "authored coordinates")
   (claims)
   (values
    (hue (one 30))
    (saturation (one 0.7))
    (brightness (one 0.5))
    (sweetness (one 0.9))
    (roundness (one 0.3)))))
 (bind
  unusual-apple
  (description
   fruits
   (about "atypical apple exemplar" "t0" "fixture identifies an apple")
   (claims apple)
   (values
    (hue (one 120))
    (saturation (one 0.7))
    (brightness (one 0.5))
    (sweetness (one 0.3))
    (roundness (one 0.9)))))
 (geometry
  appearance
  (in fruits)
  (within euclidean)
  (across additive)
  (domain-weights (color 2) (taste 0.1) (shape 2))
  (dimension-weights (hue 180 1/3) (saturation 1 1/3) (brightness 1 1/3) (sweetness 1 1) (roundness 1 1))
  (warrant "Authored appearance salience; similarity supplies neither membership nor preference"))
 (geometry
  dessert
  (in fruits)
  (within euclidean)
  (across additive)
  (domain-weights (color 0.1) (taste 4) (shape 0.1))
  (dimension-weights (hue 180 1/3) (saturation 1 1/3) (brightness 1 1/3) (sweetness 1 1) (roundness 1 1))
  (warrant "Authored taste salience for comparison, not a choice policy"))
 (query tomato-appearance (call distance appearance apple-center tomato))
 (query date-appearance (call distance appearance apple-center date-fruit))
 (query tomato-dessert (call distance dessert apple-center tomato))
 (query date-dessert (call distance dessert apple-center date-fruit))
 (query atypical-distance (call distance appearance apple-center unusual-apple))
 (query attributed-apple (call is-a unusual-apple apple))
 (query geometric-apple (call assess apple unusual-apple))
 (query recipe-class (call assess dessert-sample unusual-apple))
 (query sweetness-expectation (call expect unusual-apple sweet)))
