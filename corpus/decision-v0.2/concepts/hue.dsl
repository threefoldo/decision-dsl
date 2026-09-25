(decision-model
 hue-and-applicability
 (version "decision-v0.2")
 (dimension hue "Angular hue under fixed viewing conditions" (angular 360 degrees))
 (dimension chroma "Whether hue applies" (nominal achromatic chromatic))
 (dimension saturation "Bounded saturation coordinate; only order is supplied" (ordered 0 1 fraction))
 (dimension brightness "Bounded brightness coordinate; only order is supplied" (ordered 0 1 fraction))
 (dimension grade "Ordered ratings; gaps are not supplied" (ordinal low medium high))
 (domain
  color
  (dimensions chroma hue saturation brightness)
  (basis
   "Book chapter 2: hue, saturation and brightness are integral; chroma is an authored applicability flag")
  (requires hue (chroma chromatic)))
 (bind
  a
  (state
   color
   (source "Authored surface A")
   (chroma chromatic)
   (hue 359)
   (saturation 0.7 fraction)
   (brightness 0.5 fraction)))
 (bind
  b
  (state
   color
   (source "Authored surface B")
   (chroma chromatic)
   (hue 1)
   (saturation 0.7 fraction)
   (brightness 0.5 fraction)))
 (bind
  gray
  (state
   color
   (source "Authored achromatic surface")
   (chroma achromatic)
   (hue na)
   (saturation 0 fraction)
   (brightness 0.5 fraction)))
 (bind
  missing
  (state
   color
   (source "Chromatic but hue not measured")
   (chroma chromatic)
   (hue ?)
   (saturation 0.7 fraction)
   (brightness 0.5 fraction)))
 (bind a-hue (call view a (label hue)))
 (bind b-hue (call view b (label hue)))
 (bind rotation (difference hue 20 degrees))
 (query account hue)
 (query gap (call gap a-hue b-hue))
 (query midpoint (call midpoint a-hue b-hue))
 (query rotated-gap (call gap (call rotate a-hue rotation) (call rotate b-hue rotation)))
 (query antipodes (call midpoint (value hue 0) (value hue 180)))
 (query ambiguous-composition (call rotate (call midpoint (value hue 0) (value hue 180)) rotation))
 (query achromatic (call view gray (label hue)))
 (query missing-hue (call gap (call view missing (label hue)) b-hue))
 (query
  invalid-joint-state
  (state
   color
   (source "Deliberately inconsistent applicability")
   (chroma achromatic)
   (hue 30)
   (saturation 0 fraction)
   (brightness 0.5 fraction)))
 (query color-mix (call mix a b))
 (query grade-order (call compare (value grade low) (value grade high)))
 (query grade-distance (call gap (value grade low) (value grade high)))
 (query view a-hue))
