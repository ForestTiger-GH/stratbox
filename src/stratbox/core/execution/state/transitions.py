"""The execution lifecycle and admissible terminal transitions."""

from enum import Enum


class RunPhase(str, Enum):
    ADMITTED = 'admitted'
    ACTIVE = 'active'
    FINISHING = 'finishing'
    FINISHED = 'finished'


class TaskStage(str, Enum):
    PENDING = 'pending'
    PREPARING_INPUTS = 'preparing_inputs'
    EXPANDING = 'expanding'
    RUNNING = 'running'
    WAITING_SHARED = 'waiting_shared'
    AWAITING_ACCEPTANCE = 'awaiting_acceptance'
    ACCEPTING = 'accepting'
    COMMITTING = 'committing'


class Outcome(str, Enum):
    SUCCEEDED = 'succeeded'
    PARTIAL = 'partial'
    SKIPPED = 'skipped'
    BLOCKED = 'blocked'
    CANCELLED = 'cancelled'
    FAILED = 'failed'
    UNKNOWN = 'unknown'


ACTIVE_STAGES = frozenset(stage.value for stage in TaskStage)
TERMINAL_OUTCOMES = frozenset(outcome.value for outcome in Outcome)
USABLE_COMPLETIONS = frozenset({'succeeded', 'partial'})
RESULT_OUTCOMES = USABLE_COMPLETIONS | {'failed', 'cancelled', 'unknown'}


def is_active(stage: str) -> bool:
    return stage in ACTIVE_STAGES


def is_terminal(stage: str) -> bool:
    return stage in TERMINAL_OUTCOMES


def is_usable_completion(outcome: str) -> bool:
    return outcome in USABLE_COMPLETIONS


class StateProtocolError(RuntimeError):
    """The execution protocol's caller supplied inconsistent lifecycle evidence."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise StateProtocolError(message)


def validate_finish(kind: str, stage: str, outcome: str, reason: str) -> None:
    """Check that the producing mechanism can settle the given task stage."""
    pending = stage == 'pending'
    expanding = stage == 'expanding'
    accepting = stage == 'accepting'
    committing = stage == 'committing'
    unsuccessful = outcome in {'failed', 'cancelled', 'unknown'}
    allowed = {
        'graph': kind != 'command' and (pending or expanding) and outcome in RESULT_OUTCOMES,
        'readiness': (pending and outcome == 'skipped'
                      or (pending or expanding) and outcome in {'blocked', 'failed'}),
        'operation_failure': stage in {'pending', 'expanding', 'preparing_inputs',
                                       'awaiting_acceptance', 'accepting'} and unsuccessful,
        'cancelled': (pending or expanding or stage == 'awaiting_acceptance' or accepting)
                      and outcome == 'cancelled',
        'validated_empty': accepting and outcome in RESULT_OUTCOMES,
        'confirmed': committing and outcome in RESULT_OUTCOMES,
        'commit_refused': committing and outcome in {'failed', 'unknown'},
        'commit_unknown': committing and outcome == 'unknown',
        'drain': (is_active(stage) and outcome in {'failed', 'unknown'}
                  or (pending or expanding) and outcome == 'blocked'),
    }
    require(allowed.get(reason, False), f'Cannot settle {kind} in {stage} as {outcome} through {reason}')
