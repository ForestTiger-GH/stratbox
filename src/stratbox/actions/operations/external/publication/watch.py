"""Run one publisher-day comparison."""
from stratbox.actions.operations.external.publication._observation import observation

DEFINITION = observation('operation.publication.watch', pages=False,
    summary='Observe the latest published day and commit one monotonic change.')
