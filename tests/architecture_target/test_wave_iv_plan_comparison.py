"""Plan comparison keeps broadened producers and required evidence visible."""
from copy import deepcopy

from scripts.compare_prepared_plans import lifecycle_difference, normalized, differences


def plan():
    return {'tasks': [{'command': {'id': 'command.observations.validate',
        'method': {'locator': 'fixture:validate'}, 'target': {'id': 'fixture.series'}}}]}


def rule():
    return {'type': 'RuleDefinition', 'kind': 'valid_observations',
        'producer_ids': ['fixture:validate'], 'proof_kinds': ['value.canonical', 'value.manifest'],
        'scope': {'type': 'ScopeRef', 'kind': 'source', 'key': 'fixture.series', 'members': []},
        'ref': {'type': 'RuleRef', 'rule_id': 'fixture.series.observations.validate', 'identity': 'a' * 64}}


def test_rule_admission_review_refuses_widened_producer_or_scope():
    original = rule()
    difference = {'path': '/tasks/0/command/semantic_rules', 'before': None, 'after': [original]}
    assert lifecycle_difference(difference, plan())
    for mutation in ({'producer_ids': ['fixture:validate', 'unrelated:validate']},
                     {'scope': {**original['scope'], 'key': 'unrelated.series'}},
                     {'proof_kinds': ['caller.flag']}):
        changed = deepcopy(difference)
        changed['after'][0].update(mutation)
        assert lifecycle_difference(changed, plan()) is None


def test_nonempty_new_qualification_obligation_requires_its_own_review():
    assert lifecycle_difference({'path': '/input/qualification_requirements',
        'before': None, 'after': ['actual.proof.required']}, {}) is None


def test_semantic_rules_and_producer_kinds_are_never_removed_from_comparison():
    before = {'type': 'BoundCommand', 'semantic_rules': (), 'qualification_producers': ()}
    after = {**before, 'semantic_rules': ('scope-changed',), 'qualification_producers': ('valid_observations',)}
    delta = differences(normalized(before, compact=True), normalized(after, compact=True))
    assert {row['path'] for row in delta} == {'/semantic_rules', '/qualification_producers'}
