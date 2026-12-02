"""Finite trusted canonical value codecs for the CBR domain.

Catalog construction imports only the declarations. Scientific implementations
are resolved lazily from these fixed method references by the execution owner.
Decoded bytes cannot add types or import locations to the trusted vocabulary.
"""
from __future__ import annotations

from stratbox.actions.model.domains import PayloadCodecSpec
from stratbox.actions.model.methods import MethodRef


CBR_NATIVE_TYPES = (
    'domain.cbr.common.contracts.source_content_evidence',
    'domain.cbr.methods.actions.statistics.source_workbook',
    'domain.cbr.methods.actions.escrow.escrow_table',
    'domain.cbr.methods.tables.corporate_lending.observations.corporate_source_dataset',
    'domain.cbr.methods.tables.corporate_lending.debt.contracts.parsed_cbr0105_a_debt_corp_file',
    'domain.cbr.methods.tables.corporate_lending.debt.contracts.cbr0105_a_debt_corp_sheet_spec',
    'domain.cbr.methods.tables.corporate_lending.debt.contracts.cbr0105_a_debt_corp_source_failure',
    'domain.cbr.methods.tables.corporate_lending.issuance.contracts.parsed_issuance_file',
    'domain.cbr.methods.tables.corporate_lending.issuance.contracts.issuance_sheet_spec',
    'domain.cbr.methods.tables.corporate_lending.issuance.contracts.issuance_source_failure',
    'domain.cbr.methods.tables.corporate_lending.industry.contracts.industry_selection',
    'domain.cbr.methods.tables.corporate_lending.industry.contracts.industry_spec',
    'domain.cbr.methods.tables.corporate_lending.industry.contracts.industry_region_spec',
    'domain.cbr.methods.tables.corporate_lending.industry.contracts.industry_validation_issue',
    'domain.cbr.methods.publications.corporate_lending.contracts.cbr0105_a_debt_corp_source_link',
    'domain.cbr.methods.publications.corporate_lending.contracts.issuance_source_link',
    'domain.cbr.methods.actions.workbook_comparison.cell_change',
    'domain.cbr.methods.actions.workbook_comparison.sheet_layout',
    'domain.cbr.methods.actions.workbook_comparison.sheet_change',
    'domain.cbr.methods.actions.workbook_comparison.workbook_comparison',
    'domain.cbr.methods.tables.service_network.bank_offices.parser.scanned_cell',
    'domain.cbr.methods.tables.service_network.bank_offices.parser.scanned_table',
    'domain.cbr.methods.tables.service_network.bank_offices.parser.scanned_source',
    'domain.cbr.methods.alignment.corporate_lending.debt.contracts.cbr0105_a_debt_corp_stream_result',
    'domain.cbr.methods.alignment.corporate_lending.issuance.contracts.issuance_stream_result',
)

SORS_NATIVE_TYPES = (
    'domain.cbr.calculations.sors.contracts.sors_run_config',
    'domain.cbr.calculations.sors.contracts.sors_crosswalk_config',
    'domain.cbr.calculations.sors.contracts.sors_deterministic_config',
    'domain.cbr.calculations.sors.contracts.sors_optimization_config',
    'domain.cbr.calculations.sors.contracts.sors_selection_policy',
    'domain.cbr.calculations.sors.contracts.sors_target_scope',
    'domain.cbr.calculations.sors.inputs.contracts.sors_source_bundle',
    'domain.cbr.calculations.sors.results.sors_restoration_result',
    'domain.cbr.calculations.sors.results.sors_crosswalk_result',
    'domain.cbr.calculations.sors.results.sors_run_summary',
    'domain.cbr.calculations.sors.strict.quantities.sors_quantity_graph',
    'domain.cbr.calculations.sors.strict.compiler.strict_compilation',
    'domain.cbr.calculations.sors.strict.solver.strict_feasibility_execution',
    'domain.cbr.calculations.sors.publication.partitions.sors_publication_graph',
    'domain.cbr.calculations.sors.publication.ledger.sors_publication_ledger',
    'domain.cbr.calculations.sors.linear.contracts.csr_matrix_data',
    'domain.cbr.calculations.sors.linear.contracts.sors_linear_problem',
    'domain.cbr.calculations.sors.linear.contracts.linear_target',
    'domain.cbr.calculations.sors.linear.highs.solve_result',
    'domain.cbr.calculations.sors.stages.sors_model_inputs',
    'domain.cbr.calculations.sors.stages.sors_constraint_model',
    'domain.cbr.calculations.sors.stages.sors_inference_state',
    'domain.cbr.calculations.sors.stages.sors_candidate_facts',
    'domain.cbr.calculations.sors.stages.sors_compiled_problem',
    'domain.cbr.calculations.sors.stages.sors_feasibility_assessment',
    'domain.cbr.calculations.sors.stages.sors_optimization_proposal',
    'domain.cbr.calculations.sors.stages.sors_optimization_record',
    'domain.cbr.calculations.sors.stages.sors_certified_values',
    'domain.cbr.calculations.sors.identity.sors_content_evidence',
    'domain.cbr.products.corporate_lending.sors.contracts.sors_workbook_request',
    'domain.cbr.products.corporate_lending.sors.contracts.sors_pivot_request',
    'domain.cbr.products.corporate_lending.sors.results.sors_view_pack',
    'domain.cbr.products.corporate_lending.sors.results.sors_pivot_result',
    'domain.cbr.calculations.sors.crosswalk.problem.crosswalk_compilation',
    'domain.cbr.calculations.sors.crosswalk.analysis._scenario_execution',
    'domain.cbr.calculations.sors.crosswalk.stages.crosswalk_model',
    'domain.cbr.calculations.sors.crosswalk.stages.crosswalk_state',
    'domain.cbr.calculations.sors.crosswalk.stages.crosswalk_candidates',
    'domain.cbr.calculations.sors.crosswalk.stages.crosswalk_problem',
    'domain.cbr.calculations.sors.crosswalk.stages.crosswalk_feasibility',
    'domain.cbr.calculations.sors.crosswalk.stages.crosswalk_optimization',
)

