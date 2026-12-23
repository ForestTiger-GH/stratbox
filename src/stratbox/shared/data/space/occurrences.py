"""One grammar for publisher occurrence keys, separate from observation dates."""
from datetime import date, datetime, timezone
from hashlib import sha256
import re

from .layout import coordinate


def issue_key(value):
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if value is not None and not isinstance(value, str):
        raise ValueError('Expected an issue identifier or a date.')
    return value


def partition(route, issue):
    """Render the physical partition without losing the exact discovery key."""
    value = issue_key(issue) or ''
    kind = route.partition
    if len(value) > 512 or value.strip() != value or re.search(r'[\x00-\x1f\x7f]', value):
        raise ValueError('Invalid source issue.')
    if kind == 'rolling':
        return 'rolling'
    if not value:
        raise ValueError(f'An issue is required for {route.target}.')
    if kind == 'capture':
        instant = datetime.fromisoformat(value.replace('Z', '+00:00'))
        if instant.tzinfo is None:
            raise ValueError('Captures require an explicit UTC offset.')
        day = instant.astimezone(timezone.utc)
        fraction = f'-{day.microsecond:06d}' if day.microsecond else ''
        return day.strftime('%Y/c%Y%m%dt%H%M%S') + fraction + 'z'
    if kind in {'native', 'delivery'}:
        tag = sha256(value.encode()).hexdigest()[:32]
        return ('issues/i' if kind == 'native' else 'deliveries/d') + tag
    if kind == 'day':
        d = date.fromisoformat(value)
        if d.isoformat() != value or (route.target == 'fns.1yur' and d.day != 1):
            raise ValueError(f'Invalid daily issue for {route.target}.')
    elif kind == 'month':
        if date.fromisoformat(value + '-01').isoformat()[:-3] != value:
            raise ValueError('Invalid monthly issue.')
    elif kind == 'year':
        if not re.fullmatch('[0-9]{4}', value):
            raise ValueError('Invalid annual issue.')
        date.fromisoformat(value + '-01-01')
    elif kind == 'quarter':
        value = value.lower()
        if not re.fullmatch(r'[0-9]{4}-q[1-4]', value):
            raise ValueError('Invalid quarter.')
    else:
        raise ValueError(f'Unsupported partition {kind}.')
    return coordinate(value[:4] + '/' + value)


def selector(value):
    """Preserve native precision until the registered material route is available."""
    token = issue_key(value)
    if not token or len(token) > 512 or token.strip() != token or re.search(r'[\x00-\x1f\x7f]', token):
        raise ValueError('goals.invalid_issue')
    if re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', token):
        return date.fromisoformat(token).isoformat()
    return token


def after_cutoff(route, token, cutoff):
    """Only reject demonstrably future periods. A separate receipt must establish availability."""
    if cutoff is None:
        return False
    kind = route.partition
    if kind == 'capture':
        return datetime.fromisoformat(token.replace('Z', '+00:00')) > cutoff
    if kind in {'year', 'month', 'day'}:
        return token > cutoff.date().isoformat()[:len(token)]
    if kind == 'quarter':
        return token.lower() > f'{cutoff.year:04d}-q{(cutoff.month - 1) // 3 + 1}'
    return False
