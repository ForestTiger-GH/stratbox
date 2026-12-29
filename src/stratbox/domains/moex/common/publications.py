"""The publisher ID, reporting month and news publication day have separate meanings."""
import re

FEED = 'moex.trading_results'
ORIGIN = 'https://www.moex.com'
INDEX_URL = ORIGIN + '/ru/news/'
PAGE_PATTERN = r'\?page=[1-9][0-9]{0,5}'
ARTICLE_PATTERN = r'/n[1-9][0-9]{0,11}'
MAX_BYTES = 2 * 1024**2
MONTHS = ('январе', 'феврале', 'марте', 'апреле', 'мае', 'июне',
          'июле', 'августе', 'сентябре', 'октябре', 'ноябре', 'декабре')
MONTH_NAMES = ('январь', 'февраль', 'март', 'апрель', 'май', 'июнь',
               'июль', 'август', 'сентябрь', 'октябрь', 'ноябрь', 'декабрь')
_MONTHLY = re.compile(r'московская биржа подвела итоги торгов в (' + '|'.join(MONTHS)
                      + r') (20[0-9]{2}) года\.?')


def match_key(text):
    return ' '.join(text.split()).casefold().replace('ё', 'е')


def reporting_period(title):
    """Only the verified monthly, exchange-wide headline admits an article request."""
    matched = _MONTHLY.fullmatch(match_key(title))
    if matched:
        return f'{matched[2]}-{MONTHS.index(matched[1]) + 1:02d}'
    return None


def news_id(href):
    """Accept only native news identifiers plus optional publisher category context."""
    match = re.fullmatch(r'(?:https://www\.moex\.com)?/(n[1-9][0-9]{0,11})(?:\?nt=[0-9]{1,6})?', href)
    return match[1] if match else None
