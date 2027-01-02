from collections.abc import Callable
import functools
import itertools
from typing import Any, TypeAlias, TypeVar

from ._common import Mode, RowType

__all__ = ['register_reader',
           'register_writer',
           'get',
           'get_reader',
           'get_writer',
           'make_reader',
           'make_writer']

LineType: TypeAlias = type[str] | type[bytes]

DispatchKey: TypeAlias = tuple[Mode, RowType, LineType]

_FuncT = TypeVar('_FuncT', bound=Callable[..., Any])

REGISTRY: dict[DispatchKey, Callable[..., Any]] = {}

MODE: tuple[Mode, Mode] = ('r', 'w')
ROWTYPE: tuple[RowType, RowType, RowType] = ('list', 'dict', 'namedtuple')
LINE_TYPE: tuple[type[str], type[bytes]] = (str, bytes)

KEYS: set[DispatchKey] = set(itertools.product(MODE, ROWTYPE, LINE_TYPE))


def register(mode: Mode, /, rowtype: RowType, line_type: LineType) -> Callable[[_FuncT], _FuncT]:
    key: DispatchKey = (mode, rowtype, line_type)
    assert key in KEYS
    assert key not in REGISTRY

    def decorate(func: _FuncT) -> _FuncT:
        assert callable(func)
        REGISTRY[key] = func
        return func

    return decorate


register_reader = functools.partial(register, 'r')
register_writer = functools.partial(register, 'w')


def get(mode: Mode, /, rowtype: RowType, line_type: LineType, **kwargs: Any) -> Callable[..., Any]:
    try:
        func = REGISTRY[mode, rowtype, line_type]
    except (KeyError, TypeError):
        assert mode in MODE and line_type in LINE_TYPE
        raise ValueError(f'invalid/unsupported {rowtype=}')
    return functools.partial(func, **kwargs) if kwargs else func


get_reader = functools.partial(get, 'r')
get_writer = functools.partial(get, 'w')


def make(mode: Mode, stream: Any, /, rowtype: RowType, line_type: LineType, **kwargs: Any) -> Any:
    reader_or_writer = get(mode, rowtype, line_type)
    assert (line_type is bytes) == ('encoding' in kwargs)
    return reader_or_writer(stream, **kwargs)


make_reader = functools.partial(make, 'r')
make_writer = functools.partial(make, 'w')
