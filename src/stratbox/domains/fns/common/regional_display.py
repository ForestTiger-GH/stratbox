"""Regional indicator names, measurement units and public report destinations."""
from __future__ import annotations

from stratbox.domains.fns.common.access import LEGAL_INDEX, SME_INDEX
from stratbox.domains.fns.methods.products.requirements import LEGAL, LEGAL_METRICS, REGISTER_METRICS, SME
from stratbox.shared.data.indicator import Sheet

COUNT = 'ед.'


def legal():
    for metric, (name, label) in zip(LEGAL_METRICS, (
        ('НеПрекратили', 'Юридические лица, не прекратившие деятельность'),
        ('ВБанкротстве', 'Юридические лица в процедурах банкротства'),
        ('ЛиквБанкротство', 'Юридические лица, ликвидированные в порядке банкротства'),
    ), strict=True):
        yield Sheet(metric, 'ЮЛ_'+name, label, COUNT, 'ФНС России', (LEGAL,), report=LEGAL_INDEX)


def register(role):
    source = 'ФНС России'
    for metric, name in zip(REGISTER_METRICS[:3], ('Всего', 'ЮЛ', 'ИП'), strict=True):
        yield Sheet(metric, 'МСП_'+name, 'Число субъектов МСП · '+name, COUNT, source, (SME,), report=SME_INDEX)
    for metrics, segment in ((REGISTER_METRICS[9:], ''), (REGISTER_METRICS[3:6], 'ЮЛ_'),
                             (REGISTER_METRICS[6:9], 'ИП_')):
        for metric, name in zip(metrics, ('Микро', 'Малые', 'Средние'), strict=True):
            yield Sheet(metric, 'МСП_'+segment+name,
                        'Число субъектов МСП · '+segment.replace('_', ' · ')+name+' предприятий', COUNT, source, (SME,), report=SME_INDEX)
