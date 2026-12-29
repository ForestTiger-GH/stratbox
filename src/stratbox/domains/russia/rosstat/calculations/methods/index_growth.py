"""Transform a native percent index while preserving its comparison base."""
from decimal import Decimal

from stratbox.shared.data.datasets.calculations import calculate_index
from stratbox.shared.errors import StratboxValueError


def percent_index_growth(inputs, settings, context):
    dataset = inputs['observations']
    for row in dataset.rows:
        context.checkpoint()
        if row.get('unit') != 'percent' or row.get('scale') != Decimal(1):
            raise StratboxValueError('rosstat.index_unit_invalid')
    return calculate_index(inputs, settings, context.parameters)
