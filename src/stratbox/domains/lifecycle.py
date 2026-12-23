"""Build authored records and mechanically assemble their semantic rules.

Profiles describe competence, never observations or accepted qualifications.
Each method declaration has its own identity and scope in the selected snapshot.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

from stratbox.actions.model.domains import (
    DataLifecycleSpec, PublicationSpec, CalculationSpec, ProductSpec,
)
from stratbox.actions.model.immutable import fingerprint
from stratbox.shared.data.history.policy import RevisionRule
from stratbox.shared.data.qualifications import RuleDefinition, RuleRef, ScopeRef
from stratbox.shared.time.calendars import CalendarRule
from stratbox.shared.errors import StratboxValueError, StratboxTypeError
from stratbox.shared.errors.context import reference_context


@dataclass(frozen=True, slots=True)
class SourceProfile:
    measurement: str
    scientific_scope: str
    limitations: tuple[str, ...]
    quantities: tuple[str, ...] = ()
    expected_members: tuple[str, ...] = ()
    references: tuple[str, ...] = ()
    calendar: CalendarRule | None = None
    status: str = 'partial_scope'
    expected_scope: str = 'observed_only'
    revision: RevisionRule | None = None


_RULE_KINDS = {
    'command.material.identify': 'source_attribution',
    'command.table.extract': 'compatible_layout',
    'command.observations.validate': 'valid_observations',
    'command.observations.align': 'integrated_mapping',
    'command.calculate.formula': 'scientific_derivation',
    'command.calculate.sors': 'scientific_derivation',
    'command.calculate.change': 'calculation_applicability',
    'command.calculate.flow': 'calculation_applicability',
    'command.calculate.index': 'calculation_applicability',
    'command.calculate.ratio': 'calculation_applicability',
    'command.values.certify': 'scientific_derivation',
    'command.observations.assemble': 'scientific_derivation',
    'command.product.render': 'artifact_representation',
}
_ENTRANCES = {
    'command.material.identify': 'original',
    'command.table.extract': 'physical',
    'command.table.interpret': 'tables',
    'command.observations.validate': 'observations',
    'command.observations.align': 'observations',
    'command.calculate.formula': 'observations',
    'command.calculate.sors': 'observations',
    'command.calculate.change': 'observations',
    'command.calculate.flow': 'observations',
    'command.calculate.index': 'observations',
    'command.calculate.ratio': 'observations',
    'command.view.prepare': 'observations',
    'command.product.render': 'view',
}


def _commands(record, declaration_identity):
    commands = {}
    refs = []
    for action_id, spec in record.commands.items():
        kind = _RULE_KINDS.get(action_id)
        if kind is None:
            commands[action_id] = spec
            refs.extend(spec.semantic_rules)
            continue
        rule_id = record.id + '.' + action_id.removeprefix('command.')
        identity = _rule_identity(record.id, action_id, spec, declaration_identity)
        ref = RuleRef(rule_id, identity)
        refs.append(ref)
        commands[action_id] = replace(spec, semantic_rules=(ref,))
    return commands, tuple(refs)


def _rule_identity(record_id, action_id, spec, declaration_identity):
    return fingerprint((record_id, action_id, spec.method, spec.settings,
        spec.applicability, spec.parameters, declaration_identity))


def _declaration_identity(record, lifecycle):
    return fingerprint((lifecycle.declaration_identity, getattr(record, 'semantics', None),
        getattr(record, 'inputs', None), getattr(record, 'settings', None)))


def author_source(record, profile):
    """Complete one declaration using explicit facts supplied by its owner.

    Calendar and revision unknowns are explicit competence limits. This helper
    never chooses economic meaning by interpreting a record identifier.
    """
    if not isinstance(profile, SourceProfile):
        raise StratboxTypeError('domain.invalid_lifecycle')
    calendar = profile.calendar or CalendarRule(record.id + '.calendar', record.id,
        status='observed_only')
    revision = profile.revision or RevisionRule(record.id + '.revision', record.id, scope='asset',
        ordering='unknown', status='unknown')
    lifecycle = DataLifecycleSpec(record.id, 'source', profile.status, profile.measurement,
        profile.expected_scope, profile.scientific_scope, profile.limitations,
        calendar=calendar, revision=revision, expected_members=profile.expected_members,
        reference_dependencies=profile.references,
        retained_entrances=tuple(sorted({_ENTRANCES[key] for key in record.commands if key in _ENTRANCES})),
        quantity_kinds=profile.quantities)
    commands, refs = _commands(record, _declaration_identity(record, lifecycle))
    return replace(record, commands=commands, lifecycle=replace(lifecycle, qualification_rules=refs))


def _author_consumer(record, responsibility, *, scientific_scope, limitations, status, mode):
    if responsibility == 'product':
        measurement = 'inherited_from_exact_operands'
    else:
        measurement = 'declared_calculation_and_exact_operands'
    lifecycle = DataLifecycleSpec(record.id, responsibility, status, measurement,
        'not_applicable', scientific_scope, tuple(limitations),
        retained_entrances=tuple(sorted({_ENTRANCES[key] for key in record.commands if key in _ENTRANCES})),
        applicability_mode=mode)
    commands, refs = _commands(record, _declaration_identity(record, lifecycle))
    return replace(record, commands=commands, lifecycle=replace(lifecycle, qualification_rules=refs))


def author_calculation(record, *, scientific_scope, limitations, status='partial_scope', mode='unqualified'):
    """Declare a calculation's actual mode without granting operand authority."""
    if not isinstance(record, CalculationSpec) or mode == 'not_applicable':
        raise StratboxTypeError('domain.invalid_lifecycle')
    return _author_consumer(record, 'calculation', scientific_scope=scientific_scope,
        limitations=limitations, status=status, mode=mode)


