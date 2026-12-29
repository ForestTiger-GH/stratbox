"""Dependency closure and domain-neutral lowering into one physical handoff."""
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from dataclasses import replace, dataclass
from collections.abc import Mapping
from stratbox.actions.model import *
from stratbox.actions.model.contracts import field
from stratbox.actions.model.references import CanonicalValueRef
from stratbox.actions.model.graph import control_parts
from stratbox.actions.catalog import standard_action_catalog, DomainCatalog, load_domains
from stratbox.actions.plan import *
from stratbox.actions.preparation.requests import InvocationRequest
from stratbox.actions.preparation.dependencies import analyze_graph, output_refs
from stratbox.actions.catalog.resolution import target_id as _target_id, target_record as _record, resolve_specialization
from stratbox.actions.preparation.binding import bind_command, bind_ports
from stratbox.actions.model.parameters import ABSENT, normalize_parameters

_MISSING = object()
_SIMPLE_VALUES = (type(None), str, bool, int, float, bytes)

@dataclass(frozen=True)
class GuardedValue:
    value: object
    guards: tuple[OutputGuard, ...]
    scope_use: OutputGuard | None = None


def _unwrap(value):
    if type(value) in _SIMPLE_VALUES: return value
    if isinstance(value,GuardedValue): return _unwrap(value.value)
    if isinstance(value,(ControlSource, PreparedCondition)): return value
    if isinstance(value,Mapping): return {k:_unwrap(v) for k,v in value.items()}
    if isinstance(value,tuple): return tuple(_unwrap(v) for v in value)
    return value


def _guards(value):
    result = set()

    def collect(item):
        if type(item) in _SIMPLE_VALUES:
            return
        if isinstance(item, GuardedValue):
            result.update(item.guards)
            collect(item.value)
        elif isinstance(item, ControlSource):
            result.update(item.guards)
        elif isinstance(item, PreparedCondition):
            collect(item.source)
        elif isinstance(item, Mapping):
            for child in item.values():
                collect(child)
        elif isinstance(item, tuple):
            for child in item:
                collect(child)

    collect(value)
    return result


def _path(value,path):
    if isinstance(value,GuardedValue): return GuardedValue(_path(value.value,path),value.guards,value.scope_use)
    if isinstance(value,(ValueRef,CanonicalValueRef)): return replace(value,path='.'.join(filter(None,(value.path,path))))
    return field(value,path)


def _refs(value):
    """Physical dependencies of already resolved values and their controls."""
    result = set()

    def collect(item):
        if type(item) in _SIMPLE_VALUES:
            return
        if isinstance(item, ValueRef):
            result.add(item.task_id)
        elif isinstance(item, Mapping):
            for child in item.values():
                collect(child)
        elif isinstance(item, (tuple, list)):
            for child in item:
                collect(child)
        elif isinstance(item, (GuardedValue, ControlInput, Condition)):
            collect(item.value)
        elif isinstance(item, ControlSource):
            collect(item.reference)
        elif isinstance(item, PreparedCondition):
            collect(item.source)

    collect(value)
    return result


def _bounded_integer(parameters, name, ceiling, minimum, code):
    supplied = parameters.get(name, ceiling)
    if type(supplied) is not int or supplied < minimum:
        raise StratboxValueError(code)
    return min(ceiling, supplied)


