from __future__ import annotations

from stratbox.shared.errors import StratboxValueError, StratboxRuntimeError, StratboxTypeError, StratboxKeyError
from stratbox.domains.russia.cbr.calculations.sors._diagnostics import diagnostic_context

from dataclasses import dataclass

import numpy as np
import pandas as pd

from stratbox.domains.russia.cbr.calculations.sors.contracts import SorsOptimizationConfig
from stratbox.domains.russia.cbr.calculations.sors.linear.contracts import CsrMatrixData
from stratbox.domains.russia.cbr.calculations.sors.linear.contracts import SorsLinearProblem
from stratbox.domains.russia.cbr.calculations.sors.linear.highs import HighsSession
from stratbox.domains.russia.cbr.calculations.sors.linear.highs import SolveResult
from stratbox.domains.russia.cbr.calculations.sors.linear.highs import SorsSolverDependencyError


@dataclass(frozen=True)
class SorsRoundingProfile:
    __semantic_type_id__ = 'domain.cbr.calculations.sors.optimization.distortion.sors_rounding_profile'
    problem: SorsLinearProblem
    tau_objective: np.ndarray
    l1_objective: np.ndarray
    tau_star: float | None
    l1_star: float | None
    relaxed_l1_star: float | None
    relaxed_linf_at_l1: float | None
    benchmark_values: np.ndarray | None
    solver_runs_grid: pd.DataFrame
    backend: str | None
    version: str | None
    status: str
    scope_l1_mln: dict[str, float] | None = None
    scope_linf_mln: dict[str, float] | None = None


def _csr_rows(matrix: CsrMatrixData) -> list[list[tuple[int, float]]]:
    rows: list[list[tuple[int, float]]] = []
    for row in range(matrix.shape[0]):
        start, end = int(matrix.indptr[row]), int(matrix.indptr[row + 1])
        rows.append(
            [
                (int(column), float(value))
                for column, value in zip(matrix.indices[start:end], matrix.data[start:end], strict=True)
            ]
        )
    return rows


def _to_csr(rows: list[list[tuple[int, float]]], n_columns: int) -> CsrMatrixData:
    indptr = [0]
    indices: list[int] = []
    data: list[float] = []
    for row in rows:
        for column, coefficient in sorted(row):
            if coefficient == 0:
                continue
            indices.append(int(column))
            data.append(float(coefficient))
        indptr.append(len(indices))
    return CsrMatrixData(
        shape=(len(rows), n_columns),
        indptr=np.asarray(indptr, dtype=np.int64),
        indices=np.asarray(indices, dtype=np.int32),
        data=np.asarray(data, dtype=float),
    )


def build_rounding_distortion_problem(strict_problem: SorsLinearProblem) -> tuple[SorsLinearProblem, np.ndarray, np.ndarray]:
    constraints = strict_problem.constraints_grid
    eligible = constraints[
        constraints['published_center'].notna()
        & constraints['published_representative_status'].astype(str).eq('STABLE')
    ].copy()
    n = strict_problem.num_variables
    k = len(eligible)
    tau_index = n + k
    total_columns = n + k + 1

    rows = _csr_rows(strict_problem.matrix)
    row_lower = list(strict_problem.row_lower.astype(float))
    row_upper = list(strict_problem.row_upper.astype(float))
    meta: list[dict[str, object]] = [
        {'constraint_kind': 'STRICT_BASE', 'base_solver_row': i}
        for i in range(strict_problem.num_constraints)
    ]

    for local, item in enumerate(eligible.itertuples(index=False)):
        d_index = n + local
        indices = np.asarray(item.expression_indices, dtype=np.int32)
        coefficients = np.asarray(item.expression_coefficients, dtype=float)
        center = float(item.published_center)
        expression = [(int(i), float(c)) for i, c in zip(indices, coefficients, strict=True)]

        # A x - d <= center
        rows.append([*expression, (d_index, -1.0)])
        row_lower.append(-np.inf)
        row_upper.append(center)
        meta.append({'constraint_kind': 'ABS_POS', 'source_constraint_id': item.constraint_id})

        # -A x - d <= -center
        rows.append([*((int(i), -float(c)) for i, c in zip(indices, coefficients, strict=True)), (d_index, -1.0)])
        row_lower.append(-np.inf)
        row_upper.append(-center)
        meta.append({'constraint_kind': 'ABS_NEG', 'source_constraint_id': item.constraint_id})

        # d <= tau
        rows.append([(d_index, 1.0), (tau_index, -1.0)])
        row_lower.append(-np.inf)
        row_upper.append(0.0)
        meta.append({'constraint_kind': 'LINF_ENVELOPE', 'source_constraint_id': item.constraint_id})

    col_lower = np.concatenate([
        strict_problem.col_lower.astype(float),
        np.zeros(k + 1, dtype=float),
    ])
    col_upper = np.concatenate([
        strict_problem.col_upper.astype(float),
        np.full(k + 1, np.inf, dtype=float),
    ])
    tau_objective = np.zeros(total_columns, dtype=float)
    tau_objective[tau_index] = 1.0
    l1_objective = np.zeros(total_columns, dtype=float)
    if k:
        l1_objective[n:n+k] = 1.0
    problem = SorsLinearProblem(
        model_layer='ROUNDING_DISTORTION',
        matrix=_to_csr(rows, total_columns),
        row_lower=np.asarray(row_lower, dtype=float),
        row_upper=np.asarray(row_upper, dtype=float),
        col_lower=col_lower,
        col_upper=col_upper,
        objective=tau_objective,
        constraints_grid=pd.DataFrame(meta),
        variables_grid=strict_problem.variables_grid.copy(),
        metadata={
            **strict_problem.metadata,
            'base_variable_count': n,
            'distortion_variable_count': k,
            'tau_index': tau_index,
            'eligible_constraint_ids': tuple(eligible['constraint_id'].astype(str)),
            'eligible_constraint_scopes': tuple(
                eligible['portfolio_scope'].fillna('UNKNOWN').astype(str)
                if 'portfolio_scope' in eligible
                else pd.Series(['UNKNOWN'] * len(eligible), dtype=str)
            ),
        },
    )
    return problem, tau_objective, l1_objective


