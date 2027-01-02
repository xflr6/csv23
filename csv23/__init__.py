"""Python 3 drop-in for stdlib csv with added features and convenience functions."""

from collections.abc import Generator
from csv import (QUOTE_MINIMAL, QUOTE_ALL, QUOTE_NONNUMERIC, QUOTE_NONE,
                 Error,
                 Dialect, excel, excel_tab, unix_dialect,
                 Sniffer,
                 list_dialects, get_dialect,
                 register_dialect, unregister_dialect,
                 field_size_limit)
from typing import Any, Literal, overload

from .shortcuts import read_csv, write_csv
from .openers import open_csv, open_reader, open_writer
from .readers import reader, DictReader, NamedTupleReader
from .writers import writer, DictWriter, NamedTupleWriter

from ._common import DIALECT, ROWTYPE, ENCODING, DialectLike, OpenFile, RowType

__all__ = ['read_csv', 'write_csv',
           'iterrows',
           'open_csv', 'open_reader', 'open_writer',
           'reader', 'writer',
           'DictReader', 'DictWriter',
           'NamedTupleReader', 'NamedTupleWriter']

__all__ += ['QUOTE_MINIMAL', 'QUOTE_ALL', 'QUOTE_NONNUMERIC', 'QUOTE_NONE',
            'Error',
            'Dialect', 'excel', 'excel_tab', 'unix_dialect',
            'Sniffer',
            'list_dialects', 'get_dialect',
            'register_dialect', 'unregister_dialect',
            'field_size_limit']

__title__ = 'csv23'
__version__ = '0.4.3.dev0'
__author__ = 'Sebastian Bank <sebastian.bank@uni-leipzig.de>'
__license__ = 'MIT, see LICENSE.txt'
__copyright__ = 'Copyright (c) 2018-2026 Sebastian Bank'


@overload
def iterrows(filename: OpenFile,
             encoding: str | None = ...,
             dialect: DialectLike = ...,
             rowtype: Literal['list'] = ...,
             **fmtparams: Any) -> Generator[list[str], None, None]:
    ...


@overload
def iterrows(filename: OpenFile,
             encoding: str | None = ...,
             dialect: DialectLike = ..., *,
             rowtype: Literal['dict'],
             **fmtparams: Any) -> Generator[dict[str | Any, str | Any], None, None]:
    ...


@overload
def iterrows(filename: OpenFile,
             encoding: str | None,
             dialect: DialectLike,
             rowtype: Literal['dict'],
             **fmtparams: Any) -> Generator[dict[str | Any, str | Any], None, None]:
    ...


@overload
def iterrows(filename: OpenFile,
             encoding: str | None = ...,
             dialect: DialectLike = ..., *,
             rowtype: Literal['namedtuple'],
             **fmtparams: Any) -> Generator[tuple[str, ...], None, None]:
    ...


@overload
def iterrows(filename: OpenFile,
             encoding: str | None,
             dialect: DialectLike,
             rowtype: Literal['namedtuple'],
             **fmtparams: Any) -> Generator[tuple[str, ...], None, None]:
    ...


@overload
def iterrows(filename: OpenFile,
             encoding: str | None = ...,
             dialect: DialectLike = ...,
             rowtype: RowType = ...,
             **fmtparams: Any) -> Generator[Any, None, None]:
    ...


def iterrows(filename: OpenFile, encoding: str | None = ENCODING,
             dialect: DialectLike = DIALECT, rowtype: RowType = ROWTYPE,
             **fmtparams: Any) -> Generator[Any, None, None]:
    r"""Iterator yielding rows from a CSV file (closed on exaustion or error).

    Args:
        filename: File (name) argument for the :func:`py3:open` call.
        encoding (str): Name of the encoding used to decode the file content.
        dialect: CSV dialect argument for :func:`csv23.reader`.
        rowtype (str):
            ``'list'`` for ``list`` rows,
            ``'dict'`` for :class:`py:dict` rows,
            ``'namedtuple'`` for :func:`py:collections.namedtuple` rows.
        \**fmtparams: Keyword arguments (formatting parameters) for the
            :func:`csv23.reader`.

    Yields:
        ``list``, :class:`py:dict`, or :func:`py:collections.namedtuple`:
        The next row from the CSV file.

    >>> for row in iterrows('spam.csv', encoding='utf-8'):  # doctest: +SKIP
    ...     print(row)
    ...     break
    ['Wonderful Spam', 'Lovely Spam']

    >>> rows = iterrows('spam.csv', encoding='utf-8')  # doctest: +SKIP
    >>> next(rows)  # doctest: +SKIP
    ['Wonderful Spam', 'Lovely Spam']
    >>> rows.close()  # doctest: +SKIP

    Notes:
        - The rows are ``list`` or :class:`py:dict` of :func:`py:unicode` strings (PY3: :class:`py3:str`).
        - The underlying opened file object is closed automatically, i.e.
          on exhaustion, in case of an exception, or by garbage collection.
          To do it manually, call the ``.close()``.method  of the returned generator object.
        - If ``encoding=None`` is given, :func:`py:locale.getpreferredencoding` is used.
        - Under Python 2, an optimized implementation is used for 8-bit encodings
          that are ASCII-compatible (e.g. the default ``'utf-8'``).
    """
    with open_reader(filename, encoding, dialect, rowtype, **fmtparams) as reader:
        yield from reader
