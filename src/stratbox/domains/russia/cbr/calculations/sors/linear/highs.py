from __future__ import annotations

from stratbox.shared.errors import StratboxValueError, StratboxRuntimeError, StratboxTypeError, StratboxKeyError
from stratbox.shared.errors import StratboxError
from stratbox.domains.russia.cbr.calculations.sors._diagnostics import diagnostic_context

from contextlib import contextmanager
from contextvars import ContextVar
from typing import Callable

from dataclasses import dataclass
from time import perf_counter

import numpy as np

from stratbox.domains.russia.cbr.calculations.sors.linear.contracts import LinearTarget
from stratbox.domains.russia.cbr.calculations.sors.linear.contracts import SorsLinearProblem


class SorsSolverDependencyError(StratboxError, ImportError):
    def __init__(self):
        super().__init__('provider.optional_dependency_missing',
            context={'module': 'highspy', 'extra': 'sors-restoration'})


_solver_checkpoint: ContextVar[Callable[[], float] | None] = ContextVar(
    "sors_solver_checkpoint", default=None,
)


@contextmanager
def solver_budget(checkpoint: Callable[[], float]):
    token = _solver_checkpoint.set(checkpoint)
    try:
        yield
    finally:
        _solver_checkpoint.reset(token)


def _load_highs():
    try:
        from highspy import (
            Highs,
            HighsLp,
            HighsModelStatus,
            HighsSparseMatrix,
            MatrixFormat,
            ObjSense,
        )
    except Exception as exc:
        raise SorsSolverDependencyError() from exc
    return Highs, HighsLp, HighsSparseMatrix, MatrixFormat, ObjSense, HighsModelStatus


def normalize_highs_status(raw_status: object) -> str:
    text = str(raw_status)
    if 'kOptimal' in text:
        return 'OPTIMAL'
    if 'kInfeasible' in text:
        return 'INFEASIBLE'
    if 'kTimeLimit' in text:
        return 'TIME_LIMIT'
    if 'kIterationLimit' in text:
        return 'ITERATION_LIMIT'
    if 'kUnboundedOrInfeasible' in text:
        return 'UNBOUNDED_OR_INFEASIBLE'
    if 'kUnbounded' in text:
        return 'UNBOUNDED'
    if 'kObjectiveBound' in text or 'kObjectiveTarget' in text:
        return 'OBJECTIVE_LIMIT'
    if 'kModelError' in text or 'kSolveError' in text:
        return 'ERROR'
    return 'UNKNOWN'


@dataclass(frozen=True, slots=True)
class SolveResult:
    __semantic_type_id__ = 'domain.cbr.calculations.sors.linear.highs.solve_result'
    success: bool
    status: str
    raw_status: str
    objective_value: float | None
    values: np.ndarray | None
    runtime_seconds: float
    simplex_iterations: int | None
    ipm_iterations: int | None


