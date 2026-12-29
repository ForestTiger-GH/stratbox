"""Argument-bound views of canonical lifecycle and product reads."""
from collections.abc import Mapping

from stratbox.core.runtime.grants import argument
from stratbox.core.materials.references import same_physical_reference
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.lifecycle import CurrentnessRequest
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.processing import ProcessingPolicy
from stratbox.shared.data.product_lifecycle import (
    DeliveryIntent, ProductCandidate, ProductDeliveryRecord, ProductEdition,
    ProductHistoryQuery, ProductMemberBinding, ProductPublicationIntent, ProductSlotKey, PublicationToken,
)
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors.failures import ExecutionFailure


def _denied(role, operation):
    return ExecutionFailure('provider.undeclared', context={'subject': f'{role}.{operation}'})


def bind_canonical_reads(role, requirements, inputs, accepted_input, admit_material):
    if role == 'lifecycle':
        return {entry.operation: _lifecycle_read(entry, inputs) for entry in requirements}
    scopes = {}
    checks = {}
    for entry in requirements:
        names = entry.input_names
        if names not in scopes:
            scopes[names] = _ProductSubjects(names, inputs, accepted_input, admit_material)
        checks[entry.operation] = scopes[names].bind(entry.operation)
    return checks


def _lifecycle_read(requirement, inputs):
    operation = requirement.operation
    if operation in {'storage_scope', 'publication_state'}:
        return None, None
    if operation == 'resolve_change':
        expected = fingerprint(inputs.get(requirement.input_name))

        def authorize(args, kwargs):
            return fingerprint(argument(args, kwargs, 0, 'change')) == expected
    else:
        goal, state, time, policy, budget, basis = requirement.input_names
        expected = fingerprint((inputs.get(goal), inputs.get(state), inputs.get(policy, ProcessingPolicy()),
            inputs.get(time), inputs.get(budget, 4 * 1024**2), inputs.get(basis)))

        def authorize(args, kwargs):
            return fingerprint((
                argument(args, kwargs, 0, 'goal'), argument(args, kwargs, 1, 'state'),
                argument(args, kwargs, 2, 'policy'), kwargs.get('evaluation_time'), kwargs.get('max_bytes'), kwargs.get('basis'),
            )) == expected

    def check(args, kwargs):
        if not authorize(args, kwargs):
            raise _denied('lifecycle', operation)
    return check, None


