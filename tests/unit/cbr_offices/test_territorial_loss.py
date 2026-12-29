"""A recognized count column can contain one unreadable cell."""
from datetime import date
from decimal import Decimal

from stratbox.domains.russia.cbr.methods.tables.service_network.territorial_offices.observations import (
    territorial_observations,
)
from stratbox.domains.russia.cbr.methods.tables.service_network.territorial_offices.representation import serialize


def test_office_loss_mask():
    data = serialize([('source_row', 'section_label', 'Регион', 'Филиалы'),
                      ('5', 'Centre', 'A', '4**'), ('6', 'Centre', 'B', '3')])
    observations, excluded = territorial_observations(data, date(2024, 1, 1))
    first, second = observations
    assert excluded == ()
    assert first.value_status == 'unparsed' and first.raw_token == '4**' and first.value is None
    assert second.value_status == 'reported' and second.value == Decimal(3)
    assert territorial_observations(data, date(2024, 1, 1),
                                    unresolved=('Филиалы',))[0] is None
