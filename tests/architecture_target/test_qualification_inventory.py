"""Qualification evidence must preserve inconvenient and dynamic source facts."""
import ast
from pathlib import Path
import re

from scripts.compare_prepared_plans import differences, normalized
from scripts.qualification_inventory import _walk_specs, scan


def scanned(tmp_path, source):
    path = tmp_path / 'src' / 'stratbox' / 'fixture.py'
    path.parent.mkdir(parents=True)
    path.write_text(source)
    return scan(tmp_path, {'fixture.failure'})


def test_every_raise_is_retained_and_exception_text_is_not_a_typed_emitter(tmp_path):
    source = '''
def operation(code):
    if code:
        raise StratboxValueError('fixture.failure', context={'basis': 7})
    try:
        raise ValueError('fixture.failure')
    except ValueError:
        raise
    raise StratboxValueError(code)
'''
    inventory = scanned(tmp_path, source)
    sites = [site for site in inventory['error_sites'] if site['site_kind'] == 'raise']
    assert len(sites) == sum(isinstance(node, ast.Raise) for node in ast.walk(ast.parse(source)))
    typed = next(site for site in sites if site['codes'])
    assert typed['codes'] == ['fixture.failure']
    assert typed['context']['fields'] == ['basis']
    assert typed['conditions'] == [{'kind':'guard','expression':'code','branch':'true'}]
    builtin = next(site for site in sites if site['factory'] == 'ValueError')
    assert builtin['codes'] == []
    assert builtin['candidate_codes'] == ['fixture.failure']
    assert any(site['classification'] == 'propagated_exception' for site in sites)
    assert any(site['classification'] == 'dynamic_adapter' and site['code_expression'] == 'code' for site in sites)


def test_normalizer_does_not_inherit_nested_emitter_context_or_claim_its_code(tmp_path):
    inventory = scanned(tmp_path, '''
normalize_exception(StratboxValueError('fixture.failure', context={'basis':7}))
''')
    emitter = next(site for site in inventory['error_sites'] if site['factory'] == 'StratboxValueError')
    normalizer = next(site for site in inventory['error_sites'] if site['factory'] == 'normalize_exception')
    assert emitter['codes'] == ['fixture.failure']
    assert emitter['context']['fields'] == ['basis']
    assert normalizer['codes'] == []
    assert normalizer['classification'] == 'dynamic_adapter'


def test_bare_exception_class_establishes_a_native_failure_while_reraises_propagate(tmp_path):
    inventory = scanned(tmp_path, '''
def operation(error):
    raise ValueError
    raise error
    raise
''')
    sites = {site['factory']: site for site in inventory['error_sites'] if site['site_kind'] == 'raise'}
    assert sites['ValueError']['classification'] == 'builtin_or_external'
    assert sites['ValueError']['codes'] == []
    assert sites['error']['classification'] == 'propagated_exception'
    assert sites['reraise']['classification'] == 'propagated_exception'


def test_helper_code_position_and_unknown_predicate_reference_are_preserved(tmp_path):
    inventory = scanned(tmp_path, '''
def require(condition, reason):
    if not condition:
        raise StratboxValueError(reason)
require(False, 'fixture.failure')
SemanticPredicate(path='value', code='fixture.unregistered')
''')
    helper = next(site for site in inventory['error_sites'] if site['factory'] == 'require')
    assert helper['codes'] == ['fixture.failure']
    assert helper['code_expression'] == "'fixture.failure'"
    assert inventory['error_references'][0]['codes'] == ['fixture.unregistered']


def test_assessment_collectors_and_facts_are_not_claimed_as_occurrence_factories(tmp_path):
    inventory = scanned(tmp_path, '''
def reject(target, code):
    target.append(code)
reject(errors, 'fixture.failure')
ProcessingFinding('fixture.failure', 'warning', 1, 'Observed input')
writer._fact(run, 'output.reported', value=7)
''')
    assert not inventory['error_sites']
    assert {item['role'] for item in inventory['non_error_findings']} == {
        'failure_reference_collection','processing_finding','journal_fact'}
    assert all(item['policy'] for item in inventory['non_error_findings'])


def test_shared_method_bindings_keep_every_domain_path():
    from stratbox.actions.model import CommandSpec, MethodRef
    shared = CommandSpec(MethodRef('operator:neg'))
    bindings = list(_walk_specs({'first':shared,'second':shared}))
    assert [path for path, _ in bindings] == ['.first','.second']
    assert all(spec is shared for _, spec in bindings)