class _ProductSubjects:
    """Track only named roots and the typed witnesses returned from those roots."""

    def __init__(self, names, inputs, accepted_input, admit_material):
        self.admit_material = admit_material
        self.references, self.parents = set(), set()
        self.editions, self.edition_headers = set(), set()
        self.slots, self.artifacts = set(), {}
        self.intents, self.transitions, self.deliveries = set(), set(), set()
        for name in names:
            value = inputs.get(name)
            accepted = accepted_input(name)
            if accepted is not None:
                reference = accepted.get('accepted_use_ref')
                self._accept(reference)
                if isinstance(value, ProductEdition) and isinstance(reference, AcceptedUseRef):
                    self.editions.add(reference)
                    self.edition_headers.add(reference)
            if isinstance(value, AcceptedUseRef):
                self.editions.add(value)
                self.edition_headers.add(value)
                self._accept(value)
            elif isinstance(value, ProductSlotKey):
                self.slots.add(value)
            elif isinstance(value, PublicationToken):
                self.slots.add(value.slot)
            elif isinstance(value, ProductPublicationIntent):
                self.transitions.add(value.identity)
                self.editions.add(value.edition)
                self.edition_headers.add(value.edition)
                self.slots.add(value.slot)
            elif isinstance(value, DeliveryIntent):
                self.intents.add(value.identity)
                self.editions.add(value.edition)
                self.edition_headers.add(value.edition)
                self.deliveries.add(value.delivery_id)
                if value.prior_delivery_id is not None:
                    self.deliveries.add(value.prior_delivery_id)
            elif isinstance(value, ImmutableMaterialRef):
                self.artifacts.setdefault(value.effect_id, []).append(value)
            elif isinstance(value, tuple):
                self._members(value)

    def _accept(self, reference):
        if isinstance(reference, AcceptedUseRef):
            self.references.add(reference)
            self.parents.add(reference)

    def _members(self, members):
        for member in members:
            if isinstance(member, ProductMemberBinding):
                self._accept(member.content)
                self._accept(member.representation)
                if member.artifact is not None:
                    self.artifacts.setdefault(member.artifact.reference.effect_id, []).append(member.artifact.reference)
                    self.admit_material(member.artifact.reference)

    def bind(self, operation):
        authorize = self._authorization(operation)

        def check(args, kwargs):
            if authorize is not None and not authorize(args, kwargs):
                raise _denied('products', operation)

        return check, self._observation(operation)

    def _authorization(self, operation):
        def bound(coordinate, admitted, value_type):
            return lambda args, kwargs: (
                isinstance(item := argument(args, kwargs, 0, coordinate), value_type) and item in admitted)

        if operation in {'storage_scope', 'knowledge_cut'}:
            return None
        if operation == 'resolve_product_transition':
            return lambda args, kwargs: (
                isinstance(item := argument(args, kwargs, 0, 'transition'), ProductPublicationIntent)
                and item.identity in self.transitions)
        if operation == 'resolve_product_delivery':
            return lambda args, kwargs: (
                isinstance(item := argument(args, kwargs, 0, 'intent'), DeliveryIntent)
                and item.identity in self.intents)
        if operation == 'product_delivery':
            return bound('identity', self.deliveries, str)
        if operation == 'product_edition':
            return bound('reference', self.editions, AcceptedUseRef)
        if operation == 'product_edition_record':
            return bound('reference', self.edition_headers, AcceptedUseRef)
        if operation == 'product_token':
            return bound('slot', self.slots, ProductSlotKey)
        if operation == 'product_history':
            return lambda args, kwargs: (
                isinstance(item := argument(args, kwargs, 0, 'query'), ProductHistoryQuery)
                and item.slot in self.slots)
        if operation == 'currentness':
            return lambda args, kwargs: (
                isinstance(item := argument(args, kwargs, 0, 'request'), CurrentnessRequest)
                and item.accepted_use in self.references)
        if operation == 'available':
            return lambda args, kwargs: (
                isinstance(item := argument(args, kwargs, 0, 'reference'), ImmutableMaterialRef)
                and any(same_physical_reference(item, ref) for ref in self.artifacts.get(item.effect_id, ())))
        if operation in {'accepted_record', 'value', 'value_size', 'qualifications'}:
            return bound('reference', self.references, AcceptedUseRef)
        raise _denied('products', operation)

    def _observation(self, operation):
        if operation == 'accepted_record':
            def authorized_edges(result, args, kwargs):
                reference = argument(args, kwargs, 0, 'reference')
                if reference in self.parents and isinstance(result, Mapping) and result.get('accepted_use_ref') == reference:
                    self.references.update(binding['accepted_use_ref'] for binding in result.get('input_bindings', ())
                        if isinstance(binding.get('accepted_use_ref'), AcceptedUseRef) and not binding.get('field_path'))
            return authorized_edges
        if operation == 'product_edition':
            def edition(result, args, kwargs):
                if isinstance(result, ProductEdition):
                    self._accept(result.candidate)
                    self._accept(result.assessment)
                    self.slots.add(result.slot)
                    self._members(result.manifest.members)
            return edition
        if operation == 'value':
            def candidate(result, args, kwargs):
                if isinstance(result, ProductCandidate) and argument(args, kwargs, 0, 'reference') in self.parents:
                    self._members(result.manifest.members)
            return candidate
        if operation == 'product_delivery':
            def delivery(result, args, kwargs):
                if isinstance(result, ProductDeliveryRecord):
                    self.edition_headers.add(result.delivery_intent.edition)
            return delivery
        return None
