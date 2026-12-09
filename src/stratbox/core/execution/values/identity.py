"""Content identities of trusted callable code and its reachable helpers."""
from stratbox.shared.errors import StratboxTypeError
from types import BuiltinFunctionType, CodeType, FunctionType, ModuleType

from stratbox.shared.data.codecs.identity import fingerprint


def _code(code):
    constants = tuple(_code(item) if isinstance(item, CodeType) else item
        for index, item in enumerate(code.co_consts) if not (index == 0 and isinstance(item, str)))
    return (code.co_code, constants, code.co_names, code.co_varnames, code.co_freevars,
        code.co_cellvars, code.co_argcount, code.co_posonlyargcount, code.co_kwonlyargcount,
        code.co_flags, getattr(code, 'co_exceptiontable', b''))


def _module_root(name):
    if not isinstance(name, str):
        raise StratboxTypeError('reuse.opaque_callable_state')
    return str.partition(name, '.')[0]


def code_identity(method):
    """Fingerprint the already selected callable."""
    # A callable object's class name does not identify its captured state.
    # The caller disables reuse when an exact implementation identity is absent.
    # This covers bound methods and functools.partial as well as callable objects.
    if not isinstance(method, FunctionType):
        if (not isinstance(method, BuiltinFunctionType)
                or getattr(method, '__self__', None) is not None
                and not isinstance(method.__self__, ModuleType)):
            raise StratboxTypeError('reuse.opaque_callable_state')
    root = _module_root(getattr(method, '__module__', None))
    seen, records = set(), []
    def visit(function):
        if not isinstance(function, FunctionType) or id(function) in seen: return
        seen.add(id(function))
        closure = []
        for cell in function.__closure__ or ():
            try:
                value = cell.cell_contents
                if not isinstance(value, FunctionType): closure.append(value)
            except ValueError: pass
        records.append((function.__module__, function.__qualname__, _code(function.__code__),
            fingerprint((function.__defaults__, function.__kwdefaults__, tuple(closure)))))
        for name in function.__code__.co_names:
            dependency = function.__globals__.get(name)
            if isinstance(dependency, FunctionType) and _module_root(dependency.__module__) in {"stratbox", root}:
                visit(dependency)
            elif isinstance(dependency, ModuleType) and _module_root(vars(dependency).get('__name__')) in {"stratbox", root}:
                for attribute in function.__code__.co_names:
                    visit(vars(dependency).get(attribute))
        wrapped = getattr(function, "__wrapped__", None)
        visit(wrapped)
        for cell in function.__closure__ or ():
            try: visit(cell.cell_contents)
            except ValueError: pass
    visit(method)
    return fingerprint(tuple(sorted(records))) if records else fingerprint((getattr(method,"__module__",""), getattr(method,"__qualname__",type(method).__qualname__)))
