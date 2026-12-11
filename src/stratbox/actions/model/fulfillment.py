"""Authored completeness obligations for logical Action scopes."""
from dataclasses import dataclass

from stratbox.shared.data.expectations.fulfillment import POLICIES
from stratbox.shared.data.expectations.models import PHASES, ExpectationSet, _token
from stratbox.shared.errors import StratboxValueError


@dataclass(frozen=True, slots=True)
class FulfillmentRule:
    """Compare an independent expectation to one named accepted output."""
    id: str
    phase: str
    expectation: ExpectationSet | str
    witness_port: str
    policy: str = 'report'
    controlled_ports: tuple[str, ...] = ()
    allow_empty: bool = False

    def __post_init__(self):
        _token(self.id)
        _token(self.witness_port)
        if isinstance(self.expectation, str):
            _token(self.expectation)
        if (self.phase not in PHASES or self.policy not in POLICIES
                or not isinstance(self.expectation, (ExpectationSet, str))
                or type(self.allow_empty) is not bool
                or not isinstance(self.controlled_ports, tuple)
                or len(self.controlled_ports) > 64
                or self.policy == 'report' and self.controlled_ports):
            raise StratboxValueError('expectation.invalid_evaluation_request')
        for port in self.controlled_ports:
            _token(port)
        if len(set(self.controlled_ports)) != len(self.controlled_ports):
            raise StratboxValueError('expectation.invalid_evaluation_request')


def validate_fulfillment(rules, inputs, outputs, *, bound=False):
    key = (lambda value: value.rule) if bound else (lambda value: value)
    if (not isinstance(rules, tuple) or len(rules) > 32
            or any(not isinstance(key(value), FulfillmentRule) for value in rules)
            or len({key(value).id for value in rules}) != len(rules)):
        raise StratboxValueError('expectation.invalid_evaluation_request')
    for item in rules:
        rule = key(item)
        if (not bound and isinstance(rule.expectation, str) and rule.expectation not in inputs
                or {rule.witness_port, *rule.controlled_ports} - outputs.keys()):
            raise StratboxValueError('expectation.invalid_evaluation_request')
