"""One vocabulary for January stocks and reported annual means."""
from datetime import date

from stratbox.domains.russia.rosstat.common.population.editions import ASSETS, BULLETIN, CHANNELS, LAYOUTS
from stratbox.domains.russia.rosstat.common.population.records import COMPONENTS, SCHEMAS
from stratbox.shared.data.harmonisation.specs import FieldBinding, IndicatorSpec, MemberSpec


_LABELS = {
    "total": ("Постоянное население", "Permanent population"),
    "urban": ("Городское население", "Urban population"),
    "rural": ("Сельское население", "Rural population"),
}


def _indicator(field, mean):
    ru, en = _LABELS[field]
    metric = ("population_mean." if mean else "population.") + field
    titles = dict(ru="Среднегодовая численность — " + ru if mean else ru,
                  en="Annual mean — " + en if mean else en)
    return IndicatorSpec(metric, "rosstat", metric + ".persons", titles["en"],
        "permanent_residents", "mean" if mean else "stock",
        "calendar_year" if mean else "january_first", "annual", "person", 1,
        "disjoint_territories_only", titles, titles, dict(ru="человек", en="persons"),
        allowed_dimensions=("channel",), required_dimensions=("channel",),
        allowed_uses=("source", "regional", "model"))


INDICATORS = tuple(_indicator(field, mean) for mean in (False, True) for field in COMPONENTS)


def codes(target):
    return {f"{channel}.{indicator.id}": MemberSpec(indicator.id, {"channel": channel},
            indicator.titles, indicator.short_titles)
            for channel in (CHANNELS[target],) for indicator in INDICATORS
            if target == BULLETIN or indicator.id.startswith("population.")}


MEMBERS = tuple(item for target in CHANNELS for item in codes(target).values())


def _bindings():
    for (target, issue), layout in LAYOUTS.items():
        for role, schema in SCHEMAS.items():
            mean = role == "averages"
            if mean and not layout.annual:
                continue
            day = date(int(issue), 1, 1)
            for field in COMPONENTS:
                metric = ("population_mean." if mean else "population.") + field
                yield FieldBinding(target, ASSETS[target], schema, CHANNELS[target] + "-" + issue,
                    field, "person", 1, metric, metric + ".persons", (day, day),
                    qualifiers={"table_id": role}, dimension_values={"channel": CHANNELS[target]},
                    calendar_rule="previous_year_mean" if mean else "january_first",
                    territory_rule="published_perimeter" if role in {"regions", "averages"} else "local_path")


BINDINGS = tuple(_bindings())


def synonym(text):
    return None


def candidate(target, aligned_date):
    if type(aligned_date) in (str, int) and (target, str(aligned_date)) in LAYOUTS:
        return date(int(aligned_date), 1, 1)
    if type(aligned_date) is str:
        try:
            aligned_date = date.fromisoformat(aligned_date)
        except ValueError:
            return None
    if (type(aligned_date) is date and (aligned_date.month, aligned_date.day) == (1, 1)
            and (target, str(aligned_date.year)) in LAYOUTS):
        return aligned_date
    return None


def plan_fields(target, issue, members):
    known = codes(target)
    day = candidate(target, issue)
    fields, profiles, gaps = [], [], []
    for code in members:
        if code not in known or day is None:
            gaps.append(code)
            continue
        mean = known[code].indicator_id.startswith("population_mean.")
        if mean and not LAYOUTS[target, str(day.year)].annual:
            gaps.append(code)
            continue
        profiles.append(SCHEMAS["averages" if mean else "regions"])
        fields.append(known[code].indicator_id.rsplit(".", 1)[-1])
    return dict(fields=tuple(dict.fromkeys(fields)), controls=COMPONENTS, parser_controls=("regional_coverage",),
                checks=("person_count", "component_balance"), gaps=tuple(gaps),
                profiles=tuple(dict.fromkeys(profiles)))
