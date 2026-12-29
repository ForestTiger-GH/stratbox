"""Named native tables for the monetary, FX, household, debt and securities series."""
from collections import Counter
from hashlib import sha256

from stratbox.domains.russia.cbr.common.survey_roles import ROLES, settings
from stratbox.domains.russia.cbr.common.surveys import catalog, plan_table
from stratbox.domains.russia.cbr.methods.records.survey_checks import reconcile

__all__ = ('catalog', 'inspect_workbook', 'request', 'reconcile')


def inspect_workbook(series, data, *, checkpoint=None):
    """Probe all package entries and report only unique, visible role candidates."""
    from stratbox.core.formats.spreadsheets.cells import probe_workbook
    from stratbox.domains.russia.cbr.methods.tables.statistics.matching import role, variant
    from stratbox.shared.data.codecs.identity import fingerprint
    spec = settings()[series]
    sheets = []
    for item in probe_workbook(data, checkpoint=checkpoint):
        name = item['name']
        key = role(spec, name)
        matched = variant(spec, name)
        state = ('hidden' if item['visibility'] != 'visible' else 'candidate' if key else
                 'support' if matched and matched.role == 'metadata' else 'unknown')
        signature = fingerprint((series, name, item['visibility'], item['anchors'],
                                 item['anchor_types'], item['merges'], item['merge_count']))
        sheets.append(dict(item, escaped=ascii(name), table=key, state=state, signature=signature))
    counts = Counter(item['table'] for item in sheets if item['state'] == 'candidate')
    for item in sheets:
        if item['state'] == 'candidate' and counts[item['table']] > 1:
            item['state'] = 'ambiguous'
    available = tuple(key for key, n in counts.items() if n == 1)
    expected = tuple(ROLES[series].values())
    missing = (() if available else expected) if expected == ('vintage',) else tuple(
        key for key in expected if key not in available)
    return dict(series=series, sha256=sha256(data).hexdigest(), size=len(data),
                sheets=tuple(sheets), tables=available, missing=missing)


def request(series, *, tables, material=None, filename=None, periods=(), retain=(),
            read_from=None, network='offline', edition=None, known_at=None):
    """Demand only named tables. Use an inspected vintage.YYYY-YYYY for external debt."""
    from stratbox.actions.preparation.goals import Goal, Request
    selected = tuple(tables)
    if isinstance(tables, str) or not selected or len(set(selected)) != len(selected):
        raise ValueError('cbr.survey.invalid_request')
    inputs = {} if material is None else dict(material=material, format='xlsx')
    if filename:
        inputs['filename'] = filename
    goals = []
    for key in selected:
        goal = Goal(key, target=series, result='records', issue='rolling', table=key,
                    inputs=inputs, periods=periods, edition=edition, retain=retain, read_from=read_from)
        plan_table(goal)
        goals.append(goal)
    return Request(tuple(goals), network=network, known_at=known_at)
