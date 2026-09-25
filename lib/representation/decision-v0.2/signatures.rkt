#lang racket
;; Preserve the broad descriptive library, replacing storage-based numeric contracts.
(require (prefix-in old: "../decision-choice-r10-candidate/signatures.rkt"))
(provide signatures interval-relations (rename-out [old:signature signature]
          [old:signature-operands signature-operands] [old:signature-result signature-result]
          [old:signature-meaning signature-meaning]))
(define interval-relations old:interval-relations)
(define signatures
  (hash-set* (hash-remove old:signatures 'quantity)
   'answer (old:signature '(quantity) 'content "An offered interpreted response value; neither an adopted answer nor a computed resolution.")
   'difference (old:signature '(quantity quantity) 'quantity "The quality's licensed difference operation, preserving the point/change distinction.")
   '< (old:signature '(quantity quantity) 'content "Licensed same-quality comparison returns less; no order is assumed from numeric storage.")
   '<= (old:signature '(quantity quantity) 'content "Licensed comparison returns less or equal.")
   '= (old:signature '(quantity quantity) 'content "Licensed equality or comparison; quality and role must match.")
   '> (old:signature '(quantity quantity) 'content "Licensed comparison returns greater.")
   '>= (old:signature '(quantity quantity) 'content "Licensed comparison returns greater or equal.")
   'range (old:signature '(dimension number number) 'support "Closed possible values of a declared ratio or affine quality in its base unit.")
   'measurement (old:signature '(object dimension quantity) 'content "Attributed interpreted value of this subject's quality; the quality identity must match.")
   'reference (old:signature '(person dimension quantity time) 'content "Holder's interpreted reference value of this quality at this time.")
   'possibilities (old:signature '((enum open closed) (many (kind quantity object truth) 0)) 'support "Possible interpreted values with one quality and role; no probability implied.")))
