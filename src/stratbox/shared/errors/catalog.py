"""An immutable error catalog with explicit, conflict-checked overlays."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from functools import lru_cache
from types import MappingProxyType

from stratbox.shared.errors.contracts import ErrorDefinition, ErrorRef


@dataclass(frozen=True, slots=True, init=False)
class ErrorCatalog(Mapping):
    _definitions: Mapping

    def __init__(self, definitions=()):
        if isinstance(definitions,Mapping) and any(not isinstance(value,ErrorDefinition) for value in definitions.values()):
            raise TypeError("Error catalogs require ErrorDefinition values")
        if isinstance(definitions,Mapping) and any(key!=value.code for key,value in definitions.items()):
            raise ValueError("Error catalog keys must match definition identities")
        values = definitions.values() if isinstance(definitions,Mapping) else definitions
        result = {}
        for definition in values:
            if not isinstance(definition,ErrorDefinition): raise TypeError("Error catalogs require ErrorDefinition values")
            if definition.code in result: raise ValueError("Duplicate error definition: " + definition.code)
            result[definition.code] = definition
        object.__setattr__(self,'_definitions',MappingProxyType(dict(sorted(result.items()))))

    def __iter__(self): return iter(self._definitions)
    def __len__(self): return len(self._definitions)
    def __getitem__(self, ref): return self._definitions[ref.code if isinstance(ref,ErrorRef) else ref]
    @property
    def definitions(self): return self._definitions

    @property
    def identity(self):
        """Hash the complete authored metadata without loading value codecs."""
        from dataclasses import fields
        from enum import Enum
        from hashlib import sha256
        import json
        def scalar(value):
            return value.value if isinstance(value,Enum) else value
        payload = []
        for definition in self._definitions.values():
            record = {item.name:scalar(getattr(definition,item.name))
                for item in fields(definition) if item.name!='context_schema'}
            record['context_schema'] = {name:{item.name:scalar(getattr(spec,item.name))
                for item in fields(spec)} for name,spec in sorted(definition.context_schema.items())}
            payload.append(record)
        data = json.dumps(payload,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()
        return 'stratbox.error-catalog/1:'+sha256(data).hexdigest()

    def resolve(self, ref):
        return self[ref]

    def with_definitions(self, definitions):
        if isinstance(definitions,Mapping) and any(key!=value.code for key,value in definitions.items() if isinstance(value,ErrorDefinition)):
            raise ValueError("Error catalog keys must match definition identities")
        values = definitions.values() if isinstance(definitions,Mapping) else definitions
        merged = dict(self._definitions)
        for definition in values:
            if not isinstance(definition,ErrorDefinition): raise TypeError("Error catalogs require ErrorDefinition values")
            if definition.code in merged and merged[definition.code] != definition:
                raise ValueError("Conflicting error definition: " + definition.code)
            merged[definition.code] = definition
        return ErrorCatalog(merged)

    def validate_refs(self, refs):
        refs = tuple(refs)
        for ref in refs: self.resolve(ref)
        return refs

    def describe(self, ref):
        from stratbox.shared.errors.projection import error_definition_view
        return error_definition_view(self[ref])


@lru_cache(maxsize=1)
def standard_error_catalog():
    from stratbox.shared.errors.definitions import DEFINITIONS
    return ErrorCatalog(DEFINITIONS)
