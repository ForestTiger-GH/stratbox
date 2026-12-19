"""Representation selection shared by preflight and the monthly renderer."""


def requested_formats(formats, include_csv):
    if formats is None:
        return ('xlsx', 'csv') if include_csv else ('xlsx',)
    if (not isinstance(formats, (tuple, list)) or not formats or set(formats) - {'xlsx', 'csv'}
            or len(set(formats)) != len(formats) or include_csv and 'csv' not in formats):
        raise ValueError('Select each KEP2 format at most once.')
    return tuple(formats)
