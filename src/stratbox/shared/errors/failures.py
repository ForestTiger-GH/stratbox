"""Pure typed failure values and bounded causal references."""
from __future__ import annotations
from dataclasses import dataclass
from stratbox.shared.errors import Diagnostic, ErrorRef, StratboxError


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

