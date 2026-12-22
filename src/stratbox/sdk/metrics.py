"""Read-only, snapshot-bound statistical discovery. No providers or issue lookup."""
from dataclasses import dataclass, replace
from datetime import date
from importlib import import_module

from stratbox.shared.errors import StratboxValueError


@dataclass(frozen=True)
class Metric:
    code: str
    series: str
    indicator: object
    member: object
    title: str
    scope: dict

    @property
    def id(self):
        return self.indicator.id

    @property
    def dimensions(self):
        return self.member.dimension_values


class Metrics:
    def __init__(self, snapshot):
        self.snapshot = snapshot

    def _services(self, domain=None):
        for owner in self.snapshot.domains.domains.values():
            if domain is None or domain == owner.id:
                for source in owner.series.values():
                    if source.statistical_service:
                        yield source.id, import_module(source.statistical_service)

    def list(self, domain=None, language='en'):
        return self.search('', language, domain=domain)

    def search(self, text, language=None, *, domain=None):
        if not isinstance(text, str) or language not in (None, 'ru', 'en'):
            raise StratboxValueError('statistics.invalid_selection')
        key = text.strip().casefold()
        projection = self.snapshot.statistics
        hits = []
        for series, service in self._services(domain):
            synonym = service.synonym(key)
            for code, binding in service.codes(series).items():
                member = projection.members[binding.key]
                concept = projection.indicators[member.indicator_id]
                terms = [concept.id, code]
                for lang in (language,) if language else ('en', 'ru'):
                    terms.extend((concept.titles[lang], concept.short_titles[lang],
                                  member.titles[lang], member.short_titles[lang], *concept.aliases.get(lang, ())))
                if code == synonym or any(key in term.casefold() for term in terms):
                    hits.append(Metric(code, series, concept, member, member.titles[language or 'en'],
                                       dict(target=series, members=(code,))))
        return tuple(hits)

    def resolve(self, id, dimensions=None, at=None, use='source', *, language=None):
        if not isinstance(id, str) or not id.strip():
            raise StratboxValueError('statistics.invalid_selection')
        key = id.strip().casefold()
        services = dict(self._services())
        hits = []
        for item in self.search(id, language):
            if dimensions is not None and dict(dimensions) != item.dimensions:
                continue
            terms = [item.id, item.code]
            for lang in (language,) if language else ('en', 'ru'):
                terms.extend((item.member.titles[lang], item.member.short_titles[lang],
                              item.indicator.titles[lang], item.indicator.short_titles[lang],
                              *item.indicator.aliases.get(lang, ())))
            if key in (s.casefold() for s in terms) or services[item.series].synonym(key) == item.code:
                hits.append(item)
        if len(hits) != 1:
            raise StratboxValueError('statistics.ambiguous_binding' if hits else 'statistics.unknown_indicator')
        item, = hits
        if use not in item.indicator.allowed_uses:
            raise StratboxValueError('statistics.invalid_selection')
        if at is None:
            return item
        issue = date.fromisoformat(at) if type(at) is str else at
        plan = services[item.series].plan_fields(item.series, issue, (item.code,))
        return replace(item, scope=dict(item.scope, issue=issue.isoformat(), use=use, **plan))

    def explain(self, members, aligned_date, *, use='source'):
        services = dict(self._services())
        plans = {}
        for member in members:
            item = member if isinstance(member, Metric) else self.resolve(member, use=use)
            if use not in item.indicator.allowed_uses:
                raise StratboxValueError('statistics.invalid_selection')
            plans.setdefault(item.series, []).append(item.code)
        result = []
        for series, codes in plans.items():
            service = services[series]
            issue = service.candidate(series, aligned_date)
            plan = service.plan_fields(series, issue, codes) if issue else dict(
                gaps=('calendar_unavailable',), fields=(), controls=(), parser_controls=(), checks=(), profiles=())
            result.append(dict(target=series, issue=issue.isoformat() if issue else None,
                               members=tuple(codes), **plan))
        return tuple(result)
