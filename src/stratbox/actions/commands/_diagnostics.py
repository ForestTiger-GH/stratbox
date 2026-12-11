"""Direct errors of the observation validation and revision-history contracts."""
from stratbox.shared.errors.contracts import PORTABLE_VALUE_ERROR_CODES, error_refs


PORTABLE_OBSERVATION_VALUE_ERRORS = error_refs(PORTABLE_VALUE_ERROR_CODES)


OBSERVATION_REVISION_HISTORY_ERRORS = error_refs((
    'history.candidate_binding_invalid',
    'history.candidate_identity_mismatch',
    'history.candidate_invalid',
    'history.candidate_limit',
    'history.candidate_ordinal_conflict',
    'history.coordinate_limit',
    'history.dataset_required',
    'history.decision_evidence_incomplete',
    'history.decision_scope_invalid',
    'history.duplicate_expectation',
    'history.duplicate_identity',
    'history.eligible_candidate_invalid',
    'history.expectation_invalid',
    'history.grain_mismatch',
    'history.limit_invalid',
    'history.member_invalid',
    'history.member_limit',
    'history.member_required',
    'history.revision_asset_mismatch',
    'history.revision_decision_invalid',
    'history.revision_member_mismatch',
    'history.row_identity_mismatch',
    'history.row_required',
    'history.selected_candidate_ineligible',
    'history.selection_coverage_invalid',
    'history.semantic_binding_mismatch',
    'history.typed_ledger_required',
    'history.typed_limits_required',
    'history.unbound_row_payload',
    'history.unsupported_schema',
    'history.view_binding_mismatch',
    'history.view_scope_mismatch',
    'history.witness_limit',
    'validation.history_evidence_unverified',
    'validation.typed_certificate_required',
))
