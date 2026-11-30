"""Pure resolution of the single domain specialization for an action target."""
from stratbox.actions.model.domains import SeriesSpec


def target_id(target):
    return target if isinstance(target, str) else getattr(target, 'id', None)


def target_record(domains, target):
    if target is None:
        return None
    kind = {'SeriesTarget': 'series', 'CalculationTarget': 'calculation',
            'ProductTarget': 'product', 'FeedTarget': 'feed'}.get(type(target).__name__)
    return domains.get(target_id(target), kind=kind)


def resolve_specialization(definition, record):
    """A series binding takes precedence over its publication's generic binding."""
    if record is None:
        return None, None
    specification = getattr(record, 'commands', {}).get(definition.id)
    if specification is not None:
        return specification, record
    if isinstance(record, SeriesSpec):
        owner = record.publication
        return getattr(owner, 'commands', {}).get(definition.id), owner
    return None, record
