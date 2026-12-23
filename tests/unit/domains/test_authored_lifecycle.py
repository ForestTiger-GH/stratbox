"""Authored declarations are complete before mechanical catalog assembly."""
from dataclasses import replace

import pytest

from stratbox.actions.model.domains import CommandSpec, DomainSpec, PublicationSpec, SeriesSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.lifecycle import SourceProfile, author_source, assemble_domain


PROFILE = SourceProfile('explicit_stock', 'Reviewed example geometry only.',
    ('Historical layouts and publication due times remain unknown.',), ('stock',))


def source():
    feed = author_source(PublicationSpec('example.feed'), PROFILE)
    return author_source(SeriesSpec('example.series', feed, {'period_model': 'as_of'}, {
        'command.table.extract': CommandSpec(MethodRef('example.methods:extract'), settings={'column': 2}),
    }), PROFILE)


def domain(record):
    return DomainSpec('example', {'publications': {record.publication.id: record.publication}},
        {record.id: record})


def test_record_is_complete_without_reenrichment_and_assembly_preserves_it():
    record = source()
    assert record.lifecycle.measurement == PROFILE.measurement
    assert record.lifecycle.calendar.status == 'observed_only'
    assert record.lifecycle.revision.ordering == 'unknown'
    assembled = assemble_domain(domain(record))
    assert assembled.series[record.id] == record
    ref = record.commands['command.table.extract'].semantic_rules[0]
    assert assembled.rules[ref.rule_id].ref == ref
    assert assembled == assemble_domain(assembled)


def test_assembly_rejects_stale_method_settings_and_changed_meaning():
    record = source()
    spec = record.commands['command.table.extract']
    stale = replace(record, commands={**record.commands,
        'command.table.extract': replace(spec, settings={'column': 3})})
    with pytest.raises(ValueError, match='lifecycle_rule_scope'):
        assemble_domain(domain(stale))
    changed = replace(record, lifecycle=replace(record.lifecycle, scientific_scope='A different scope.'))
    assert changed.lifecycle.declaration_identity != record.lifecycle.declaration_identity
    with pytest.raises(ValueError, match='lifecycle_rule_scope'):
        assemble_domain(domain(changed))
    refreshed = author_source(stale, PROFILE)
    assert refreshed.commands['command.table.extract'].semantic_rules != spec.semantic_rules
    assert assemble_domain(domain(refreshed)).series[record.id] == refreshed


def test_assembly_rejects_unqualified_and_noncanonical_publications():
    record = source()
    bare = replace(record, lifecycle=None)
    with pytest.raises(ValueError, match='invalid_lifecycle'):
        assemble_domain(domain(bare))
    mismatched_feed = replace(record.publication, title='Different publication contract')
    with pytest.raises(ValueError, match='lifecycle_rule_scope'):
        assemble_domain(replace(domain(record), common={'publications': {mismatched_feed.id: mismatched_feed}}))


def test_parameters_are_part_of_the_authored_rule_even_if_the_base_contract_accepts_them():
    from stratbox.actions.model.parameter_profiles import parameter_contracts

    record = source()
    key = 'command.table.extract'
    before = record.commands[key]
    updated = replace(before, parameters=parameter_contracts(('issue_id',)))
    stale = replace(record, commands={key: updated})
    assert before.semantic_rules == updated.semantic_rules
    with pytest.raises(ValueError, match='domain.lifecycle_rule_scope') as caught:
        assemble_domain(domain(stale))
    from stratbox.shared.errors import standard_error_catalog
    context = standard_error_catalog()[caught.value.code].validate_context(caught.value.context)
    assert context == {'reason': 'stale_identity', 'record_ref': record.id,
        'domain_ref': domain(stale).id, 'action_ref': key, 'rule_ref': before.semantic_rules[0].rule_id}
    refreshed = author_source(stale, PROFILE)
    assert refreshed.commands[key].semantic_rules != before.semantic_rules
    assert assemble_domain(domain(refreshed)).series[record.id] == refreshed
