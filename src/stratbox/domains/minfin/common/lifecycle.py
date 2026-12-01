"""Fiscal rows have separate stock, flow and relative temporal meaning."""
from stratbox.domains.lifecycle import SourceProfile


def source_profile(record):
    command = record.commands.get('command.table.interpret')
    settings = getattr(command, 'settings', None)
    basis = getattr(settings, 'basis', None)
    if record.id.startswith(('minfin.fedbud.', 'minfin.conbud.', 'minfin.subbud.')):
        return SourceProfile('row_declared_' + (basis or 'published_interval'),
            'Declared fiscal rows and headers in the reviewed budget perimeter.', (
                'Observation frequency is not a public issue calendar or due window.',
                'YTD differencing requires a common fiscal year, definition, currency and budget perimeter.',
                'A gap stays a gap; negative period flow is preserved rather than rejected solely by sign.',
                'Regional and consolidated scopes can overlap and require a disjoint aggregation rule.',
                'Historical layouts, revision ordering and public due windows require independent evidence.',
            ), quantities=('flow',), references=('geography',))
    if 'preferred_shares' in record.id:
        measurement, quantities = 'per_field_nominal_holding_or_relative_measure', ('stock', 'ratio')
    elif record.id == 'minfin.nwf.flows':
        # The publication family includes movement, while the actual reviewed
        # rows are closing balances. The family name cannot override the rows.
        measurement, quantities = 'reviewed_fund_closing_balance_rows', ('stock',)
    elif 'deposit' in record.id:
        measurement, quantities = 'per_row_balance_or_contract_dates', ('stock',)
    else:
        measurement, quantities = 'published_asset_balance_as_of', ('stock',)
    return SourceProfile(measurement,
        'Explicit reviewed fund fields, unit, valuation basis and published perimeter.', (
            'Document-only preservation remains available when no reviewed numerical cell map exists.',
            'Report dates, capture dates and economic periods are separate.',
            'Relative indicators are not additive nominal amounts.',
            'Public issue cadence, due windows and authoritative revision ordering remain unqualified.',
        ), quantities=quantities)
