"""Prepare a shared representation-independent product view."""

from stratbox.actions.commands.view.prepare import DEFINITION as PREPARE
from stratbox.actions.model import Call, InputRef, OutputRef
from stratbox.actions.operations._builders import op

DEFINITION = op('operation.product.prepare', PREPARE.inputs,
    (Call('prepare', PREPARE.id, {'dataset': InputRef('dataset')}),),
    {'view': OutputRef('prepare', 'view')}, contracts=PREPARE.outputs,
    summary='Prepare one accepted product view for downstream representations.')
