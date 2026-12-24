"""One transient render contract for direct source tables and cross-source aligned panels."""
import csv
from dataclasses import replace
from io import StringIO

import pytest

from stratbox.core.rendering.statistics import project
from stratbox.core.rendering.verification import verify
from stratbox.sdk import StrategyBox
from stratbox.sdk.space.acquisition.sources import invoke
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.statistical import StatisticalCoverage, StatisticalTable
from stratbox.shared.data.harmonisation.proof import PropertyReceipt
from stratbox.shared.errors import StratboxValueError


SME = 'fns.sme'
LEGAL = 'fns.1yur'


def _native(target, region='31'):
    day = '2026-11-10' if target == SME else '2026-12-01'
    value = 17 if target == SME else 2
    row = dict(value=value, period=day, value_status='reported', scale=1, unit='count',
               raw_token=str(value), region_code=region, evidence_ref='source:4')
    coverage = StatisticalCoverage('fixture', (region,), (region,), eligible_uses=('source', 'regional'))
    return StatisticalTable('native', target, day, 'fixture', 'fixture', (row,), ('region_code',),
                            coverage, origin='reported', definition='fixture', method='selected')


def _aligned(target, region='31'):
    # Independent producer fixture, with receipts bound to every property column.
    base = _native(target, region)
    dimensions = {'entity_class': 'legal_entity', 'size': 'micro'} if target == SME else {'legal_kind': 'all'}
    indicator = 'fns.sme.registered' if target == SME else 'fns.1yur.bankruptcy_proceedings'
    additions = dict(role=('fixture',), dimensions=(dimensions,), indicator=(indicator,), territory=(region,),
                     quantity=(base.rows[0]['value'],), aligned_date=('2026-12-01',),
                     names=({'en': 'Test'},), comparable=(True,))
    receipts = tuple(PropertyReceipt(base.identity, base.coverage.scope, name, 'fixture', base.definition,
                                    base.coverage.identity, fingerprint(column),
                                    input_unit='count' if name == 'quantity' else '',
                                    output_unit='count' if name == 'quantity' else '')
                     for name, column in additions.items())
    return replace(base, native_identity=base.identity, kind='aligned', additions=additions, receipts=receipts)


def _rows(product):
    assert product.media_type == 'text/csv'
    return tuple(csv.DictReader(StringIO(product.data.decode())))


@pytest.mark.parametrize('target', (SME, LEGAL))
def test_direct_transient_render_exact_view_and_content(target):
    table = _native(target)
    product = target + '.regional'
    with StrategyBox() as box:
        settings = box.domains.get(product, kind='product').settings
        view = invoke(box, 'operation.product.prepare', {'dataset': table}, product)['view']
        prepared = invoke(box, 'operation.product.render', {'view': view}, product)
        direct = invoke(box, 'operation.product.render', {'dataset': table}, product)
        assert prepared == direct and direct['assessment'].complete
        representation = direct['representation']
        row, = _rows(representation)
        assert 'aligned_date' not in row and row['period'] == table.issue
        assert representation.lineage == (table.identity,)
        assert representation.descriptor == {'product_id': product, 'profile': 'native',
                                             'rows': 1, 'sha256': representation.identity.sha256}
        for bad in (replace(representation, data=representation.data[:-5]),
                    replace(representation, media_type='application/json'),
                    replace(representation, descriptor={'product_id': 'other'}),
                    replace(representation, lineage=())):
            with pytest.raises(StratboxValueError):
                verify({'view': view, 'product': bad}, settings, {})
        table = _aligned(target)
        standard = invoke(box, 'operation.product.render', {'dataset': table}, product, view_profile='standardised')
        row, = _rows(standard['representation'])
        assert row['indicator'] == table.additions['indicator'][0] and 'aligned_date' not in row
        rich = invoke(box, 'operation.product.render', {'dataset': table}, product, view_profile='aligned')
        row, = _rows(rich['representation'])
        assert row['period'] == table.issue and row['aligned_date'] == '2026-12-01'
        with pytest.raises(StratboxValueError):
            project(_native(target), settings, {'view_profile': 'aligned'})


def test_two_columns_keep_separate_origins_and_refuse_unknown_or_duplicate_members():
    pair = (_aligned(LEGAL), _aligned(SME))
    with StrategyBox() as box:
        settings = box.domains.get('regional_mart', kind='product').settings
        result = invoke(box, 'operation.product.render', {'dataset': pair}, 'regional_mart')
        product = result['representation']
        assert product.lineage == tuple(table.identity for table in pair)
        row, = _rows(product)
        assert row['territory'] == '31' and row['aligned_date'] == '2026-12-01'
        assert set(row.values()) >= {'17', '2', '2026-12-01', '2026-11-10'}
        for invalid in ((pair[0], pair[0]), (pair[0], _native(SME)), (pair[0], _aligned(SME, '71'))):
            with pytest.raises(StratboxValueError):
                project(invalid, settings, {})
        partial = invoke(box, 'operation.product.render', {'dataset': (pair[0], _aligned(SME, '71'))},
                         'regional_mart', allow_partial=True)
        assert partial['assessment'].status == 'partial'
        assert len(_rows(partial['representation'])) == 2
