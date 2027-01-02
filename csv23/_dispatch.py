import functools
import itertools

__all__ = ['register_reader',
           'register_writer',
           'get',
           'get_reader',
           'get_writer',
           'make_reader',
           'make_writer']

REGISTRY = {}

MODE = ('r', 'w')
ROWTYPE = ('list', 'dict', 'namedtuple')
LINE_TYPE = (str, bytes)

KEYS = set(itertools.product(MODE, ROWTYPE, LINE_TYPE))


def register(mode, /, rowtype, line_type):
    key = (mode, rowtype, line_type)
    assert key in KEYS
    assert key not in REGISTRY

    def decorate(func):
        assert callable(func)
        REGISTRY[key] = func
        return func

    return decorate


(register_reader,
 register_writer) = (functools.partial(register, m) for m in MODE)


def get(mode, /, rowtype, line_type, **kwargs):
    try:
        func = REGISTRY[mode, rowtype, line_type]
    except (KeyError, TypeError):
        assert mode in MODE and line_type in LINE_TYPE
        raise ValueError(f'invalid/unsupported {rowtype=}'
                         f' must be one of {list(ROWTYPE)}')
    return functools.partial(func, **kwargs) if kwargs else func


(get_reader,
 get_writer) = (functools.partial(get, m) for m in MODE)


def make(mode, stream, /, rowtype, line_type, **kwargs):
    reader_or_writer = get(mode, rowtype, line_type)
    assert (line_type is bytes) == ('encoding' in kwargs)
    return reader_or_writer(stream, **kwargs)


(make_reader,
 make_writer) = (functools.partial(make, m) for m in MODE)
