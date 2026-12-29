"""Owned definitions, distinct from publisher labels and product presentation."""
from datetime import date

from stratbox.shared.data.harmonisation.specs import (
    ExtractionSpec, FieldBinding, IndicatorSpec, MemberSpec, RuleSpec,
)
from .workbooks import BOOKS


_TERMS = (
    ('cbr.credit.portfolio', 'Кредитный портфель', 'Loan portfolio',
     'Outstanding debt including the overdue portion. Point in time, rights treatment explicit'),
    ('cbr.credit.overdue_portfolio', 'Просроченный кредитный портфель', 'Overdue loan portfolio',
     'Overdue component. Exclude the interpretation “entire exposure of borrowers in arrears” [E2]'),
    ('cbr.credit.issuance', 'Объём выданных кредитов', 'Loans issued',
     'Monetary flow with explicit start, end and accumulation rule'),
    ('cbr.credit.overdue_share', 'Доля просроченной задолженности', 'Share of overdue debt',
     'Derived I02 / I01 at identical scope, positive denominator. Store a ratio and define display rounding'),
    ('cbr.credit.issued_count', 'Количество выданных кредитов', 'Loans issued, number',
     'Period count. No balance or currency conversion'),
    ('cbr.credit.borrowers_outstanding', 'Заёмщики с задолженностью', 'Borrowers with debt',
     'Stock count of borrowers. Never add nested populations'),
    ('cbr.credit.borrowers_issued', 'Заёмщики, получившие кредит', 'Borrowers receiving credit',
     'Period borrower count. Distinct from loan or tranche count [E2]'),
    ('cbr.credit.acquired_claims', 'Приобретённые права требования', 'Acquired loan claims',
     'Rights-only stock with published valuation and transfer basis'),
    ('cbr.credit.portfolio_including_rights', 'Кредитный портфель с приобретёнными правами требования', 'Loan portfolio including acquired claims',
     'Preserve the inclusive published series. Validate potential identities only after reconciling definitions'),
    ('cbr.credit.weighted_rate', 'Средневзвешенная ставка по кредитам', 'Weighted lending rate',
     'Percentage level with a stated weight rule. Preserve percentage points and Excel formatting evidence'),
    ('cbr.credit.weighted_term', 'Средневзвешенный срок кредитования', 'Weighted loan term',
     'Duration in the published time unit. Require an explicit weighting method'),
    ('cbr.funding.client_funds', 'Средства клиентов', 'Client funds',
     'Non-bank client balances. Include residency and escrow scope, exclude subordinated funding under the applicable definition [E2]'),
    ('cbr.funding.organization_accounts', 'Средства на счетах организаций', 'Organization account balances',
     'F02, distinct from deposits'),
    ('cbr.funding.corporate_deposits', 'Депозиты юридических лиц', 'Corporate deposits',
     'F03 excludes IE and includes the defined deposit certificate perimeter'),
    ('cbr.funding.entrepreneur_funds', 'Средства индивидуальных предпринимателей', 'Individual entrepreneur funds',
     'F04 includes accounts and deposits'),
    ('cbr.funding.household_funds', 'Вклады и другие средства физических лиц', 'Household deposits and other funds',
     'F05 and F06, required escrow inclusion axis. Both extend beyond pure deposits [E2]'),
    ('cbr.funding.household_escrow', 'Средства физических лиц на счетах эскроу', 'Household escrow balances',
     'F07, real-estate settlement perimeter. Distinguish the housing-project survey'),
    ('cbr.funding.budget_balances', 'Средства бюджетов', 'Budget balances',
     'Budget level and credit institution account scope required for each balance'),
)
_UNITS = {'RUB': ('млрд руб.', 'RUB billion'), 'count': ('ед.', 'units'),
          'percent': ('%', '%'), 'month': ('мес.', 'months'), 'ratio': ('доля', 'ratio')}
_AXES = ('series', 'table', 'denomination', 'population', 'escrow', 'rights',
         'activity', 'territory', 'component', 'construction', 'interval',
         'rate_type', 'benchmark', 'budget_level', 'account_scope')


def _definition(index, entry):
    id, ru, en, meaning = entry
    titles = dict(ru=ru, en=en)
    unit = {4: 'ratio', 5: 'count', 6: 'count', 7: 'count', 10: 'percent', 11: 'month'}.get(index, 'RUB')
    period = 'interval' if index in (3, 5, 7, 10, 11) else 'snapshot'
    kind = {4: 'ratio', 10: 'rate', 11: 'duration'}.get(index, 'flow' if period == 'interval' else 'stock')
    return IndicatorSpec(id, 'cbr', id + '.v1', meaning, 'published_perimeter', kind, period,
        'monthly', unit, 1_000_000_000 if unit == 'RUB' else 1,
        'non_additive' if index in (4, 6, 7, 10, 11) else 'disjoint_same_basis', titles, titles,
        dict(zip(('ru', 'en'), _UNITS[unit])), allowed_dimensions=_AXES,
        required_dimensions=('series', 'table', 'population', 'denomination'),
        allowed_uses=('source', 'regional', 'model_candidate'))


