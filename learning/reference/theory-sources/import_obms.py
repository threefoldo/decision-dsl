"""Recreate the Lean catalog from local HTML snapshots of the listed public pages.

Arguments are the ABC inventory page, the OBMS index page, a directory with
<number>.html for each linked theory, and the destination Lean file.
BeautifulSoup is only used when refreshing sources.
"""
import argparse
import json
from pathlib import Path
import re

from bs4 import BeautifulSoup


def page(path):
    return BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")


def quote(value):
    return json.dumps(value, ensure_ascii=False)


def literal_list(strings):
    return "[" + ", ".join(quote(s) for s in strings) + "]"


RELATIONS = {
    "influences": "influences", "part of": "partOf", "type of": "typeOf",
    "influences (*)": "influencesStar", "positively influences": "positive",
    "transitions to": "transitionsTo", "negatively influences": "negative",
    "correlates with": "correlatesWith", "may influence": "mayInfluence",
    "influences (+)": "influencesPlus", "has attribute": "hasAttribute",
}
DISPOSITIONS = {7: "autonomic", 21: "descriptive", 61: "descriptive",
                15: "integratedIn80", 36: "integratedIn80", 37: "integratedIn80", 38: "integratedIn80"}


def render(abc, index, folder):
    numbered = next(e for e in page(abc).select("ul,ol") if len(e.find_all("li", recursive=False)) == 83)
    names = [li.get_text(strip=True).split(". ", 1) for li in numbered.find_all("li", recursive=False)]
    links = {int(a["href"].split("/")[-1]) for a in page(index).select('a[href^="/theory/"]')}
    if links != set(range(1, 84)) - DISPOSITIONS.keys():
        raise ValueError("Published theory inventory changed")
    content = ["""-- Adapted from Hale et al. (2020), https://doi.org/10.17605/OSF.IO/4DVPE
-- CC BY 4.0, https://creativecommons.org/licenses/by/4.0/
-- The public triples and construct lists have been transcribed into Lean.
-- Catalog titles and original numbers follow Michie et al. (2014).
import DecisionPrinciples.Foundations.TheoryGraph

namespace DecisionDSL.Theory
"""]
    for i, (number, title) in enumerate(names, 1):
        if int(number) != i:
            raise ValueError("Unexpected theory number")
        status = DISPOSITIONS.get(i, "graph")
        edges, concepts = [], []
        if i in links:
            card = page(folder / f"{i}.html")
            if not card.find("h3").get_text(strip=True).startswith(f"Theory {i}:"):
                raise ValueError(f"Wrong page {i}")
            header = card.find(string=lambda t: t and t.strip() == "Theory triples")
            for li in header.parent.find_next("ul").find_all("li", recursive=False):
                source, relation, target = li.stripped_strings
                edges.append(f"⟨{quote(source)}, .{RELATIONS[relation]}, {quote(target)}⟩")
            nodes = card.find("a", attrs={"name": "constructs"}).find_next("ul")
            concepts = [b.get_text(strip=True) for b in nodes.select("li > b")]
            counts = re.search(r"Number of Constructs:\s*(\d+) Number of Triples:\s*(\d+)", card.get_text(" ", strip=True))
            if not counts or not 0 < len(concepts) <= int(counts[1]) or len(edges) != int(counts[2]):
                raise ValueError(f"Source count mismatch for {i}")
        triples = ",\n    ".join(edges)
        content.append(f"def entry{i} : Theory :=\n  ⟨{i}, {quote(title)}, .{status},\n   {literal_list(concepts)},\n   [{triples}]⟩\n")
    content.append("def catalog : List Theory := [\n  " + ",\n  ".join(
        ", ".join(f"entry{i}" for i in range(start, min(start+10, 84))) for start in range(1,84,10))
        + "]\n\nend DecisionDSL.Theory\n")
    return "\n".join(content)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("abc", "index", "cards", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    args.output.write_text(render(args.abc, args.index, args.cards))
