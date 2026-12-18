"""Canonical observation coordinates independently of selection or history."""
from stratbox.shared.data.codecs.identity import fingerprint


def observation_key(row, grain=None):
    if grain is None:
        grain = ("period", "metric", "subject_namespace", "subject", "unit", "scale", "perimeter",
                 "measure_kind", "frequency", "period_kind", "basis", "value_basis", "dimensions",
                 "legal_kind", "currency", "portfolio", "activity", "bank", "sex", "age")
    return fingerprint(tuple((name, row.get(name)) for name in grain))
