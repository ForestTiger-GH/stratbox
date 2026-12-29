"""Apply reviewed survey concepts to parsed observations, retaining the native rows."""
from dataclasses import replace
from datetime import date

from stratbox.domains.russia.cbr.common.escrow import escrow_comparable
from stratbox.domains.russia.cbr.common.escrow_indicators import BINDINGS, INDICATORS
from stratbox.domains.russia.cbr.methods.alignment.observations import align as align_subjects
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.harmonisation.evaluate import convert
from stratbox.shared.errors import StratboxValueError


def align(inputs, settings, context):
    source = inputs['dataset']
    if type(source) is not SourceDataset or source.semantics.get('source') != 'escrow':
        raise StratboxValueError('statistics.native_basis_required')
    result = align_subjects(inputs, settings, context)
    dataset = result['dataset']
    concepts = {item.id: item for item in INDICATORS}
    fields = {item.native_role: item for item in BINDINGS}
    rows = []
    for item in dataset.rows:
        context.checkpoint()
        binding = fields.get(item['metric'])
        if binding is None:
            rows.append(item)
            continue
        issue = item.get('reporting_date')
        if (not issue or item.get('period_kind') != 'as_of' or item.get('period') != issue
                or source.history_membership is None and source.issue_id != issue
                or dict(item.get('dimensions', ())).get('source_period_basis') != 'as_of'):
            raise StratboxValueError('cbr.issue_input_conflict')
        try:
            day = date.fromisoformat(issue)
        except (ValueError, TypeError) as error:
            raise StratboxValueError('cbr.issue_input_conflict') from error
        if not binding.applies(day) or not escrow_comparable(item['metric'], day):
            rows.append(item)
            continue
        concept = concepts[binding.indicator_id]
        if (item['unit'] != binding.native_unit or item['scale'] != binding.native_scale
                or item['measure_kind'] != concept.measure_kind):
            raise StratboxValueError('statistics.invalid_quantity')
        value = item['value']
        if value is not None:
            value = convert(value, binding.native_unit, binding.native_scale, concept.unit, concept.scale)
            if concept.unit == 'count' and (value < 0 or value != int(value)):
                raise StratboxValueError('statistics.invalid_quantity')
        rows.append(dict(item, source_metric=item['metric'], source_value=item['value'],
                         source_unit=item['unit'], source_scale=item['scale'],
                         metric=concept.id, indicator_definition=concept.definition_id,
                         indicator_titles=concept.titles, indicator_short_titles=concept.short_titles,
                         unit=concept.unit, scale=concept.scale, value=value))
    result['dataset'] = replace(dataset, rows=tuple(rows),
                                lineage=(*dataset.lineage, fingerprint((BINDINGS, INDICATORS))))
    return result
