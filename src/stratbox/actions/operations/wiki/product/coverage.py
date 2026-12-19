"""Assess the retained members of a requested representation set."""

from stratbox.actions.commands.product.representation_coverage import DEFINITION as COVERAGE
from stratbox.actions.model import Call, InputRef, OutputRef
from stratbox.actions.operations._builders import op

DEFINITION = op('operation.product.representation_coverage', COVERAGE.inputs,
    (Call('observe', COVERAGE.id, {name: InputRef(name) for name in COVERAGE.inputs}),),
    {'coverage': OutputRef('observe', 'coverage')}, contracts=COVERAGE.outputs,
    summary='Observe the confirmed representations in a requested set.')
