"""Delivered report identities qualify preservation independently of analytics."""
from stratbox.domains.lifecycle import SourceProfile


def source_profile(record):
    return SourceProfile('content_declared_period_separate_from_delivery_and_filename',
        'Delivered file identity, recognition, preservation and explicit caller-reviewed numerical layouts.', (
            'Fourteen recognized file families do not imply reviewed publisher business cell maps.',
            'Filename periods and weekly or quarterly labels are conditional identity evidence only.',
            'Missing local files do not establish absent delivery under failed or incomplete access.',
            'Multiple same-family issues need qualified revision evidence or explicit ambiguity.',
            'Raw preservation survives unrecognized layouts; no automatic deletion follows interpretation failure.',
            'No public polling calendar or publication due window is claimed.',
        ), status='observed_only')
