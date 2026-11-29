"""Normalize typed failures at execution boundaries without parsing messages."""
from __future__ import annotations
import json
from dataclasses import dataclass, replace

from stratbox.shared.errors import (Diagnostic, DiagnosticLocation, ErrorRef,
    ContextField, RetryAdvice, SafeCauseSnapshot, Severity, StratboxError, standard_error_catalog)


@dataclass(frozen=True, slots=True)
class DiagnosticReference:
    """Internal causal pointer after the occurrence payload was discarded."""
    diagnostic_id: str
    code: str


class OperationFailure(StratboxError, RuntimeError):
    def __init__(self, diagnostic, *, context=None, outcome="failed", cause_refs=()):
        if isinstance(diagnostic, Diagnostic):
            super().__init__(ErrorRef(diagnostic.code), context=diagnostic.context,
                outcome=outcome, diagnostic=diagnostic, cause_refs=diagnostic.cause_refs)
        elif isinstance(diagnostic, DiagnosticReference):
            super().__init__(ErrorRef(diagnostic.code), outcome=outcome,
                cause_refs=(diagnostic.diagnostic_id,))
        else:
            super().__init__(diagnostic, context=context, outcome=outcome, cause_refs=cause_refs)


class ExecutionFailure(OperationFailure):
    """An execution contract failed, with an explicit outcome qualification."""


def error_code(error):
    """Read an explicit typed contract; exception text never establishes a code."""
    if isinstance(error, StratboxError): return error.code
    # Technical exceptions may retain OSError/ImportError as their builtin base.
    # Only repository-owned classes expose this explicit typed field.
    if type(error).__module__.startswith("stratbox."):
        value = getattr(error,"code",None)
        try:
            if isinstance(value,str): return ErrorRef(value).code
        except ValueError:
            pass
    return "internal.error"


def diagnostic_for(ref, *, catalog=None, location=None, context=None, cause_refs=(),
                   outcome="failed", safe_cause=None, evidence_ref=None):
    """Resolve metadata and omit unsafe context without losing the occurrence."""
    catalog = catalog if catalog is not None else standard_error_catalog()
    code = ref.code if isinstance(ref,ErrorRef) else ErrorRef(ref).code
    definition = catalog.get(code)
    admitted, omitted = {},0
    if definition is not None:
        for name,value in (context or {}).items():
            field = definition.context_schema.get(name)
            if field is None:
                omitted += 1
                continue
            try:
                candidate = field.validate(value)
                if field.disclosure.value == 'public' and len(json.dumps(
                        {**admitted,name:candidate},ensure_ascii=True,allow_nan=False).encode())<=8192:
                    admitted[name] = candidate
                else:
                    omitted += 1
            except (ValueError,TypeError):
                omitted += 1
        omitted += sum(spec.required and name not in admitted for name,spec in definition.context_schema.items())
    else:
        omitted = len(context or {})
    retry = RetryAdvice.RECONCILE_FIRST if outcome == "unknown" else (
        definition.default_retry if definition else RetryAdvice.INSPECT_DEFECT)
    return Diagnostic(code, location or DiagnosticLocation(),
        definition.default_severity if definition else Severity.ERROR, admitted,
        tuple(cause_refs)[-32:], evidence_ref, retry,
        definition.description if definition else "An undeclared typed failure occurred.",
        safe_cause=safe_cause, omitted_context_fields=omitted)


def admit_diagnostic(occurrence, *, catalog=None, location=None, outcome='failed'):
    """Revalidate supplied occurrences while preserving their causal identity."""
    admitted = diagnostic_for(occurrence.code,catalog=catalog,
        location=location or occurrence.location,context=occurrence.context,
        cause_refs=occurrence.cause_refs,outcome=outcome)
    evidence = occurrence.evidence_ref
    if evidence is not None:
        try: ContextField('reference',max_length=192).validate(evidence)
        except (TypeError,ValueError): evidence = None
    return replace(occurrence,location=admitted.location,context=admitted.context,
        safe_message=admitted.safe_message,evidence_ref=evidence,
        retry_advice=RetryAdvice.RECONCILE_FIRST if outcome=='unknown' else occurrence.retry_advice,
        omitted_context_fields=occurrence.omitted_context_fields+admitted.omitted_context_fields)


def normalize_exception(error, *, catalog=None, location=None, max_causes=8):
    """Return a bounded causal chain, primary occurrence last.

    The returned values contain no exception objects, tracebacks or locals.
    Repeated consumers of the same physical failure reuse its diagnostic ID.
    """
    catalog = catalog if catalog is not None else standard_error_catalog()
    location = location or DiagnosticLocation()
    if type(max_causes) is not int or not 1<=max_causes<=32:
        raise ValueError('A diagnostic cause chain requires a finite positive bound')
    seen = set()
    def visit(current, remaining):
        existing = getattr(current,"diagnostic",None)
        if id(current) in seen or remaining<1: return []
        seen.add(id(current))
        cause = current.__cause__ or (None if current.__suppress_context__ else current.__context__)
        chain = visit(cause, remaining-1) if isinstance(cause,Exception) else []
        if isinstance(current, ExecutionFailure):
            # Admission has several independent reasons, not one exception cause.
            # Its decision boundary admits at most 32 reason occurrences.
            chain.extend(admit_diagnostic(item, catalog=catalog)
                for item in getattr(current, 'diagnostics', ())[:32]
                if isinstance(item, Diagnostic) and item is not existing)
        if isinstance(existing,Diagnostic):
            return [*chain,admit_diagnostic(existing,catalog=catalog,outcome=getattr(current,'outcome','failed'))]
        refs = (*getattr(current,"cause_refs",()), *(item.diagnostic_id for item in chain[-1:]))
        name = type(current).__name__
        origin = None
        trace = current.__traceback__
        for _ in range(64):
            if trace is None: break
            module = trace.tb_frame.f_globals.get('__name__','')
            if isinstance(module,str) and module.startswith('stratbox.'):
                origin = module+':'+trace.tb_frame.f_code.co_name
            trace = trace.tb_next
        try: snapshot = SafeCauseSnapshot(name,origin)
        except ValueError:
            try: snapshot = SafeCauseSnapshot(name)
            except ValueError: snapshot = SafeCauseSnapshot("Exception")
        context = dict(getattr(current,"context",{})) if isinstance(current,StratboxError) else {}
        code = error_code(current)
        if code == "internal.error": context["exception_type"] = snapshot.exception_type
        occurrence = diagnostic_for(code,catalog=catalog,location=location,context=context,
            cause_refs=refs,outcome=getattr(current,"outcome","failed"),safe_cause=snapshot)
        try:
            current.diagnostic = occurrence
        except (AttributeError,TypeError):
            pass
        return [*chain,occurrence]
    return tuple({item.diagnostic_id:item for item in visit(error,max_causes)}.values())


def contract_violation(occurrence, *, catalog=None, location=None):
    location = location or occurrence.location
    return diagnostic_for("diagnostic.contract_violation",catalog=catalog,location=location,
        context={"undeclared_code":occurrence.code,"occurrence_ref":occurrence.diagnostic_id,
                 "action_id":location.action_id},cause_refs=(occurrence.diagnostic_id,))
