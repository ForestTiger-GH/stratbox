"""Count expression visits independently from timing and memory measurements."""
from statistics import median
from time import perf_counter
import tracemalloc

import pytest

from stratbox.actions.model import Call, CollectCall, GraphBody, OutputRef
from stratbox.actions.preparation import dependencies


def _flat(width):
    members = tuple(Call(f'm{i}', 'scenario.test', {'key': i}) for i in range(width))
    collect = CollectCall('results', tuple(OutputRef(step.step_id, 'dataset') for step in members))
    return GraphBody((*members, collect), {'results': OutputRef('results', 'items')})


def _count(body, monkeypatch):
    visits = 0
    original = dependencies.output_refs

    def counted(expression):
        nonlocal visits
        visits += 1
        yield from original(expression)

    with monkeypatch.context() as patch:
        patch.setattr(dependencies, 'output_refs', counted)
        analysis = dependencies.analyze_graph(body, ('results',))
    assert len(analysis.needed) == len(body.steps)
    return visits


@pytest.mark.parametrize('width', [100, 1_000, 10_000])
def test_flat_cascade_expression_visits_are_linear(width, monkeypatch, record_property):
    body = _flat(width)
    visits = _count(body, monkeypatch)
    assert width <= visits <= 10 * width + 10
    assert visits <= 2 * _count(_flat(width // 2), monkeypatch) + 10
    elapsed = []
    for _ in range(3):
        start = perf_counter()
        dependencies.analyze_graph(body, ('results',))
        elapsed.append(perf_counter() - start)
    tracing = tracemalloc.is_tracing()
    if not tracing:
        tracemalloc.start()
    try:
        baseline = tracemalloc.get_traced_memory()[0]
        if not tracing:
            tracemalloc.reset_peak()
        dependencies.analyze_graph(body, ('results',))
        peak = tracemalloc.get_traced_memory()[1] - baseline
    finally:
        if not tracing:
            tracemalloc.stop()
    values = {'members': width, 'expression_visits': visits,
              'analysis_median_seconds': median(elapsed), 'analysis_peak_bytes': peak}
    for key, value in values.items():
        record_property(key, value)
    print('Dependency analysis', values)
