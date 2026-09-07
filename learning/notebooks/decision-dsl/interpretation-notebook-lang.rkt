#lang racket

;; Minimal IRacket namespace for the interpretation verification notebook. The authoritative
;; Interpretation 2.0 loader runs in interpretation-notebook-audit.rkt as a separate Racket process.

(require "solveit.rkt")

(provide (all-from-out racket)
         (all-from-out "solveit.rkt"))
