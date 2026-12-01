"""Rosstat source competence keeps issue dates separate from economic periods."""
from stratbox.domains.lifecycle import SourceProfile


def source_profile(record):
    if record.id == 'rosstat.short_term_indicators':
        from stratbox.domains.rosstat.common.kep2 import KEP2_INDICATORS
        return SourceProfile('source_month_quarter_year_intervals_and_native_index_base',
            'The eleven reviewed KEP2 indicators and declared physical layouts.', (
                'A rolling workbook and its observation grid do not imply a monthly public issue calendar.',
                'Index comparison bases remain explicit; indexes are not month-end stocks.',
                'Unreviewed indicators, layouts and historical classification bridges remain unsupported.',
                'Revision ordering and public due windows require additional competent evidence.',
            ), quantities=('index', 'flow', 'ratio'),
            expected_members=tuple(item.id for item in KEP2_INDICATORS), references=('geography', 'okved2'))
    if record.id == 'rosstat.population_municipalities':
        return SourceProfile('annual_stock_at_january_1',
            'Reviewed population 2022/2023 source rows and 2024 TERSON-MO layout.', (
                'Current municipalities are not an expected historical census.',
                'Raw territory identity is preserved; canonical crosswalks require independent effective-date evidence.',
                'Publication due windows and revision ordering remain unqualified.',
            ), quantities=('stock',), references=('geography',))
    if record.id == 'rosstat.socioeconomic_regions.industrial_production':
        return SourceProfile('published_index_interval_and_comparison_base',
            'Reviewed regional industrial production layouts for June and August 2026.', (
                'Index bases, source territories and activity classifications remain distinct.',
                'Text decoding of other PDF tables does not establish numerical table support.',
                'Unreviewed layouts, public due windows and revision ordering remain unknown.',
            ), quantities=('index',), references=('geography', 'okved2'))
    return SourceProfile('publication_identity_only',
        'Observed Rosstat publication family and selected physical assets.', (
            'Family discovery does not establish a complete logical table census.',
            'Publication date, measurement period and source observation time are independent.',
            'Numerical interpretation requires its own reviewed series and layout.',
            'Public due windows and authoritative revision ordering remain unqualified.',
        ), status='observed_only')
