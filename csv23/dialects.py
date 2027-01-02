from collections.abc import Callable
import csv
from typing import TypeVar

__all__ = ['AsciiDelimited']

_DialectT = TypeVar('_DialectT', bound=type[csv.Dialect])


def register_dialect_cls(*, name: str) -> Callable[[_DialectT], _DialectT]:
    assert name.isidentifier()

    def decorate(cls: _DialectT) -> _DialectT:
        assert issubclass(cls, csv.Dialect)
        csv.register_dialect(name, cls)
        return cls

    return decorate


@register_dialect_cls(name='ascii')
class AsciiDelimited(csv.Dialect):
    """https://en.wikipedia.org/wiki/Delimiter#ASCII_Delimited_Text"""

    delimiter = '\x1f'  # https://en.wikipedia.org/wiki/Unit_separator

    quotechar = escapechar = None

    doublequote = False

    skipinitialspace = False

    lineterminator = '\x1e'  # https://en.wikipedia.org/wiki/Record_separator

    quoting = csv.QUOTE_NONE

    strict = True
