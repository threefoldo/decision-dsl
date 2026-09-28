;; general-v1: illustrative rules for functional-v0.1. No rule mentions a domain (money, charity, donation);
;; domain words appear only as constants in programs. Written 2026-09-28 from three hand-worked conversations
;; (design/functional-v0.1/NOTE.md §3). Untested on any outcome.
(library general-v1
  (constants essentials nothing)

  ;; evidence about the people in the decision (open world: absent means unknown)
  (predicate needed-for 2 person (says "resource ?1 is needed for ?2"))
  (predicate contributes-regularly 2 person (says "?1 already contributes regularly to kind of goal ?2"))
  (predicate values 2 person (says "?1 values goal ?2"))
  (predicate same-situation 2 person (says "?1 is in the same situation as ?2"))
  (predicate takes 2 person (says "?1 takes option ?2"))
  (predicate moves-action-later 2 person (says "?1 moves the action ?2 outside the decision setting"))
  (predicate puts-first 2 person (says "?1 puts ?2 first"))

  ;; the options and general knowledge (closed world)
  (predicate costs 2 world (says "option ?1 costs ?2"))
  (predicate serves 2 world (says "option ?1 serves goal ?2"))
  (predicate part-of 2 world (says "?1 is a part of ?2"))
  (predicate small 1 world (says "?1 is small"))

  ;; only rules conclude these (closed world)
  (predicate not-free 1 derived (says "?1 is not free to spend"))
  (predicate ruled-out 1 derived (says "option ?1 is ruled out"))
  (predicate need-met 1 derived (says "the need behind goal ?1 is already met"))
  (predicate affordable 1 derived (says "option ?1 costs only what is free to spend"))
  (predicate has-reason 1 derived (says "the person has a reason to take option ?1"))

  (rule essentials-first
    (says "Something needed for essentials is not free to spend on anything else.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (when (needed-for ?r essentials))
    (then (add (not-free ?r))))

  (rule large-part-is-not-free
    (says "A part of something not free to spend is not free either, unless the part is small.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (when (not-free ?r) (part-of ?p ?r) (no (small ?p)))
    (then (add (not-free ?p))))

  (rule cannot-pay
    (says "An option that costs something not free to spend is ruled out.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (when (option ?o) (costs ?o ?r) (not-free ?r))
    (then (add (ruled-out ?o))))

  (rule already-covered
    (says "Someone who already contributes regularly to a kind of goal treats a new request for it as covered.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (when (contributes-regularly person ?k) (option ?o) (serves ?o ?g) (kind-of ?g ?k))
    (then (add (need-met ?g))))

  (rule no-reason-to-pay
    (says "An option whose goal's need is already met is ruled out.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (when (option ?o) (serves ?o ?g) (need-met ?g))
    (then (add (ruled-out ?o))))

  (rule moved-outside-the-setting
    (says "An action the person moves outside the decision setting is often not taken.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (when (moves-action-later person ?o))
    (then (add (ruled-out ?o))))

  (rule affordable-if-free
    (says "An option is affordable when what it costs is free to spend.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (when (option ?o) (costs ?o ?r) (no (not-free ?r)))
    (then (add (affordable ?o))))

  (rule reason-from-a-valued-goal
    (says "An option that serves a goal the person values gives them a reason to take it.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (when (option ?o) (serves ?o ?g) (values person ?v) (kind-of ?g ?v))
    (then (add (has-reason ?o))))

  (rule reason-from-a-peer
    (says "Someone in the same situation taking an option gives the person a reason to take it too.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (when (takes ?p ?o) (same-situation ?p person) (option ?o))
    (then (add (has-reason ?o))))

  (rule take-an-affordable-option-with-a-reason
    (says "Take an option that is affordable, that the person has a reason for, and that is not ruled out.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (when (has-reason ?o) (affordable ?o) (no (ruled-out ?o)))
    (then (choose ?o)))

  (rule the-only-option-left
    (says "When every option but one is ruled out, take the one left.")
    (source "illustrative: functional-v0.1 NOTE §3")
    (when (only-remaining ?o))
    (then (choose ?o))))
