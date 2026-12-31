"""Convenience context managers."""

import contextlib
import functools

from ._common import DIALECT, ROWTYPE, ENCODING, none_encoding
from ._dispatch import get_reader, get_writer

__all__ = ['open_reader',
           'open_writer']

OPEN_FUNCS = {}

MODES = ('r', 'w')


def register_open_func(*, mode: str):
    assert mode in MODES
    assert mode not in OPEN_FUNCS

    def decorate(func):
        assert callable(func)
        OPEN_FUNCS[mode] = func
        return func

    return decorate


def open_csv(filename, mode='r',
             encoding=ENCODING, dialect=DIALECT, rowtype=ROWTYPE,
             **fmtparams):
    r"""Context manager returning a CSV reader/writer (closing the file on exit).

    Args:
        filename: File (name) argument for the :func:`py3:open` call.
        mode (str): ``'r'`` for a :func:`csv23.reader`, ``'w'`` for a :func:`csv23.writer`.
        encoding (str): Name of the encoding used to de/encode the file content.
        dialect: CSV dialect argument for the :func:`csv23.reader`/:func:`csv23.writer`.
        rowtype (str):
            ``'list'`` for a :func:`csv23.reader`/:func:`csv23.writer`,
            ``'dict'`` for a :class:`csv23.DictReader`/:class:`csv23.DictWriter`,
            ``'namedtuple'`` for a :class:`csv23.NamedTupleReader`/:class:`csv23.NamedTupleWriter`.
        \**fmtparams: Keyword arguments (formatting parameters) for the
            :func:`csv23.reader`/:func:`csv23.writer` (must include
            ``fieldnames`` if ``mode='w'`` and ``rowtype='dict'``).

    Returns:
        A context manager returning a Python 3 :func:`py3:csv.reader`/:func:`py3:csv.writer` stand-in when entering.

    >>> row = ['Wonderful Spam', 'Lovely Spam']
    >>> with open_csv('spam.csv', mode='w') as writer:  # doctest: +SKIP
    ...     writer.writerow(row)
    >>> with open_csv('spam.csv') as reader:  # doctest: +SKIP
    ...     assert list(reader) == [row]

    Raises:
        TypeError: With ``mode='w'`` and ``rowtype='dict'`` but missing ``fieldnames`` keyword argument.

    Notes:
        - The ``reader``/``writer`` yields/expects string values as :func:`py:unicode` strings (PY3: :class:`py3:str`).
        - The underlying opened file object is closed on leaving the ``with``-block.
        - If ``encoding=None`` is given, :func:`py:locale.getpreferredencoding` is used.
        - Under Python 2, an optimized implementation is used for 8-bit encodings
          that are ASCII-compatible (e.g. the default ``'utf-8'``).
    """
    try:
        open_func = OPEN_FUNCS[mode]
    except (KeyError, TypeError):
        raise ValueError(f'invalid {mode=}')
    return open_func(filename, encoding, dialect, rowtype, **fmtparams)


@register_open_func(mode='r')
def open_reader(filename,
                encoding=ENCODING, dialect=DIALECT, rowtype=ROWTYPE,
                **fmtparams):
    r"""Context manager returning a CSV reader (closing the file on exit).

    Args:
        filename: File (name) argument for the :func:`py3:open` call.
        encoding (str): Name of the encoding used to decode the file content.
        dialect: Dialect argument for the :func:`csv23.reader`.
        rowtype (str): ``'list'`` for a :func:`csv23.reader`,
           ``'dict'`` for a :class:`csv23.DictReader`,
           ``'namedtuple'`` for a :class:`csv23.NamedTupleReader`.
        \**fmtparams: Keyword arguments (formatting parameters) for the
            :func:`csv23.reader`.

    Returns:
        A context manager returning a Python 3 :func:`py3:csv.reader` stand-in when entering.

    >>> with open_reader('spam.csv', encoding='utf-8') as reader:  # doctest: +SKIP
    ...     for row in reader:
    ...         print(row)
    ['Spam!', 'Spam!', 'Spam!']
    ['Spam!', 'Lovely Spam!', 'Lovely Spam!']
    >>> reader.line_num  # doctest: +SKIP
    2

    Notes:
        - The reader yields a ``list`` or :class:`py:dict` of :func:`py:unicode` strings (PY3: :class:`py3:str`).
        - The underlying opened file object is closed on leaving the ``with``-block.
        - If ``encoding=None`` is given, :func:`py:locale.getpreferredencoding` is used.
        - Under Python 2, an optimized implementation is used for 8-bit encodings
          that are ASCII-compatible (e.g. the default ``'utf-8'``).
    """
    if encoding is None:
        encoding = none_encoding()
    return _open_csv_file(filename, {'mode': 'r', 'encoding': encoding},
                          csv_func=functools.partial(get_reader(rowtype, str),
                                                     dialect=dialect,
                                                     **fmtparams))


@register_open_func(mode='w')
def open_writer(filename,
                encoding=ENCODING, dialect=DIALECT, rowtype=ROWTYPE,
                **fmtparams):
    r"""Context manager returning a CSV writer (closing the file on exit).

    Args:
        filename: File (name) argument for the :func:`py3:open` call.
        encoding (str): Name of the encoding used to encode the output lines.
        dialect: Dialect argument for the :func:`csv23.writer`.
        rowtype (str): ``'list'`` for a :func:`csv23.writer`,
            ``'dict'`` for a :class:`csv23.DictWriter`,
            ``'namedtuple'`` for a :class:`csv23.NamedTupleWriter`.
        \**fmtparams: Keyword arguments (formatting parameters) for the
            :func:`csv23.writer` (must include ``fieldnames`` with
            ``rowtype='dict'``).

    Returns:
        A context manager returning a Python 3 :func:`py3:csv.writer` stand-in when entering.

    >>> with open_writer('spam.csv', encoding='utf-8') as writer:  # doctest: +SKIP
    ...     writer.writerow(['Spam!', 'Spam!', 'Spam!'])
    ...     writer.writerow(['Spam!', 'Lovely Spam!', 'Lovely Spam!'])

    Raises:
        TypeError: With ``rowtype='dict'`` but missing ``fieldnames`` keyword argument.

    Notes
        - The writer expects string values as :func:`py:unicode` strings (PY3: :class:`py3:str`).
        - The underlying opened file object is closed on leaving the ``with``-block.
        - If ``encoding=None`` is given, :func:`py:locale.getpreferredencoding` is used.
        - Under Python 2, an optimized implementation is used for 8-bit encodings
          that are ASCII-compatible (e.g. the default ``'utf-8'``).
    """
    if encoding is None:
        encoding = none_encoding()
    if rowtype == 'dict' and 'fieldnames' not in fmtparams:
        raise TypeError("open_writer(rowtype='dict') requires a 'fieldnames' "
                        "keyword argument to be passed to csv.DictWriter")
    return _open_csv_file(filename, {'mode': 'w', 'encoding': encoding},
                          csv_func=functools.partial(get_writer(rowtype, str),
                                                     dialect=dialect,
                                                     **fmtparams))


@contextlib.contextmanager
def _open_csv_file(filename, open_kwargs, csv_func):
    """open() context manager returning csv_func(<file>, **csv_func_kwargs)."""
    with open(filename, newline='', **open_kwargs) as f:
        yield csv_func(f)
