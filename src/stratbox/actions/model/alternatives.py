"""Conservative port declarations for finite, authored recipe alternatives."""
from dataclasses import replace

from stratbox.actions.model.contracts import PortContract


def alternative_ports(definitions, member):
    """Describe all possible ports; the selected recipe retains exact contracts."""
    result = {}
    for definition in definitions:
        for name, contract in getattr(definition, member).items():
            if name not in result:
                result[name] = replace(contract, required=False)
                continue
            previous = result[name]
            left = previous.value_type if isinstance(previous.value_type, tuple) else (previous.value_type,)
            right = contract.value_type if isinstance(contract.value_type, tuple) else (contract.value_type,)
            types = tuple(dict.fromkeys((*left, *right)))
            result[name] = PortContract(previous.type_id, types, required=False,
                alternatives=previous.alternatives | contract.alternatives | {contract.type_id},
                outcomes=previous.outcomes | contract.outcomes,
                collection=previous.collection and contract.collection)
    return result
