#lang racket/base

;; Reference sketch of Foundation v2.4 search, for the teaching notebooks in this folder.
;; This module only runs the DSL program: it searches and returns the result as JSON-ready data.
;; Tables and pictures are drawn in Python by search_view.py.
;;
;; Not DSL v0.2 and not a proposed implementation.  A problem is written in a proposed notation,
;; which Racket reads directly as data.  The search then
;;   - reads each vague word against this person's facts first, then the group's, then the population's;
;;   - finds the library rules whose conditions hold in the problem space;
;;   - runs every combination and records what removed or ranked each option.
;; It never invents a fact or a rule: facts come from the problem, rules from the library.

(require racket/list racket/string racket/format)

(provide read-library load-space search result->jsexpr apply-variant)

(define LEVELS '(person group population))    ; search order: most specific first

;; ------------------------------------------------------------------ reading the notation

(define (clauses form head)
  (filter (lambda (c) (and (pair? c) (eq? (car c) head))) form))
(define (one form head [default #f])
  (define found (clauses form head))
  (if (null? found) default (car found)))
(define (source-of form)
  (define s (one form 'source))
  (if s (cadr s) ""))

(define (read-library path)
  (call-with-input-file path read))

(struct fact (level key value source))
(struct meaning (name attr op refs source))
(struct rule (name kind when body source))
(struct statement (kind target strength detail source))
(struct space (name context facts fact-order groups options statements choice meanings rules))
;; facts: path symbol -> fact.  groups: level -> (cons description defined-by-key-or-#f).
;; options: list of (cons name (hash attribute -> value)).

(define (load-space problem library)
  (define meanings
    (for/hash ([m (clauses library 'meaning)])
      (values (cadr m) (meaning (cadr m) (cadr (one m 'attr)) (cadr (one m 'op)) (cdr (one m 'refs)) (source-of m)))))
  (define rules
    (for/list ([r (clauses library 'rule)])
      (rule (cadr r) (cadr (one r 'kind)) (let ([w (one r 'when)]) (if w (cdr w) '()))
            (filter (lambda (c) (and (pair? c) (not (memq (car c) '(kind when source))))) (cddr r))
            (source-of r))))
  (define facts (make-hash))
  (define order '())
  (define groups (make-hash))
  (for ([level-form (list (one problem 'person) (one problem 'group) (one problem 'population))]
        #:when level-form)
    (define level (car level-form))
    (define member (one level-form 'defined-by))
    (hash-set! groups level (cons (~a (cadr level-form)) (and member (cadr member))))
    (for ([f (clauses level-form 'fact)])
      (define path (string->symbol (format "~a.~a" level (cadr f))))
      (hash-set! facts path (fact level (cadr f) (caddr f) (source-of f)))
      (set! order (append order (list path)))))
  (define options
    (for/list ([o (clauses (one problem 'options) 'option)])
      (cons (cadr o) (for/hash ([a (cddr o)]) (values (car a) (cadr a))))))
  (define statements
    (for/list ([s (cdr (one problem 'statements))])
      (statement (car s) (cadr s) (let ([x (one s 'strength)]) (if x (cadr x) 'hard))
                 (if (and (> (length s) 2) (string? (caddr s))) (caddr s) "")
                 (source-of s))))
  (space (cadr problem) (cadr (one problem 'context)) facts order groups options statements
         (cadr (one problem 'choice)) meanings rules))

(define (value-of sp path)
  (define f (hash-ref (space-facts sp) path #f))
  (and f (fact-value f)))
(define (path-level path)
  (string->symbol (car (string-split (symbol->string path) "."))))
(define (option-names sp) (map car (space-options sp)))
(define (attr-of sp option attr) (hash-ref (cdr (assq option (space-options sp))) attr))

;; ------------------------------------------------------------------ variants of a problem (returns new data)
;; (variant BASE edit ...) with edits (add-fact LEVEL (fact ...)), (remove-fact LEVEL KEY), (choice OPTION).

(define (edit-level problem level f)
  (for/list ([c problem]) (if (and (pair? c) (eq? (car c) level)) (f c) c)))
(define (with-fact problem fact-form)
  (edit-level problem 'person (lambda (p) (append p (list fact-form)))))
(define (without-fact problem key)
  (edit-level problem 'person
              (lambda (p) (filter (lambda (c) (not (and (pair? c) (eq? (car c) 'fact) (eq? (cadr c) key)))) p))))
(define (with-choice problem option)
  (for/list ([c problem]) (if (and (pair? c) (eq? (car c) 'choice)) (list 'choice option) c)))

;; ------------------------------------------------------------------ search

(define (compare v op r)
  (case op [(<=) (<= v r)] [(>=) (>= v r)] [(<) (< v r)] [(>) (> v r)] [(=) (equal? v r)]))

(define (holds? sp c)
  (cond [(pair? c) (equal? (value-of sp (car c)) (caddr c))]
        [(eq? c 'reason-for) (for/or ([s (space-statements sp)]) (eq? (statement-kind s) 'reason-for))]
        [else (and (value-of sp c) #t)]))

(define (cond-name c) (if (pair? c) (car c) c))

(struct step (label kind marks uses))                ; marks: option -> 'pass 'fail 'kept 'best 'lower
(struct attempt (number readings weigh steps survivors top reached? blocked uses))
;; readings: list of (list target meaning ref value level)
(struct result (space applicable attempts))

(define (result-paths r) (filter attempt-reached? (result-attempts r)))
(define (result-best r) (let ([p (result-paths r)]) (and (pair? p) (car p))))
(define (attempt-levels a) (map fifth (attempt-readings a)))

(define (reasons-for sp)
  (for/list ([s (space-statements sp)] #:when (eq? (statement-kind s) 'reason-for)) (statement-target s)))
(define (vague-statements sp)
  (filter (lambda (s) (memq (statement-kind s) '(needs avoid))) (space-statements sp)))

(define (reading-choices sp st)
  (define m (hash-ref (space-meanings sp) (statement-target st)))
  (for/list ([ref (sort (meaning-refs m) < #:key (lambda (r) (index-of LEVELS (path-level r))))]
             #:when (value-of sp ref))
    (list (statement-target st) (meaning-name m) ref (value-of sp ref) (path-level ref))))

(define (lex<? a b)
  (cond [(null? a) #f] [(< (car a) (car b)) #t] [(> (car a) (car b)) #f] [else (lex<? (cdr a) (cdr b))]))

(define (run-attempt sp number readings weigh applicable)
  (define reasons (reasons-for sp))
  (define alive (option-names sp))
  (define steps '())
  (define uses '())
  (define (add-step! s) (set! steps (append steps (list s))) (set! uses (append uses (step-uses s))))
  ;; 1. vague statements under the chosen readings
  (for ([st (vague-statements sp)])
    (define reading (assq (statement-target st) readings))
    (define m (hash-ref (space-meanings sp) (second reading)))
    (define ref (third reading))
    (define ref-value (fourth reading))
    (define marks (make-hasheq))
    (for ([o alive])
      (cond [(compare (attr-of sp o (meaning-attr m)) (meaning-op m) ref-value) (hash-set! marks o 'pass)]
            [(and (eq? (statement-strength st) 'soft) (eq? weigh 'liking-outweighs-soft-limit) (memq o reasons))
             (hash-set! marks o 'kept)]
            [else (hash-set! marks o 'fail)]))
    (set! alive (filter (lambda (o) (not (eq? (hash-ref marks o) 'fail))) alive))
    (define member (cdr (hash-ref (space-groups sp) (fifth reading) (cons #f #f))))
    (define kept (for/list ([(o v) marks] #:when (eq? v 'kept)) o))
    (add-step! (step (format "\"~a\": ~a ~a ~a (~a)" (if (string=? (statement-detail st) "") (statement-target st) (statement-detail st))
                             (meaning-attr m) (meaning-op m) ref-value ref)
                     'meaning marks
                     (append (list (meaning-name m) (string->symbol (format "said.~a" (statement-target st))) ref)
                             (if member (list (string->symbol (format "person.~a" member))) '())
                             (if (pair? kept) (cons weigh (for/list ([o kept]) (string->symbol (format "said.~a" o)))) '())))))
  ;; 2. library requirements found applicable
  (for ([r (filter (lambda (r) (eq? (rule-kind r) 'require)) (map car applicable))])
    (define test (cdr (one (rule-body r) 'test)))
    (define attr (first test)) (define op (second test)) (define ref (third test))
    (define ref-value (if (and (symbol? ref) (value-of sp ref)) (value-of sp ref) ref))
    (define marks (make-hasheq))
    (for ([o alive]) (hash-set! marks o (if (compare (attr-of sp o attr) op ref-value) 'pass 'fail)))
    (set! alive (filter (lambda (o) (eq? (hash-ref marks o) 'pass)) alive))
    (add-step! (step (format "~a: ~a ~a ~a" (rule-name r) attr op ref-value) 'require marks
                     (cons (rule-name r) (map cond-name (rule-when r))))))
  ;; 3. library preferences found applicable, in library order
  (define keys '())
  (define ranked alive)
  (for ([r (filter (lambda (r) (eq? (rule-kind r) 'prefer)) (map car applicable))])
    (define body (rule-body r))
    (define-values (key label extra)
      (cond [(one body 'order)
             => (lambda (o) (define attr (cadr o)) (define lv (cddr o))
                  (values (lambda (x) (index-of lv (attr-of sp x attr)))
                          (format "~a: ~a ~a" (rule-name r) attr (string-join (map ~a lv) " > ")) '()))]
            [(one body 'liked-first)
             (values (lambda (x) (if (memq x reasons) 0 1))
                     (format "~a: options with a stated reason first" (rule-name r))
                     (for/list ([t reasons]) (string->symbol (format "said.~a" t))))]
            [else
             (define attr (value-of sp (cadr (one body 'higher-on))))
             (define scale (cdr (one body 'scale)))
             (values (lambda (x) (- (index-of scale (attr-of sp x attr))))
                     (format "~a: higher ~a first" (rule-name r) attr) '())]))
    (set! keys (append keys (list key)))
    (define (key-list x) (map (lambda (k) (k x)) keys))
    (set! ranked (sort ranked lex<? #:key key-list))
    (define best (and (pair? ranked) (key-list (car ranked))))
    (define marks (make-hasheq))
    (for ([o ranked]) (hash-set! marks o (if (equal? (key-list o) best) 'best 'lower)))
    (add-step! (step label 'prefer marks (append (cons (rule-name r) (map cond-name (rule-when r))) extra))))
  (define top
    (if (and (pair? keys) (pair? ranked))
        (filter (lambda (o) (equal? (map (lambda (k) (k o)) keys) (map (lambda (k) (k (car ranked))) keys))) ranked)
        ranked))
  (define reached? (and (memq (space-choice sp) top) #t))
  (define blocked
    (if reached? ""
        (or (for/or ([s steps])
              (case (hash-ref (step-marks s) (space-choice sp) #f)
                [(fail) (format "removed by ~a" (step-label s))]
                [(lower) (format "ranked below ~a by ~a"
                                 (string-join (for/list ([(o v) (step-marks s)] #:when (eq? v 'best)) (~a o)) ", ")
                                 (step-label s))]
                [else #f]))
            "")))
  (attempt number readings weigh steps alive top reached? blocked (remove-duplicates (filter values uses))))

(define (search sp)
  (define applicable
    (for/list ([r (space-rules sp)]
               #:unless (eq? (rule-kind r) 'weigh)
               #:when (andmap (lambda (c) (holds? sp c)) (rule-when r)))
      (cons r (string-join (for/list ([c (rule-when r)])
                             (if (pair? c) (format "~a = ~a" (car c) (caddr c)) (~a c))) ", "))))
  (define vague (vague-statements sp))
  (define soft (for/list ([s vague] #:when (eq? (statement-strength s) 'soft)) (statement-target s)))
  (define weighs (for/list ([r (space-rules sp)] #:when (eq? (rule-kind r) 'weigh)) (rule-name r)))
  (define combos
    (sort (apply cartesian-product (map (lambda (s) (reading-choices sp s)) vague)) <
          #:key (lambda (picks) (for/sum ([p picks]) (index-of LEVELS (fifth p))))))
  (define attempts '())
  (define (add! a) (set! attempts (append attempts (list a))))
  (for ([picks combos])
    (define plain (run-attempt sp (add1 (length attempts)) picks #f applicable))
    (add! plain)
    ;; A weighing rule is tried only where a soft limit removed an option the person gave a reason for.
    (define conflict?
      (for/or ([s (attempt-steps plain)] [st vague] #:when (memq (statement-target st) soft))
        (for/or ([o (reasons-for sp)]) (eq? (hash-ref (step-marks s) o #f) 'fail))))
    (when conflict?
      (for ([w weighs]) (add! (run-attempt sp (add1 (length attempts)) picks w applicable)))))
  (result sp applicable attempts))

;; ------------------------------------------------------------------ variants

(define (apply-variant base variant)
  (for/fold ([p base]) ([edit (cddr variant)])
    (case (car edit)
      [(add-fact) (edit-level p (cadr edit) (lambda (l) (append l (list (caddr edit)))))]
      [(remove-fact)
       (define key (caddr edit))
       (define before (length (clauses (one p (cadr edit)) 'fact)))
       (define after (edit-level p (cadr edit)
                                 (lambda (l) (filter (lambda (c) (not (and (pair? c) (eq? (car c) 'fact) (eq? (cadr c) key)))) l))))
       (when (= before (length (clauses (one after (cadr edit)) 'fact)))
         (error 'variant "no ~a fact named ~a" (cadr edit) key))
       after]
      [(choice) (with-choice p (cadr edit))]
      [else (error 'variant "unknown edit ~a" (car edit))])))

;; ------------------------------------------------------------------ JSON export

(define (j v) (cond [(symbol? v) (symbol->string v)] [(string? v) v] [(number? v) v] [(boolean? v) v]
                    [(list? v) (map j v)] [else (~a v)]))

(define (result->jsexpr r)
  (define sp (result-space r))
  (hasheq
   'status "ok"
   'space
   (hasheq 'name (j (space-name sp)) 'context (space-context sp) 'choice (j (space-choice sp))
           'facts (for/list ([p (space-fact-order sp)])
                    (define f (hash-ref (space-facts sp) p))
                    (hasheq 'path (j p) 'level (j (fact-level f)) 'key (j (fact-key f)) 'value (j (fact-value f)) 'source (fact-source f)))
           'groups (for/hasheq ([(lv g) (space-groups sp)]) (values lv (hasheq 'description (car g) 'defined_by (j (or (cdr g) "")))))
           'options (for/list ([o (space-options sp)])
                      (hasheq 'name (j (car o)) 'attributes (for/hasheq ([(k v) (cdr o)]) (values k (j v)))))
           'statements (for/list ([s (space-statements sp)])
                         (hasheq 'kind (j (statement-kind s)) 'target (j (statement-target s)) 'strength (j (statement-strength s))
                                 'detail (statement-detail s) 'source (statement-source s)))
           'rules (for/list ([x (space-rules sp)])
                    (hasheq 'name (j (rule-name x)) 'kind (j (rule-kind x)) 'source (rule-source x))))
   'applicable (for/list ([a (result-applicable r)])
                 (hasheq 'rule (j (rule-name (car a))) 'kind (j (rule-kind (car a))) 'why (cdr a) 'source (rule-source (car a))))
   'attempts
   (for/list ([a (result-attempts r)])
     (hasheq 'number (attempt-number a)
             'readings (for/list ([p (attempt-readings a)])
                         (hasheq 'target (j (first p)) 'meaning (j (second p)) 'ref (j (third p)) 'value (j (fourth p)) 'level (j (fifth p))))
             'weigh (if (attempt-weigh a) (j (attempt-weigh a)) (json-null*))
             'steps (for/list ([s (attempt-steps a)])
                      (hasheq 'label (step-label s) 'kind (j (step-kind s))
                              'marks (for/hasheq ([(o m) (step-marks s)]) (values o (j m)))
                              'uses (j (step-uses s))))
             'survivors (j (attempt-survivors a)) 'top (j (attempt-top a))
             'reached (attempt-reached? a) 'blocked (attempt-blocked a) 'uses (j (attempt-uses a))))))

(define (json-null*) 'null)