def author_product(record, *, scientific_scope, limitations, status='partial_scope'):
    """Declare representation competence separately from source qualification."""
    if not isinstance(record, ProductSpec):
        raise StratboxTypeError('domain.invalid_lifecycle')
    return _author_consumer(record, 'product', scientific_scope=scientific_scope,
        limitations=limitations, status=status, mode='not_applicable')


def _scope_error(domain, record, reason, action_id=None, ref=None):
    context = reference_context(domain_ref=domain.id, record_ref=record.id,
        action_ref=action_id, rule_ref=getattr(ref, 'rule_id', None))
    return StratboxValueError('domain.lifecycle_rule_scope', context={'reason': reason, **context})


def assemble_domain(domain):
    """Collect authored rule references; never repair or enrich declarations."""
    rules = dict(domain.rules)
    publications = domain.common.get('publications', {})
    records = (*publications.values(), *domain.series.values(),
        *domain.calculations.values(), *domain.products.values())
    seen = {}
    for record in records:
        if record.lifecycle is None:
            raise StratboxValueError('domain.invalid_lifecycle')
        publication = getattr(record, 'publication', None)
        if isinstance(publication, PublicationSpec):
            canonical = publications.get(publication.id)
            if canonical is not None and publication != canonical:
                raise _scope_error(domain, record, 'publication_conflict')
            if publication.lifecycle is None:
                raise StratboxValueError('domain.invalid_lifecycle')
            seen[(type(publication), publication.id)] = publication
        key = (type(record), record.id)
        previous = seen.get(key)
        if previous is not None and previous != record:
            raise StratboxValueError('domain.record_identity')
        seen[key] = record
    for record in seen.values():
        refs = set()
        for action_id, spec in record.commands.items():
            kind = _RULE_KINDS.get(action_id)
            for ref in spec.semantic_rules:
                refs.add(ref)
                if kind is None:
                    if ref.rule_id not in rules:
                        raise _scope_error(domain, record, 'missing_rule', action_id, ref)
                    continue
                if ref.rule_id != record.id + '.' + action_id.removeprefix('command.'):
                    raise _scope_error(domain, record, 'rule_id', action_id, ref)
                if ref.identity != _rule_identity(record.id, action_id, spec,
                        _declaration_identity(record, record.lifecycle)):
                    raise _scope_error(domain, record, 'stale_identity', action_id, ref)
                definition = RuleDefinition(ref, kind, ScopeRef('source', record.id),
                    (spec.method.locator,), ('value.canonical', 'value.manifest'))
                existing = rules.get(ref.rule_id)
                if existing is not None and existing != definition:
                    raise _scope_error(domain, record, 'definition_conflict', action_id, ref)
                rules[ref.rule_id] = definition
        if set(record.lifecycle.qualification_rules) != refs:
            raise _scope_error(domain, record, 'reference_set')
    return replace(domain, rules=rules)


def lifecycle_rows(domain):
    """Finite per-record and per-binding qualification dispositions for diagnostics."""
    rows = []
    groups = (('series', domain.series), ('calculation', domain.calculations),
              ('product', domain.products), ('feed', domain.common.get('publications', {})))
    for kind, records in groups:
        for key, record in records.items():
            lifecycle = record.lifecycle
            rows.append({'domain_id': domain.id, 'target_id': key, 'kind': kind,
                'status': lifecycle.status, 'measurement': lifecycle.measurement,
                'expected_scope': lifecycle.expected_scope,
                'calendar_status': lifecycle.calendar.status if lifecycle.calendar else 'not_applicable',
                'revision_ordering': lifecycle.revision.ordering if lifecycle.revision else 'not_applicable',
                'scientific_scope': lifecycle.scientific_scope, 'limitations': lifecycle.limitations,
                'applicability_mode': lifecycle.applicability_mode,
                'methods': tuple((action, spec.method.locator,
                    tuple(ref.rule_id for ref in spec.semantic_rules)) for action, spec in record.commands.items())})
    return tuple(rows)


def certify_observed_rows(dataset, settings, context, *, producer):
    """Record exact local validity separately from source membership coverage.

    The calling substantive validator has checked the actual rows. This value
    remains a candidate until validation-command acceptance commits its binding.
    """
    from stratbox.shared.data.assessment import Assessment
    from stratbox.shared.data.history import make_validation_certificate
    if dataset.history_membership is not None:
        # A local check of the displayed view cannot replace the exact member
        # certificates referenced by its historical candidates. Preserve those
        # witnesses unchanged; validation acceptance independently verifies
        # every inherited certificate against the exact admitted input uses.
        verify = getattr(context, 'verify_validation_certificate', None)
        if callable(verify):
            from stratbox.shared.data.history import verify_history_certificates
            from stratbox.shared.errors import StratboxValueError
            if not verify_history_certificates(dataset, verify):
                raise StratboxValueError('validation.history_evidence_unverified')
        return dataset
    if not dataset.rows:
        return dataset
    material_identities = tuple(dict.fromkeys(use.coordinate.material_identity
        for use in dataset.source_uses if use.coordinate.material_identity is not None))
    certificate = make_validation_certificate(dataset, rule_id=producer,
        method_identity=getattr(context, 'method_identity', fingerprint((producer, settings))),
        build_identity=getattr(context, 'build_identity', 'direct-domain-evaluation'),
        material_identities=material_identities,
        assessment=Assessment('complete', qualifications=frozenset({'validated_observed_rows'})))
    return replace(dataset, validation_certificates=(certificate,))
