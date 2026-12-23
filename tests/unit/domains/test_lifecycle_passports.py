"""Every catalog entry declares bounded competence without inferred support."""
from dataclasses import replace
from datetime import date, datetime, timezone

import pytest

from stratbox.actions.catalog.domains import load_domains
from stratbox.domains.lifecycle import lifecycle_rows
from stratbox.shared.time.calendars import enumerate_expectations


def test_all_domain_records_and_every_binding_have_explicit_lifecycle_dispositions():
    catalog = load_domains()
    counts = [0, 0, 0, 0]
    bindings = {}
    for domain in catalog.domains.values():
        direct = 0
        for index, records in enumerate((domain.series, domain.calculations, domain.products)):
            counts[index] += len(records)
            for record in records.values():
                assert record.lifecycle.target_id == record.id
                assert record.lifecycle.measurement and record.lifecycle.scientific_scope
                assert record.lifecycle.limitations
                for spec in record.commands.values():
                    direct += 1
                    for ref in spec.semantic_rules:
                        assert domain.rules[ref.rule_id].ref == ref
                        assert spec.method.locator in domain.rules[ref.rule_id].producer_ids
                for ref in record.lifecycle.qualification_rules:
                    assert domain.rules[ref.rule_id].ref == ref
        rows = lifecycle_rows(domain)
        assert len(rows) == len(domain.series) + len(domain.calculations) + len(domain.products) + len(domain.common.get('publications', {}))
        for record in domain.common.get('publications', {}).values():
            direct += len(record.commands)
            for spec in record.commands.values():
                for ref in spec.semantic_rules:
                    assert domain.rules[ref.rule_id].ref == ref
        counts[3] += direct
        nested = sum(len(source.publication.commands) for source in domain.series.values()
                     if hasattr(source.publication, 'commands'))
        bindings[domain.id] = (direct, nested)

    # Count direct declarations separately from uses of a nested publication.
    assert bindings == {
        # 40 survey-independent workbook services add validate + standardise,
        # 36 select physical sheets, escrow observes coverage, and the
        # industry issue workbook declares prepare + render.
        'cbr': (889, 0),
        'fns': (19, 0),
        'frank_rg': (115, 42),
        'minfin': (109, 0),
        'rosstat': (47, 20),
    }
    escrow = catalog.domains['cbr'].series['cbr.project_finance.escrow']
    assert escrow.commands['command.document.decode'].method.locator == (
        'stratbox.domains.cbr.methods.materials.project_finance:decode_document')
    assert 'command.archive.select' in catalog.domains['fns'].series['fns.1yur'].commands
    assert 'command.workbook.decode' in catalog.domains['rosstat'].series['rosstat.short_term_indicators'].commands

    # KEP2 CSV and XLSX now share one monthly product and its two profiles.
    # The former format-specific ProductSpec and its one binding are removed.
    monthly = catalog.get('rosstat.kep2.monthly', kind='product')
    assert {profile.format for profile in monthly.product_contract.profiles} == {'csv', 'xlsx'}
    assert 'rosstat.kep2.monthly.xlsx' not in catalog.domains['rosstat'].products
    assert counts == [98, 20, 12, 1179]
    assert sum(direct + nested for direct, nested in bindings.values()) == 1241
    for domain in catalog.domains.values():
        for source in domain.series.values():
            if hasattr(source.publication, 'commands'):
                assert source.publication.lifecycle is not None
                declared = domain.common.get('publications', {}).get(source.publication.id)
                if declared is not None:
                    assert source.publication == declared


def test_source_calendar_and_revision_competence_cannot_be_inferred_from_frequency():
    from stratbox.domains.cbr.common.lifecycle import FORMS_ARCHIVE

    reviewed_cadences = {
        'cbr.reporting_forms.f101': ('month',),
        'cbr.reporting_forms.f102': ('quarter', 'month'),
        'cbr.reporting_forms.f123': ('month',),
        'cbr.reporting_forms.f135': ('month',),
        'cbr.reporting_forms.f802': ('quarter',),
        'cbr.reporting_forms.f805': ('quarter',),
    }
    catalog = load_domains()
    for domain in catalog.domains.values():
        for record in (*domain.series.values(), *domain.common.get('publications', {}).values()):
            lifecycle = record.lifecycle
            assert lifecycle.calendar.source_id == record.id
            assert lifecycle.revision.source_id == record.id
            assert lifecycle.revision.ordering == 'unknown'
            if record.id in reviewed_cadences:
                calendar = lifecycle.calendar
                assert calendar.status == 'partial_scope'
                assert tuple(segment.cadence for segment in calendar.segments) == reviewed_cadences[record.id]
                assert calendar.evidence_ref == FORMS_ARCHIVE
                assert all(segment.evidence_ref == FORMS_ARCHIVE
                    and segment.due_after_days is None for segment in calendar.segments)
                assert lifecycle.expected_scope == 'observed_only'
            else:
                assert lifecycle.calendar.status == 'observed_only'
                assert lifecycle.calendar.segments == ()
            assert record.descriptor.calendar_rule_ref == lifecycle.calendar.identity
            assert record.descriptor.revision_rule_ref == lifecycle.revision.identity


