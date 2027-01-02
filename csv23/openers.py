"""Convenience context managers."""

from collections.abc import Callable, Iterator
import contextlib
from typing import Any, IO, Literal, TypeVar, overload

from ._common import DIALECT, ROWTYPE, ENCODING, DialectLike, Mode, OpenFile, RowType, none_encoding
from ._dispatch import MODE, get as get_csv_func
from .readers import CsvReader, DictReader, NamedTupleReader
from .writers import CsvWriter, DictWriter, NamedTupleWriter

__all__ = ['open_csv',
           'open_reader',
           'open_writer']

_T = TypeVar('_T')


@overload
def open_csv(filename: OpenFile, mode: Literal['r'] = ...,
             encoding: str | None = ..., dialect: DialectLike = ...,
             rowtype: Literal['list'] = ...,
             **fmtparams: Any) -> contextlib.AbstractContextManager[CsvReader]:
    ...


@overload
def open_csv(filename: OpenFile, mode: Literal['r'] = ...,
             encoding: str | None = ..., dialect: DialectLike = ..., *,
             rowtype: Literal['dict'],
             **fmtparams: Any) -> contextlib.AbstractContextManager[DictReader]:
    ...


@overload
def open_csv(filename: OpenFile, mode: Literal['r'],
             encoding: str | None, dialect: DialectLike,
             rowtype: Literal['dict'],
             **fmtparams: Any) -> contextlib.AbstractContextManager[DictReader]:
    ...


@overload
def open_csv(filename: OpenFile, mode: Literal['r'] = ...,
             encoding: str | None = ..., dialect: DialectLike = ..., *,
             rowtype: Literal['namedtuple'],
             **fmtparams: Any) -> contextlib.AbstractContextManager[NamedTupleReader]:
    ...


@overload
def open_csv(filename: OpenFile, mode: Literal['r'],
             encoding: str | None, dialect: DialectLike,
             rowtype: Literal['namedtuple'],
             **fmtparams: Any) -> contextlib.AbstractContextManager[NamedTupleReader]:
    ...


@overload
def open_csv(filename: OpenFile, mode: Literal['w'],
             encoding: str | None = ..., dialect: DialectLike = ...,
             rowtype: Literal['list'] = ...,
             **fmtparams: Any) -> contextlib.AbstractContextManager[CsvWriter]:
    ...


@overload
def open_csv(filename: OpenFile, mode: Literal['w'],
             encoding: str | None = ..., dialect: DialectLike = ..., *,
             rowtype: Literal['dict'],
             **fmtparams: Any) -> contextlib.AbstractContextManager[DictWriter]:
    ...


@overload
def open_csv(filename: OpenFile, mode: Literal['w'],
             encoding: str | None, dialect: DialectLike,
             rowtype: Literal['dict'],
             **fmtparams: Any) -> contextlib.AbstractContextManager[DictWriter]:
    ...


@overload
def open_csv(filename: OpenFile, mode: Literal['w'],
             encoding: str | None = ..., dialect: DialectLike = ..., *,
             rowtype: Literal['namedtuple'],
             **fmtparams: Any) -> contextlib.AbstractContextManager[NamedTupleWriter]:
    ...


@overload
def open_csv(filename: OpenFile, mode: Literal['w'],
             encoding: str | None, dialect: DialectLike,
             rowtype: Literal['namedtuple'],
             **fmtparams: Any) -> contextlib.AbstractContextManager[NamedTupleWriter]:
    ...


@overload
def open_csv(filename: OpenFile, mode: Mode = ...,
             encoding: str | None = ..., dialect: DialectLike = ...,
             rowtype: RowType = ...,
             **fmtparams: Any) -> contextlib.AbstractContextManager[Any]:
    ...


def open_csv(filename: OpenFile, mode: Mode = 'r',
             encoding: str | None = ENCODING, dialect: DialectLike = DIALECT,
             rowtype: RowType = ROWTYPE,
             **fmtparams: Any) -> contextlib.AbstractContextManager[Any]:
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
    if mode not in MODE:
        raise ValueError(f'invalid {mode=}')
    if mode == 'w' and rowtype == 'dict' and 'fieldnames' not in fmtparams:
        raise TypeError("open_writer(rowtype='dict') requires a 'fieldnames' "
                        "keyword argument to be passed to csv.DictWriter")
    if encoding is None:
        encoding = none_encoding()
    csv_func = get_csv_func(mode, rowtype, str, dialect=dialect, **fmtparams)
    return _open_csv_file(filename, mode=mode, csv_func=csv_func, encoding=encoding)


