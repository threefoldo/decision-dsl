(decision-model
 temperature-positions-and-changes
 (version "decision-v0.2")
 (dimension
  temperature
  "Temperature position, distinct from temperature change"
  (affine (C 1 0) (F 5/9 -160/9)))
 (dimension
  time
  "A separate affine quality with superficially identical coordinates"
  (affine (C 1 0) (F 5/9 -160/9)))
 (bind cold (value temperature 10 C))
 (bind warm (value temperature 20 C))
 (bind delta (call difference warm cold))
 (bind middle (call interpolate cold warm 1/2))
 (query account temperature)
 (query change-C delta)
 (query change-F (call convert delta (label F)))
 (query position-F (call convert cold (label F)))
 (query shift (call shift cold delta))
 (query interpolate-then-convert (call convert middle (label F)))
 (query
  convert-then-interpolate
  (call interpolate (call convert cold (label F)) (call convert warm (label F)) 1/2))
 (query add-positions (call add cold warm))
 (query ratio-positions (call ratio warm cold))
 (query shift-by-position (call shift cold warm))
 (query same-numbers-different-quality (call difference warm (value time 10 C)))
 (query thermal-mixture (call mix cold warm)))