PAYLOAD_CODECS = (
    PayloadCodecSpec('cbr.canonical_value', 1, CBR_NATIVE_TYPES,
        MethodRef('stratbox.domains.cbr.payloads:standard_encode'),
        MethodRef('stratbox.domains.cbr.payloads:standard_decode')),
    PayloadCodecSpec('cbr.sors_value', 2, SORS_NATIVE_TYPES,
        MethodRef('stratbox.domains.cbr.payloads:sors_encode'),
        MethodRef('stratbox.domains.cbr.payloads:sors_decode')),
)


def _limit(max_bytes):
    from stratbox.shared.errors import StratboxValueError
    if type(max_bytes) is not int or max_bytes < 1:
        raise StratboxValueError('codec.invalid_limits')


def standard_encode(value, *, max_bytes):
    """Encode a bounded canonical tree using only the reviewed CBR schemas."""
    import json
    from stratbox.shared.data.codecs.canonical import canonical_tree
    from stratbox.shared.data.codecs.portable import validate_portable_tree
    from stratbox.shared.errors import StratboxValueError
    from stratbox.domains.cbr.methods.actions.serialization import ADMITTED_TYPES, _validate
    _limit(max_bytes)
    tree = validate_portable_tree(canonical_tree(_validate(value)), admitted_types=ADMITTED_TYPES)
    data = bytearray()
    for chunk in json.JSONEncoder(ensure_ascii=False, sort_keys=True, separators=(',', ':'),
                                 allow_nan=False).iterencode(tree):
        raw = chunk.encode('utf-8')
        if len(data) + len(raw) > max_bytes:
            raise StratboxValueError('codec.output_limit')
        data.extend(raw)
    return bytes(data)


def standard_decode(data, *, max_bytes):
    """Restore data-only CBR types without consulting any payload import name."""
    import json
    from stratbox.shared.data.codecs.portable import restore_tree
    from stratbox.shared.errors import StratboxValueError
    from stratbox.domains.cbr.methods.actions.serialization import ADMITTED_TYPES, _validate
    _limit(max_bytes)
    if type(data) is not bytes or len(data) > max_bytes:
        raise StratboxValueError('codec.output_limit')

    def unique_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise StratboxValueError('codec.mapping_duplicate_key')
            result[key] = value
        return result

    try:
        tree = json.loads(data, object_pairs_hook=unique_pairs)
    except (UnicodeError, ValueError, RecursionError) as error:
        if isinstance(error, StratboxValueError):
            raise
        raise StratboxValueError('codec.encoded_value_invalid',
            context={'failure_kind': type(error).__name__}) from error
    return _validate(restore_tree(tree, admitted_types=ADMITTED_TYPES))


def sors_encode(value, *, max_bytes):
    """Retain the complete scientific SORS state in its explicit schema."""
    from stratbox.domains.cbr.calculations.sors.serialization import encode
    _limit(max_bytes)
    return encode(value, max_bytes=max_bytes)


def sors_decode(data, *, max_bytes):
    """Restore the declared scientific state without opening a solver session."""
    from stratbox.domains.cbr.calculations.sors.serialization import decode
    _limit(max_bytes)
    return decode(data, max_bytes=max_bytes)
