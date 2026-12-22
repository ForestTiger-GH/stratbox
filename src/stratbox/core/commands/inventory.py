"""Read-only assessment over an authorised catalog cut."""
from stratbox.shared.data.space.inventory import inspect_page
from stratbox.shared.errors import StratboxValueError


def inspect(inputs, settings, context):
    try:
        return inspect_page(inputs['candidates'], inputs['query'])
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        raise StratboxValueError('qualification.authority_required') from error
