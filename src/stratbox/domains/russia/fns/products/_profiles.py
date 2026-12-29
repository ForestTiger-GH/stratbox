"""Input requirements for a single monthly register. No inferred alignment."""

def regional_settings(series, **options):
    return {
        'format': 'csv', 'product_id': series + '.regional', 'default_for': series,
        'view_profile': 'native',
        'view_profiles': {
            'native': (),
            'standardised': ('role', 'dimensions', 'indicator'),
            'aligned': ('role', 'dimensions', 'indicator', 'territory', 'quantity',
                        'aligned_date', 'names', 'comparable'),
        },
        **options,
    }
