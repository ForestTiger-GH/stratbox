"""Registered series services. Planning is entirely local and independent of file access."""
from stratbox.domains.russia.fns.common.bindings import default_profile, plan_fields, profiles
from stratbox.domains.russia.fns.common.calendars import candidate
from stratbox.domains.russia.fns.common.indicators import MEMBERS, SYNONYMS
from stratbox.domains.russia.fns.methods.records import covers, native, project, read_wide
from stratbox.domains.russia.fns.methods.records.predicates import covers_regions, project_regions, validate_regions


def product(series):
    return series + '.regional'


def codes(series):
    return {key: member for key, member in MEMBERS.items() if member.indicator_id.startswith(series + '.')}


def synonym(text):
    return SYNONYMS.get(text.casefold())
