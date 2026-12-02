"""Deterministic finite graph construction with explicitly bound stage inputs."""
from collections.abc import Mapping
from dataclasses import replace
from stratbox.actions.model import Call, CollectCall, GraphBody, OutputRef
from stratbox.shared.data.processing import ProcessingAssessment
from stratbox.shared.errors import StratboxValueError


def apply(definition, values, parameters, record, catalog=None):
    assessment, requests = values.get('assessment'), values.get('requests')
    if (not isinstance(assessment, ProcessingAssessment) or not isinstance(requests, tuple)
            or len(assessment.decisions) > 100 or len(requests) != len(assessment.decisions)):
        raise StratboxValueError('processing.requirement_invalid')
    steps, outputs, required = [], [], []
    for ordinal, (decision, request) in enumerate(zip(assessment.decisions, requests)):
        if decision.status == 'fulfilled':
            if request is not None or decision.accepted_use is None:
                raise StratboxValueError('processing.policy_conflict')
            from stratbox.shared.data.product_lifecycle import ProductProcessingKey, ProductMemberBinding
            outputs.append(decision.entrance if isinstance(decision.key, ProductProcessingKey)
                and isinstance(decision.entrance, ProductMemberBinding) else decision.accepted_use)
            continue
        path = (decision.action_id, *decision.prerequisites)
        if (decision.status in {'blocked', 'incomplete', 'conflict'} or len(path) > 12
                or any(action not in definition.possible_calls for action in path) or not isinstance(request, Mapping)):
            raise StratboxValueError('processing.policy_conflict')
        if 'steps' in request:
            bindings = request['steps']
            if set(request) != {'steps'} or not isinstance(bindings, tuple) or len(bindings) != len(path):
                raise StratboxValueError('processing.requirement_invalid')
        else:
            if len(path) != 1:
                raise StratboxValueError('processing.requirement_invalid')
            bindings = (request,)
        previous = None
        local_outputs = []
        for index, (action_id, binding) in enumerate(zip(path, bindings)):
            if (not isinstance(binding, Mapping) or set(binding) - {'inputs', 'parameters', 'target', 'result_port', 'previous_input', 'entrance_input', 'step_inputs', 'decision_inputs'}):
                raise StratboxValueError('processing.requirement_invalid')
            selected = catalog.get(action_id)
            port = binding.get('result_port')
            if port is None:
                candidates = [name for name, stage in selected.data_stages.items() if stage == decision.stage]
                if len(candidates) != 1:
                    raise StratboxValueError('processing.requirement_invalid')
                port = candidates[0]
            if port not in selected.outputs:
                raise StratboxValueError('processing.requirement_invalid')
            inputs = dict(binding.get('inputs', {}))
            if any(not isinstance(binding.get(field, {}), Mapping) or len(binding.get(field, {})) > 100
                   for field in ('step_inputs', 'decision_inputs')):
                raise StratboxValueError('processing.requirement_invalid')
            if 'entrance_input' in binding:
                from stratbox.shared.data.state_evidence import AcceptedUseRef
                name = binding['entrance_input']
                if (index != 0 or name not in selected.inputs or name in inputs
                        or not isinstance(decision.entrance, AcceptedUseRef)):
                    raise StratboxValueError('processing.requirement_invalid')
                from stratbox.actions.plan.models import CanonicalValueRef
                inputs[name] = CanonicalValueRef(decision.entrance)
            if 'previous_input' in binding:
                name = binding['previous_input']
                if previous is None or name not in selected.inputs or name in inputs:
                    raise StratboxValueError('processing.requirement_invalid')
                inputs[name] = previous
            for input_name, earlier in binding.get('step_inputs', {}).items():
                if (input_name not in selected.inputs or input_name in inputs
                        or type(earlier) is not int or not 0 <= earlier < len(local_outputs)):
                    raise StratboxValueError('processing.requirement_invalid')
                inputs[input_name] = local_outputs[earlier]
            for input_name, earlier in binding.get('decision_inputs', {}).items():
                if type(earlier) is int:
                    if input_name not in selected.inputs or input_name in inputs or not 0 <= earlier < len(outputs):
                        raise StratboxValueError('processing.requirement_invalid')
                    inputs[input_name] = outputs[earlier]
                    continue
                if (input_name not in selected.inputs or input_name in inputs
                        or not isinstance(earlier, tuple) or len(earlier) > 100
                        or any(type(item) is not int or not 0 <= item < len(outputs) for item in earlier)):
                    raise StratboxValueError('processing.requirement_invalid')
                collection = 'dependency' + str(ordinal) + '_' + str(index) + '_' + input_name
                steps.append(CollectCall(collection, tuple(outputs[item] for item in earlier),
                    min_items=len(earlier)))
                required.append(collection)
                inputs[input_name] = OutputRef(collection, 'items')
            name = 'work' + str(ordinal) + '_' + str(index)
            steps.append(Call(name, action_id, inputs, binding.get('parameters', {}), target=binding.get('target')))
            previous = OutputRef(name, port)
            local_outputs.append(previous)
            required.append(name)
        outputs.append(previous)
    if outputs:
        steps.append(CollectCall('results', tuple(outputs), min_items=len(outputs)))
        result = {'results': OutputRef('results', 'items'), 'outcomes': OutputRef('results', 'outcomes')}
    else:
        result = {'results': (), 'outcomes': ()}
    return replace(definition, body=GraphBody(tuple(steps), result, required_completions=tuple(required)))
