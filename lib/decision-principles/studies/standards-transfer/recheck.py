"""One targeted revision on development groups. Preserve the first queue."""
import argparse
import gzip
import re
from pathlib import Path
from select_cases import HERE, check, digest, originals

PATTERNS = {
    "advice2": r"\b(?:i asked|i consulted|asked (?:my|a) .{0,25}(?:opinion|advice)).{0,120}(?:recommend|advice|suggest|told me (?:to|not to)|said i should)",
    "fairness2": r"\b(?:my (?:fair )?share|their (?:fair )?share|equal(?:ly)?|everyone else (?:was|is|did)|half (?:the|of the) (?:cost|bill|rent))\b.{0,200}\b(?:i (?:decided|paid|refused|agreed|did|didn.t)|so i|i also)\b",
    "trust2": r"\b(?:i (?:needed|wanted|had) to (?:check|make sure|verify|confirm)|(?:wouldn.t|refused to|couldn.t) .{0,55} until .{0,40}(?:sure|check|proof|verified|confirmed|saw)|i (?:double.checked|confirmed|verified) .{0,80}before)\b"
}


def extend(root,save=False,display=False):
    inventory = [line.split("|") for line in gzip.decompress((HERE/"inventory.psv.gz").read_bytes()).decode().splitlines()[1:]]
    taken = {g for k,g,split,screen,stage in inventory if stage!="-"}
    groups = {k:g for k,g,split,screen,stage in inventory if split=="development" and g not in taken}
    texts = {k:t for k,t,*_ in originals(root) if k in groups}
    out = "key|sample|sha256\n"
    queue = "key|topics\n"
    filters = {name:re.compile(pattern,re.I|re.S) for name,pattern in PATTERNS.items()}
    hits = {}
    for k in groups:
        topics = [n for n,rx in filters.items() if rx.search(texts[k])]
        if topics:
            hits[k] = topics
            queue += k+"|"+",".join(topics)+"\n"
    for family in "HS":
        for topic in filters:
            count = 0
            for k,topics in hits.items():
                if k[0]==family and groups[k] not in taken and topic in topics:
                    taken.add(groups[k])
                    out += f"{k}|{topic}|{digest(texts[k])}\n"
                    count+=1
                    if display:
                        print(k,topic," ".join(texts[k].split()))
                    if count==3:
                        break
    for file,value in [("queue.psv",queue),("extra.psv",out)]:
        if save:
            with (HERE/file).open("x") as dst:
                dst.write(value)
        check((HERE/file).read_text()==value,file)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    parser.add_argument("--save",action="store_true")
    parser.add_argument("--read",action="store_true")
    args = parser.parse_args()
    extend(args.root,args.save,args.read)
