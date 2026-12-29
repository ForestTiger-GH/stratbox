"""Operational errors retain the violated basis while schemas reject false facts."""
from datetime import date, datetime
from io import BytesIO
from struct import pack_into
from types import SimpleNamespace

import pytest

from stratbox.actions.model import SourceRequirement
from stratbox.core.observability.diagnostics import admit_diagnostic, diagnostic_for, normalize_exception
from stratbox.core.formats.dbf_lossless import DBFReader, DBFDecodeError
from stratbox.domains.russia.cbr.errors import DEFINITIONS as CBR_ERRORS
from stratbox.domains.russia.cbr.common.issues import resolve_form_period
from stratbox.shared.errors import ContextField, ErrorCatalog, ErrorCategory, ErrorDefinition, StratboxValueError, standard_error_catalog
from stratbox.shared.errors.context import safe_reference
from stratbox.shared.identity import ByteIdentity


CATALOG = standard_error_catalog().with_definitions(CBR_ERRORS)


def test_date_context_roundtrips_through_occurrence_readmission():
    catalog = ErrorCatalog((ErrorDefinition('fixture.calendar', ErrorCategory.INPUT,
        'Calendar date', 'A calendar-date invariant failed.', 'fixture',
        context_schema={'observed': ContextField('date', required=True)}),))
    original = diagnostic_for('fixture.calendar', catalog=catalog, context={'observed':date(2026, 11, 29)})
    restored = admit_diagnostic(original, catalog=catalog)
    assert dict(restored.context) == {'observed':'2026-11-29'}
    assert restored.diagnostic_id == original.diagnostic_id
    assert restored.omitted_context_fields == 0
    assert catalog['fixture.calendar'].validate_context(restored.context) == restored.context


@pytest.mark.parametrize('value', ['20261129','2026-W48-7','2026-02-30','2026-11-29T00:00:00',datetime(2026,11,29),29,None])
def test_date_context_rejects_noncanonical_dates_and_timestamps(value):
    with pytest.raises(ValueError):
        ContextField('date').validate(value)


@pytest.mark.parametrize('code,status', [('http.unauthorized',401),('http.forbidden',403),
    ('http.not_found',404),('http.rate_limited',429)])
def test_http_status_is_required_and_exact_for_its_code(code,status):
    definition = CATALOG[code]
    assert definition.validate_context({'status_code':status}) == {'status_code':status}
    for context in ({}, {'status_code':200}, {'status_code':True}, {'status_code':404 if status!=404 else 403}):
        with pytest.raises(ValueError):
            definition.validate_context(context)
    occurrence = diagnostic_for(code,catalog=CATALOG,context={'status_code':status,'url':'https://host/path?token=secret'})
    assert dict(occurrence.context) == {'status_code':status}
    assert occurrence.omitted_context_fields == 1
    unknown = diagnostic_for(code,catalog=CATALOG,context={'status_code':status},outcome='unknown')
    assert unknown.retry_advice.value == 'reconcile_first'


def test_missing_material_evidence_identifies_the_required_basis():
    with pytest.raises(StratboxValueError) as caught:
        SourceRequirement(attribution='optional').validate(object())
    error = caught.value
    assert error.code == 'source.evidence_required'
    assert error.context['carrier_kind'] == 'object'
    assert error.context['missing_basis'] == 'typed_material_semantics'
    assert error.context['source_use_count'] == 0
    assert 'source_ref' not in error.context
    assert CATALOG[error.code].validate_context(error.context) == error.context
    occurrence = normalize_exception(error,catalog=CATALOG)[-1]
    assert occurrence.context == error.context
    assert occurrence.omitted_context_fields == 0


def test_source_identity_conflict_is_bounded_and_preserves_expected_basis():
    from stratbox.shared.data.materials.carriers import Material
    required = SourceRequirement(frozenset({'expected.source'}), require_evidence=True)
    with pytest.raises(StratboxValueError) as caught:
        required.validate(Material(b'value',source_id='actual.source'))
    occurrence = normalize_exception(caught.value,catalog=CATALOG)[-1]
    assert occurrence.code == 'source.context_conflict'
    assert occurrence.context['expected_series'] == ('expected.source',)
    assert occurrence.context['physical_source_ref'] == 'actual.source'
    assert occurrence.omitted_context_fields == 0


def test_form102_requires_explicit_flow_interval_and_reports_issue():
    settings = SimpleNamespace(code='102',series_id='cbr.reporting_forms.102',require_measurement=False)
    with pytest.raises(StratboxValueError) as caught:
        resolve_form_period(settings,{},'2026-07-01')
    context = caught.value.context
    assert caught.value.code == 'cbr.form_flow_period_required'
    assert dict(context) == {'form':'102','source_ref':'cbr.reporting_forms.102',
        'issue_ref':'2026-07-01','rule':'interval_required','temporal_semantics':'flow'}
    assert CATALOG[caught.value.code].validate_context(context) == context
    assert resolve_form_period(settings,{'period':('2026-01-01','2026-06-30')},'2026-07-01') == (
        ('2026-01-01','2026-06-30'),'interval')
    with pytest.raises(StratboxValueError) as reversed_period:
        resolve_form_period(settings,{'period':('2026-06-30','2026-01-01')},'2026-07-01')
    assert reversed_period.value.context['rule'] == 'reversed_interval'
    assert reversed_period.value.context['period_start'] == '2026-06-30'
    with pytest.raises(StratboxValueError) as invalid_date:
        resolve_form_period(settings,{'period':('2026-01-01','bad date')},'2026-07-01')
    assert invalid_date.value.code == 'cbr.form_period_invalid'
    assert invalid_date.value.context['rule'] == 'invalid_date'


@pytest.mark.parametrize('max_records,max_cells,dimension,limit',[(1,100,'records',1),(100,1,'cells',1)])
def test_dbf_capacity_reports_exact_header_counts(max_records,max_cells,dimension,limit):
    data=bytearray(75)
    data[0]=3
    pack_into('<IHH',data,4,2,65,5)
    identity=ByteIdentity.of(bytes(data))
    with pytest.raises(DBFDecodeError) as caught:
        DBFReader(BytesIO(data),identity,max_records=max_records,max_cells=max_cells)
    assert caught.value.code == 'dbf.cell_limit'
    context={'format':'dbf','material_ref':identity.sha256,'dimension':dimension,
        'required':2,'limit':limit,'record_count':2,'field_count':1}
    assert dict(caught.value.context) == context
    assert dict(CATALOG[caught.value.code].validate_context(context)) == context


def test_public_reference_does_not_disclose_locator_or_traverse_objects():
    hidden='https://host/private?token=secret'
    assert safe_reference(hidden).startswith('sha256:')
    assert hidden not in safe_reference(hidden)
    assert safe_reference('logical.source') == 'logical.source'
    class Opaque:
        def __str__(self):
            raise AssertionError('Object stringification must not occur')
    assert safe_reference(Opaque()) is None


def test_registered_failures_have_conditions_and_success_facts_are_separate():
    for definition in CATALOG.values():
        assert 'contract rejected the operation:' not in definition.description
        assert 'during the attempted conversion or lookup' not in definition.description
        assert 1 <= len(definition.description) <= 2048
    assert not {'collection.completed','effect.settled','iteration.assessed','map.completed',
        'output.reported','source.selected','label.typed_asset','rule.default_primary'} & set(CATALOG)
