"""Build and retain only workbook members produced by the verification gate."""

from stratbox.actions.commands.artifact.commit import DEFINITION as COMMIT
from stratbox.actions.commands.product.bind import DEFINITION as BIND
from stratbox.actions.commands.regional_mart.definitions import ADMIT, ASSEMBLE, RENDER, VERIFY
from stratbox.actions.model import Call, InputRef, OutputRef
from stratbox.actions.operations._builders import op
from stratbox.actions.products.regional_mart.profile import MEMBERS, ROLES


def _single(command):
    return op(command.id.replace('command.', 'operation.', 1), command.inputs,
              (Call('execute', command.id, {key: InputRef(key) for key in command.inputs}),),
              {key: OutputRef('execute', key) for key in command.outputs}, contracts=command.outputs,
              summary=command.summary)


ADMIT_INPUTS = _single(ADMIT)
ASSEMBLE_MATRIX = _single(ASSEMBLE)

_steps = [Call(f'render_{role}', RENDER.id, {'dataset': InputRef('dataset'), 'role': role}) for role in ROLES]
_steps.append(Call('verify', VERIFY.id, {'dataset': InputRef('dataset'),
    'allow_partial': InputRef('allow_partial'),
    **{role: OutputRef(f'render_{role}', 'product') for role in ROLES}}))
for _role in MEMBERS:
    _steps.append(Call(f'retain_{_role}', COMMIT.id,
        {'material': OutputRef('verify', _role), 'destination': f'regional-mart/{_role}'}))
for _role in MEMBERS:
    _steps.append(Call(f'bind_{_role}', BIND.id, {
        'content': InputRef('dataset'), 'representation': OutputRef('verify', _role),
        'reference': OutputRef(f'retain_{_role}', 'reference'),
        'key': InputRef(f'{_role}_key'), 'profile': InputRef(f'{_role}_profile'),
    }))

RETAIN_BUNDLE = op('operation.regional_mart.retain_bundle', {
    'dataset': ASSEMBLE.outputs['dataset'], 'allow_partial': VERIFY.inputs['allow_partial'],
    **{f'{role}_key': BIND.inputs['key'] for role in MEMBERS},
    **{f'{role}_profile': BIND.inputs['profile'] for role in MEMBERS},
}, _steps, {
    **{role: OutputRef(f'retain_{role}', 'reference') for role in MEMBERS},
    **{f'{role}_member': OutputRef(f'bind_{role}', 'member') for role in MEMBERS},
}, contracts={
    **{role: COMMIT.outputs['reference'] for role in MEMBERS},
    **{f'{role}_member': BIND.outputs['member'] for role in MEMBERS},
}, summary='Seal an exactly verified regional workbook bundle in retained storage.')