def test_form102_calendar_has_independent_quarterly_and_monthly_issue_grids():
    source = load_domains().get('cbr.reporting_forms.f102')
    expected = enumerate_expectations(source.lifecycle.calendar, date(2024,1,1), date(2025,3,1),
        evaluated_at=datetime(2026,12,1,tzinfo=timezone.utc))
    assert [item.issue_key for item in expected.issues] == [
        '2024-01-01','2024-04-01','2024-07-01','2024-10-01',
        '2025-01-01','2025-02-01','2025-03-01']
    assert all(item.due_at is None for item in expected.issues)
    assert all(item.state == 'unknown' for item in expected.issues)
    assert source.lifecycle.expected_scope == 'observed_only'
    assert any('every bank' in limitation for limitation in source.lifecycle.limitations)


def test_kep2_population_and_fiscal_passports_preserve_actual_measure_semantics():
    catalog = load_domains()
    kep = catalog.get('rosstat.short_term_indicators').lifecycle
    assert len(kep.expected_members) == 11
    assert 'investment' in kep.expected_members and 'agriculture' in kep.expected_members
    assert catalog.get('rosstat.population_municipalities').lifecycle.measurement == 'annual_stock_at_january_1'
    fiscal = catalog.get('minfin.fedbud.annex3.monthly').lifecycle
    assert fiscal.measurement == 'row_declared_ytd' and fiscal.quantity_kinds == ('flow',)
    movement = catalog.get('minfin.nwf.flows').lifecycle
    assert movement.quantity_kinds == ('stock',)
    assert movement.measurement == 'reviewed_fund_closing_balance_rows'


def test_delivered_filename_identity_does_not_grant_business_layout_support():
    domain = load_domains().domains['frank_rg']
    for source in domain.series.values():
        assert source.lifecycle.status == 'observed_only'
        assert source.lifecycle.quantity_kinds == ()
        assert source.lifecycle.calendar.segments == ()
        assert 'business cell maps' in source.lifecycle.limitations[0]
        assert all(domain.rules[ref.rule_id].kind != 'expected_coverage'
            for ref in source.lifecycle.qualification_rules)


def test_semantic_rule_identity_changes_with_actual_method_settings():
    from stratbox.domains.lifecycle import SourceProfile, author_source
    domain = load_domains(('fns',)).domains['fns']
    source = domain.series['fns.sme']
    name = 'command.table.extract'
    spec = source.commands[name]
    changed = replace(source, commands={**source.commands, name: replace(spec, settings={'changed': True})})
    lifecycle = source.lifecycle
    profile = SourceProfile(lifecycle.measurement, lifecycle.scientific_scope, lifecycle.limitations,
        lifecycle.quantity_kinds, lifecycle.expected_members, lifecycle.reference_dependencies,
        lifecycle.calendar, lifecycle.status, lifecycle.expected_scope, lifecycle.revision)
    rebuilt = author_source(changed, profile)
    assert rebuilt.commands[name].semantic_rules != spec.semantic_rules
    assert author_source(source, profile) == source


def test_alignment_records_only_the_reference_edition_actually_used():
    from types import SimpleNamespace
    from stratbox.domains.cbr.common.contracts import MappingRules, SubjectBinding
    from stratbox.domains.cbr.methods.alignment.observations import align
    from stratbox.shared.data.assessment import Assessment
    from stratbox.shared.data.datasets.models import SourceDataset
    source_id = 'cbr.example'
    source = SourceDataset(source_id, ({'subject_namespace':'source.region', 'subject':'01',
        'metric':'m', 'period':'2024-01-01'},), assessment=Assessment('complete'))
    consumed = []
    context = SimpleNamespace(checkpoint=lambda:None, use=consumed.append)
    rules = MappingRules(source_id, bindings=(SubjectBinding('source.region', '01',
        'canonical.region', 'RU-01', 'reference-edition-2024', date(2024,1,1), date(2024,12,31)),))
    result = align({'dataset':source}, rules, context)['dataset']
    assert result.rows[0]['subject'] == 'RU-01'
    assert len(consumed) == 1 and consumed[0].exact_identity == 'reference-edition-2024'
    assert consumed[0].subject_key.key == 'source.region->canonical.region'
    assert consumed[0].relevant_scope.members == ('source.region:01',)
    consumed.clear()
    older = replace(source, rows=({**source.rows[0], 'period':'2023-01-01'},))
    result = align({'dataset':older}, rules, context)['dataset']
    assert result.rows[0]['subject'] == '01' and result.assessment.status == 'partial'
    assert consumed == []