CONCEPTS = {i: _definition(i, item) for i, item in enumerate(_TERMS, 1)}
_MEASURES = {'debt': 1, 'overdue': 2, 'issued': 3, 'issued_count': 5, 'acquired': 8, 'including_rights': 9}
_BALANCE = dict(F01=12, F02=13, F03=14, F04=15, F05=16, F06=16, F07=17)


def measure(table):
    return table.removeprefix('district.').split('.')[0]


def dimensions(book, table):
    code = book.code
    population = ('sme_ie' if code in ('C05', 'C06', 'C15') else
                  'sme' if code in ('C03', 'C04', 'C13', 'C14', 'C16', 'C18', 'C19') else
                  'corporate' if code.startswith('C') else
                  'households' if code in ('H01', 'H02') else
                  'mortgage_scpa' if code in ('H04', 'H06', 'H08', 'H10') else
                  'mortgage' if code.startswith('H') else book.stem)
    return dict(series=book.series, table=table, population=population,
                denomination=table.split('.')[-1] if '.' in table else 'published',
                escrow={'F05': 'included', 'F06': 'excluded', 'F07': 'only'}.get(code, 'published'),
                construction='individual' if code == 'H11' else 'published',
                rights='included' if code == 'C20' else
                       {'acquired': 'only', 'including_rights': 'included'}.get(measure(table), 'published'))


def candidates(book, table):
    if book.code == 'F08':
        return (12, 13, 14, 15, 16, 17)
    if book.code == 'C19':
        return (5, 6, 7)
    if book.code == 'C20':
        return (9,)
    if book.code == 'F09':
        return (18,)
    if book.pattern == 'M3':
        return (1, 2, 3, 5, 10, 11)
    return (_BALANCE[book.code] if measure(table) == 'balance' else _MEASURES[measure(table)],)


def field_maps():
    for book in BOOKS.values():
        for table in book.roles:
            options = candidates(book, table)
            for index in options:
                definition = CONCEPTS[index]
                labels = {lang: f'{label} · {book.stem} · {table}' for lang, label in definition.titles.items()}
                dims = dimensions(book, table)
                member = MemberSpec(definition.id, dims, labels, definition.short_titles)
                qualifiers = {'table_id': table}
                extra = {'C20': ('rate_type', 'benchmark'), 'F09': ('budget_level', 'account_scope')}.get(book.code, ())
                if len(options) > 1 or extra:
                    qualifiers['block'] = definition.id
                binding = FieldBinding(book.series, 'main', 'cbr.sheet.v1', book.layout, measure(table),
                    definition.unit, 1_000_000 if definition.unit == 'RUB' else 1,
                    definition.id, definition.definition_id, qualifiers=qualifiers, dimension_values=dims,
                    effective_span=(date(2019, 7, 1) if book.code == 'F06' else None, None),
                    dynamic_dimensions=('territory', 'activity', 'component', 'interval', *extra),
                    calendar_rule='cbr.monthly', territory_rule='cbr.published',
                    quantity_rule='exact_scale' if definition.unit == 'RUB' else 'native')
                yield (book.series, table, index), (member, binding)


FIELDS = dict(field_maps())
GRAPH = {'role': (), 'dimensions': ('role',), 'indicator': ('role', 'dimensions'),
         'territory': (), 'quantity': ('indicator',), 'aligned_date': (),
         'names': ('indicator', 'dimensions'),
         'comparable': ('role', 'dimensions', 'indicator', 'territory', 'quantity', 'aligned_date', 'names')}
RULES = {series: {key: RuleSpec(series + '.' + key, key, 'cbr.' + key + ('.v2' if BOOKS[series].code in ('C17', 'C18', 'C19', 'C20', 'F09') else '.v1'), series,
         prerequisites=parents, output_kind='aligned' if key == 'comparable' else 'enriched',
         conflict_policy='unresolved') for key, parents in GRAPH.items()} for series in BOOKS}


def extraction(book):
    return tuple(ExtractionSpec(table, {'value': measure(table)}, sheets=(table,),
        layout_guards=(book.layout, book.pattern), controls=('workbook',) if book.layout == 'X' else ())
        for table in book.roles)
