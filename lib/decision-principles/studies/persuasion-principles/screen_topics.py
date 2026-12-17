"""Find passages for review. Matches never become factors automatically."""
import re

TOPICS = {
    "history": r"donat\w* (?:to (?:them|this|it|you|save|the|your)\b|.*before|.*past|.*previous)|(?:already|used to|previously|before|regularly|past|each|monthly|annually|every|often|always|sometimes|have|had|never|once|usually|did|i.ve|i.d) .{0,30}(?:giv|donat|support)|(?:giv|donat)\w* .{0,40}(?:monthly|year|regular|already|annual|often)|commit|pledge",
    "advice": r"you (?:think|suggest|recommend|giving|going to|are donating|donate|will give|will donate|be donating|expect|would like|would give)|you.*(?:give|giving|donat)|recommend|suggest|match|joining|join you|should i|how much|ideal|minimum",
    "fairness": r"\bfair\b|equally|fairness|unfair|\bequal\b|evenly|\bshare\b|both|mutual|split|same amount|half|everyone|everybody|together|match",
    "cost": r"small|little|cheap|afford|not much|such a|only .{0,7}(?:cent|dollar)|isn.t much|spare|expensive|tiny|a lot of money|no big deal|won.t miss|just .{0,6}cent",
    "trust": r"trust|legitim|reput|research|grade [aA]|rated|rating|\brate\b|charity watch|navigator|verify|require|directly|at least|specific|legit|evidence|\bproof\b|make sure|scam",
}

def candidates(groups, cases):
    for root,c in cases.items():
        for t in groups[root]:
            if int(t["id"]) > int(c["through"]) and t["id"] != c["stop"]:
                continue
            if t["meta"]["role"] != 1:
                continue
            keys = [k for k, pattern in TOPICS.items() if re.search(pattern,t["text"],re.I)]
            if keys:
                yield root,t["id"],",".join(keys), " ".join(t["text"].split())
            if t["id"]==c["stop"]:
                break
