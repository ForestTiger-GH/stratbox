"""Resolved diagnostic closure over retained scopes and shared templates."""
from stratbox.actions.catalog.diagnostics import control_diagnostics, diagnostic_contract


def scope_contract(definition, scope_id, tasks, scopes, outputs, errors, *, condition=()):
    children = [scope.diagnostic_contract for scope in scopes if scope.parent_id == scope_id]
    dynamic = set()
    kinds = set()
    for task in tasks:
        if task.scope_id != scope_id or hasattr(task, 'command'):
            continue
        kinds.add(task.kind)
        if task.condition:
            kinds.add('condition')
        templates = ([task.template] if hasattr(task, 'template') else [])
        templates.extend(getattr(task, 'alternatives', {}).values())
        for template in templates:
            dynamic.add(template.action_id)
            for root in template.scopes:
                if root.parent_id is None:
                    children.append(root.diagnostic_contract)
                    dynamic.update(root.diagnostic_contract.dynamic_actions)
    contract = diagnostic_contract(definition, errors, children=children,
        dynamic_actions=dynamic, outputs=outputs, structural_kinds=kinds,
        obligations=bool(tasks))
    return control_diagnostics(contract, errors) if condition else contract
