"""Explicit bounded wire views; no reflection over runtime object graphs."""
from stratbox.shared.errors.contracts import DisclosurePolicy


def diagnostic_view(value):
    location = value.location
    return {
        "diagnostic_id":value.diagnostic_id,"code":value.code,"severity":value.severity.value,
        "context":dict(value.context),"cause_refs":value.cause_refs,
        "evidence_ref":value.evidence_ref,"retry_advice":value.retry_advice.value,
        "safe_message":value.safe_message,"omitted_context_fields":value.omitted_context_fields,
        "location":{"action_id":location.action_id,"run_id":location.run_id,
            "scope_id":location.scope_id,"task_id":location.task_id,"attempt_id":location.attempt_id,
            "physical_work_id":location.physical_work_id,"stage":location.stage,"intent_id":location.intent_id},
        "safe_cause":None if value.safe_cause is None else {
            "exception_type":value.safe_cause.exception_type,"origin":value.safe_cause.origin},
    }


def error_definition_view(value):
    return {"code":value.code,"category":value.category.value,"title":value.title,
        "description":value.description,"owner":value.owner,"severity":value.default_severity.value,
        "retry_advice":value.default_retry.value,"disclosure":value.disclosure.value,
        "context_schema":{name:{"kind":spec.kind,"required":spec.required,"nullable":spec.nullable,
            "max_length":spec.max_length,"max_items":spec.max_items,"allowed_values":spec.allowed_values,
            "minimum":spec.minimum,"maximum":spec.maximum}
            for name,spec in value.context_schema.items() if spec.disclosure == DisclosurePolicy.PUBLIC}}
