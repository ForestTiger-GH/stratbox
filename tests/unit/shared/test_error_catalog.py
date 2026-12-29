"""Error definitions are explicit, immutable and metadata-only."""
from dataclasses import FrozenInstanceError
import importlib
import json
import subprocess
import sys

import pytest

from stratbox.shared.errors import (ContextField, DisclosurePolicy, ErrorCatalog, ErrorCategory,
    ErrorDefinition, ErrorRef, standard_error_catalog)


def test_common_catalog_and_explicit_domain_extensions_are_unique():
    catalog = standard_error_catalog()
    assert len(catalog)>1000
    from stratbox.actions.catalog.domains import DOMAINS
    for locator in DOMAINS.values():
        definitions = importlib.import_module(locator.removesuffix('.domain:DOMAIN') + '.errors._manifest').DEFINITIONS
        assert not set(catalog).intersection(item.code for item in definitions)
        catalog = catalog.with_definitions(definitions)
    assert len(catalog)>1600
    assert tuple(catalog)==tuple(sorted(catalog))
    assert catalog.identity == ErrorCatalog(reversed(tuple(catalog.values()))).identity
    assert catalog[ErrorRef('http.forbidden')].default_retry.value=='after_access_check'
    with pytest.raises(FrozenInstanceError):
        catalog._definitions = {}
    with pytest.raises(TypeError):
        catalog.definitions['fixture.bad'] = None


def test_context_schema_rejects_unknown_fields_bool_as_int_and_unbounded_trees():
    definition = ErrorDefinition('fixture.context',ErrorCategory.INPUT,'Fixture','Fixture context.','fixture',
        context_schema={'count':ContextField('int',required=True,minimum=0),
                        'role':ContextField('enum',allowed_values=('source','output')),
                        'secret':ContextField('text',disclosure=DisclosurePolicy.RESTRICTED)})
    assert dict(definition.validate_context({'count':2,'secret':'hidden'}))=={'count':2}
    for context in ({'count':True},{},{'count':1,'extra':'unknown'},{'count':1,'role':'bad'},{'count':{'huge':'tree'}}):
        with pytest.raises(ValueError):definition.validate_context(context)
    with pytest.raises(ValueError):ContextField('reference').validate('https://host/path?token=secret')
    with pytest.raises(ValueError):ContextField('text',max_length=3).validate('long')
    with pytest.raises(ValueError):ContextField('references',max_items=1).validate(('a','b'))
    assert ContextField('enum',allowed_values=(1,2)).validate(1)==1
    with pytest.raises(ValueError):ContextField('enum',allowed_values=(1,2)).validate(True)


def test_conflicting_overlays_and_dynamic_error_identifiers_are_rejected():
    first = ErrorDefinition('fixture.failure',ErrorCategory.INPUT,'Failure','First condition.','fixture')
    second = ErrorDefinition('fixture.failure',ErrorCategory.INPUT,'Failure','Different condition.','fixture')
    catalog = ErrorCatalog((first,))
    assert catalog.with_definitions((first,))[first.code] is first
    with pytest.raises(ValueError):catalog.with_definitions((second,))
    with pytest.raises(ValueError):ErrorCatalog((first,first))
    with pytest.raises(KeyError):catalog.validate_refs((ErrorRef('fixture.unknown'),))
    for value in ('http.response_failed:403','secret@example.test','a','HTTP.Forbidden'):
        with pytest.raises(ValueError):ErrorRef(value)


def test_catalog_import_does_not_load_runtime_or_optional_backends():
    code = '''import json,sys
from stratbox.shared.errors import standard_error_catalog
standard_error_catalog()
print(json.dumps(sorted(name for name in sys.modules if name.split('.')[0] in {'numpy','pandas','openpyxl','highspy','requests'} or name.startswith('stratbox.core'))))'''
    result = subprocess.run([sys.executable,'-c',code],capture_output=True,text=True,check=True)
    assert json.loads(result.stdout)==[]
