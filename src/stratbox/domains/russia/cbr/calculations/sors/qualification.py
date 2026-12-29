"""Scientific evaluation of a complete SORS certification boundary.

This check describes native mathematics and source scope. The execution owner
binds it to the exact accepted operand and catalog rule; the canonical journal
separately verifies that the complete source ancestry is current and suitable.
"""
from __future__ import annotations

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.qualifications import QualificationAssessment, QualificationFinding, ScopeRef
from stratbox.shared.errors import StratboxError


ASSEMBLE_METHOD = 'stratbox.domains.russia.cbr.calculations.sors.stages:observations_assemble'
CERTIFY_METHOD = 'stratbox.domains.russia.cbr.calculations.sors.stages:values_certify'


def assess_certified_values(certified, accepted_record):
    """Evaluate actual native evidence without promoting a selected kernel fixture."""
    from stratbox.domains.russia.cbr.calculations.sors.admission import validate_bundle_context
    from stratbox.domains.russia.cbr.calculations.sors.identity import validate_content
    from stratbox.domains.russia.cbr.calculations.sors.inputs.validation import validate_source_bundle
    from stratbox.domains.russia.cbr.calculations.sors.portfolio import PORTFOLIO_SCOPES
    from stratbox.domains.russia.cbr.calculations.sors.results import SorsRestorationResult

    findings, checks = [], ()
    operand_identity = fingerprint(certified)
    producer = accepted_record.get('produced_by', accepted_record.get('producer_action_id'))
    if (producer != 'command.values.certify'
            or accepted_record.get('producer_method_identity') != fingerprint(CERTIFY_METHOD)
            or accepted_record.get('value_identity') != operand_identity):
        findings.append(QualificationFinding('certification', 'fail', 'sors.certified_values_required'))
    result = certified.result
    if not isinstance(result, SorsRestorationResult) or result.source_bundle is None:
        findings.append(QualificationFinding('native_result', 'fail', 'sors.product_certified_result_required'))
    else:
        try:
            validate_content(result)
            validate_bundle_context(result.source_bundle)
            validation = validate_source_bundle(result.source_bundle, raise_on_error=False)
            checks = tuple((str(row.check_id), str(row.status)) for row in validation.itertuples(index=False))
            if not checks or any(status != 'PASS' for _, status in checks):
                findings.append(QualificationFinding('source_scope', 'fail', 'sors.source_validation_failed'))
        except StratboxError as error:
            findings.append(QualificationFinding('native_proof', 'fail', error.code))
        if (result.summary.strict_status != 'OPTIMAL'
                or set(result.summary.portfolio_scopes) != set(PORTFOLIO_SCOPES)):
            findings.append(QualificationFinding('feasibility', 'fail', 'sors.global_feasibility_required'))
        if result.summary.deterministic_status != 'FIXED_POINT':
            findings.append(QualificationFinding('fixed_point', 'fail', 'sors.completed_fixed_point_required'))
    evaluation = QualificationAssessment(ASSEMBLE_METHOD, ScopeRef('source', 'cbr.sors'),
        (operand_identity,), 'fail' if findings else 'pass', tuple(findings))
    proof = {
        'native_identity': fingerprint(result),
        'state_basis': certified.state_basis,
        'feasibility_basis': certified.feasibility_basis,
        'source_checks': checks,
        'source_context_identity': fingerprint(result.source_bundle) if isinstance(result, SorsRestorationResult)
            and result.source_bundle is not None else None,
        'content_evidence_identity': result.evidence.output if isinstance(result, SorsRestorationResult)
            and result.evidence is not None else None,
    }
    return evaluation, proof
