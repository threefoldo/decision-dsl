"""Authored review records. These builders format DSL text; they do not interpret it."""
from textwrap import dedent

CASES = []


def model(identifier, body):
    return f'(decision-model {identifier} (version "decision-v0.2")\n{dedent(body).strip()}\n)'


def case(book, chapter, question, source_location, account, program, requirements,
         prediction, walk, variation, feedback, baseline, review, families,
         kind="theoretical-control", trace_query=None, baseline_code=None):
    CASES.append(dict(book=book, chapter=chapter, question=question,
        source_location=source_location, account=account, program=model(f'{book.lower()}-{chapter:02d}', program),
        requirements=requirements, prediction=prediction, walk=walk,
        variation=variation, feedback=feedback, baseline=baseline, review=review,
        families=families, kind=kind, trace_query=trace_query, baseline_code=baseline_code))


def R(meaning, verdict, mapping, gap):
    assert verdict in {"represented", "partially represented", "not represented", "source unresolved"}
    return dict(meaning=meaning, verdict=verdict, mapping=mapping, gap=gap)
