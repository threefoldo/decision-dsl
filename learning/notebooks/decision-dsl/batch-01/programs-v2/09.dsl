(decision self-description
  (uses everyday-v1)
  (asks "How well does each statement describe you?")
  (scale (1 disagree) (2 unlabeled) (3 neutral) (4 unlabeled) (5 agree))
  (knows (rated "I feel little concern for others." 1)
         (rated "I am interested in people." 5)
         (rated "I sympathize with others' feelings." 5)
         (rated "I leave my belongings around." 1)
         (rated "I get stressed out easily." 5)
         (rated "I am relaxed most of the time." 4)
         (rated "I seldom feel blue." 1)
         (rated "I am the life of the party." 1)
         (rated "I keep in the background." 5)
         (rated "I don't like to draw attention to myself." 5)
         (rated "I have difficulty understanding abstract ideas." 1)
         (rated "I have a vivid imagination." 5)
         (rated "I am quick to understand things." 5))
  (related "I don't mind being the center of attention." opposite-of "I don't like to draw attention to myself.")
  (related "I often feel blue." opposite-of "I seldom feel blue.")
  (related "I am not really interested in others." opposite-of "I am interested in people.")
  (related "I often forget to put things back in their proper place." same-meaning-as "I leave my belongings around.")
  (related "I do not have a good imagination." opposite-of "I have a vivid imagination.")
  (check "I am the life of the party." opposite-of "I keep in the background.")
  (check "I get stressed out easily." opposite-of "I am relaxed most of the time.")
  (check "I sympathize with others' feelings." opposite-of "I feel little concern for others.")
  (check "I am quick to understand things." opposite-of "I have difficulty understanding abstract ideas.")
  (group "respondents from SG with one record per IP address"
    (statement "I don't mind being the center of attention." (share 1 0.16) (share 2 0.225) (share 3 0.213) (share 4 0.271) (share 5 0.131))
    (statement "I often feel blue." (share 1 0.152) (share 2 0.294) (share 3 0.212) (share 4 0.242) (share 5 0.101))
    (statement "I am not really interested in others." (share 1 0.173) (share 2 0.404) (share 3 0.22) (share 4 0.158) (share 5 0.045))
    (statement "I often forget to put things back in their proper place." (share 1 0.181) (share 2 0.274) (share 3 0.148) (share 4 0.245) (share 5 0.152))
    (statement "I do not have a good imagination." (share 1 0.327) (share 2 0.398) (share 3 0.149) (share 4 0.097) (share 5 0.029)))
  (predict "I don't mind being the center of attention."
           "I often feel blue."
           "I am not really interested in others."
           "I often forget to put things back in their proper place."
           "I do not have a good imagination.")
  (try use-the-related-statement
       side-with-the-group)
  (answer-with (if (at-least (count c in (checks) where (applies answered-as-opposites c)) 3)
                   use-the-related-statement
                   side-with-the-group)))
