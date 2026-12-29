from __future__ import annotations

from stratbox.shared.errors import StratboxValueError, StratboxRuntimeError, StratboxTypeError, StratboxKeyError
from stratbox.domains.russia.cbr.calculations.sors._diagnostics import diagnostic_context

from dataclasses import dataclass
from math import floor, inf, isfinite

import numpy as np


@dataclass(frozen=True, slots=True)
class PublicationInterval:
    __semantic_type_id__ = 'domain.cbr.calculations.sors.publication.rounding.publication_interval'
    lower: float
    upper: float
    lower_attained: bool = True
    upper_attained: bool = False

    def __post_init__(self) -> None:
        if self.upper < self.lower:
            raise StratboxValueError('sors.publication_interval_reversed', context=diagnostic_context(numbers={'lower': self.lower, 'upper': self.upper}))

    @property
    def width(self) -> float:
        return float(self.upper - self.lower)

    @property
    def is_point(self) -> bool:
        return self.lower == self.upper and self.lower_attained and self.upper_attained


@dataclass(frozen=True, slots=True)
class RoundingPolicy:
    __semantic_type_id__ = 'domain.cbr.calculations.sors.publication.rounding.rounding_policy'
    step: float = 1.0
    tolerance: float = 1e-8

    def __post_init__(self) -> None:
        if self.step <= 0:
            raise StratboxValueError('sors.rounding_step_invalid', context=diagnostic_context(numbers={'step': self.step}))
        if self.tolerance <= 0:
            raise StratboxValueError('sors.rounding_tolerance_invalid', context=diagnostic_context(numbers={'tolerance': self.tolerance}))

    def interval(self, value: float) -> PublicationInterval:
        value = float(value)
        if value < 0:
            raise StratboxValueError('sors.published_value_negative', context=diagnostic_context(numbers={'value': value, 'step': self.step}))
        half = self.step / 2.0
        return PublicationInterval(
            lower=max(0.0, value - half),
            upper=value + half,
            lower_attained=True,
            upper_attained=False,
        )

    def bucket(self, value: float) -> float:
        value = float(value)
        if value < -self.tolerance:
            raise StratboxValueError('sors.published_bucket_value_negative', context=diagnostic_context(numbers={'value': value, 'step': self.step}))
        value = max(0.0, value)
        return floor(value / self.step + 0.5) * self.step

    def single_bucket_interval(self, interval: PublicationInterval) -> float | None:
        if interval.upper < interval.lower - self.tolerance:
            return None
        if not (isfinite(interval.lower) and isfinite(interval.upper)):
            return None
        lower_value = max(0.0, float(interval.lower))
        upper_value = max(0.0, float(interval.upper))
        lower_index = floor(lower_value / self.step + 0.5)
        upper_scaled = upper_value / self.step + 0.5
        nearest = round(upper_scaled)
        if not interval.upper_attained and abs(upper_scaled - nearest) <= self.tolerance:
            upper_index = int(nearest) - 1
        else:
            upper_index = floor(upper_scaled)
        return float(lower_index) * self.step if lower_index == upper_index else None

    def single_bucket(
        self,
        lower: float,
        upper: float,
        *,
        lower_attained: bool = True,
        upper_attained: bool = True,
    ) -> float | None:
        return self.single_bucket_interval(
            PublicationInterval(
                float(lower),
                float(upper),
                lower_attained=lower_attained,
                upper_attained=upper_attained,
            )
        )

    def candidate_buckets(
        self,
        lower: float,
        upper: float,
        *,
        lower_attained: bool = True,
        upper_attained: bool = True,
        max_buckets: int | None = None,
    ) -> tuple[float, ...]:
        """Return every published bucket intersecting a latent interval.

        This is deliberately based on interval intersection rather than on the
        number of arithmetic transformations that produced the bounds.  A target
        can inherit several independent +/- half-step publication uncertainties;
        the final feasible interval already contains that accumulated ambiguity.
        """

        interval = PublicationInterval(
            float(lower),
            float(upper),
            lower_attained=bool(lower_attained),
            upper_attained=bool(upper_attained),
        )
        if not (isfinite(interval.lower) and isfinite(interval.upper)):
            return ()
        if interval.upper < -self.tolerance:
            return ()
        lo = max(0.0, interval.lower)
        hi = max(0.0, interval.upper)
        start = max(0, int(floor(lo / self.step + 0.5)) - 1)
        stop = max(start, int(floor(hi / self.step + 0.5)) + 1)
        buckets: list[float] = []
        for index in range(start, stop + 1):
            bucket = float(index) * self.step
            publication = self.interval(bucket)
            left = max(interval.lower, publication.lower)
            right = min(interval.upper, publication.upper)
            if left < right - self.tolerance:
                buckets.append(bucket)
            elif abs(left - right) <= self.tolerance:
                # A one-point intersection is feasible only when that endpoint is
                # attained by both intervals. Publication upper endpoints are open.
                target_attained = True
                if abs(left - interval.lower) <= self.tolerance:
                    target_attained = target_attained and interval.lower_attained
                if abs(left - interval.upper) <= self.tolerance:
                    target_attained = target_attained and interval.upper_attained
                pub_attained = True
                if abs(left - publication.lower) <= self.tolerance:
                    pub_attained = pub_attained and publication.lower_attained
                if abs(left - publication.upper) <= self.tolerance:
                    pub_attained = pub_attained and publication.upper_attained
                if target_attained and pub_attained:
                    buckets.append(bucket)
            if max_buckets is not None and len(buckets) > max_buckets:
                return tuple(buckets)
        return tuple(buckets)


def publication_interval(value: float, step: float = 1.0) -> PublicationInterval:
    return RoundingPolicy(step=step).interval(value)


def published_bucket(
    lower: float,
    upper: float,
    step: float = 1.0,
    tol: float = 1e-8,
    *,
    lower_attained: bool = True,
    upper_attained: bool = True,
) -> float | None:
    return RoundingPolicy(step=step, tolerance=tol).single_bucket(
        lower,
        upper,
        lower_attained=lower_attained,
        upper_attained=upper_attained,
    )


def solver_lower_bound(value: float, attained: bool, *, open_margin: float = 0.0) -> float:
    value = float(value)
    if attained or not isfinite(value):
        return value
    if open_margin < 0:
        raise StratboxValueError('sors.rounding_lower_margin', context=diagnostic_context(numbers={'open_margin': open_margin}))
    adjacent = float(np.nextafter(value, inf))
    return max(adjacent, value + float(open_margin))


def solver_upper_bound(value: float, attained: bool, *, open_margin: float = 0.0) -> float:
    value = float(value)
    if attained or not isfinite(value):
        return value
    if open_margin < 0:
        raise StratboxValueError('sors.rounding_upper_margin', context=diagnostic_context(numbers={'open_margin': open_margin}))
    adjacent = float(np.nextafter(value, -inf))
    return min(adjacent, value - float(open_margin))
