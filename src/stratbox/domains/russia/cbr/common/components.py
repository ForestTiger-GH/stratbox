"""Reviewed account and loan breakdowns in the Bank of Russia tables.

Source captions are data. The normalized keys below never replace the raw labels.
The budget groups follow the Bank of Russia Statistical Bulletin (11/2023,
budget balances). The corporate rate split follows the SORS 0409303 methodology.
"""
import re


_BUDGET = {
    'средства федерального бюджета': 'federal',
    'федеральный бюджет': 'federal',
    'средства бюджетов субъектов российской федерации и местных бюджетов': 'regional_and_local',
    'средства бюджетов субъектов рф и местных бюджетов': 'regional_and_local',
    'средства бюджетов субъектов российской федерации': 'regional',
    'средства местных бюджетов': 'local',
    'прочие бюджетные средства': 'other_budget',
    'средства внебюджетных фондов': 'extrabudgetary_funds',
}
_RATE_GROUPS = {
    'с фиксированной процентной ставкой': 'fixed',
    'с фиксированной ставкой': 'fixed',
    'фиксированная процентная ставка': 'fixed',
    'с плавающей процентной ставкой': 'floating',
    'плавающая процентная ставка': 'floating',
    'с переменной процентной ставкой': 'variable',
    'переменная процентная ставка': 'variable',
    'с плавающей или переменной процентной ставкой': 'floating_or_variable',
    'с плавающей (переменной) процентной ставкой': 'floating_or_variable',
}
_BENCHMARKS = {
    'ключевая ставка банка россии': 'key_rate',
    'ключевая ставка': 'key_rate',
    'ruonia': 'ruonia',
    'ставка ruonia': 'ruonia',
    'mosprime rate': 'mosprime',
}


def _key(value):
    text = ' '.join(value.casefold().replace('ё', 'е').split())
    text = re.sub(r'(?:,\s*млн\.?\s*руб\.?|\s*\*+)$', '', text).strip(' :')
    return text.removeprefix('в том числе: ').removeprefix('в том числе ')


def reviewed_axes(code, label, row):
    """Return axes only for eligible balance rows with a supported parent scope."""
    if (row.get('unit') != 'RUB' or row.get('scale') != 1_000_000 or not row.get('period')
            or isinstance(row['period'], tuple) or row.get('measure_kind') in ('flow', 'ratio', 'count')):
        return None
    header = _key(row.get('annotations', {}).get('source_measurement_header', ''))
    parts = tuple(_key(part) for part in label.split(' / '))
    if not parts or any(token in header for token in ('доля в', 'изменение за', 'темп прироста')):
        return None
    if code == 'F09':
        if not ('бюджет' in header and 'счет' in header and 'кредитн' in header):
            return None
        if any(part not in ('всего', 'итого', 'бюджетные средства', 'бюджетные средства - всего',
                            'остатки бюджетных средств') for part in parts[:-1]):
            return None
        component = _BUDGET.get(parts[-1])
        if component:
            return dict(budget_level=component, account_scope='credit_institution_accounts')
    if code == 'C20':
        if (not all(token in header for token in ('задолжен', 'приобретенн', 'прав', 'кредит',
                                                 'юридическ', 'индивидуальн', 'ставк'))
                or any(token in header for token in ('без учета приобрет', 'малого и среднего', 'мсп'))):
            return None
        path = tuple(p for p in parts if p not in ('всего', 'итого', 'в том числе'))
        if not path or len(path) > 2:
            return None
        category = _RATE_GROUPS.get(path[0].removeprefix('кредиты '))
        if not category:
            return None
        if len(path) == 1:
            return dict(rate_type=category, benchmark='not_applicable' if category == 'fixed' else 'all')
        benchmark = _BENCHMARKS.get(path[1])
        if category != 'fixed' and benchmark:
            return dict(rate_type=category, benchmark=benchmark)
    return None
