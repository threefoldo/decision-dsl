#lang racket
;; Enforces authored review dispositions; does not infer source meaning or judge fidelity.
(provide (struct-out meaning-check) (struct-out case-review) (struct-out gate-result)
         admission-gate pilot-ready?)
(struct meaning-check (id required? judgment source-anchor program-anchor reader-anchor note) #:transparent)
(struct case-review (id artifact-verified? source-checked? reader-recovery comparator useful? meanings) #:transparent)
(struct gate-result (acceptance blockers) #:transparent)
(define (text? x) (and (string? x) (not (string=? (string-trim x) ""))))
(define (invalid message) (error 'admission-gate message))
(define (admission-gate review)
  (unless (case-review? review) (invalid "expected an authored case-review"))
  (match-define (case-review id artifacts? source? recovery comparator useful? meanings) review)
  (unless (and (text? id) (boolean? artifacts?) (boolean? source?) (boolean? useful?)
               (memq recovery '(none fragment decision unclear))
               (memq comparator '(accept reject unresolved unreviewed))
               (list? meanings) (andmap meaning-check? meanings))
    (invalid "malformed review fields"))
  (define ids (map meaning-check-id meanings))
  (unless (= (length ids) (length (remove-duplicates ids))) (invalid "duplicate meaning IDs"))
  (for ([m meanings])
    (unless (and (text? (meaning-check-id m)) (boolean? (meaning-check-required? m))
                 (memq (meaning-check-judgment m) '(preserved missing altered unsupported unreviewed))
                 (text? (meaning-check-source-anchor m)) (text? (meaning-check-note m))
                 (or (not (meaning-check-program-anchor m)) (text? (meaning-check-program-anchor m)))
                 (or (not (meaning-check-reader-anchor m)) (text? (meaning-check-reader-anchor m))))
      (invalid "meaning checks need source evidence and a substantive explanation")))
  (define losses
    (filter (lambda (m)
              (or (memq (meaning-check-judgment m) '(altered unsupported))
                  (and (meaning-check-required? m) (eq? (meaning-check-judgment m) 'missing))))
            meanings))
  (define ungrounded
    (filter (lambda (m)
              (and (eq? (meaning-check-judgment m) 'preserved)
                   (or (not (meaning-check-program-anchor m))
                       (not (meaning-check-reader-anchor m))))) meanings))
  (define unreviewed (filter (lambda (m) (eq? (meaning-check-judgment m) 'unreviewed)) meanings))
  (define blockers
    (append
     (if artifacts? '() '(artifact-verification-incomplete))
     (if source? '() '(essential-source-verification-incomplete))
     (if (eq? recovery 'decision) '() (list (list 'reader-recovery recovery)))
     (if (eq? comparator 'accept) '() (list (list 'comparator comparator)))
     (if useful? '() '(full-decision-usefulness-not-established))
     (if (and (pair? meanings) (ormap meaning-check-required? meanings)) '() '(required-source-ledger-missing))
     (map (lambda (m) (list 'meaning-loss (meaning-check-id m) (meaning-check-judgment m))) losses)
     (map (lambda (m) (list 'missing-preservation-evidence (meaning-check-id m))) ungrounded)
     (map (lambda (m) (list 'unreviewed-meaning (meaning-check-id m))) unreviewed)))
  (gate-result
   (cond [(or (pair? losses) (eq? comparator 'reject)) 'rejected]
         [(null? blockers) 'accepted]
         [else 'unresolved])
   blockers))
(define (pilot-ready? reviews)
  (and (list? reviews) (<= 3 (length reviews) 5)
       (andmap case-review? reviews)
       (= (length reviews) (length (remove-duplicates (map case-review-id reviews))))
       (andmap (lambda (r) (eq? (gate-result-acceptance (admission-gate r)) 'accepted)) reviews)))

;; Limits: callers must supply honest evidence-bound judgments, version/hash/access checks,
;; the predeclared pilot membership and materially different cases. This function cannot verify
;; those from booleans, discover omitted ledger items, or turn invented anchors into evidence.
