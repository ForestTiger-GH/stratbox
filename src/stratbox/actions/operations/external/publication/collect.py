"""Persist one bounded page of release candidates."""
from stratbox.actions.operations.external.publication._observation import observation

DEFINITION = observation('operation.publication.collect', pages=True,
    summary='Check one news page and register qualified candidates before advancing.')
