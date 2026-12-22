"""Apply the registered FNS column rules to one source or its qualified history."""
from stratbox.domains.fns.methods.alignment import execute


def align(inputs, settings, context):
    return execute(inputs, settings, context, full=True)
