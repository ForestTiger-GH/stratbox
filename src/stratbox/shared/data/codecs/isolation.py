"""Owned payload measurement, scientific cell counts and private reader copies."""
from stratbox.shared.errors import StratboxValueError
from dataclasses import fields, is_dataclass
from array import array
from collections import deque
from collections.abc import Mapping
import sys
import re
from types import MemberDescriptorType, MappingProxyType
from datetime import date,datetime,time,timedelta
from decimal import Decimal
from enum import Enum


_COPY_BUDGET = object()
# Only exact, attribute-free types can avoid the generic slot/attribute walk.
# Subclasses can carry additional data and must still pass through it.
_SCALARS = (str, int, float, bool, type(None), Decimal, date, datetime, time)
_LEAVES = (*_SCALARS, bytes, complex, timedelta, range, object, re.Pattern)


def is_shared_leaf(value):
    """True for exact immutable leaves that isolation retains by reference."""
    cls = type(value)
    return type(cls) is type and cls in _LEAVES


class _CopyBudget:
    def __init__(self, max_bytes, max_nodes=1000000):
        self.remaining, self.nodes = max_bytes, max_nodes

    def reserve(self, value):
        self.nodes -= 1
        if self.nodes < 0:
            raise StratboxValueError('value.copy_object_limit')
        if type(value).__module__.startswith('numpy') and hasattr(value, 'nbytes'):
            amount = int(value.nbytes) + 64
        elif type(value).__module__.startswith('pandas') and hasattr(value, 'memory_usage'):
            usage = value.memory_usage(deep=False)
            amount = int(usage.sum() if hasattr(usage, 'sum') else usage) + 256
        elif isinstance(value, Mapping):
            amount = 64 + len(value) * 48
        elif isinstance(value, (tuple, list, set, frozenset)):
            amount = 64 + len(value) * 16
        else:
            amount = sys.getsizeof(value) + 16
        self.remaining -= amount
        if self.remaining < 0:
            raise StratboxValueError('value.copy_bytes_limit')



def copy_memo(max_bytes):
    return {_COPY_BUDGET: _CopyBudget(max_bytes)}



def measure_size(value, seen=None):
    seen = set() if seen is None else seen
    if id(value) in seen:
        return 0
    seen.add(id(value))
    cls = type(value)
    if type(cls) is type and cls in _SCALARS:
        return sys.getsizeof(value)
    if isinstance(value, (bytes, bytearray)):
        return len(value)
    if isinstance(value, memoryview):
        return value.nbytes
    if type(value).__module__.startswith('numpy') and type(value).__name__ == 'ndarray':
        return int(value.nbytes) + (sum(measure_size(item, seen) for item in value.flat)
            if value.dtype.hasobject else 0)
    if isinstance(value, Mapping):
        return sys.getsizeof(value) + sum(measure_size(k, seen) + measure_size(x, seen) for k, x in value.items())
    if isinstance(value, (tuple, list)):
        return sys.getsizeof(value) + sum(measure_size(x, seen) for x in value)
    if isinstance(value,(set,frozenset)):
        return sys.getsizeof(value)+sum(measure_size(x,seen) for x in value)
    if type(value).__module__.startswith('pandas') and hasattr(value, "memory_usage"):
        try:
            usage = value.memory_usage(deep=False)
            total = int(usage.sum() if hasattr(usage, 'sum') else usage)
            if hasattr(value, 'columns'):
                for position, dtype in enumerate(value.dtypes):
                    if dtype.kind == 'O':
                        total += sum(measure_size(item, seen) for item in value.iloc[:, position].array)
            elif value.dtype.kind == 'O':
                total += sum(measure_size(item, seen) for item in value.array)
            if getattr(value.index.dtype, 'kind', None) == 'O':
                total += sum(measure_size(item, seen) for item in value.index)
            return total
        except Exception:
            pass
    if is_dataclass(value) and not isinstance(value,type):
        return sys.getsizeof(value) + sum(measure_size(getattr(value, item.name), seen) for item in fields(value))
    total=sys.getsizeof(value)
    if not isinstance(value,type):
        try: attributes=object.__getattribute__(value,'__dict__')
        except AttributeError: attributes=None
        if attributes is not None: total+=measure_size(attributes,seen)
        for cls in type(value).__mro__:
            for name,descriptor in vars(cls).items():
                if isinstance(descriptor,MemberDescriptorType) and name not in {'__dict__','__weakref__'}:
                    try: item=object.__getattribute__(value,name)
                    except AttributeError: continue
                    total+=measure_size(item,seen)
    return total



def cell_count(value, *, _owned=None):
    """Count actual supplied semantic cells, without inferring Cartesian coverage."""
    from stratbox.shared.data.datasets.models import SourceDataset
    from stratbox.shared.data.physical import TableEvidenceSet, WorkbookEvidence
    from stratbox.shared.data.workbook_cells import SelectedWorkbookCells, WorkbookCells, WorkbookCell
    def count(item):
        if _owned is not None and (cells := _owned(item)) is not None:
            return cells
        if is_shared_leaf(item):
            return 0
        if isinstance(item, WorkbookCell):
            return 1
        if isinstance(item, SourceDataset):
            return sum(len(row) for row in item.rows)
        if isinstance(item, WorkbookEvidence):
            return count(item.workbook)
        if isinstance(item, (WorkbookCells, SelectedWorkbookCells)):
            return sum(len(sheet.cells) for sheet in item.sheets)
        if isinstance(item, TableEvidenceSet):
            return sum(count(table) for table in item.tables)
        if isinstance(item, Mapping):
            return sum(count(part) for part in item.values())
        if isinstance(item, (tuple, list)):
            return sum(count(part) if not is_shared_leaf(part) and (
                isinstance(part, (Mapping, tuple, list)) or is_dataclass(part) or hasattr(part, "shape")
            ) else 1 for part in item)
        if hasattr(item, "shape") and len(item.shape) == 2:
            return int(item.shape[0] * item.shape[1])
        if is_dataclass(item) and not isinstance(item, type):
            return sum(count(getattr(item, field.name)) for field in fields(item))
        return 0

    return count(value)


