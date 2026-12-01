"""FNS reporting-date and census competence, independent of delivery time."""
from stratbox.domains.lifecycle import SourceProfile


def source_profile(record):
    if record.id == 'fns.sme':
        return SourceProfile('published_register_snapshot_date',
            'Reviewed SME register summary by published territory and legal category.', (
                'The API observation time is separate from the register snapshot date.',
                'A missing month is unknown; no carry-forward or fabricated zero is permitted.',
                'Current geography and entity classifications do not prove historical population.',
                'Source publication due windows and revision ordering remain unqualified.',
            ), quantities=('stock',), references=('geography',),
            expected_members=('legal_entities', 'individual_entrepreneurs'))
    return SourceProfile('per_table_stock_or_event_count_with_explicit_accumulation_limits',
        'Reviewed legal-entity workbook sheets with separate stock and event measures.', (
            'The first-day report anchor does not establish a public publication deadline.',
            'Sheet, region and federal-district membership is qualified for the selected layout and reporting date.',
            'Registration and deregistration events must retain intervals; current entity stock is as-of.',
            'Unreviewed historical layouts and revision ordering remain explicit unknown.',
        ), quantities=('stock', 'count'), references=('geography',))