def _run_row(solve_id: str, direction: str, result: SolveResult, backend: str, version: str) -> dict[str, object]:
    return {
        'solve_id': solve_id,
        'model_layer': 'ROUNDING_DISTORTION',
        'direction': direction,
        'status': result.status,
        'raw_status': result.raw_status,
        'objective_value': result.objective_value,
        'runtime_seconds': result.runtime_seconds,
        'simplex_iterations': result.simplex_iterations,
        'ipm_iterations': result.ipm_iterations,
        'solver_backend': backend,
        'solver_version': version,
    }


def distortion_linf_from_values(
    problem: SorsLinearProblem, values: np.ndarray | None
) -> float | None:
    """Return the actual maximum absolute source residual in one witness.

    The auxiliary ``tau`` column is authoritative only when it is itself being
    minimized or capped. During relaxed L1 solves it is otherwise a free envelope
    variable, so reading its column value can overstate the witness distortion.
    The L1 objective minimizes every absolute-residual variable directly; their
    maximum is therefore the meaningful L∞ diagnostic for that witness.
    """

    if values is None:
        return None
    n = int(problem.metadata.get('base_variable_count', 0))
    k = int(problem.metadata.get('distortion_variable_count', 0))
    if k <= 0:
        return 0.0
    residuals = np.asarray(values[n:n + k], dtype=float)
    if residuals.size != k:
        return None
    return max(0.0, float(np.max(residuals)))


def _scope_distortion_summary(
    problem: SorsLinearProblem, values: np.ndarray | None
) -> tuple[dict[str, float], dict[str, float]]:
    if values is None:
        return {}, {}
    n = int(problem.metadata.get('base_variable_count', 0))
    k = int(problem.metadata.get('distortion_variable_count', 0))
    scopes = tuple(problem.metadata.get('eligible_constraint_scopes', ()))
    if k <= 0 or len(scopes) != k:
        return {}, {}
    distortion = np.asarray(values[n:n + k], dtype=float)
    l1: dict[str, float] = {}
    linf: dict[str, float] = {}
    for scope, value in zip(scopes, distortion, strict=True):
        key = str(scope)
        magnitude = max(0.0, float(value))
        l1[key] = l1.get(key, 0.0) + magnitude
        linf[key] = max(linf.get(key, 0.0), magnitude)
    return l1, linf


def configure_linf_face_session(
    session: HighsSession,
    profile: SorsRoundingProfile,
    *,
    linf_extra: float,
) -> None:
    """Restrict a session to the minimum-L∞ face without fixing L1.

    Bucket competition needs this weaker face so every candidate bucket can be
    scored by its own minimum L1 cost. Applying the global L1 optimum first would
    make every slightly worse alternative infeasible and would therefore hide the
    actual economic cost of choosing that bucket.
    """

    if profile.tau_star is None:
        raise StratboxValueError('sors.rounding_linf_optimum_required')
    session.add_objective_cap(
        profile.tau_objective, profile.tau_star + float(linf_extra)
    )


