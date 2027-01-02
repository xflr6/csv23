"""Register custom CSV data format(s) for use the stdlib csv module.

References:
    - https://docs.python.org/3/library/csv.html#dialects-and-formatting-parameters
"""

import csv

__all__ = ['AsciiDelimited']


def register_dialect_cls(*, name: str):
    assert name.isidentifier()

    def decorate(cls):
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

    # NOTE: ignored by stdlib csv.reader
    # Cf. https://docs.python.org/3/library/csv.html#csv.Dialect.lineterminator
    lineterminator = '\x1e'  # https://en.wikipedia.org/wiki/Record_separator

    quoting = csv.QUOTE_NONE

    strict = True
