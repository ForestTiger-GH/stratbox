"""Inspect selected contracts and typed causes in a complete offline SDK call."""
from stratbox.actions.model import CommandDefinition, MethodRef, ParameterContract, PortContract
from stratbox.sdk import StrategyBox, format_result
from stratbox.shared.errors import ContextField, ErrorCategory, ErrorDefinition, StratboxValueError


ERROR = ErrorDefinition(
    'example.scale.negative', ErrorCategory.VALIDATION, 'A nonnegative value is required',
    'Scaling requires a nonnegative input. Correct the supplied integer and prepare the request again.',
    'examples.scale', context_schema={'value': ContextField('int', required=True)},
)


def scale(inputs, settings, context):
    value = inputs['value']
    if value < 0:
        raise StratboxValueError(ERROR.ref, context={'value': value})
    return {'value': value * context.parameters['factor']}


DEFINITION = CommandDefinition(
    'command.example.scale',
    inputs={'value': PortContract('integer', int)},
    outputs={'value': PortContract('integer', int)},
    parameters={'factor': ParameterContract(int, default=2, minimum=1, maximum=100)},
    method=MethodRef('typed_overlay:scale'), direct_errors=(ERROR.ref,),
    summary='Scale an admitted nonnegative integer by a bounded factor.',
)


def main():
    with StrategyBox() as box:
        selected = box.overlay(DEFINITION, errors=(ERROR,))
        description = box.describe(DEFINITION.id, snapshot=selected)
        print('Selected action:', description['id'])
        print('Expected errors:', description['direct_errors']['entries'])
        for value in (3, -1):
            plan = box.prepare(DEFINITION.id, inputs={'value': value}, snapshot=selected)
            print('Plan status:', box.describe_plan(plan)['trust'])
            with box.run(plan) as result:
                print(format_result(result))
                if result.outcome == 'succeeded':
                    print('Accepted output:', result.output())
                else:
                    occurrence = next(item for item in result.diagnostics if item.code == ERROR.code)
                    detail = box.describe_diagnostic(result, occurrence.diagnostic_id)
                    print('Selected meaning:', detail['description'])
                    print('Admitted context:', detail['context'])
                    print('Retained occurrence:', result.diagnostic(occurrence.diagnostic_id).diagnostic_id)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
