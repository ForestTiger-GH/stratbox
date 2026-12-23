"""Shared publication roots and the boundary with statistical storage."""
import pytest

from stratbox.sdk import DataSpace
from stratbox.shared.data.space.publication import folder


def test_flat_domain_and_distinct_issue_series(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        for route in (*space.routes.entries, *space.routes.numbered):
            root = folder(space.routes, route)
            assert root.split('/')[:3] == route.prefix.split('/')[:3]
            assert len(root.split('/')) == (3 if route.partition in {'rolling', 'capture', 'delivery'} else 4)
        debt = 'cbr.corporate_lending.debt_0105a'
        credit = 'cbr.corporate_lending.corp_debt_subj'
        domain = 'russia/authorities/cbr'
        original, = space.capture(credit, '', b'one', filename='report.xlsx')
        dated, = space.capture(debt, '2026-03-01', b'two', filename='01_05_A_Debt_corp_20260301.xlsx')
        readable, = space.capture(debt, '2026-03-01', b'copy', filename='report.md', role='readables')
        assert original.relative_path == 'originals/' + domain + '/report.xlsx'
        assert dated.relative_path == 'originals/' + domain + '/debt-0105a/01_05_A_Debt_corp_20260301.xlsx'
        assert readable.relative_path.startswith('readables/' + domain + '/debt-0105a/2026-03-01')
        assert space.folder('originals/' + domain + '/debt-0105a').members == (dated,)
        assert space.incoming(credit, create=False) == tmp_path / 'originals' / domain
        assert space.incoming(debt, create=False) == (tmp_path / dated.relative_path).parent
        with pytest.raises(FileExistsError):
            space.capture('cbr.funding.dep_corp', '', b'different', filename='REPORT.xlsx')
    with DataSpace.open(tmp_path, create=False, mode='offline') as space:
        assert space.read(original) == b'one'
        assert space.read(dated) == b'two'
        assert space.read(readable) == b'copy'
