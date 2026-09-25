(decision-model
 P0009
 (version "decision-v0.2")
 (dimension
  adults
  "Household members 18 yrs and older (Household Roster)"
  (coded
   (ratio (person 1 0))
   (scope partial)
   (warrant
    "Recorded numeric source labels denote the reported count or duration in the declared unit; source codes alone do not supply magnitudes")))
 (dimension
  age
  "Age of respondent"
  (coded
   (ratio (year 1 0))
   (scope partial)
   (warrant
    "Recorded numeric source labels denote the reported count or duration in the declared unit; source codes alone do not supply magnitudes")
   (29 "29" (value 29 year))
   (30 "30" (value 30 year))
   (31 "31" (value 31 year))
   (34 "34" (value 34 year))
   (35 "35" (value 35 year))
   (37 "37" (value 37 year))
   (38 "38" (value 38 year))
   (41 "41" (value 41 year))
   (42 "42" (value 42 year))
   (43 "43" (value 43 year))
   (44 "44" (value 44 year))
   (45 "45" (value 45 year))
   (46 "46" (value 46 year))
   (50 "50" (value 50 year))
   (51 "51" (value 51 year))
   (54 "54" (value 54 year))
   (57 "57" (value 57 year))
   (60 "60" (value 60 year))
   (68 "68" (value 68 year))
   (80 "80" (value 80 year))
   (83 "83" (value 83 year))))
 (dimension
  babies
  "Household members less than 6 yrs old"
  (coded
   ordinal
   (scope partial)
   (warrant
    "Category order follows source labels in this sample; top-coded endpoints remain categories, with no interval arithmetic")
   (0 "0")
   (1 "1")
   (2 "2 or more (top-coded in current cumulative release)")))
 (dimension
  childs
  "Number of children"
  (coded
   (ratio (child 1 0))
   (scope partial)
   (warrant
    "Recorded numeric source labels denote the reported count or duration in the declared unit; source codes alone do not supply magnitudes")
   (0 "0" (value 0 child))
   (1 "1" (value 1 child))
   (2 "2" (value 2 child))
   (3 "3" (value 3 child))
   (4 "4" (value 4 child))
   (5 "5" (value 5 child))))
 (dimension
  degree
  "R's highest degree"
  (coded
   ordinal
   (scope partial)
   (warrant
    "Category order follows source labels in this sample; top-coded endpoints remain categories, with no interval arithmetic")
   (0 "less than high school")
   (1 "high school")
   (3 "bachelor's")
   (4 "graduate")))
 (dimension
  educ
  "Highest year of school completed"
  (coded
   ordinal
   (scope partial)
   (warrant
    "Category order follows source labels in this sample; top-coded endpoints remain categories, with no interval arithmetic")
   (11 "11th grade")
   (12 "12th grade")
   (13 "1 year of college")
   (14 "2 years of college")
   (15 "3 years of college")
   (16 "4 years of college")
   (17 "5 years of college")
   (18 "6 years of college")
   (19 "7 years of college")
   (20 "8 or more years of college")))
 (dimension
  finalter
  "Change in financial situation"
  (coded
   ordinal
   (scope partial)
   (warrant
    "Category order follows source labels in this sample; top-coded endpoints remain categories, with no interval arithmetic")
   (2 "worse")
   (3 "stayed same")
   (1 "better")))
 (dimension
  hrs1
  "Number of hours worked last week"
  (coded
   (ratio (hour 1 0))
   (scope partial)
   (warrant
    "Recorded numeric source labels denote the reported count or duration in the declared unit; source codes alone do not supply magnitudes")
   (20 "20" (value 20 hour))
   (28 "28" (value 28 hour))
   (30 "30" (value 30 hour))
   (33 "33" (value 33 hour))
   (34 "34" (value 34 hour))
   (35 "35" (value 35 hour))
   (40 "40" (value 40 hour))
   (41 "41" (value 41 hour))
   (42 "42" (value 42 hour))
   (45 "45" (value 45 hour))
   (46 "46" (value 46 hour))
   (50 "50" (value 50 hour))
   (60 "60" (value 60 hour))))
 (dimension
  hrs2
  "Number of hours usually work a week"
  (coded
   (ratio (hour 1 0))
   (scope partial)
   (warrant
    "Recorded numeric source labels denote the reported count or duration in the declared unit; source codes alone do not supply magnitudes")
   (50 "50" (value 50 hour))))
 (dimension
  income16
  "Total family income"
  (coded
   ordinal
   (scope partial)
   (warrant
    "Category order follows source labels in this sample; top-coded endpoints remain categories, with no interval arithmetic")
   (7 "$7,000 to $7,999")
   (9 "$10,000 to $12,499")
   (12 "$17,500 to $19,999")
   (13 "$20,000 to $22,499")
   (18 "$40,000 to $49,999")
   (19 "$50,000 to $59,999")
   (20 "$60,000 to $74,999")
   (21 "$75,000 to $89,999")
   (22 "$90,000 to $109,999")
   (23 "$110,000 to $129,999")
   (25 "$150,000 to $169,999")
   (26 "$170,000 or over")))
 (dimension
  jobfind
  "Could R find equally good job"
  (coded
   ordinal
   (scope partial)
   (warrant
    "Category order follows source labels in this sample; top-coded endpoints remain categories, with no interval arithmetic")
   (3 "not easy")
   (2 "somewhat easy")
   (1 "very easy")))
 (dimension
  joblose
  "Is R likely to lose job"
  (coded
   ordinal
   (scope partial)
   (warrant
    "Category order follows source labels in this sample; top-coded endpoints remain categories, with no interval arithmetic")
   (4 "not likely")
   (3 "not too likely")
   (2 "fairly likely")))
 (dimension
  marital
  "Marital status"
  (coded
   nominal
   (scope partial)
   (warrant "Source labels identify distinct categories; neither numeric order nor distance is asserted")
   (1 "married")
   (2 "widowed")
   (3 "divorced")
   (4 "separated")
   (5 "never married")))
 (dimension
  preteen
  "Household members 6 thru 12 yrs old"
  (coded
   ordinal
   (scope partial)
   (warrant
    "Category order follows source labels in this sample; top-coded endpoints remain categories, with no interval arithmetic")
   (0 "0")
   (1 "1")
   (2 "2 or more (top-coded in current cumulative release)")))
 (dimension
  region
  "Region of interview"
  (coded
   nominal
   (scope partial)
   (warrant "Source labels identify distinct categories; neither numeric order nor distance is asserted")
   (1 "northeast")
   (2 "midwest")
   (3 "south")
   (4 "west")))
 (dimension
  sex
  "Respondents sex"
  (coded
   nominal
   (scope partial)
   (warrant "Source labels identify distinct categories; neither numeric order nor distance is asserted")
   (1 "male")
   (2 "female")))
 (dimension
  socfrend
  "Spend evening with friends"
  (coded
   ordinal
   (scope partial)
   (warrant
    "Category order follows source labels in this sample; top-coded endpoints remain categories, with no interval arithmetic")
   (7 "never")
   (6 "about once a year")
   (5 "several times a year")
   (4 "about once a month")
   (3 "several times a month")
   (2 "once or twice a week")))
 (dimension
  socrel
  "Spend evening with relatives"
  (coded
   ordinal
   (scope partial)
   (warrant
    "Category order follows source labels in this sample; top-coded endpoints remain categories, with no interval arithmetic")
   (7 "never")
   (5 "several times a year")
   (4 "about once a month")
   (3 "several times a month")
   (2 "once or twice a week")
   (1 "almost daily")))
 (dimension
  teens
  "Household members 13 thru 17 yrs old"
  (coded
   ordinal
   (scope partial)
   (warrant
    "Category order follows source labels in this sample; top-coded endpoints remain categories, with no interval arithmetic")
   (0 "0")
   (1 "1")
   (2 "2 or more (top-coded in current cumulative release)")))
 (dimension
  wrkstat
  "Labor force status"
  (coded
   nominal
   (scope partial)
   (warrant "Source labels identify distinct categories; neither numeric order nor distance is asserted")
   (1 "working full time")
   (2 "working part time")
   (3 "with a job, but not at work because of temporary illness, vacation, strike")
   (4 "unemployed, laid off, looking for work")
   (7 "keeping house")))
 (dimension
  satisfaction
  "Satisfaction with present family financial situation"
  (coded
   ordinal
   (scope partial)
   (warrant
    "Least to most satisfied according to the offered question labels; numeric codes are identifiers")
   (3 "Not satisfied at all")
   (2 "More or less satisfied")
   (1 "Pretty well satisfied")))
 (bind
  observed-adults
  (observation
   adults
   (source "corpus/R01/round-01/cases/P0009.json#/recorded_background/attributes/adults")
   (missing "y" "not available in this year")))
 (bind
  observed-age
  (observation
   age
   (source "corpus/R01/round-01/cases/P0009.json#/recorded_background/attributes/age")
   (recorded 29 "29")))
 (bind
  observed-babies
  (observation
   babies
   (source "corpus/R01/round-01/cases/P0009.json#/recorded_background/attributes/babies")
   (recorded 2 "2 or more (top-coded in current cumulative release)")))
 (bind
  observed-childs
  (observation
   childs
   (source "corpus/R01/round-01/cases/P0009.json#/recorded_background/attributes/childs")
   (recorded 2 "2")))
 (bind
  observed-degree
  (observation
   degree
   (source "corpus/R01/round-01/cases/P0009.json#/recorded_background/attributes/degree")
   (recorded 3 "bachelor's")))
 (bind
  observed-educ
  (observation
   educ
   (source "corpus/R01/round-01/cases/P0009.json#/recorded_background/attributes/educ")
   (recorded 16 "4 years of college")))
 (bind
  observed-finalter
  (observation
   finalter
   (source "corpus/R01/round-01/cases/P0009.json#/recorded_background/attributes/finalter")
   (recorded 1 "better")))
 (bind
  observed-hrs1
  (observation
   hrs1
   (source "corpus/R01/round-01/cases/P0009.json#/recorded_background/attributes/hrs1")
   (missing "i" "iap")))
 (bind
  observed-hrs2
  (observation
   hrs2
   (source "corpus/R01/round-01/cases/P0009.json#/recorded_background/attributes/hrs2")
   (recorded 50 "50")))
 (bind
  observed-income16
  (observation
   income16
   (source "corpus/R01/round-01/cases/P0009.json#/recorded_background/attributes/income16")
   (recorded 23 "$110,000 to $129,999")))
 (bind
  observed-jobfind
  (observation
   jobfind
   (source "corpus/R01/round-01/cases/P0009.json#/recorded_background/attributes/jobfind")
   (recorded 2 "somewhat easy")))
 (bind
  observed-joblose
  (observation
   joblose
   (source "corpus/R01/round-01/cases/P0009.json#/recorded_background/attributes/joblose")
   (recorded 4 "not likely")))
 (bind
  observed-marital
  (observation
   marital
   (source "corpus/R01/round-01/cases/P0009.json#/recorded_background/attributes/marital")
   (recorded 1 "married")))
 (bind
  observed-preteen
  (observation
   preteen
   (source "corpus/R01/round-01/cases/P0009.json#/recorded_background/attributes/preteen")
   (recorded 0 "0")))
 (bind
  observed-region
  (observation
   region
   (source "corpus/R01/round-01/cases/P0009.json#/recorded_background/attributes/region")
   (recorded 3 "south")))
 (bind
  observed-sex
  (observation
   sex
   (source "corpus/R01/round-01/cases/P0009.json#/recorded_background/attributes/sex")
   (recorded 2 "female")))
 (bind
  observed-socfrend
  (observation
   socfrend
   (source "corpus/R01/round-01/cases/P0009.json#/recorded_background/attributes/socfrend")
   (recorded 4 "about once a month")))
 (bind
  observed-socrel
  (observation
   socrel
   (source "corpus/R01/round-01/cases/P0009.json#/recorded_background/attributes/socrel")
   (recorded 3 "several times a month")))
 (bind
  observed-teens
  (observation
   teens
   (source "corpus/R01/round-01/cases/P0009.json#/recorded_background/attributes/teens")
   (recorded 0 "0")))
 (bind
  observed-wrkstat
  (observation
   wrkstat
   (source "corpus/R01/round-01/cases/P0009.json#/recorded_background/attributes/wrkstat")
   (recorded 3 "with a job, but not at work because of temporary illness, vacation, strike")))
 (bind
  profile
  (record
   (source "corpus/R01/round-01/cases/P0009.json")
   (adults observed-adults)
   (age observed-age)
   (babies observed-babies)
   (childs observed-childs)
   (degree observed-degree)
   (educ observed-educ)
   (finalter observed-finalter)
   (hrs1 observed-hrs1)
   (hrs2 observed-hrs2)
   (income16 observed-income16)
   (jobfind observed-jobfind)
   (joblose observed-joblose)
   (marital observed-marital)
   (preteen observed-preteen)
   (region observed-region)
   (sex observed-sex)
   (socfrend observed-socfrend)
   (socrel observed-socrel)
   (teens observed-teens)
   (wrkstat observed-wrkstat)))
 (decision
  financial-answer
  (subject "family financial satisfaction")
  (question
   satfin
   (text
    "We are interested in how people are getting along financially these days. So far as you and your family are concerned, would you say that you are pretty well satisfied with your present financial situation, more or less satisfied, or not satisfied at all?")
   (source "learning/notebooks/decision-dsl/data/satfin-question.json#/question"))
  (entity respondent person "survey respondent")
  (information (about respondent) profile)
  (alternatives
   closed
   (option high (answer (category satisfaction 1)))
   (option middle (answer (category satisfaction 2)))
   (option low (answer (category satisfaction 3))))
  (policy
   unknown
   (basis
    "corpus/R01/round-01/process-records/P0009.json: no source-grounded mapping from profile to SATFIN")))
 (query information (call information financial-answer))
 (query question (call question financial-answer))
 (query offered-answers (call alternatives financial-answer))
 (query income-category (call view profile (label income16)))
 (query income-order (call compare (call view profile (label income16)) (category income16 20)))
 (query income-ratio (call ratio (call view profile (label income16)) (category income16 20)))
 (query resolution (call resolve financial-answer))
 (query reported-choice (call occurrences financial-answer (label selected))))
