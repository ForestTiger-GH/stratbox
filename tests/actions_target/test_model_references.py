"""Shared projection rules do not make a local binding portable."""
import ast
from pathlib import Path

import pytest

from stratbox.actions.model.contracts import PortContract, SemanticPredicate, canonical_input_refs
from stratbox.actions.model.graph import ControlInput
from stratbox.actions.model.references import CanonicalValueRef
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.portable import validate_portable_tree
from stratbox.shared.data.codecs.schema import CodecError, semantic_type_id
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors import StratboxTypeError, StratboxValueError


def test_local_body_reference_and_portable_occurrence_have_distinct_roles():
    accepted = AcceptedUseRef('stream', 'occurrence', 'value')
    binding = CanonicalValueRef(accepted, 'rows.0')
    generic = PortContract('value')
    assert canonical_input_refs(accepted, generic) == ()
    assert canonical_input_refs(binding, generic) == (accepted,)
    assert semantic_type_id(type(binding)) == 'runtime:stratbox.actions.model.references:CanonicalValueRef'
    validate_portable_tree(canonical_tree(accepted))
    with pytest.raises(CodecError, match='codec.type_not_admitted'):
        validate_portable_tree(canonical_tree(binding))
    with pytest.raises(StratboxTypeError, match='evidence.accepted_use_invalid'):
        CanonicalValueRef('occurrence')


@pytest.mark.parametrize('path', ['data._private', '.key', 'values.01', 'rows.-1', 'rows..cell'])
def test_all_projection_consumers_reject_the_same_invalid_path(path):
    accepted = AcceptedUseRef('stream', 'occurrence', 'value')
    for build in (lambda: SemanticPredicate(path), lambda: ControlInput(accepted, path),
                  lambda: CanonicalValueRef(accepted, path)):
        with pytest.raises(StratboxValueError, match='predicate.invalid_path'):
            build()


def test_action_models_do_not_depend_on_the_plan_or_its_locators():
    source = Path(__file__).resolve().parents[2] / 'src/stratbox/actions/model'
    for path in source.rglob('*.py'):
        for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
            if isinstance(node, ast.ImportFrom):
                names = [(node.module or '')]
                if node.level == 2:
                    names += [alias.name for alias in node.names]
                    assert 'plan' not in names and not names[0].startswith('plan.'), path
            elif isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                names = [node.value]
            else:
                continue
            assert not any(name == 'stratbox.actions.plan' or name.startswith('stratbox.actions.plan.')
                           for name in names), path