@contextlib.contextmanager
def _open_csv_file(filename: OpenFile, /, *, mode: Mode,
                   csv_func: Callable[[IO[str]], _T],
                   encoding: str, newline: str = '') -> Iterator[_T]:
    """open() context manager returning csv_func(<file>, **csv_func_kwargs)."""
    with open(filename, mode=mode, encoding=encoding, newline=newline) as f:
        yield csv_func(f)


@overload
def open_reader(filename: OpenFile,
                encoding: str | None = ..., dialect: DialectLike = ...,
                rowtype: Literal['list'] = ...,
                **fmtparams: Any) -> contextlib.AbstractContextManager[CsvReader]:
    ...


@overload
def open_reader(filename: OpenFile,
                encoding: str | None = ..., dialect: DialectLike = ..., *,
                rowtype: Literal['dict'],
                **fmtparams: Any) -> contextlib.AbstractContextManager[DictReader]:
    ...


@overload
def open_reader(filename: OpenFile,
                encoding: str | None, dialect: DialectLike,
                rowtype: Literal['dict'],
                **fmtparams: Any) -> contextlib.AbstractContextManager[DictReader]:
    ...


@overload
def open_reader(filename: OpenFile,
                encoding: str | None = ..., dialect: DialectLike = ..., *,
                rowtype: Literal['namedtuple'],
                **fmtparams: Any) -> contextlib.AbstractContextManager[NamedTupleReader]:
    ...


@overload
def open_reader(filename: OpenFile,
                encoding: str | None, dialect: DialectLike,
                rowtype: Literal['namedtuple'],
                **fmtparams: Any) -> contextlib.AbstractContextManager[NamedTupleReader]:
    ...


@overload
def open_reader(filename: OpenFile,
                encoding: str | None = ..., dialect: DialectLike = ...,
                rowtype: RowType = ...,
                **fmtparams: Any) -> contextlib.AbstractContextManager[CsvReader | DictReader | NamedTupleReader]:
    ...


def open_reader(filename: OpenFile,
                encoding: str | None = ENCODING, dialect: DialectLike = DIALECT,
                rowtype: RowType = ROWTYPE,
                **fmtparams: Any) -> contextlib.AbstractContextManager[Any]:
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
    return open_csv(filename, mode='r', dialect=dialect, rowtype=rowtype,
                    encoding=encoding, **fmtparams)


@overload
def open_writer(filename: OpenFile,
                encoding: str | None = ..., dialect: DialectLike = ...,
                rowtype: Literal['list'] = ...,
                **fmtparams: Any) -> contextlib.AbstractContextManager[CsvWriter]:
    ...


@overload
def open_writer(filename: OpenFile,
                encoding: str | None = ..., dialect: DialectLike = ..., *,
                rowtype: Literal['dict'],
                **fmtparams: Any) -> contextlib.AbstractContextManager[DictWriter]:
    ...


@overload
def open_writer(filename: OpenFile,
                encoding: str | None, dialect: DialectLike,
                rowtype: Literal['dict'],
                **fmtparams: Any) -> contextlib.AbstractContextManager[DictWriter]:
    ...


@overload
def open_writer(filename: OpenFile,
                encoding: str | None = ..., dialect: DialectLike = ..., *,
                rowtype: Literal['namedtuple'],
                **fmtparams: Any) -> contextlib.AbstractContextManager[NamedTupleWriter]:
    ...


@overload
def open_writer(filename: OpenFile,
                encoding: str | None, dialect: DialectLike,
                rowtype: Literal['namedtuple'],
                **fmtparams: Any) -> contextlib.AbstractContextManager[NamedTupleWriter]:
    ...


@overload
def open_writer(filename: OpenFile,
                encoding: str | None = ..., dialect: DialectLike = ...,
                rowtype: RowType = ...,
                **fmtparams: Any) -> contextlib.AbstractContextManager[CsvWriter | DictWriter | NamedTupleWriter]:
    ...


def open_writer(filename: OpenFile,
                encoding: str | None = ENCODING, dialect: DialectLike = DIALECT,
                rowtype: RowType = ROWTYPE,
                **fmtparams: Any) -> contextlib.AbstractContextManager[Any]:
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
    return open_csv(filename, mode='w', dialect=dialect, rowtype=rowtype,
                    encoding=encoding, **fmtparams)
