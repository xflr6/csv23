import functools
import itertools

__all__ = ['register_reader',
           'register_writer',
           'get_csv_func',
           'get_reader',
           'get_writer']

REGISTRY = {}

MODE = ('r', 'w')
ROWTYPE = ('list', 'dict', 'namedtuple')
LINE_TYPE = (str, bytes)

KEYS = set(itertools.product(MODE, ROWTYPE, LINE_TYPE))


def register(mode, rowtype, line_type):
    key = (mode, rowtype, line_type)
    assert key in KEYS
    assert key not in REGISTRY

    def decorate(cls):
        assert callable(cls)
        REGISTRY[key] = cls
        return cls

    return decorate


(register_reader,
 register_writer) = (functools.partial(register, m) for m in MODE)


def get_csv_func(mode, rowtype, line_type):
    try:
        return REGISTRY[mode, rowtype, line_type]
    except (KeyError, TypeError):
        assert mode in MODE and line_type in LINE_TYPE
        raise ValueError(f'invalid/unsupported {rowtype=}')


(get_reader,
 get_writer) = (functools.partial(get_csv_func, m) for m in MODE)
