"""Statistical vocabulary is authored once, selected by date and versioned by use."""
from dataclasses import replace
from datetime import date

import pytest

from stratbox.actions.catalog import DomainCatalog, catalog_snapshot
from stratbox.actions.catalog.statistics import compile_statistics
from stratbox.actions.model.domains import DomainSpec, ObservationSemantics, PublicationSpec, SeriesSpec
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.datasets.statistical import RecordProfile
from stratbox.shared.data.harmonisation.selection import StatisticalSelection
from stratbox.shared.data.harmonisation.specs import IndicatorSpec, MemberSpec, FieldBinding, ExtractionSpec, RuleSpec
from stratbox.shared.errors import StratboxValueError


DAY = date(2026, 9, 1)
NAMES = {'ru': 'ru-title', 'en': 'Number of units'}
CONCEPT = IndicatorSpec('sample.count', 'sample', 'units.v1', 'Count at the observation date',
    'eligible units', 'stock', 'as_of', 'monthly', 'units', 1, 'disjoint_only',
    NAMES, {'ru': 'ru-short', 'en': 'Count'}, {'ru': 'ru-unit', 'en': 'Units'},
    aliases={'en': ('Inventory',)})
BINDING = FieldBinding('sample.table', 'main', 's1', 'flat', 'amount', 'units', 1,
                       CONCEPT.id, CONCEPT.definition_id)
PROFILE = RecordProfile('sample.native', 'native', 's1', ('area', 'amount'), ('area',),
    ('amount',), 'companion', ('date',), 'table', 'table', 'projection', ('source',))
SERIES = SeriesSpec('sample.table', PublicationSpec('sample.feed', formats={'json'}),
    ObservationSemantics(('amount',), 'as_of'), {},
    extractions=(ExtractionSpec('counts', {'number': 'amount'}),), record_profile_ids=(PROFILE.id,))


def declarations(**overrides):
    record = DomainSpec('sample', {}, {SERIES.id: SERIES}, indicators=(CONCEPT,),
                        field_bindings=(BINDING,), record_profiles=(PROFILE,))
    return DomainCatalog({'sample': replace(record, **overrides)})


def test_one_field_uses_one_standard_extraction_map_and_one_meaning():
    snapshot = catalog_snapshot(domains=declarations())
    projection = snapshot.statistics
    assert projection.extractions[SERIES.id, 'counts'].parser_method == 'command.table.interpret'
    assert projection.resolve(*BINDING.address, day=DAY) == BINDING
    assert projection.search('inventory', language='en', owner='sample', series=SERIES.id, as_of=DAY) == (CONCEPT,)
    assert projection.search('inventory', language='ru') == ()
    assert projection.record_profiles[PROFILE.id].identity == PROFILE.identity
    selected = StatisticalSelection((CONCEPT.id,), as_of=DAY, controls=('balance',))
    contracts = parameter_contracts(('statistical_selection', 'properties', 'record_profile', 'languages'))
    contracts['statistical_selection'].validate(selected)
    assert projection.bindings_for(selected) == (BINDING,)
    with pytest.raises(TypeError):
        projection.indicators['new'] = CONCEPT
    for value in (CONCEPT, BINDING, SERIES.extractions[0], PROFILE, selected):
        assert restore_tree(canonical_tree(value)) == value


