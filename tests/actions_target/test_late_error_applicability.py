"""Typed domain failures belong to their actual command callers."""
import json

import pytest

from stratbox.actions.catalog import catalog_snapshot
from stratbox.actions.model.targets import CalculationTarget, SeriesTarget
from stratbox.domains.russia.cbr.calculations.reporting_forms.form_101 import FORM_101
from stratbox.domains.russia.cbr.calculations.industry.debt_apk import DEBT_APK
from stratbox.domains.russia.cbr.calculations.sors.definition import SORS
from stratbox.domains.russia.cbr.calculations.sors.crosswalk_definition import SORS_CROSSWALK
from stratbox.domains.russia.cbr.calculations.sors.contracts import SorsRunConfig, SorsCrosswalkConfig
from stratbox.domains.russia.cbr.calculations.sors.serialization import encode
from stratbox.domains.russia.cbr.series.service_network.bank_offices import BANK_OFFICES
from stratbox.domains.russia.cbr.series.service_network.territorial_offices import TERRITORIAL_OFFICES
from stratbox.domains.russia.cbr.products.form_workbook import FORM_WORKBOOK
from stratbox.domains.russia.cbr.products.industry_workbook import INDUSTRY_WORKBOOK
from stratbox.domains.russia.cbr.products.escrow_history import ESCROW_HISTORY
from stratbox.domains.russia.cbr.domain import DOMAIN
from stratbox.sdk import StrategyBox
from stratbox.shared.data.codecs.frames import _atom
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.identity import ByteIdentity


def codes(record, command):
    return {ref.code for ref in record.commands[command].direct_errors}


def test_selected_reference_contracts_do_not_spill_into_unrelated_methods():
    assert 'reference.geography_invalid' in codes(TERRITORIAL_OFFICES, 'command.table.extract')
    assert 'reference.geography_invalid' not in codes(BANK_OFFICES, 'command.table.extract')
    assert 'cbr.service_network.source_data_colspan_ambiguous' in codes(BANK_OFFICES, 'command.table.extract')
    assert 'cbr.service_network.source_data_colspan_ambiguous' not in codes(TERRITORIAL_OFFICES, 'command.table.extract')
    assert 'reference.receipt_unqualified' in codes(SORS, 'command.model.inputs')
    assert 'reference.okved_schema_invalid' in codes(SORS, 'command.model.inputs')
    assert 'reference.receipt_unqualified' in codes(SORS, 'command.values.certify')
    assert not any(code.startswith('reference.') for code in codes(SORS, 'command.observations.assemble'))
    assert 'cbr.form_model_required_field_missing' in codes(FORM_101, 'command.calculate.formula')
    assert 'cbr.form_model_required_field_missing' not in codes(DEBT_APK, 'command.calculate.formula')


def test_new_failure_refs_resolve_and_keep_shared_system_profiles_narrow():
    selected = catalog_snapshot()
    for name in ('command.workbook.decode', 'command.document.decode',
                 'command.archive.inspect', 'command.archive.unpack'):
        assert 'provider.optional_dependency_missing' in {
            ref.code for ref in selected.actions.get(name).direct_errors}
    for name in ('command.csv.decode', 'command.json.decode', 'command.product.render'):
        contract = selected.contract_for(name).diagnostic_contract
        assert 'provider.optional_dependency_missing' not in {
            ref.code for ref in (*contract.direct_errors, *contract.system_errors)}
    assert 'sors.crosswalk_target_interval_empty' in codes(SORS_CROSSWALK, 'command.bounds.optimize')
    assert 'sors.crosswalk_target_interval_empty' not in codes(SORS_CROSSWALK, 'command.model.inputs')


@pytest.mark.parametrize('record,command,present,absent', (
    (SORS, 'command.model.inputs',
     {'sors.source_validation_failed', 'sors.source_regional_date', 'sors.config_as_of_date'},
     {'sors.solver_model_rejected', 'sors.closure_dominance_arity'}),
    (SORS, 'command.constraints.build',
     {'sors.portfolio_scope_unknown', 'sors.publication_family_overlap', 'sors.closure_added_quantity_unknown'},
     {'sors.source_regional_date', 'sors.interval_conflict'}),
    (SORS, 'command.bounds.propagate',
     {'sors.closure_dominance_arity', 'sors.interval_conflict', 'sors.publication_fact_conflict'},
     {'sors.source_regional_date', 'sors.solver_model_rejected'}),
    (SORS, 'command.facts.inherit',
     {'sors.inheritance_target_duplicate', 'sors.publication_fact_conflict'},
     {'sors.closure_dominance_arity', 'sors.solver_model_rejected'}),
    (SORS, 'command.model.feasibility',
     {'sors.solver_model_rejected', 'sors.solver_time_limit_rejected'},
     {'provider.optional_dependency_missing', 'sors.solver_constraint_rejected'}),
    (SORS, 'command.bounds.optimize',
     {'sors.solver_constraint_rejected', 'sors.rounding_optimal_profile_required'},
     {'sors.solver_bounds_rejected', 'sors.solver_column_lengths'}),
    (SORS, 'command.values.certify',
     {'sors.solver_refresh_quantity_unknown', 'sors.publication_interval_reversed'},
     {'sors.solver_model_rejected', 'sors.interval_conflict'}),
    (SORS_CROSSWALK, 'command.model.feasibility',
     {'sors.solver_model_rejected', 'sors.solver_time_limit_rejected'},
     {'provider.optional_dependency_missing', 'sors.solver_constraint_rejected'}),
    (SORS_CROSSWALK, 'command.bounds.optimize',
     {'provider.optional_dependency_missing', 'sors.solver_model_rejected', 'sors.certified_interval_reversed'},
     {'sors.solver_constraint_rejected', 'sors.source_regional_date'}),
    (SORS, 'command.value.decode',
     {'sors.config_as_of_date', 'sors.config_solver', 'sors.config_crosswalk_scenarios_unique'},
     {'sors.source_regional_date', 'sors.solver_model_rejected', 'sors.closure_dominance_arity'}),
))
def test_scientific_failures_follow_selected_stage_mechanisms(record, command, present, absent):
    selected = codes(record, command)
    assert present <= selected
    assert not absent & selected