class Compiler:
    def __init__(self, catalog, domains, build_identity, snapshot, *, expansion_ancestry=()):
        self.catalog, self.domains, self.build_identity = catalog, domains, build_identity
        self.snapshot = snapshot
        self.tasks, self.scopes, self.ports = [], [], {}
        self.stack = []
        self.expansion_ancestry = tuple(expansion_ancestry)

    def nested_compiler(self):
        return Compiler(self.catalog, self.domains, self.build_identity, self.snapshot,
                        expansion_ancestry=(*self.expansion_ancestry, *self.stack))

    def call_parameters(self, identifier, inherited, explicit, target):
        contracts = self.snapshot.parameters_for(identifier, target)
        if set(explicit) - contracts.keys():
            raise StratboxValueError('parameter.unknown')
        local = {'transition_case', 'transition_digest'}
        return {**{key: value for key, value in inherited.items() if key not in local}, **explicit}

    def recipe_parameter_contracts(self, identifier, selected_target, values, parameters, target):
        # A concrete recipe target uses the same selected snapshot as its later
        # bound call. Targets depending on a produced value remain deferred.
        if any(output_refs(selected_target)):
            return None
        selected_target = _unwrap(self.resolve(selected_target, values, parameters, {}, target))
        if selected_target is _MISSING or isinstance(selected_target, (ValueRef, TemplateInput)):
            return None
        return self.snapshot.parameters_for(identifier, selected_target)

    def resolve(self, value, inputs, parameters, results, target):
        if type(value) in _SIMPLE_VALUES:
            return value
        if isinstance(value, InputRef):
            result = inputs.get(value.name, _MISSING)
            if result is not _MISSING and value.path:
                return _path(result,value.path)
            return result
        if isinstance(value, ParameterRef):
            result = parameters.get(value.name, _MISSING)
            return _path(result,value.path) if result is not _MISSING and value.path else result
        if isinstance(value, TargetRef): return target
        if isinstance(value, OutputRef):
            if value.step not in results: raise StratboxValueError('graph.forward_or_unknown_reference', context={"subject": value.step})
            if value.port not in results[value.step]: raise StratboxValueError('graph.unknown_output', context={"subject": value.port})
            result=results[value.step][value.port]
            if value.path:
                return _path(result,value.path)
            return result
        if isinstance(value, Mapping):
            values={k:self.resolve(v,inputs,parameters,results,target) for k,v in value.items()}
            return {k:v for k,v in values.items() if v is not _MISSING}
        if isinstance(value, tuple): return tuple(self.resolve(v,inputs,parameters,results,target) for v in value)
        return value

    def control_source(self, value, resolve, *, path=''):
        operand, basis_projection, projection, qualifications, origin = control_parts(value, path)
        resolved = resolve(operand)
        if resolved is _MISSING:
            resolved = ABSENT
        reference = _unwrap(resolved)
        if basis_projection and isinstance(reference, (ValueRef, CanonicalValueRef)):
            reference = _path(reference, basis_projection)
            basis_projection = ''
        guards = tuple(sorted(_guards(resolved), key=lambda guard: (guard.scope_id, guard.port)))
        return ControlSource(reference, projection, guards, qualifications,
            origin, basis_projection=basis_projection, scope_use=getattr(resolved, 'scope_use', None))

    def condition(self, condition, site, resolve):
        if condition is None:
            return ()
        source = self.control_source(condition.value, resolve, path=condition.path)
        return (PreparedCondition(site, source, condition.equals),)

    def bind(self, definition, target, parameters, values=None):
        from stratbox.actions.catalog.diagnostics import diagnostic_contract
        record = _record(self.domains, target)
        specification, _ = resolve_specialization(definition, record)
        contract = self.snapshot.contract_for(definition.id).diagnostic_contract
        if specification is not None:
            contract = replace(contract, direct_errors=(*contract.direct_errors, *specification.direct_errors))
        bound = bind_command(definition, record, target, parameters, values or {}, diagnostic_contract=contract, rule_definitions=self.snapshot.rules)
        return replace(bound, diagnostic_contract=diagnostic_contract(bound, self.snapshot.errors,
            direct_errors=contract.direct_errors))

    def validate_inputs(self, contracts, values):
        unknown=set(values)-contracts.keys()
        if unknown: raise StratboxValueError('invocation.unknown_input', context={"subject": sorted(unknown)[0]})
        for name,contract in contracts.items():
            if name not in values:
                if contract.required: raise StratboxValueError('invocation.input_required', context={"subject": name})
                continue
            value=values[name]
            if isinstance(value,ValueRef):
                producer=self.ports.get((value.task_id,value.port))
                if not value.path and producer is not None and not (replace(contract,source=None) if contract.source and producer.source is None else contract).compatible_with(producer):
                    raise StratboxTypeError('graph.port_mismatch', context={"subject": name})
            elif not isinstance(value,TemplateInput):
                from stratbox.actions.model.contracts import canonical_input_refs
                if not canonical_input_refs(value, contract):
                    contract.validate(value)
                    from stratbox.shared.data.product_lifecycle import ProductRequirements
                    if isinstance(value, ProductRequirements):
                        from stratbox.actions.catalog.product_contracts import resolve_product_requirements
                        resolve_product_requirements(self.snapshot, value)

    @staticmethod
    def fulfillment(definition, values):
        return tuple(PreparedFulfillmentRule(rule, _unwrap(values.get(rule.expectation))
            if isinstance(rule.expectation, str) else rule.expectation)
            for rule in definition.fulfillment)

    def compile(self, identifier, values, parameters, target, selected, prefix, parent=None, required=True, *, condition=()):
        definition=self.catalog.get(identifier)
        ancestry = (*self.expansion_ancestry, *self.stack)
        if identifier in ancestry:
            limit = definition.recipe_bounds.get('recursion_depth')
            if limit is None:
                raise StratboxValueError('graph.definition_cycle', context={'subject': identifier})
            if ancestry.count(identifier) > limit:
                raise StratboxValueError('recipe.bound_exceeded')
        from stratbox.actions.preparation.recipes import resolve_recipe
        record=_record(self.domains,target)
        from stratbox.actions.catalog.publication_policy import require_action
        require_action(record, identifier, parent=ancestry[-1] if ancestry else None,
                       inputs=values, parameters=parameters)
        from stratbox.actions.preparation.transitions import resolve_profile
        values = resolve_profile(self.snapshot, definition, values, parameters, target)
        missing = {name for name, port in definition.inputs.items() if port.required} - values.keys()
        if missing:
            raise StratboxValueError('invocation.input_required', context={'subject': sorted(missing)[0]})
        parameter_contracts = self.snapshot.parameters_for(identifier, target)
        parameters = dict(normalize_parameters(parameter_contracts, parameters, reject_unknown=False))
        from stratbox.actions.preparation.transitions import (
            _facts, choose, claim_for, check_body, check_input, check_prepared,
        )
        from stratbox.actions.model.transitions import case_acceptance
        facts = (_facts(self.snapshot, definition, _unwrap(values), _unwrap(parameters))
                 if getattr(definition, 'transitions', ()) else None)
        variant = choose(self.snapshot, definition, target, values.keys(), parameters=parameters, facts=facts)
        definition=resolve_recipe(definition,_unwrap(values),_unwrap(parameters),record,self.catalog,
            parameter_names=set(parameter_contracts),
            parameter_contracts_for=lambda child, selected_target: self.recipe_parameter_contracts(
                child, selected_target, values, parameters, target))
        if selected is None: selected=tuple(definition.outputs)
        if not set(selected)<=definition.outputs.keys(): raise StratboxValueError('invocation.unknown_output')
        requested=tuple(selected)
        if variant is not None:
            check_body(variant, definition, _unwrap(values), requested, self.catalog.get(identifier))
        acceptance = case_acceptance(definition, variant.transition if variant else None)
        acceptance_outputs=set(acceptance.coherent_outputs)
        for rule in definition.fulfillment:
            acceptance_outputs.update((rule.witness_port, *rule.controlled_ports))
        for predicate in definition.acceptance.predicates:
            first=predicate.path.split('.',1)[0]
            acceptance_outputs.update((first,) if first in definition.outputs else definition.outputs)
        if variant is not None:
            acceptance_outputs.update(variant.transition.closure(set(requested) | acceptance_outputs))
        selected=tuple(dict.fromkeys((*selected,*sorted(acceptance_outputs))))
        claim = claim_for(variant, target, values.keys(), selected, requested, facts=facts) if variant else None
        if isinstance(definition,CommandDefinition):
            bound=self.bind(definition,target,_unwrap(parameters),_unwrap(values))
            if condition:
                from stratbox.actions.catalog.diagnostics import control_diagnostics
                bound = replace(bound, diagnostic_contract=control_diagnostics(bound.diagnostic_contract, self.snapshot.errors))
            self.validate_inputs(bound.inputs,_unwrap(values))
            guards=tuple(sorted(_guards(values)|_guards(parameters),key=lambda g:(g.scope_id,g.port)))
            deps = tuple(sorted(_refs(values) | _refs(parameters) | _refs(condition)))
            task = CommandTask(prefix, bound, _unwrap(values), deps, prefix, condition=condition,
                               required=required, guards=guards)
            self.tasks.append(task)
            for name,port in bound.outputs.items(): self.ports[(prefix,name)]=port
            outputs={name:ValueRef(prefix,name) for name in selected}
            self.scopes.append(PreparedScope(prefix,identifier,'command',parent,outputs,{name:bound.outputs[name] for name in selected},bound.acceptance,(prefix,),required=required, condition=condition,
                diagnostic_contract=bound.diagnostic_contract, action_stage=bound.action_stage,
                data_stages={name: stage for name, stage in bound.data_stages.items() if name in selected}, target=target,
                fulfillment=self.fulfillment(definition, values)))
            if definition.fulfillment:
                return {name: GuardedValue(outputs[name], (OutputGuard(prefix, name),),
                                           OutputGuard(prefix, name)) for name in requested}
            return {name:outputs[name] for name in requested}
        unknown=set(values)-set(definition.inputs)-set(definition.entrances)
        if unknown: raise StratboxValueError('invocation.unknown_input', context={"subject": sorted(unknown)[0]})
        supplied={name:value for name,value in values.items() if name in definition.inputs}
        contracts={name:replace(definition.inputs[name],required=False) for name in supplied}
        specification, _ = resolve_specialization(definition, record)
        contracts, _, _ = bind_ports(definition, record, parameters, inputs=contracts,
                                     specification=specification)
        # Supplied entrances must fulfill the actual output being substituted,
        # including its source and acceptance evidence, before cutting a step.
        from stratbox.actions.preparation.binding import preserve_port_contract
        steps = {step.step_id: step for step in definition.body.steps}
        for name, reference in definition.entrances.items():
            if name not in values:
                continue
            step = steps.get(reference.step)
            if not isinstance(step, Call) or reference.path:
                raise StratboxValueError('recipe.undeclared_port')
            child = self.catalog.get(step.action_id)
            child_specification, _ = resolve_specialization(child, record)
            _, child_outputs, _ = bind_ports(child, record, parameters,
                specification=child_specification)
            expected = child_outputs[reference.port]
            contracts[name] = preserve_port_contract(contracts[name], expected) if name in contracts else expected
            supplied[name] = values[name]
        self.validate_inputs(contracts,_unwrap(supplied))
        input_guards=tuple(InputGuard(_unwrap(value), contracts[name],
            owner=prefix if claim else None, port=name if claim else None)
            for name,value in supplied.items())
        if claim is not None:
            needs = {item.port: item for item in claim.inputs}
            for guard in input_guards:
                check_input(needs[guard.port], guard.contract, guard.value, claim)
        first_task=len(self.tasks)
        first_scope=len(self.scopes)
        self.stack.append(identifier)
        try:
            outputs=self.graph(definition,values,parameters,target,selected,prefix,parent,required,
                               inherited_condition=condition, transition=claim)
            for index in range(first_task,len(self.tasks)):
                task=self.tasks[index]
                self.tasks[index]=replace(task,
                    deps=tuple(sorted(set(task.deps)|_refs(supplied))),
                    input_guards=(*task.input_guards,*input_guards))
            if variant is not None:
                check_prepared(variant, self.scopes[-1], self.tasks[first_task:], self.scopes[first_scope:])
            guarded = {}
            for name in requested:
                use = OutputGuard(prefix, name)
                guards = tuple(sorted(_guards(outputs[name]) | {use}, key=lambda guard: (guard.scope_id, guard.port)))
                guarded[name] = GuardedValue(_unwrap(outputs[name]), guards, use)
            return guarded
        finally: self.stack.pop()

    def graph(self, definition, values, parameters, target, selected, prefix, parent, required, *, inherited_condition=(), transition=None):
        body=definition.body
        steps={step.step_id:step for step in body.steps}
        results={}
        cut={}
        for name,reference in definition.entrances.items():
            if name in values:
                if name in definition.inputs and not isinstance(values[name],(ValueRef,TemplateInput)):
                    from stratbox.actions.model.contracts import canonical_input_refs
                    if not canonical_input_refs(values[name], definition.inputs[name]):
                        definition.inputs[name].validate(_unwrap(values[name]))
                cut.setdefault(reference.step,{})[reference.port]=values[name]
        checks=set(body.required_checks)|set(definition.acceptance.required_checks)
        effects=set(body.required_effects)|set(definition.acceptance.required_effects)
        obligations=checks|effects|set(body.required_completions)
        analysis = analyze_graph(body, selected, cut, obligations=(
            *definition.acceptance.required_checks, *definition.acceptance.required_effects))
        from stratbox.actions.preparation.transitions import check_cut
        check_cut(definition, transition, steps, analysis.needed)
        results.update(cut)
        initial_tasks=len(self.tasks); initial_scopes=len(self.scopes)
        local_tasks, local_scopes = [], []
        for name in analysis.order:
            step=steps[name]; path=prefix+'/'+name
            resolve=lambda v:self.resolve(v,values,parameters,results,target)
            condition = (*inherited_condition, *self.condition(step.condition, path, resolve))
            if isinstance(step,Call):
                child=self.catalog.get(step.action_id)
                allowed={'operation':{'command','operation'},'scenario':{'operation','scenario'},'cascade':{'scenario'}}[definition.kind]
                if child.kind not in allowed: raise StratboxValueError('graph.invalid_kind')
                before=len(self.tasks)
                first_scope=len(self.scopes)
                child_target=resolve(step.target)
                args=resolve(step.inputs);params=self.call_parameters(step.action_id, parameters, resolve(step.parameters), child_target)
                # A completion-only child still needs its authored result contract.
                demanded = analysis.used_ports.get(name)
                used = tuple(sorted(demanded)) if demanded else tuple(child.outputs)
                results[name]=self.compile(step.action_id,args,params,child_target,used,path,prefix,
                                           required and step.required, condition=condition)
                extra=set()
                for dependency in step.depends_on:
                    extra |= set().union(*(_refs(v) for v in results.get(dependency,{}).values())) if results.get(dependency) else set()
                if extra:
                    for index in range(first_scope, len(self.scopes)):
                        scope = self.scopes[index]
                        self.scopes[index] = replace(scope, required_checks=tuple(sorted(set(scope.required_checks) | extra)))
                    for index in range(before, len(self.tasks)):
                        task = self.tasks[index]
                        self.tasks[index] = replace(task, deps=tuple(sorted(set(task.deps) | extra)))
            elif isinstance(step,CollectCall):
                items=resolve(step.items)
                item_guards={index:tuple(sorted(_guards(item),key=lambda g:(g.scope_id,g.port))) for index,item in enumerate(items)}
                self.tasks.append(CollectTask(path, _unwrap(items), tuple(sorted(_refs(items) | _refs(condition))),
                    prefix, required and step.required, condition,
                    optional_items=step.optional_items,min_items=step.min_items,item_guards=item_guards,
                    completion=step.completion))
                results[name]={'items':ValueRef(path,'items'),'outcomes':ValueRef(path,'outcomes')}
                self.ports[(path,'items')]=PortContract('result_collection',tuple,
                    role='diagnostic' if step.completion == 'diagnostic' else None)
                self.ports[(path,'outcomes')]=PortContract('unit_outcomes',tuple,role='diagnostic')
            elif isinstance(step,MapCall):
                allowed={'operation':{'command','operation'},'scenario':{'operation','scenario'},'cascade':{'scenario'}}[definition.kind]
                if self.catalog.get(step.action_id).kind not in allowed: raise StratboxValueError('graph.invalid_map_kind')
                items = self.control_source(step.items, resolve)
                args = resolve(step.inputs)
                args[step.item_input]=TemplateInput(step.item_input)
                nested=self.nested_compiler()
                out=nested.compile(step.action_id,args,self.call_parameters(step.action_id,parameters,resolve(step.parameters),resolve(step.target)),resolve(step.target),None,'template')
                template=nested.finish(step.action_id,out,resolve(step.target))
                if step.output_port not in template.outputs: raise StratboxValueError('graph.map_output_required', context={"subject": step.output_port})
                window=_bounded_integer(parameters,'window',step.window,1,'graph.invalid_map_limits')
                max_items=_bounded_integer(parameters,'max_items',step.max_items,0,'graph.invalid_map_limits')
                completion = parameters.get('completion', step.completion) if 'completion' in definition.parameters else step.completion
                if window<1 or max_items<0 or completion not in {'all_selected','eligible_subset'}:
                    raise StratboxValueError('graph.invalid_map_limits')
                deps = _refs(items) | _refs(args) | _refs(condition)
                self.tasks.append(MapTask(path, template, items, step.item_input, step.output_port, window,
                    max_items, completion, tuple(sorted(deps)), prefix, required and step.required, condition))
                results[name]={'items':ValueRef(path,'items'),'outcomes':ValueRef(path,'outcomes')};self.ports[(path,'items')]=PortContract('result_collection',tuple);self.ports[(path,'outcomes')]=PortContract('unit_outcomes',tuple,role='diagnostic')
            elif isinstance(step,DispatchCall):
                selector = self.control_source(step.selector, resolve)
                forwarded = (self.control_source(step.forwarded, resolve) if step.selector_kind == 'material_format'
                             else resolve(step.forwarded))
                alternatives = {}
                for fmt,action in step.alternatives.items():
                    args={**resolve(step.inputs),step.input_name:TemplateInput(step.input_name)}
                    for omitted in step.omitted_inputs.get(fmt, ()):
                        args.pop(omitted, None)
                    if step.selector_kind == 'material_format' and getattr(self.catalog.get(action), 'transitions', ()):
                        choices = self.snapshot.transitions.find(
                            operation=action, target=resolve(step.target), format=fmt)
                        # The existence of a physical or table entrance cannot
                        # authorise dispatch of a material in another format.
                        if not any(choice.transition.fits(set(args)) for choice in choices):
                            continue
                    nested=self.nested_compiler()
                    try:
                        branch_parameters = resolve(step.alternative_parameters.get(fmt, {}))
                        out=nested.compile(action,args,self.call_parameters(action,parameters,{**resolve(step.parameters),**branch_parameters},resolve(step.target)),resolve(step.target),None,'template')
                    except ValueError as error:
                        from stratbox.shared.errors import StratboxError
                        if isinstance(error, StratboxError) and error.code.startswith('applicability.'):
                            continue
                        raise
                    alternatives[fmt]=nested.finish(action,out,resolve(step.target))
                if not alternatives: raise StratboxValueError('recipe.no_supported_representation')
                deps = _refs(selector) | _refs(forwarded) | _refs(condition)
                self.tasks.append(DispatchTask(path, selector, alternatives, step.input_name, step.output_port,
                    step.selector_kind, tuple(sorted(deps)), prefix, required and step.required, condition,
                    forwarded=_unwrap(forwarded)))
                results[name] = {step.output_port: ValueRef(path, step.output_port)}
                first = next(iter(alternatives.values())).action_id
                self.ports[(path, step.output_port)] = self.catalog.get(first).outputs[step.output_port]
            elif isinstance(step,RepeatUntil):
                initial = self.control_source(step.initial, resolve)
                captures = resolve(step.inputs)
                environment = {**values, **captures, step.state_input: TemplateInput(step.state_input)}
                nested=self.nested_compiler()
                temporary=OperationDefinition('operation.internal.iteration',body=step.body,outputs={step.state_output:PortContract('inference_state')})
                out=nested.graph(temporary,environment,parameters,target,(step.state_output,),'template',None,True)
                template=nested.finish(temporary.id,out,target)
                deps = _refs(initial) | _refs(captures) | _refs(condition)
                limit=_bounded_integer(parameters,'max_passes',step.max_passes,1,'graph.invalid_repeat_limit')
                if limit<1: raise StratboxValueError('graph.invalid_repeat_limit')
                self.tasks.append(RepeatTask(path, template, initial, step.state_input, step.state_output,
                    step.stop, limit, tuple(sorted(deps)), prefix, required and step.required, condition,
                    state_qualifications=step.state_qualifications))
                results[name]={step.state_output:ValueRef(path,'state')};self.ports[(path,'state')]=PortContract('inference_state')
            else: raise StratboxTypeError('graph.unsupported_node')
            # Optionality belongs to this member's relationship with its
            # parent. Its own completion obligations survive that relationship.
            if step.required or name in obligations:
                if isinstance(step, Call) and (self.catalog.get(step.action_id).kind != 'command'
                        or self.catalog.get(step.action_id).fulfillment):
                    local_scopes.append(path)
                else:
                    local_tasks.append(path)
        outputs={name:self.resolve(body.outputs[name],values,parameters,results,target) for name in selected}
        tasks=tuple(local_tasks)
        children=tuple(local_scopes)
        def roots_tasks(names):
            return tuple(sorted(set().union(*(_refs(v) for name in names for v in results.get(name,{}).values()))))
        from stratbox.actions.plan.contracts import scope_contract
        output_contracts = {name:definition.outputs[name] for name in selected}
        diagnostic = scope_contract(definition, prefix, self.tasks[initial_tasks:],
            self.scopes[initial_scopes:], output_contracts, self.snapshot.errors, condition=inherited_condition)
        strict_scopes = {scope.scope_id: scope for scope in self.scopes[initial_scopes:]
                         if any(item.rule.policy != 'report' for item in scope.fulfillment)}
        guarded_outputs = {name: tuple(sorted((guard for guard in _guards(output)
            if guard.scope_id in strict_scopes and any(guard.port in strict_scopes[guard.scope_id].fulfillment_ports(item.rule)
                for item in strict_scopes[guard.scope_id].fulfillment)), key=lambda guard: (guard.scope_id, guard.port)))
            for name, output in outputs.items()} if strict_scopes else {}
        from stratbox.actions.model.transitions import case_acceptance
        case = (next(item for item in definition.transitions if item.id == transition.case)
                if transition else None)
        self.scopes.append(PreparedScope(prefix,definition.id,definition.kind,parent,_unwrap(outputs),
            output_contracts,case_acceptance(definition, case),tasks,children,required,
            roots_tasks(checks),roots_tasks(effects), condition=inherited_condition, diagnostic_contract=diagnostic,
            action_stage=definition.action_stage,
            data_stages={name: stage for name, stage in definition.data_stages.items() if name in selected}, target=target,
            fulfillment=self.fulfillment(definition, values),
            transition=transition,
            fulfillment_guards={name: guards for name, guards in guarded_outputs.items() if guards}))
        return outputs

    def finish(self, identifier, outputs, target):
        # The final identity is computed only after structural normalization.
        return PreparedPlan(action_id=identifier, tasks=tuple(self.tasks), scopes=tuple(self.scopes),
            outputs=_unwrap(outputs), fingerprint='', build_identity=self.build_identity, target=target,
            catalog_identity=self.snapshot.identity)


