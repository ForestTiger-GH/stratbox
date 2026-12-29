"""Apply the registered FNS column rules to one source or its qualified history."""
from stratbox.domains.russia.fns.methods.alignment import execute


def align_observations(inputs, settings, context):
    return execute(inputs, settings, context, full=True)