class HighsSession:
    def __init__(
        self,
        problem: SorsLinearProblem,
        *,
        time_limit_seconds: float | None,
        threads: int,
        solver: str = 'simplex',
        run_crossover: str = 'choose',
    ) -> None:
        (
            Highs,
            HighsLp,
            HighsSparseMatrix,
            MatrixFormat,
            ObjSense,
            HighsModelStatus,
        ) = _load_highs()
        self._ObjSense = ObjSense
        self._HighsModelStatus = HighsModelStatus
        self.backend = 'highspy'
        self.highs = Highs()
        self.highs.setOptionValue('output_flag', False)
        self.highs.setOptionValue('threads', int(threads))
        self.highs.setOptionValue('presolve', 'on')
        self.highs.setOptionValue('solver', str(solver))
        self.highs.setOptionValue('run_crossover', str(run_crossover))
        self.highs.setOptionValue('random_seed', 0)
        self.solver = str(solver)
        self._time_limit_seconds = time_limit_seconds
        self.run_crossover = str(run_crossover)
        if time_limit_seconds is not None:
            self.highs.setOptionValue('time_limit', float(time_limit_seconds))
        matrix = problem.matrix
        lp = HighsLp()
        lp.num_col_ = problem.num_variables
        lp.num_row_ = problem.num_constraints
        lp.col_cost_ = np.zeros(problem.num_variables, dtype=float)
        lp.col_lower_ = problem.col_lower.astype(float)
        lp.col_upper_ = np.where(
            np.isfinite(problem.col_upper), problem.col_upper, 1e30
        ).astype(float)
        lp.row_lower_ = np.where(
            np.isfinite(problem.row_lower), problem.row_lower, -1e30
        ).astype(float)
        lp.row_upper_ = np.where(
            np.isfinite(problem.row_upper), problem.row_upper, 1e30
        ).astype(float)
        sparse = HighsSparseMatrix()
        sparse.num_col_ = problem.num_variables
        sparse.num_row_ = problem.num_constraints
        sparse.format_ = MatrixFormat.kRowwise
        sparse.start_ = matrix.indptr.astype(np.int64)
        sparse.index_ = matrix.indices.astype(np.int32)
        sparse.value_ = matrix.data.astype(float)
        lp.a_matrix_ = sparse
        lp.sense_ = ObjSense.kMinimize
        status = self.highs.passModel(lp)
        if 'kOk' not in str(status):
            raise StratboxRuntimeError('sors.solver_model_rejected', context=diagnostic_context(references={'solver_status': getattr(status,"name",None)}))
        self.version = str(self.highs.version())
        self._current_indices = np.asarray([], dtype=np.int32)


    def update_column_bounds(
        self,
        lower: np.ndarray,
        upper: np.ndarray,
    ) -> None:
        lower = np.asarray(lower, dtype=float)
        upper = np.asarray(upper, dtype=float)
        if len(lower) != len(upper):
            raise StratboxValueError('sors.solver_column_lengths', context=diagnostic_context(numbers={'lower_count': len(lower), 'upper_count': len(upper)}))
        indices = np.arange(len(lower), dtype=np.int32)
        effective_lower = np.where(np.isfinite(lower), lower, -1e30).astype(float)
        effective_upper = np.where(np.isfinite(upper), upper, 1e30).astype(float)
        status = self.highs.changeColsBounds(
            int(len(indices)),
            indices,
            effective_lower,
            effective_upper,
        )
        if 'kOk' not in str(status):
            raise StratboxRuntimeError('sors.solver_bounds_rejected', context=diagnostic_context(references={'solver_status': getattr(status,"name",None)}))

    def _set_cost(self, indices: np.ndarray, coefficients: np.ndarray) -> None:
        indices = np.asarray(indices, dtype=np.int32)
        coefficients = np.asarray(coefficients, dtype=float)
        if len(self._current_indices):
            self.highs.changeColsCost(
                int(len(self._current_indices)),
                self._current_indices,
                np.zeros(len(self._current_indices), dtype=float),
            )
        if len(indices):
            self.highs.changeColsCost(int(len(indices)), indices, coefficients)
        self._current_indices = indices.copy()

    def solve_vector(
        self,
        indices: np.ndarray,
        coefficients: np.ndarray,
        *,
        maximize: bool = False,
        constant: float = 0.0,
        include_values: bool = False,
    ) -> SolveResult:
        coefficients = np.asarray(coefficients, dtype=float)
        effective = -coefficients if maximize else coefficients
        self._set_cost(np.asarray(indices, dtype=np.int32), effective)
        self.highs.changeObjectiveSense(self._ObjSense.kMinimize)
        checkpoint = _solver_checkpoint.get()
        if checkpoint is not None:
            from math import isfinite

            left = checkpoint()
            if isfinite(left):
                cap = min(left, self._time_limit_seconds) if self._time_limit_seconds is not None else left
                status = self.highs.setOptionValue('time_limit', cap)
                if 'kOk' not in str(status):
                    raise StratboxRuntimeError('sors.solver_time_limit_rejected', context=diagnostic_context(references={'solver_status': getattr(status,"name",None)}))
        started = perf_counter()
        self.highs.run()
        if checkpoint is not None:
            checkpoint()
        runtime = perf_counter() - started
        raw_status = self.highs.getModelStatus()
        status = normalize_highs_status(raw_status)
        success = status == 'OPTIMAL'
        objective = float(self.highs.getObjectiveValue()) if success else None
        if objective is not None:
            if maximize:
                objective = -objective
            objective += float(constant)
        values = None
        if success and include_values:
            values = np.asarray(self.highs.getSolution().col_value, dtype=float)
        simplex_iterations = None
        ipm_iterations = None
        try:
            info = self.highs.getInfo()
            simplex_iterations = int(getattr(info, 'simplex_iteration_count', 0))
            ipm_iterations = int(getattr(info, 'ipm_iteration_count', 0))
        except Exception:
            pass
        return SolveResult(
            success=success,
            status=status,
            raw_status=str(raw_status),
            objective_value=objective,
            values=values,
            runtime_seconds=float(runtime),
            simplex_iterations=simplex_iterations,
            ipm_iterations=ipm_iterations,
        )

    def solve_target(
        self,
        target: LinearTarget,
        *,
        maximize: bool,
        include_values: bool = False,
    ) -> SolveResult:
        return self.solve_vector(
            target.indices,
            target.coefficients,
            maximize=maximize,
            constant=target.constant,
            include_values=include_values,
        )

    def solve_objective(
        self,
        objective: np.ndarray,
        *,
        include_values: bool = False,
    ) -> SolveResult:
        objective = np.asarray(objective, dtype=float)
        indices = np.flatnonzero(objective != 0).astype(np.int32)
        return self.solve_vector(
            indices,
            objective[indices],
            include_values=include_values,
        )

    def solve_feasibility(self) -> SolveResult:
        return self.solve_vector(
            np.asarray([], dtype=np.int32),
            np.asarray([], dtype=float),
        )

    def add_objective_cap(self, objective: np.ndarray, upper: float) -> None:
        objective = np.asarray(objective, dtype=float)
        indices = np.flatnonzero(objective != 0).astype(np.int32)
        values = objective[indices]
        status = self.highs.addRow(-1e30, float(upper), len(indices), indices, values)
        if 'kOk' not in str(status):
            raise StratboxRuntimeError('sors.solver_objective_cap_rejected', context=diagnostic_context(references={'solver_status': getattr(status,"name",None)}))

    def add_linear_constraint(
        self,
        indices: np.ndarray,
        coefficients: np.ndarray,
        *,
        lower: float = -1e30,
        upper: float = 1e30,
    ) -> None:
        indices = np.asarray(indices, dtype=np.int32)
        coefficients = np.asarray(coefficients, dtype=float)
        if len(indices) != len(coefficients):
            raise StratboxValueError('sors.solver_constraint_lengths', context=diagnostic_context(numbers={'index_count': len(indices), 'coefficient_count': len(coefficients)}))
        effective_lower = -1e30 if not np.isfinite(lower) else float(lower)
        effective_upper = 1e30 if not np.isfinite(upper) else float(upper)
        status = self.highs.addRow(
            effective_lower,
            effective_upper,
            int(len(indices)),
            indices,
            coefficients,
        )
        if 'kOk' not in str(status):
            raise StratboxRuntimeError('sors.solver_constraint_rejected', context=diagnostic_context(references={'solver_status': getattr(status,"name",None)}))

    def close(self) -> None:
        self.highs = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
        return False