def solve_rounding_profile(
    strict_problem: SorsLinearProblem,
    config: SorsOptimizationConfig,
    *,
    point_tolerance: float,
) -> SorsRoundingProfile:
    """Solve both the strict rounding optimum and the relaxed L1 baseline.

    ``tau_star``/``l1_star`` define the strong lexicographic optimum used for
    ROUNDING_OPTIMUM_IDENTIFIED.  ``relaxed_l1_star`` deliberately drops the
    minimum-L∞ cap while keeping every official publication interval hard.  The
    latter is the baseline for weak bucket competition: it lets accumulated target
    uncertainty use the full legal source-rounding room without ever widening an
    original CBR interval.
    """

    problem, tau_objective, l1_objective = build_rounding_distortion_problem(strict_problem)
    records: list[dict[str, object]] = []
    try:
        with HighsSession(
            problem,
            time_limit_seconds=config.per_solve_time_limit_seconds,
            threads=config.threads,
            solver=config.rounding_solver,
            run_crossover=config.run_crossover,
        ) as session:
            backend, version = session.backend, session.version
            tau = session.solve_objective(tau_objective)
            records.append(_run_row('rounding:linf', 'MIN_LINF', tau, backend, version))
            if not tau.success or tau.objective_value is None:
                return SorsRoundingProfile(
                    problem=problem, tau_objective=tau_objective, l1_objective=l1_objective,
                    tau_star=None, l1_star=None, relaxed_l1_star=None,
                    relaxed_linf_at_l1=None, benchmark_values=None,
                    solver_runs_grid=pd.DataFrame(records), backend=backend, version=version,
                    status=tau.status, scope_l1_mln={}, scope_linf_mln={},
                )
            tau_star = float(tau.objective_value)

            relaxed_l1_star: float | None = None
            relaxed_linf_at_l1: float | None = None
            if config.selection.enabled:
                relaxed = session.solve_objective(l1_objective, include_values=True)
                records.append(
                    _run_row(
                        'rounding:l1_relaxed',
                        'MIN_L1_WITH_OFFICIAL_INTERVALS',
                        relaxed,
                        backend,
                        version,
                    )
                )
                if relaxed.success and relaxed.objective_value is not None:
                    relaxed_l1_star = float(relaxed.objective_value)
                    if relaxed.values is not None:
                        relaxed_linf_at_l1 = distortion_linf_from_values(
                            problem, relaxed.values
                        )

            session.add_objective_cap(tau_objective, tau_star + point_tolerance)
            l1 = session.solve_objective(l1_objective, include_values=True)
            records.append(_run_row('rounding:l1', 'MIN_L1_GIVEN_LINF', l1, backend, version))
            if not l1.success or l1.objective_value is None:
                return SorsRoundingProfile(
                    problem=problem, tau_objective=tau_objective, l1_objective=l1_objective,
                    tau_star=tau_star, l1_star=None, relaxed_l1_star=relaxed_l1_star,
                    relaxed_linf_at_l1=relaxed_linf_at_l1, benchmark_values=None,
                    solver_runs_grid=pd.DataFrame(records), backend=backend, version=version,
                    status=l1.status, scope_l1_mln={}, scope_linf_mln={},
                )
            scope_l1, scope_linf = _scope_distortion_summary(problem, l1.values)
            return SorsRoundingProfile(
                problem=problem,
                tau_objective=tau_objective,
                l1_objective=l1_objective,
                tau_star=tau_star,
                l1_star=float(l1.objective_value),
                relaxed_l1_star=relaxed_l1_star,
                relaxed_linf_at_l1=relaxed_linf_at_l1,
                benchmark_values=l1.values,
                solver_runs_grid=pd.DataFrame(records),
                backend=backend,
                version=version,
                status='OPTIMAL',
                scope_l1_mln=scope_l1,
                scope_linf_mln=scope_linf,
            )
    except SorsSolverDependencyError as exc:
        return SorsRoundingProfile(
            problem=problem,
            tau_objective=tau_objective,
            l1_objective=l1_objective,
            tau_star=None,
            l1_star=None,
            relaxed_l1_star=None,
            relaxed_linf_at_l1=None,
            benchmark_values=None,
            solver_runs_grid=pd.DataFrame([{
                'solve_id': 'rounding:solver_unavailable',
                'model_layer': 'ROUNDING_DISTORTION',
                'status': 'SOLVER_UNAVAILABLE',
                'raw_status': type(exc).__name__,
            }]),
            backend='highspy',
            version='unavailable',
            status='SOLVER_UNAVAILABLE',
        )


def configure_optimal_face_session(
    session: HighsSession,
    profile: SorsRoundingProfile,
    *,
    linf_extra: float,
    l1_extra: float,
) -> None:
    if profile.tau_star is None or profile.l1_star is None:
        raise StratboxValueError('sors.rounding_optimal_profile_required')
    session.add_objective_cap(profile.tau_objective, profile.tau_star + float(linf_extra))
    session.add_objective_cap(profile.l1_objective, profile.l1_star + float(l1_extra))
