"""Regional indicator names, measurement units and public report destinations."""
from __future__ import annotations

from stratbox.domains.russia.fns.common.access import LEGAL_INDEX, SME_INDEX
from stratbox.domains.russia.fns.common.indicators import MEMBERS, Y1, Y2, Y3
from stratbox.domains.russia.fns.methods.products.requirements import LEGAL, LEGAL_METRICS, REGISTER_METRICS, SME
from stratbox.shared.data.indicator import Sheet

COUNT = 'ед.'


def legal():
    names = ('НеПрекратили', 'ВБанкротстве', 'ЛиквБанкротство')
    for metric, name, concept in zip(LEGAL_METRICS, names, (Y1, Y2, Y3), strict=True):
        yield Sheet(metric, 'ЮЛ_'+name, concept.titles['ru'], COUNT, 'ФНС России', (LEGAL,), report=LEGAL_INDEX, native_unit='count')


def register(role):
    names = ('Всего', 'ЮЛ', 'ИП', 'ЮЛ_Микро', 'ЮЛ_Малые', 'ЮЛ_Средние',
             'ИП_Микро', 'ИП_Малые', 'ИП_Средние', 'Микро', 'Малые', 'Средние')
    for ordinal in (1, 2, 3, 10, 11, 12, 4, 5, 6, 7, 8, 9):
        member = MEMBERS[f'M{ordinal:02}']
        yield Sheet(REGISTER_METRICS[ordinal-1], 'МСП_'+names[ordinal-1], member.titles['ru'],
                    COUNT, 'ФНС России', (SME,), report=SME_INDEX, native_unit='count')
