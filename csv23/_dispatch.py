import functools
import itertools

__all__ = ['register_reader',
           'register_writer',
           'get_reader',
           'get_writer']

REGISTRY = {}

KIND = ('reader', 'writer')
ROWTYPE = ('list', 'dict', 'namedtuple')
LINETYPE = ('bytes', 'text')

KEYS = set(itertools.product(KIND, ROWTYPE, LINETYPE))


def register(kind, rowtype, linetype, second_linetype=None):
    keys = ([(kind, rowtype, linetype)]
            + ([(kind, rowtype, second_linetype)] if second_linetype is not None
               else []))
    for k in keys:
        assert k in KEYS
        assert k not in REGISTRY

    def decorate(cls):
        assert callable(cls)
        for k in keys:
            REGISTRY[k] = cls
        return cls

    return decorate


(register_reader,
 register_writer) = (functools.partial(register, k) for k in KIND)


def get(kind, rowtype, linetype):
    try:
        return REGISTRY[kind, rowtype, linetype]
    except (KeyError, TypeError):
        assert kind in KIND and linetype in LINETYPE
        raise ValueError(f'invalid/unsupported {rowtype=}')


(get_reader,
 get_writer) = (functools.partial(get, k) for k in KIND)
