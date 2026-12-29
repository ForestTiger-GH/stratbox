"""Conservative document grammars. A title alone never qualifies an amount."""
from datetime import datetime
from decimal import Decimal
import re

from stratbox.domains.russia.minfin.common.semantics import DocumentField
from stratbox.shared.errors import StratboxValueError


def _text(value):
    return " ".join(value.casefold().replace("ё", "е").split()).strip(" .:")


def _require(test):
    if not test:
        raise StratboxValueError('minfin.document.layout_unsupported')


def _date(value):
    for fmt in ('%d.%m.%Y', '%Y-%m-%d'):
        try:
            return datetime.strptime(value.strip(), fmt).date().isoformat()
        except ValueError:
            pass
    raise StratboxValueError('minfin.document.layout_unsupported')


_INSTITUTION = {'эмитент', 'наименование эмитента', 'наименование банка',
                'наименование кредитной организации', 'банк', 'заемщик'}
_INSTRUMENT = {'инструмент', 'выпуск', 'номер выпуска', 'номер договора',
               'регистрационный номер выпуска', 'вид инструмента'}
_DATE = {'дата', 'на дату', 'отчетная дата', 'дата отчета'}
_METRIC = {'volume': 'nwf.volume', 'preferred_shares': 'nwf.preferred_shares',
           'veb_deposits': 'nwf.veb_deposits'}
_HEADING = {'volume': ('объем',), 'preferred_shares': ('привилегированн', 'акци'),
            'veb_deposits': ('депозит',)}
_AMOUNT = re.compile(
    r'(?:объем(?: средств)?|остаток(?: средств)?|сумма|номинальная стоимость|стоимость)'
    r'(?: (?:фнб|фонда национального благосостояния|депозитов|привилегированных акций))?'
    r'[\s,(]+(млрд|млн|тыс)?\.?\s*(руб(?:лей)?|долл(?:аров)?\.? сша|евро|юан(?:ей|и)|usd|rub|eur|cny)\.?\)?')
_UNITS = {'руб': 'RUB', 'рублей': 'RUB', 'евро': 'EUR', 'юаней': 'CNY', 'юани': 'CNY'}
_SCALE = {None: 1, 'тыс': 1000, 'млн': 1000000, 'млрд': 1000000000}


def _quantity(label, scope):
    if scope == 'volume' and label in {'% к ввп', '% ввп', 'в процентах к ввп'}:
        return 'nwf.percent_gdp', 'percent', Decimal(1)
    match = _AMOUNT.fullmatch(label)
    if not match:
        return None
    scale, currency = match.groups()
    unit = 'USD' if currency.startswith('долл') else _UNITS.get(currency, currency.upper())
    kind = ('nominal' if label.startswith('номинальная') else
            'valuation' if label.startswith('стоимость') else 'amount')
    metric = _METRIC[scope] + '.' + kind + '.' + unit.lower()
    return metric, unit, Decimal(_SCALE[scale])


def anchored_fields(tables, settings):
    """Match one exact grid with a dated heading or explicit report-date column."""
    scope = settings.scope
    _require(scope in _METRIC)
    blocks = tables.tables
    # Keep the search on headings. Do not select a date from a body note.
    headings = [b.text for b in blocks if b.kind == 'paragraph' and b.text.strip()][:8]
    anchors = [value for value in headings if 'фнб' in _text(value)
               or 'фонд' in _text(value) and 'национального благосостояния' in _text(value)]
    title = _text(" ".join(anchors))
    _require(anchors and all(key in title for key in _HEADING[scope]))
    if scope == 'veb_deposits':
        _require('вэб' in title or 'внешэкономбанк' in title)
        digest = tables.metadata.get('converted_from')
        _require(digest and any(getattr(item, 'sha256', None) == digest
                                for item in getattr(tables.material, 'lineage', ())))
    if scope == 'volume':
        _require('привилегированн' not in title and 'депозит' not in title)
    dates = {_date(value) for value in re.findall(
        r'\bна\s+(\d{2}\.\d{2}\.\d{4}|\d{4}-\d{2}-\d{2})(?!\d)', title)}
    _require(len(dates) <= 1)
    fixed = next(iter(dates), None)
    matched = []
    for i, block in enumerate(blocks):
        if block.kind != 'table' or len(block.rows) < 2:
            continue
        header = tuple(map(_text, block.rows[0]))
        amounts = {col: value for col, label in enumerate(header)
                   if (value := _quantity(label, scope)) is not None}
        if not amounts:
            continue
        _require(len(set(header)) == len(header) and all(header))
        def axis(allowed):
            positions = [j for j, label in enumerate(header) if label in allowed]
            _require(len(positions) <= 1)
            return positions[0] if positions else None
        entity, instrument, period = axis(_INSTITUTION), axis(_INSTRUMENT), axis(_DATE)
        _require(fixed or period is not None)
        if scope == 'volume':
            _require(entity is None and instrument is None)
        else:
            _require(entity is not None and instrument is not None)
        permitted = {x for x in (entity, instrument, period) if x is not None} | set(amounts)
        _require(len(permitted) == len(header))
        fields = []
        for j, row in enumerate(block.rows[1:], 1):
            _require(len(row) == len(header))
            if not any(map(_text, row)):
                continue
            as_of = _date(row[period]) if period is not None else fixed
            _require(not fixed or as_of == fixed)
            label_at = entity if entity is not None else (period if period is not None else 0)
            subject = 'RU'
            if entity is not None:
                if _text(row[entity]) in {'итого', 'всего'}:
                    continue
                names = tuple(" ".join(row[k].split()) for k in (entity, instrument))
                _require(all(names) and not any(' / ' in value for value in names))
                subject = " / ".join(names)
            for column, (metric, unit, scale) in amounts.items():
                fields.append(DocumentField(i, j, column, metric, unit, scale, as_of,
                                            row[label_at], label_at, subject))
        if fields:
            matched.append(tuple(fields))
    _require(len(matched) == 1)
    return matched[0], tuple(anchors)
