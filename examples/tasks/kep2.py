"""Retain reviewed KEP2 observations and one monthly three-block workbook.

The caller supplies the publisher original or already decoded workbook evidence.
Annual and quarterly observations remain in the retained numerical dataset;
only monthly observations enter the final single-sheet human workbook. Native
index bases and measured intervals remain unchanged. The displayed date is the
first day after the measured month. The caller owns the StrategyBox lifetime.
"""
from contextlib import ExitStack
from pathlib import PurePosixPath

from stratbox.domains.russia.rosstat.common.kep2 import KEP2_INDICATORS, KEP2_MEASURES
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.selection import ObservationQuery

SOURCE = 'rosstat.short_term_indicators'
PRODUCT = 'rosstat.kep2.monthly'
INDICATORS = tuple(item.id for item in KEP2_INDICATORS)
MEASURES = tuple(item[0] for item in KEP2_MEASURES)


def run_kep2_task(box, *, issue, original=None, physical=None,
                  destination='kep2', include_long_csv=False):
    """Use ordinary Actions for acquisition-independent complete task work.

    ``original`` is supplied bytes or a Material-compatible value. ``physical``
    is supplied WorkbookEvidence with its original material. Exactly one is
    required. The supplied issue identifies the publication, independently of
    the annual, quarterly and monthly periods read from its cells.
    """
    if (original is None) == (physical is None):
        raise ValueError('Supply exactly one original or physical workbook.')
    if not isinstance(issue, str) or not issue:
        raise ValueError('An explicit publication issue is required.')
    if type(include_long_csv) is not bool:
        raise TypeError('include_long_csv must be a boolean.')
    directory = PurePosixPath(destination)
    if directory.is_absolute() or '..' in directory.parts or not directory.parts:
        raise ValueError('A relative destination scope is required.')
    if isinstance(original, bytes):
        original = Material(original,
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', SOURCE,
            metadata={'issue_id': issue, 'asset_id': 'main_workbook', 'format': 'xlsx'})
    if physical is not None:
        original = physical.material

    with ExitStack() as results:
        def invoke(action, inputs, *, target=None, parameters=None):
            result = results.enter_context(box.invoke(action, inputs=inputs,
                target=target, parameters=parameters or {}))
            if result.outcome != 'succeeded':
                raise RuntimeError((action, result.diagnostics))
            return result

        def bound(result, port):
            return box.evidence.bind(result.accepted_use(port))

        def retain(value, name):
            result = invoke('command.artifact.commit', {
                'material': value, 'destination': str(directory / name)})
            return result.output('reference')

        original_ref = retain(original, 'originals')
        if physical is None:
            decoded = invoke('command.workbook.decode', {'material': original})
            extracted = invoke('operation.series.extract_workbook',
                {'physical': bound(decoded, 'physical')}, target=SOURCE,
                parameters={'issue_id': issue, 'required_indicators': INDICATORS})
        else:
            extracted = invoke('operation.series.extract_workbook',
                {'physical': physical}, target=SOURCE,
                parameters={'issue_id': issue, 'required_indicators': INDICATORS})
        dataset = extracted.output('dataset')
        encoded = invoke('command.value.encode', {'value': bound(extracted, 'dataset')})
        dataset_ref = retain(bound(encoded, 'representation'), 'observations')
        # Request all three native measures explicitly. Evidence and metadata
        # remain in the independent retained dataset, so the human XLSX has one
        # sheet with absolute, year-on-year and previous-period blocks.
        view = invoke('command.view.prepare', {'dataset': bound(extracted, 'dataset')},
            target=PRODUCT, parameters={
                'observation_query': ObservationQuery(filters={
                    'indicator_id': INDICATORS, 'measure': MEASURES,
                    'frequency': ('monthly',)}),
                'workbook_settings': {'sheet_name': 'Rosstat',
                    'include_evidence': False, 'include_metadata': False}})
        monthly = view.output('view').value
        rendered = invoke('command.product.render', {'view': bound(view, 'view')},
            target=PRODUCT, parameters={'format': 'xlsx'})
        workbook_ref = retain(bound(rendered, 'product'), 'monthly-workbook')
        long_csv_ref = None
        if include_long_csv:
            long_view = invoke('command.view.prepare', {'dataset': bound(extracted, 'dataset')})
            long_product = invoke('command.product.render', {'view': bound(long_view, 'view')},
                parameters={'format': 'csv'})
            long_csv_ref = retain(bound(long_product, 'product'), 'long-csv')
        return {
            'source_id': SOURCE, 'issue_id': issue,
            'source_identity': original.identity,
            'dataset_identity': dataset.identity,
            'dataset': dataset,
            'monthly_dataset': monthly,
            'indicators': INDICATORS,
            'frequencies': tuple(sorted({row['frequency'] for row in dataset.rows})),
            'measures': tuple(sorted({row['measure'] for row in dataset.rows})),
            'assessment': dataset.assessment,
            'original': original_ref, 'observations': dataset_ref,
            'monthly_workbook': workbook_ref, 'long_csv': long_csv_ref,
        }