def test_plan_normalization_preserves_changed_effects_obligations_targets_and_guards():
    before = {'type':'PreparedPlan','capability_id':'operation.fixture','fingerprint':'old',
        'target':'A','required_effects':['save'],'effects':['write'],
        'input_guards':[{'required':False}], 'contract':{'diagnostic_contract':'business-value'}}
    after = {'type':'PreparedPlan','action_id':'operation.fixture','fingerprint':'new',
        'target':'B','required_effects':[],'effects':[],
        'input_guards':[{'required':True}], 'contract':{'diagnostic_contract':'changed-business-value'},
        'diagnostic_contract':{'direct':[]}}
    delta = differences(normalized(before, compact=True), normalized(after, compact=True))
    assert {item['path'] for item in delta} == {'/target','/required_effects','/effects',
        '/input_guards/0/required','/contract/diagnostic_contract'}
    assert 'diagnostic_contract' in normalized(after)


def test_repository_inventory_raise_count_is_complete():
    root = Path(__file__).resolve().parents[2]
    from stratbox.shared.errors import standard_error_catalog
    inventory = scan(root, standard_error_catalog())
    expected = 0
    for scope in (root / 'src' / 'stratbox', root / 'examples'):
        for path in scope.rglob('*.py'):
            relative = path.relative_to(root).as_posix()
            if '/errors/definitions/' not in relative and not re.fullmatch(r'src/stratbox/domains/(?:russia|world)/[^/]+/errors.py', relative):
                expected += sum(isinstance(node, ast.Raise) for node in ast.walk(ast.parse(path.read_text())))
    assert sum(site['site_kind'] == 'raise' for site in inventory['error_sites']) == expected


def test_constructor_keyword_projection_uses_the_actual_forwarded_context(tmp_path):
    inventory = scanned(tmp_path, '''
class CodecError(StratboxError):
    def __init__(self, code, *, type_id=None, schema=None, ignored=None):
        unrelated = ("ignored", ignored)
        context = {key: value for key, value in (("type_id", type_id), ("schema", schema))
                   if isinstance(value, (str, int))}
        super().__init__(code, context=context)
raise CodecError('fixture.failure', type_id='value.fixture', schema=2, ignored='private')
''')
    site = next(item for item in inventory['error_sites'] if item['site_kind'] == 'raise')
    assert site['codes'] == ['fixture.failure']
    assert site['context']['fields'] == ['schema', 'type_id']
    assert not site['context']['dynamic']
    assert site['context']['projection']


def test_local_typed_factory_requires_an_explicit_terminal_typed_return(tmp_path):
    inventory = scanned(tmp_path, '''
def operation():
    def refused(additional=0):
        return StratboxValueError('fixture.failure', context={'basis':additional})
    def maybe_refused(condition):
        if condition:
            return StratboxValueError('fixture.failure')
    raise refused(7)
    raise maybe_refused(True)
''')
    sites = {item['factory']: item for item in inventory['error_sites'] if item['site_kind'] == 'raise'}
    assert sites['refused']['codes'] == ['fixture.failure']
    assert sites['refused']['local_typed_factory']
    assert not sites['refused']['typed_exception_class']
    assert not sites['maybe_refused']['codes']


def test_nested_stage_and_condition_are_not_error_codes(tmp_path):
    inventory = scanned(tmp_path, """
def operation(error):
    if error:
        raise ExecutionFailure(self.failure(error, stage='admission.instance'))
    raise ExecutionFailure('fixture.failure' if error == 'control.guard' else ErrorRef('fixture.other'))
""")
    nested, conditional = sorted((site for site in inventory['error_sites'] if site['site_kind'] == 'raise'),
                                 key=lambda site: site['line'])
    assert nested['candidate_codes'] == [] and nested['classification'] == 'dynamic_adapter'
    assert 'admission.instance' in nested['code_expression']
    assert conditional['candidate_codes'] == ['fixture.failure', 'fixture.other']
    assert conditional['codes'] == ['fixture.failure']


def test_cycle_helper_is_checked_at_the_code_argument(tmp_path):
    inventory = scanned(tmp_path, """
def _acyclic(edges, code):
    if edges:
        raise StratboxValueError(code)

_acyclic({'node.id': set()}, 'fixture.failure')
""")
    site = next(site for site in inventory['error_sites'] if site['factory'] == '_acyclic')
    assert site['candidate_codes'] == site['codes'] == ['fixture.failure']
