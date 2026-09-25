(decision-model
 color-regions
 (version "decision-v0.2")
 (dimension hue "Circular hue under fixed viewing conditions" (angular 360 degree))
 (dimension saturation "Stipulated chromatic interval scale" (measured 0.2 1 index))
 (dimension brightness "Stipulated brightness interval scale" (measured 0.2 0.8 index))
 (domain
  color
  (dimensions hue saturation brightness)
  (basis "Integral color dimensions; authored chromatic product approximation"))
 (space surfaces (domains color) (regions finite-boxes))
 (property
  red
  color
  (in surfaces)
  (box (hue (arc 345 15)) (saturation (interval 0.4 1)) (brightness (interval 0.3 0.7))))
 (property measured-saturation color (in surfaces) (box (saturation (one 0.7))))
 (concept
  red-surface
  (in surfaces)
  (boundary red)
  (parents)
  (typical)
  (basis "Authored class defined by the red region"))
 (geometry
  balanced
  (in surfaces)
  (within euclidean)
  (across additive)
  (domain-weights (color 1))
  (dimension-weights (hue 180 1/3) (saturation 1 1/3) (brightness 1 1/3))
  (warrant "Authored scaled gaps and Euclidean comparison; not calibrated perception"))
 (bind
  west
  (description
   surfaces
   (about "surface A" "t0" "authored control")
   (claims)
   (values (hue (one 359)) (saturation (one 0.7)) (brightness (one 0.5)))))
 (bind
  east
  (description
   surfaces
   (about "surface B" "t0" "authored control")
   (claims)
   (values (hue (one 1)) (saturation (one 0.7)) (brightness (one 0.5)))))
 (bind
  missing
  (description
   surfaces
   (about "surface C" "t0" "partial authored observation")
   (claims)
   (values (hue (one 359)) (saturation ?) (brightness (one 0.5)))))
 (bind
  arc-sample
  (description
   surfaces
   (about "surface D" "t0" "bounded authored observation")
   (claims)
   (values (hue (arc 350 10)) (saturation (one 0.7)) (brightness (one 0.5)))))
 (bind
  measured
  (call refine measured-saturation missing (text "Saturation measurement, same surface and time")))
 (query west-red (call assess red-surface west))
 (query east-red (call assess red-surface east))
 (query separation (call distance balanced west east))
 (query missing-red (call assess red missing))
 (query arc-red (call assess red arc-sample))
 (query measured-red (call assess red measured))
 (query retained-description (call assess red missing)))
