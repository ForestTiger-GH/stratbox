"""Immutable standard definitions, with explicit temporary overlays."""
from stratbox.shared.errors import StratboxValueError
from dataclasses import dataclass
from functools import lru_cache
from collections.abc import Mapping
from stratbox.actions.model import ActionDefinition, freeze

@dataclass(frozen=True)
class ActionCatalog:
    definitions: Mapping[str, ActionDefinition]

    def __post_init__(self):
        values = freeze(self.definitions)
        if any(not isinstance(v, ActionDefinition) or key != v.id for key, v in values.items()):
            raise StratboxValueError('catalog.definition_identity')
        object.__setattr__(self, 'definitions', values)

    def get(self, identifier):
        try: return self.definitions[identifier]
        except KeyError: raise StratboxValueError('catalog.unknown_action', context={"subject": identifier}) from None

    def with_definitions(self, *definitions):
        values = dict(self.definitions)
        for definition in definitions:
            if definition.id in values and values[definition.id] != definition:
                raise StratboxValueError('catalog.conflicting_definition', context={"subject": definition.id})
            values[definition.id] = definition
        return ActionCatalog(values)

    def describe(self, identifier):
        from stratbox.actions.model.immutable import canonical
        return canonical(self.get(identifier))

    def list(self, *, kind=None):
        return tuple(v for v in self.definitions.values() if kind is None or v.kind == kind)


@lru_cache(maxsize=1)
def standard_action_catalog():
    from stratbox.actions.commands._manifest import DEFINITIONS as COMMANDS
    from stratbox.actions.operations._manifest import DEFINITIONS as OPERATIONS
    from stratbox.actions.scenarios._manifest import DEFINITIONS as SCENARIOS
    from stratbox.actions.cascades._manifest import DEFINITIONS as CASCADES
    values = (*COMMANDS, *OPERATIONS, *SCENARIOS, *CASCADES)
    if len({v.id for v in values}) != len(values): raise StratboxValueError('catalog.duplicate_id')
    return ActionCatalog({v.id: v for v in values})
