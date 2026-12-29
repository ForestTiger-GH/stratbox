"""Explicit issue inputs qualify a series interpretation without a hidden lookup."""
from stratbox.shared.errors import StratboxValueError
from collections.abc import Mapping
from pathlib import PurePosixPath
from datetime import date, timedelta
from stratbox.shared.errors.context import reference_context
from urllib.parse import urlsplit
from stratbox.shared.data.publications import PublicationAsset
from stratbox.shared.data.materials.attribution import SourceClaim


def issue_parameters(inputs, context, retained_issue=""):
    result = dict(context.parameters)
    supplied = inputs.get("issue")
    if isinstance(supplied, PublicationAsset):
        details = {"issue_id": supplied.issue_id, "source_name": PurePosixPath(urlsplit(supplied.locator).path).name}
    elif isinstance(supplied, SourceClaim):
        details = {"issue_id": supplied.issue_id}
    elif isinstance(supplied, str):
        details = {"issue_id": supplied}
    elif isinstance(supplied, Mapping):
        details = dict(supplied)
    elif supplied is None:
        details = {}
    else:
        raise StratboxValueError("cbr.issue_input_unqualified")
    for key, value in details.items():
        if key in result and result[key] != value:
            raise StratboxValueError("cbr.issue_input_conflict")
        result[key] = value
    if "issue_id" not in result and retained_issue:
        result["issue_id"] = retained_issue
    if retained_issue and result.get("issue_id", retained_issue) != retained_issue:
        raise StratboxValueError("cbr.issue_input_conflict")
    return result


def period_context(settings, issue, *, rule, period=None, kind=None):
    result = {**reference_context(form=settings.code, source_ref=settings.series_id, issue_ref=issue),
        'rule': rule, 'temporal_semantics': 'flow' if settings.code in {'102', '803'} else 'stock'}
    if kind is not None:
        result['period_kind'] = kind
    if isinstance(period, tuple) and len(period) == 2:
        result.update(reference_context(period_start=period[0], period_end=period[1]))
    elif isinstance(period, str):
        result.update(reference_context(period_as_of=period))
    return result


def resolve_form_period(settings, parameters, issue):
    # This rule is part of the selected form definition. It does not apply to
    # consolidated form 803 or unknown layouts merely because they contain P&L.
    standard_ytd = settings.code == '102' and getattr(settings, 'period_rule', None) == 'standard_ytd'
    expected = None
    if standard_ytd:
        try:
            reporting = date.fromisoformat(issue)
        except (TypeError, ValueError):
            raise StratboxValueError('cbr.form_period_invalid', context=period_context(
                settings, issue, rule='invalid_issue_date')) from None
        if (not date(2024, 1, 1) <= reporting < date(2027, 1, 1) or reporting.day != 1
                or reporting.year == 2024 and reporting.month not in {1, 4, 7, 10}):
            raise StratboxValueError('cbr.form_flow_period_required', context=period_context(
                settings, issue, rule='standard_ytd_scope_required'))
        end = reporting - timedelta(days=1)
        expected = (date(end.year, 1, 1).isoformat(), end.isoformat())
    supplied = parameters.get("period")
    if supplied is not None:
        try:
            if isinstance(supplied, tuple) and len(supplied) == 2:
                start, end = (date.fromisoformat(str(value)) for value in supplied)
                if start > end:
                    raise StratboxValueError("cbr.form_period_invalid", context=period_context(
                        settings, issue, rule='reversed_interval',
                        period=(start.isoformat(), end.isoformat()), kind='interval'))
                value = (start.isoformat(), end.isoformat())
                if expected is not None and value != expected:
                    raise StratboxValueError('cbr.form_flow_period_invalid', context=period_context(
                        settings, issue, rule='ytd_assertion_conflict', period=value, kind='interval'))
                return value, "interval"
            if hasattr(supplied, "kind"):
                if supplied.kind == "interval":
                    value = (supplied.start.isoformat(), supplied.end.isoformat())
                    if expected is not None and value != expected:
                        raise StratboxValueError('cbr.form_flow_period_invalid', context=period_context(
                            settings, issue, rule='ytd_assertion_conflict', period=value, kind='interval'))
                    return value, "interval"
                if expected is not None:
                    raise StratboxValueError('cbr.form_flow_period_invalid', context=period_context(
                        settings, issue, rule='interval_required', kind='as_of'))
                return supplied.as_of.isoformat(), "as_of"
            if expected is not None:
                raise StratboxValueError('cbr.form_flow_period_invalid', context=period_context(
                    settings, issue, rule='interval_required', kind='as_of'))
            return date.fromisoformat(str(supplied)).isoformat(), "as_of"
        except StratboxValueError:
            raise
        except (TypeError, ValueError, AttributeError):
            raise StratboxValueError("cbr.form_period_invalid", context=period_context(
                settings, issue, rule='invalid_date')) from None
    if expected is not None:
        return expected, 'interval'
    if settings.require_measurement:
        raise StratboxValueError("cbr.form_published_measurement_required", context=period_context(
            settings, issue, rule='measurement_required'))
    if settings.code == "102":
        raise StratboxValueError("cbr.form_flow_period_required", context=period_context(
            settings, issue, rule='interval_required'))
    try:
        observed = date.fromisoformat(issue)
    except (TypeError, ValueError):
        raise StratboxValueError("cbr.form_period_invalid", context=period_context(
            settings, issue, rule='invalid_issue_date')) from None
    return observed.isoformat(), "as_of"


