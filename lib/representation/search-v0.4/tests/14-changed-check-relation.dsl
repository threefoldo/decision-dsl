; Review probe changed-check-relation: the four checks declared same-meaning-as instead of opposite-of.
; answered-as-opposites now requires a declared opposite, so no check holds and the policy falls back to the group.
; v0.2 ignored the relation and gave the same answer as before.
; expect-status: ok
; expect-note: condition fails, so side-with-the-group
(decision self-description
  (uses everyday-v4)
  (asks "How well does each statement describe you?")
  (options on-scale (1 disagree) (2 unlabeled) (3 neutral) (4 unlabeled) (5 agree))
  (thing "I feel little concern for others." (rating 1))
  (thing "I am interested in people." (rating 5))
  (thing "I sympathize with others' feelings." (rating 5))
  (thing "I leave my belongings around." (rating 1))
  (thing "I get stressed out easily." (rating 5))
  (thing "I am relaxed most of the time." (rating 4))
  (thing "I seldom feel blue." (rating 1))
  (thing "I am the life of the party." (rating 1))
  (thing "I keep in the background." (rating 5))
  (thing "I don't like to draw attention to myself." (rating 5))
  (thing "I have difficulty understanding abstract ideas." (rating 1))
  (thing "I have a vivid imagination." (rating 5))
  (thing "I am quick to understand things." (rating 5))
  (thing "I don't mind being the center of attention." (relation opposite-of) (partner "I don't like to draw attention to myself."))
  (thing "I often feel blue." (relation opposite-of) (partner "I seldom feel blue."))
  (thing "I am not really interested in others." (relation opposite-of) (partner "I am interested in people."))
  (thing "I often forget to put things back in their proper place." (relation same-meaning-as) (partner "I leave my belongings around."))
  (thing "I do not have a good imagination." (relation opposite-of) (partner "I have a vivid imagination."))
  (check "I am the life of the party." same-meaning-as "I keep in the background.")
  (check "I get stressed out easily." same-meaning-as "I am relaxed most of the time.")
  (check "I sympathize with others' feelings." same-meaning-as "I feel little concern for others.")
  (check "I am quick to understand things." same-meaning-as "I have difficulty understanding abstract ideas.")
  (group "respondents from SG with one record per IP address" (about "I don't mind being the center of attention.") (people 5264) (share 1 0.16) (share 2 0.225) (share 3 0.213) (share 4 0.271) (share 5 0.131))
  (group "respondents from SG with one record per IP address" (about "I often feel blue.") (people 5262) (share 1 0.152) (share 2 0.294) (share 3 0.212) (share 4 0.242) (share 5 0.101))
  (group "respondents from SG with one record per IP address" (about "I am not really interested in others.") (people 5271) (share 1 0.173) (share 2 0.404) (share 3 0.22) (share 4 0.158) (share 5 0.045))
  (group "respondents from SG with one record per IP address" (about "I often forget to put things back in their proper place.") (people 5271) (share 1 0.181) (share 2 0.274) (share 3 0.148) (share 4 0.245) (share 5 0.152))
  (group "respondents from SG with one record per IP address" (about "I do not have a good imagination.") (people 5261) (share 1 0.327) (share 2 0.398) (share 3 0.149) (share 4 0.097) (share 5 0.029))
  (try use-the-related-statement
       side-with-the-group)
  (answer-with (if (applies answers-follow-meanings) use-the-related-statement side-with-the-group))
  (predict (each item in "I don't mind being the center of attention."
                     "I often feel blue."
                     "I am not really interested in others."
                     "I often forget to put things back in their proper place."
                     "I do not have a good imagination.")))