def test_editions_have_inclusive_intervals_and_require_distinguishing_qualifiers():
    old = replace(BINDING, effective_span=(None, date(2026, 8, 31)))
    new = replace(BINDING, effective_span=(DAY, None), qualifiers={'status': 'active'})
    second = replace(new, qualifiers={'status': 'held'})
    lookup = compile_statistics(declarations(field_bindings=(new, old, second)))
    assert lookup.resolve(*BINDING.address, day=date(2026, 8, 31)) == old
    assert lookup.resolve(*BINDING.address, day=DAY) is None
    assert lookup.resolve(*BINDING.address, day=DAY, qualifiers={'status': 'active'}) == new
    with pytest.raises(StratboxValueError, match='ambiguous_binding'):
        compile_statistics(declarations(field_bindings=(replace(old, effective_span=(None, DAY)), new)))
    with pytest.raises(StratboxValueError, match='duplicate_id'):
        compile_statistics(declarations(indicators=(CONCEPT, CONCEPT)))
    with pytest.raises(StratboxValueError, match='labels_required'):
        replace(CONCEPT, titles={'ru': 'ru-title'})
    with pytest.raises(StratboxValueError, match='unknown_dimension'):
        compile_statistics(declarations(field_bindings=(replace(BINDING, dimension_values={'axis': 'all'}),)))
    with pytest.raises(StratboxValueError, match='invalid_quantity'):
        compile_statistics(declarations(field_bindings=(replace(BINDING, native_scale=1000),)))


def test_members_are_literal_and_a_changed_name_does_not_change_scientific_meaning():
    item = replace(CONCEPT, allowed_dimensions=('category',), required_dimensions=('category',))
    member = MemberSpec(item.id, {'category': 'all'}, NAMES, item.short_titles)
    field = replace(BINDING, dimension_values=member.dimension_values)
    catalog = compile_statistics(declarations(indicators=(item,), members=(member,), field_bindings=(field,)))
    assert catalog.members[member.key] == member
    assert catalog.bindings_for(StatisticalSelection((item.id,), dimensions={'category': 'unknown'})) == ()
    relabelled = replace(item, titles={**NAMES, 'ru': 'revised-ru'})
    assert item.meaning_identity == relabelled.meaning_identity
    assert item.display_identity('en') == relabelled.display_identity('en')
    assert item.display_identity('ru') != relabelled.display_identity('ru')


def test_dependencies_are_resolved_at_one_date_and_only_selected_rules_contribute_references():
    role = RuleSpec('r1', 'role', 'identify', SERIES.id, references={'layout': 'sha-a'})
    label = RuleSpec('r2', 'names', 'translate', SERIES.id, ('role',), {'dictionary': 'sha-b'})
    when = RuleSpec('r3', 'aligned_date', 'calendar', SERIES.id, references={'calendar': 'sha-c'})
    catalog = compile_statistics(declarations(property_rules=(when, label, role)))
    assert catalog.dependencies(SERIES.id, ('names',), day=DAY) == (role, label)
    assert catalog.references_for(SERIES.id, ('names',), day=DAY) == {'layout': 'sha-a', 'dictionary': 'sha-b'}
    assert catalog.references_for(SERIES.id, ('aligned_date',), day=DAY) == {'calendar': 'sha-c'}
    with pytest.raises(StratboxValueError, match='cycle'):
        compile_statistics(declarations(property_rules=(replace(role, prerequisites=('names',)), label)))
    with pytest.raises(StratboxValueError, match='unknown_rule'):
        compile_statistics(declarations(property_rules=(replace(role, effective_span=(DAY, None)), label)))
    with pytest.raises(KeyError):
        catalog_snapshot(domains=declarations(property_rules=(replace(when, diagnostics=('missing.code',)),)))


def test_catalog_offers_only_supported_profiles_for_the_typed_entrance():
    def find(domain, case):
        snapshot = catalog_snapshot(domains=domain)
        return snapshot.transitions.find(operation='operation.records.open', case=case, target=SERIES.id,
                                         profile=PROFILE.id)

    assert not find(declarations(), 'dataset')
    profile = replace(PROFILE, writer='statistical_csv', inverse='statistical_csv',
                      status_encoding='value_status', evidence_requirements=('evidence_ref',),
                      order=('area', 'amount', 'period', 'unit', 'scale', 'value', 'value_status',
                             'raw_token', 'evidence_ref'))
    declared = declarations(record_profiles=(profile,))
    assert find(declared, 'dataset')
    assert not find(declared, 'rows')