def isolate(value, memo=None, *, max_bytes=None):
    """Give mutable tabular payloads a private owner without copying immutable bytes."""
    memo = (copy_memo(max_bytes) if max_bytes is not None else {}) if memo is None else memo
    if id(value) in memo: return memo[id(value)]
    if type(value) is type or is_shared_leaf(value):
        return value
    if isinstance(value, Enum):
        if type(value.value) not in {str, bytes, bool, int, float, type(None)}:
            raise StratboxValueError('value.mutable_enum_not_admitted')
        return value
    if type(value).__module__.startswith('numpy'):
        import numpy as np
        # NumPy scalars also expose .flat. Numeric/text/time scalar kinds are
        # immutable; structured void scalars and object storage are not.
        if isinstance(value, np.generic) and value.dtype.kind in 'biufcmMSU':
            return value
    if type(value).__module__.startswith('pandas') and type(value).__name__ in {'Timestamp', 'Timedelta', 'Period', 'Interval', 'NaTType', 'NAType'}:
        return value
    # Immutable leaves are retained by reference, so repeated labels and small
    # scalar cells do not spend the copy budget or its compound-object limit.
    if _COPY_BUDGET in memo:
        memo[_COPY_BUDGET].reserve(value)
    if isinstance(value, (array, deque)):
        # Unsupported native container semantics must not bypass recursive
        # ownership, staged-reference discovery or the portable value boundary.
        raise StratboxValueError('value.native_container_not_admitted', context={"subject": type(value).__name__})
    if isinstance(value,bytearray):
        result = bytearray(value); memo[id(value)] = result; return result
    if isinstance(value,memoryview):
        result = memoryview(value.tobytes()).cast(value.format,shape=value.shape)
        memo[id(value)] = result; return result
    if type(value).__module__.startswith('pandas') and hasattr(value, 'memory_usage') and hasattr(value, 'copy'):
        # Pandas deep-copy owns numeric blocks and object cells below. Axis
        # labels must belong to its admitted scalar vocabulary; arbitrary
        # mutable hashable labels otherwise remain aliased inside Index.
        from stratbox.shared.data.codecs.frames import _axis_value
        try:
            _axis_value(value.index)
            if hasattr(value, 'columns'):
                _axis_value(value.columns)
        except (TypeError, ValueError) as error:
            raise StratboxValueError('value.axis_not_admitted') from error
        result = value.copy(deep=True); memo[id(value)] = result
        if hasattr(result,"columns"):
            for position,dtype in enumerate(result.dtypes):
                if dtype.kind == "O":
                    for index, cell in enumerate(value.iloc[:, position].array):
                        private = isolate(cell, memo)
                        if private is not cell:
                            result.iat[index, position] = private
        elif getattr(result.dtype,"kind",None) == "O":
            for index, cell in enumerate(value.array):
                private = isolate(cell, memo)
                if private is not cell:
                    result.iat[index] = private
        return result
    if type(value).__module__.startswith("numpy") and type(value).__name__ == "ndarray":
        result = value.copy(order="K"); memo[id(value)] = result
        if result.dtype.hasobject:
            for index in range(result.size): result.flat[index] = isolate(result.flat[index],memo)
        return result
    if isinstance(value, Mapping):
        result = {}; memo[id(value)] = result
        result.update({isolate(key, memo): isolate(item, memo) for key, item in value.items()})
        if isinstance(value, MappingProxyType):
            result = MappingProxyType(result); memo[id(value)] = result
        return result
    if isinstance(value, tuple):
        result = tuple(isolate(item, memo) for item in value); memo[id(value)] = result; return result
    if isinstance(value, list):
        result = []; memo[id(value)] = result
        result.extend(isolate(item, memo) for item in value); return result
    if isinstance(value,(set,frozenset)):
        result=type(value)(isolate(item,memo) for item in value)
        memo[id(value)]=result
        return result
    if is_dataclass(value) and not isinstance(value,type):
        result = object.__new__(type(value)); memo[id(value)] = result
        for item in fields(value):
            object.__setattr__(result, item.name, isolate(getattr(value, item.name), memo))
        return result
    if type(value).__module__ not in {"builtins","datetime","decimal","enum","zoneinfo"}:
        try: attributes = object.__getattribute__(value,"__dict__")
        except AttributeError: attributes = None
        slots = [(name,descriptor) for cls in type(value).__mro__ for name,descriptor in vars(cls).items()
            if isinstance(descriptor,MemberDescriptorType) and name not in {"__dict__","__weakref__"}]
        if attributes or slots:
            try: result = object.__new__(type(value))
            except TypeError: raise StratboxValueError("value.opaque_owner_not_admitted") from None
            memo[id(value)] = result
            if attributes is not None:
                for name,item in attributes.items(): object.__setattr__(result,name,isolate(item,memo))
            for name,_ in slots:
                try: item = object.__getattribute__(value,name)
                except AttributeError: continue
                object.__setattr__(result,name,isolate(item,memo))
            return result
    if type(value).__module__ in {'zoneinfo', 'datetime'}:
        return value
    raise StratboxValueError('value.opaque_owner_not_admitted', context={"subject": type(value).__name__})

