"""Synthetic publisher and archive samples with independent, hand-checked counts."""
from collections import Counter
from functools import lru_cache, wraps
from io import BytesIO
from threading import Lock
from zipfile import ZipFile

from stratbox.domains.russia.fns.common.access import LEGAL_INDEX, SME_DATA, SME_INDEX
from tests.domains_target.fns.fixtures import FORM_EPOCHS, encoded, fixture, form_workbook
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP


SME = 'fns.sme'
LEGAL = 'fns.1yur'
SME_DAY = '2026-11-10'
LEGAL_DAY = '2026-11-01'
LEGAL_URL = 'https://www.nalog.gov.ru/files/docs/gosreg/release.zip'
SME_PAGE = b'<select id="statDate"><option value="10.11.2026">November</option></select>'
LEGAL_PAGE = (
    f'<li>регистрации юридических лиц 01.11.2026 <a href="{LEGAL_URL}">ZIP</a></li>'
).encode()

# These wide imports omit the source perimeter and control evidence.
WIDE_SME = (
    'region_code,region_name,total,ul_micro,ul_small,ul_medium,ip_micro,ip_small,ip_medium\n'
    '71,Тульская область,55964,13169,1598,163,40739,280,15\n'
).encode()
WIDE_LEGAL = (
    'region_code,region_name,le_not_ceased__all,le_bankruptcy_proceedings__all,'
    'le_ceased_bankruptcy_liquidation__all\n71,Тульская область,22134,243,2131\n'
).encode()


def sme_json():
    rows = fixture(count=1)
    rows[-1].update(ssrf='71', name='Тульская область', cnt_name='Тульская область',
                    cnt_total=55964, cnt_ul_total=14930, cnt_ip_total=41034,
                    cnt_ul_micro=13169, cnt_ul_mini=1598, cnt_ul_normal=163,
                    cnt_ip_micro=40739, cnt_ip_mini=280, cnt_ip_normal=15)
    rows[0].update(cnt_total=55964, cnt_ul_total=14930, cnt_ip_total=41034)
    return encoded(rows)


@lru_cache(maxsize=6)
def workbook(layout='C3'):
    """Build the two orientations together, including one unreviewed indicator."""
    if layout == 'unknown':
        return form_workbook((1, 77, 12), FORM_EPOCHS[-1][3])
    _, _, indicators, kinds = next(epoch for epoch in FORM_EPOCHS if epoch[1] == layout)
    return form_workbook(indicators, kinds, legacy=layout == 'A')


@lru_cache(maxsize=1)
def archive():
    output = BytesIO()
    with ZipFile(output, 'w') as package:
        package.writestr('release_I.xlsx', workbook())
        package.writestr('release_II.xlsx', b'Invalid unless the parser respects Part I selection')
        package.writestr('readme.txt', b'Companion')
    return output.getvalue()


class Counters:
    """Count actual boundary crossings, including failed attempts, across threads."""
    def __init__(self):
        self._lock = Lock()
        self.calls = Counter(dict.fromkeys(
            ('index', 'asset', 'decode', 'parse', 'rules', 'open', 'commit',
             'offer', 'receipt', 'cancellation'), 0))

    def increment(self, kind):
        with self._lock:
            self.calls[kind] += 1

    def wrap(self, kind, method):
        @wraps(method)
        def counted(*args, **kwargs):
            self.increment(kind)
            return method(*args, **kwargs)
        return counted

    def watch(self, monkeypatch, owner, name, kind):
        monkeypatch.setattr(owner, name, self.wrap(kind, getattr(owner, name)))

    def observe(self, monkeypatch):
        from stratbox.core.commands import decoding
        from stratbox.domains.russia.fns.methods.alignment import legal_entities, sme
        from stratbox.domains.russia.fns.methods.interpretation import legal_entities as form, sme as counters
        from stratbox.sdk import DataSpace
        from stratbox.sdk.space.session import ManagedRun

        for owner, method, kind in (
            (decoding, 'workbook_decode', 'decode'), (decoding, 'json_decode', 'decode'),
            (form, 'interpret', 'parse'), (counters, 'interpret_counters', 'parse'),
            (legal_entities, 'align', 'rules'), (sme, 'align_observations', 'rules'),
            (DataSpace, 'read', 'open'), (DataSpace, 'capture', 'commit'),
            (DataSpace, 'offer', 'offer'), (ManagedRun, 'check_cancelled', 'cancellation'),
        ):
            self.watch(monkeypatch, owner, method, kind)


class Publisher(ResourceHTTP):
    """Finite transport. Unknown URLs cannot fall through to a network client."""
    def __init__(self, counts, *, legal=False):
        resources = {SME_INDEX: (SME_PAGE, 'text/html'), SME_DATA: (sme_json(), 'application/json')}
        if legal:
            resources.update({LEGAL_INDEX: (LEGAL_PAGE, 'text/html'), LEGAL_URL: (archive(), 'application/zip')})
        super().__init__(resources)
        self.counts = counts

    def _value(self, request):
        self.counts.increment('index' if request.url in {SME_INDEX, LEGAL_INDEX} else 'asset')
        return super()._value(request)

    def _response(self, *args, **kwargs):
        response = super()._response(*args, **kwargs)
        self.counts.increment('receipt')
        return response
