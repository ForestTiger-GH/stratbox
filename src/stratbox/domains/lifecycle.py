"""Attach authored lifecycle meaning to the sole immutable domain catalog.

Profiles describe competence, never observations or accepted qualifications.
Each method declaration has its own identity and scope in the selected snapshot.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from collections.abc import Mapping

from stratbox.actions.model.domains import DataLifecycleSpec, PublicationSpec
from stratbox.actions.model.immutable import fingerprint
from stratbox.shared.data.history.policy import RevisionRule
from stratbox.shared.data.qualifications import RuleDefinition, RuleRef, ScopeRef
from stratbox.shared.time.calendars import CalendarRule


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


def _commands(record, profile, rules):
    commands = {}
    refs = []
    for action_id, spec in record.commands.items():
        kind = _RULE_KINDS.get(action_id)
        if kind is None:
            commands[action_id] = spec
            continue
        rule_id = record.id + '.' + action_id.removeprefix('command.')
        identity = fingerprint((record.id, action_id, spec.method, spec.settings, profile))
        ref = RuleRef(rule_id, identity)
        rules[rule_id] = RuleDefinition(ref, kind, ScopeRef('source', record.id),
            (spec.method.locator,), ('value.canonical', 'value.manifest'))
        refs.append(ref)
        commands[action_id] = replace(spec, semantic_rules=(ref,))
    return commands, tuple(refs)


def _source(record, profile, rules):
    commands, refs = _commands(record, profile, rules)
    calendar = profile.calendar or CalendarRule(record.id + '.calendar', record.id,
        status='observed_only')
    revision = RevisionRule(record.id + '.revision', record.id, scope='asset',
        ordering='unknown', status='unknown')
    lifecycle = DataLifecycleSpec(record.id, 'source', profile.status, profile.measurement,
        profile.expected_scope, profile.scientific_scope, profile.limitations,
        calendar=calendar, revision=revision, expected_members=profile.expected_members,
        qualification_rules=refs, reference_dependencies=profile.references,
        retained_entrances=tuple(sorted({_ENTRANCES[key] for key in commands if key in _ENTRANCES})),
        quantity_kinds=profile.quantities)
    return replace(record, commands=commands, lifecycle=lifecycle)


def _consumer(record, responsibility, rules):
    semantics = getattr(record, 'semantics', None)
    profile = (record.id, semantics, record.settings, record.inputs)
    commands, refs = _commands(record, profile, rules)
    limitations = (
        'Exact accepted operands, method scope, units, periods and perimeter are required for use.',
        'A declaration does not establish input completeness or scientific validity.',
    )
    if responsibility == 'product':
        scope = 'Representations of explicitly qualified selected input; display does not establish source truth.'
        measurement = 'inherited_from_exact_operands'
    else:
        scope = 'Declared numerical purpose with operand-specific applicability and retained assumptions.'
        measurement = 'declared_calculation_and_exact_operands'
        if isinstance(semantics, Mapping) and semantics.get('readiness') == 'requires_publisher_financial_model':
            scope = 'Published fields are preserved; an independently reviewed financial model is required.'
    lifecycle = DataLifecycleSpec(record.id, responsibility, 'partial_scope', measurement,
        'not_applicable', scope, limitations, qualification_rules=refs,
        retained_entrances=tuple(sorted({_ENTRANCES[key] for key in commands if key in _ENTRANCES})))
    return replace(record, commands=commands, lifecycle=lifecycle)


def qualify_catalog(domain, source_profile):
    """Construct the domain's single records without importing scientific parsers."""
    rules = dict(domain.rules)
    common = dict(domain.common)
    publications = common.get('publications')
    if publications is not None:
        common['publications'] = {
            key: _source(value, source_profile(value), rules) for key, value in publications.items()
        }
    series = {}
    for key, value in domain.series.items():
        # A series and its feed refer to one definition in this snapshot. The
        # nested reference must not retain an unqualified copy of the feed.
        publication = common.get('publications', {}).get(getattr(value.publication, 'id', None))
        if publication is not None:
            value = replace(value, publication=publication)
        elif isinstance(value.publication, PublicationSpec):
            publication = _source(value.publication, source_profile(value), rules)
            value = replace(value, publication=publication)
        series[key] = _source(value, source_profile(value), rules)
    calculations = {key: _consumer(value, 'calculation', rules) for key, value in domain.calculations.items()}
    products = {key: _consumer(value, 'product', rules) for key, value in domain.products.items()}
    return replace(domain, series=series, common=common, calculations=calculations, products=products, rules=rules)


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
