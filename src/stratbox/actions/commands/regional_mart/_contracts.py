"""Shared ports for authored regional mart commands."""

from collections.abc import Mapping

from stratbox.actions.commands._contracts import P
from stratbox.actions.model import SourceBindingPolicy
from stratbox.shared.data.products import EncodedProduct
from stratbox.shared.errors import ErrorRef

RUNTIME = 'stratbox.actions.products.regional_mart.pilot.runtime:'
NO_TARGET = SourceBindingPolicy(bind_target=False)
INPUT_ERROR = ErrorRef('regional_mart.input_invalid')
WORKBOOK_ERROR = ErrorRef('regional_mart.workbook_invalid')
SNAPSHOT = P('regional_input_snapshot', Mapping)
PRODUCT = P('representation', EncodedProduct)
