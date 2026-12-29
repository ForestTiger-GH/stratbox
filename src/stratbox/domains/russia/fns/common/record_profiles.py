"""Approved record contracts. The issue selects one dated, reversible field dictionary."""
from stratbox.domains.russia.fns.common.bindings import CHECKS, OPERANDS, SPANS, columns, profiles
from stratbox.domains.russia.fns.common.indicators import FORMULA, LEGAL, SME, USES
from stratbox.shared.data.datasets.statistical import RecordProfile


ORDER = ('coordinate', 'period', 'level', 'region_code', 'region_name', 'perimeter',
         'metric', 'member', 'alias', 'value', 'unit', 'scale', 'raw_token', 'value_status', 'evidence_ref')
INDEX = ('source_date', 'level', 'region_code', 'region_name')
SUFFIXES = {'R1': '1-YUR_ALL', 'R2': '1-YUR', 'R3': 'SME-REG_LEGAL',
            'R4': 'SME-REG', 'R5': 'SME-COUNTERS', 'RD': 'SME-DERIVED'}


def filename(profile, issue):
    return f'{issue}_{SUFFIXES[profile]}.csv'


def _spec(series, profile):
    spans = tuple(SPANS.values()) if series == LEGAL else (('2016-08-01', '9999-12-31'),)
    layouts = tuple((start, end, tuple((key, code, alias) for key, (code, alias) in
                        columns(series, start, profile).items())) for start, end in spans)
    wide = (series, INDEX[2:] if profile == 'R4' else INDEX, layouts,
            tuple(CHECKS.items()) if series == SME else ())
    return RecordProfile(profile, 'native', series + '.' + profile + '.v1', ORDER, ('coordinate',), (),
                         'value_status', ('origin', 'method', 'definition', 'evidence_ref'),
                         'statistical_csv', 'statistical_csv', 'exact', USES, wide=wide)


PROFILES = {name: _spec(series, name) for series in (LEGAL, SME) for name in profiles(series)}
PROFILES['RD'] = RecordProfile('RD', 'derived', 'fns.sme.subtotal.v1', ORDER + ('operands',),
    ('coordinate',), (), 'value_status', ('parents', 'method', 'definition', 'operands'),
    'statistical_csv', 'statistical_csv', 'exact', USES,
    formulas=tuple((SME, FORMULA + '.v1', member, roles) for member, roles in OPERANDS.items()))
