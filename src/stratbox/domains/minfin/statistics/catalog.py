"""One reversible catalogue derived from the published line contracts."""
from datetime import date

from stratbox.domains.minfin.series._manifest import SERIES
from stratbox.shared.data.datasets.statistical import RecordProfile
from stratbox.shared.data.harmonisation.specs import FieldBinding, IndicatorSpec, MemberSpec

TABLES = {item.id: item.commands['command.table.extract'].settings
          for item in SERIES if item.record_profile_ids}
ASSETS = {item.id: item.publication.settings.asset.asset_id
          for item in SERIES if item.id in TABLES}
USES = ('source', 'model_candidate')
AXES = ('perimeter', 'frequency')


def _profile(key):
    return RecordProfile('minfin.' + key, 'native', 'minfin.matrix.' + key,
                         ('line', 'indicator', 'unit', 'period', 'value'), ('line', 'period'),
                         (), 'blank_or_dash', ('source', 'period', 'line'),
                         'minfin.matrix', 'minfin.matrix', 'projection', USES)


PROFILES = tuple(_profile(key) for key in ('budget', 'fund'))


def _span(rule):
    if rule.metric in {'budget.culture_media', 'budget.health_sport', 'budget.transfers_legacy',
                       'budget.debt_service_included'}:
        return None, date(2010, 12, 31)
    if rule.code.endswith('.detail'):
        return date(2011, 1, 1), None
    return None, None


def _catalog():
    for series, table in TABLES.items():
        for rule in table.rows:
            basis = table.basis if rule.basis == 'source' else rule.basis
            kind = ('stock' if basis in {'stock', 'opening'} else
                    'ratio' if basis == 'ratio' else 'flow')
            identifier = series + '.' + rule.metric.rsplit('.', 1)[-1]
            title = rule.metric.split('.')[-1].replace('_', ' ').capitalize()
            english = title + ' (' + table.family_id.removeprefix('minfin.') + ', ' + table.frequency + ')'
            names = {'ru': rule.label, 'en': english}
            unit = ('млрд ' if rule.scale != 1 else '') + rule.unit
            units = {'ru': unit, 'en': ('billion ' if rule.scale != 1 else '') + rule.unit}
            dimensions = dict(perimeter=table.perimeter, frequency=table.frequency)
            indicator = IndicatorSpec(identifier, 'minfin', identifier + '.definition',
                english, table.perimeter, kind, basis, table.frequency, rule.unit, rule.scale,
                'no_aggregation', names, {'ru': rule.label, 'en': title}, units,
                AXES, AXES, USES)
            member = MemberSpec(identifier, dimensions, names, indicator.short_titles)
            binding = FieldBinding(series, ASSETS[series], 'minfin.matrix.' + (
                'fund' if series == 'minfin.nwf.flows' else 'budget'), table.family_id,
                rule.code, rule.unit, rule.scale, identifier, indicator.definition_id,
                effective_span=_span(rule), dimension_values=dimensions)
            yield indicator, member, binding


INDICATORS, MEMBERS, BINDINGS = tuple(zip(*_catalog()))
BY_ROLE = {(binding.series, binding.native_role): indicator
           for indicator, binding in zip(INDICATORS, BINDINGS)}