def prepare(action, *, inputs=None, parameters=None, target=None, outputs=None, catalog=None,
            domains=None, snapshot=None, build_identity=None, constraints=None, anchor=None):
    from stratbox.actions.preparation.intent import ActionIntent, normalize_intent, request_from_intent
    from stratbox.actions.catalog.assembly import catalog_snapshot
    from stratbox.actions.model.invocation import ExecutionConstraints
    from stratbox.actions.plan.seal import seal_plan
    if isinstance(action, (InvocationRequest, ActionIntent)):
        if any(value is not None for value in (inputs, parameters, target, outputs, constraints, anchor)):
            raise StratboxValueError('invocation.request_arguments_conflict')
        request = action.request if isinstance(action, ActionIntent) else action
    else:
        request = InvocationRequest(action_id=action,
            inputs={} if inputs is None else inputs, parameters={} if parameters is None else parameters,
            target=target, outputs=outputs, constraints=ExecutionConstraints() if constraints is None else constraints, anchor=anchor)
    if snapshot is not None and (catalog is not None or domains is not None):
        raise StratboxValueError('catalog.snapshot_arguments_conflict')
    if snapshot is None:
        if domains is None:
            needs_domains = request.target is not None or any(
                (item.get('target') if isinstance(item, Mapping) else getattr(item, 'target', None))
                for item in request.inputs.get('members', ()))
            domains = load_domains() if needs_domains or catalog is None or catalog is standard_action_catalog() else DomainCatalog({})
        snapshot = catalog_snapshot(actions=catalog, domains=domains)
    intent = action if isinstance(action, ActionIntent) else normalize_intent(request, snapshot=snapshot)
    request = request_from_intent(intent, snapshot=snapshot)
    if build_identity is None:
        from stratbox.shared.build import implementation_identity
        build_identity = implementation_identity()
    compiler = Compiler(snapshot.actions, snapshot.domains, build_identity, snapshot)
    result = compiler.compile(request.action_id, dict(request.inputs), dict(request.parameters),
                              request.target, request.outputs, 'root')
    draft = replace(compiler.finish(request.action_id, result, request.target),
        intent_id=intent.intent_id, catalog_identity=snapshot.identity,
        effect_constraints=request.constraints, input_persistence=intent.input_persistence,
        selection_anchor=intent.anchor, deferred_selection=intent.deferred_selection)
    return seal_plan(draft)


def prepare_request(request, **kwargs):
    if not isinstance(request, InvocationRequest):
        raise StratboxTypeError('invocation.request_required')
    return prepare(request, **kwargs)
