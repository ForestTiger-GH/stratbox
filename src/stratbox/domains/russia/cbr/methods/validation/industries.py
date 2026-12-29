"""Methods validation industries."""
from stratbox.shared.errors import StratboxValueError
from dataclasses import replace


def validate(inputs, settings, context):
    from collections.abc import Mapping
    from stratbox.shared.data.history import verify_history_certificates
    from stratbox.domains.lifecycle import certify_observed_rows
    from stratbox.shared.data.codecs.identity import fingerprint
    from stratbox.domains.russia.cbr.methods.validation.observations import validate as validate_observations
    result = validate_observations(inputs, settings, context, certify=False)
    dataset = result["dataset"]
    native = dataset.native
    rule = "cbr.industry.source"
    method = getattr(context, "method_identity", fingerprint((rule, settings)))
    build = getattr(context, "build_identity", "direct-domain-evaluation")
    if native is None or dataset.validation_certificates:
        verifier = getattr(context, "verify_validation_certificate", None)
        def competent(certificate):
            return (certificate.rule_id == rule and certificate.method_identity == method
                and certificate.build_identity == build and certificate.source_id == settings.series_id
                and verifier is not None and verifier(certificate))
        if not verify_history_certificates(dataset, competent):
            raise StratboxValueError("cbr.industry_source_validation_evidence_required")
        return {"dataset": replace(dataset, native=None), "assessment": dataset.assessment}
    issues = getattr(native, "validation_issues", ())
    if any(issue.severity == "error" for issue in issues):
        raise StratboxValueError("cbr.industry_source_validation_failed")
    accepted = getattr(context, "accepted_input", None)
    if accepted is not None:
        evidence = accepted("dataset")
        producer = evidence.get("produced_by") if isinstance(evidence, Mapping) else getattr(evidence, "produced_by", None)
        if producer != "command.table.interpret":
            raise StratboxValueError("cbr.industry_source_validation_evidence_required")
    # Substantive row and native checks establish validity of these observed
    # rows. Missing numeric cells or wider source coverage remain properties of
    # dataset.assessment; they cannot invalidate this exact local certificate or
    # be promoted into expected coverage or scientific derivation.
    qualified = certify_observed_rows(dataset, settings, context, producer=rule)
    return {"dataset": qualified, "assessment": qualified.assessment}