@pytest.mark.parametrize('value,field,invalid,code', (
    (SorsRunConfig('2026-06-01'), 'as_of_date', 'invalid-date', 'sors.config_as_of_date'),
    (SorsRunConfig('2026-06-01'), 'publication_step', 0.0, 'sors.config_publication_step'),
    (SorsCrosswalkConfig(), 'point_tolerance', 0.0, 'sors.config_crosswalk_tolerance_passes'),
))
def test_actual_snapshot_decoder_preserves_expected_constructor_failures(value, field, invalid, code):
    payload = json.loads(encode(value))
    payload['value']['fields'][field] = {'scalar': _atom(invalid)}
    representation = Material(json.dumps(payload).encode(), 'application/vnd.stratbox.sors+json')
    with StrategyBox() as box:
        with box.invoke('command.value.decode', inputs={'representation': representation},
                        target=CalculationTarget('cbr.sors')) as result:
            assert result.outcome == 'failed' and not result.outputs
            occurrence = next(item for item in result.diagnostics if item.code == code)
            assert occurrence.omitted_context_fields == 0
            assert 'diagnostic.contract_violation' not in result.diagnostic_codes


def test_source_and_product_guards_stay_with_the_actual_selected_method():
    debt = DOMAIN.series['cbr.corporate_lending.debt_0105a']
    assert {'cbr.industry_cell_invalid', 'cbr.corporate_table_invalid',
            'cbr.corporate_publication_invalid'} <= codes(debt, 'command.table.interpret')
    assert 'cbr.industry_cell_invalid' in codes(SORS, 'command.model.inputs')
    assert 'cbr.corporate_publication_invalid' not in codes(debt, 'command.publication.scan')
    assert 'cbr.industry_geography_invalid' not in codes(debt, 'command.observations.align')
    assert {'cbr.form_model_schema_mismatch', 'cbr.form_product_keys_duplicate',
            'cbr.form_model_hierarchy_cycle', 'cbr.form_product_indicator_unknown'} <= codes(
        FORM_WORKBOOK, 'command.view.prepare')
    assert 'cbr.form_product_keys_duplicate' not in codes(INDUSTRY_WORKBOOK, 'command.view.prepare')
    assert 'cbr.form_model_hierarchy_cycle' not in codes(FORM_101, 'command.calculate.formula')
    assert 'cbr.form_product_indicator_unknown' not in codes(FORM_WORKBOOK, 'command.product.render')
    assert 'cbr.form_model_schema_mismatch' not in codes(ESCROW_HISTORY, 'command.view.prepare')
    assert 'cbr.corporate_workbook_invalid' in codes(ESCROW_HISTORY, 'command.product.render')
    assert 'cbr.sors_product_invalid' in codes(SORS, 'command.value.decode')


def test_portable_decoder_errors_apply_only_to_the_cbr_shared_codec_caller():
    shared_errors = {'codec.value_invalid', 'codec.encoded_value_invalid'}
    assert shared_errors <= codes(BANK_OFFICES, 'command.value.decode')
    assert not shared_errors & codes(BANK_OFFICES, 'command.value.encode')
    assert not shared_errors & codes(SORS, 'command.value.decode')
    assert not shared_errors & codes(SORS_CROSSWALK, 'command.value.decode')


@pytest.mark.parametrize('failure_kind,code', (
    ('syntax', 'codec.encoded_value_invalid'),
    ('constructor', 'codec.value_invalid'),
))
def test_cbr_shared_decoder_retains_actual_portable_failure(failure_kind, code):
    if failure_kind == 'syntax':
        data = b'{"value": invalid}'
    else:
        tree = canonical_tree(ByteIdentity.of(b'original'))
        tree['value']['fields']['sha256'] = 'invalid-digest'
        data = json.dumps(tree).encode()
    with StrategyBox() as box:
        with box.invoke('command.value.decode', inputs={'representation': data},
                        target=SeriesTarget(BANK_OFFICES.id)) as result:
            assert result.outcome == 'failed' and not result.outputs
            occurrence = next(item for item in result.diagnostics if item.code == code)
            assert occurrence.omitted_context_fields == 0
            assert 'diagnostic.contract_violation' not in result.diagnostic_codes
