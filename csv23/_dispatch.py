import functools
import itertools

__all__ = ['register_reader',
           'register_writer',
           'get_reader',
           'get_writer']

REGISTRY = {}

KIND = ('reader', 'writer')
ROWTYPE = ('list', 'dict', 'namedtuple')
LINE_TYPE = (str, bytes)

KEYS = set(itertools.product(KIND, ROWTYPE, LINE_TYPE))


def register(kind, rowtype, line_type):
    key = (kind, rowtype, line_type)
    assert key in KEYS
    assert key not in REGISTRY

    def decorate(cls):
        assert callable(cls)
        REGISTRY[key] = cls
        return cls

    return decorate


(register_reader,
 register_writer) = (functools.partial(register, k) for k in KIND)


def get(kind, rowtype, line_type):
    try:
        return REGISTRY[kind, rowtype, line_type]
    except (KeyError, TypeError):
        assert kind in KIND and line_type in LINE_TYPE
        raise ValueError(f'invalid/unsupported {rowtype=}')


(get_reader,
 get_writer) = (functools.partial(get, k) for k in KIND)
