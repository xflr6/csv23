"""Re/decoding csv.reader wrappers."""

import collections
from collections.abc import Callable, Iterable, Sequence
import csv
import functools
from typing import Any, Generic, Literal, Protocol, Self, TypeVar, cast, overload

from ._common import DIALECT, ENCODING, DialectLike, none_encoding, is_8bit_clean
from ._dispatch import register_reader, make_reader

__all__ = ['reader',
           'ListBytesReader',
           'DictReader',
           'NamedTupleReader']

_RowT = TypeVar('_RowT')


class CsvReader(Protocol):
    """Protocol for ``csv.reader``-compatible iterators."""

    @property
    def dialect(self) -> Any:
        ...

    @property
    def line_num(self) -> int:
        ...

    def __iter__(self) -> Self:
        ...

    def __next__(self) -> list[str]:
        ...


@overload
def reader(stream: Iterable[str],
           dialect: DialectLike = ...,
           encoding: Literal[False] = ...,
           **fmtparams: Any) -> CsvReader:
    ...


@overload
def reader(stream: Iterable[bytes],
           dialect: DialectLike = ...,
           encoding: str | None = ...,
           **fmtparams: Any) -> 'ListBytesReader':
    ...


@overload
def reader(stream: Iterable[str] | Iterable[bytes],
           dialect: DialectLike = ...,
           encoding: str | Literal[False] | None = ...,
           **fmtparams: Any) -> CsvReader:
    ...


def reader(stream: Iterable[str] | Iterable[bytes],
           dialect: DialectLike = DIALECT,
           encoding: str | Literal[False] | None = False,
           **fmtparams: Any) -> CsvReader:
    r"""CSV reader yielding lists of :func:`py:unicode` strings (PY3: :class:`py3:str`).

    Args:
        stream: Iterable of text (:func:`py:unicode`, PY3: :class:`py3:str`) lines.
            If an ``encoding`` is given, iterable of encoded (:class:`py:str`, PY3: :class:`py3:bytes`)
            lines in the given (8-bit clean) ``encoding``.
        dialect: Dialect argument for the underlying :func:`py:csv.reader`.
        encoding: If not ``False`` (default): name of the encoding needed to
            decode the encoded (:class:`py:str`, PY3: :class:`py3:bytes`) lines from ``stream``.
        \**fmtparams: Keyword arguments (formatting parameters) for the
            underlying :func:`py:csv.reader`.

    Returns:
        A Python 3 :func:`py3:csv.reader` stand-in yielding a list of :func:`py:unicode` strings
        (PY3: :class:`py3:str`) for each row.

    >>> import io
    >>> text = 'Spam!,Spam!,Spam!\r\nSpam!,Lovely Spam!,Lovely Spam!\r\n'
    >>> with io.StringIO(text, newline='') as f:
    ...     for row in reader(f):
    ...         print(', '.join(row))
    Spam!, Spam!, Spam!
    Spam!, Lovely Spam!, Lovely Spam!

    Raises:
        NotImplementedError: If ``encoding`` is not 8-bit clean.
    """
    kwargs: dict[str, Any] = {'dialect': dialect} | fmtparams
    if encoding is False:
        return cast(CsvReader, make_reader(stream, rowtype='list', line_type=str, **kwargs))
    if encoding is None:
        encoding = none_encoding()
    if not is_8bit_clean(encoding):
        raise NotImplementedError(encoding)
    kwargs['encoding'] = encoding
    return cast(ListBytesReader, make_reader(stream, rowtype='list', line_type=bytes, **kwargs))


register_reader('list', line_type=str)(csv.reader)


class Reader(Generic[_RowT]):
    """Proxy for wrapped ``csv.reader``."""

    def __init__(self, stream: Iterable[str] | Iterable[bytes], **kwargs: Any) -> None:
        self._reader: CsvReader = reader(stream, **kwargs)

    def __iter__(self) -> Self:
        return self

    def __next__(self) -> _RowT:
        return cast(_RowT, next(self._reader))

    @property
    def dialect(self) -> Any:
        """A read-only description of the dialect in use by the parser."""
        return self._reader.dialect

    @property
    def line_num(self) -> int:
        """The number of lines read from the source iterator.
        This is not the same as the number of records returned,
        as records can span multiple lines."""
        return self._reader.line_num


@register_reader('list', line_type=bytes)
class ListBytesReader(Reader[list[str]]):
    """CSV reader for iterables of 8-bit clean encoded (``bytes``) lines."""

    def __init__(self, stream: Iterable[bytes], dialect: DialectLike = DIALECT,
                 encoding: str = ENCODING, **kwargs: Any) -> None:
        text_stream = (str(line, encoding) for line in stream)
        super().__init__(text_stream, dialect=dialect, **kwargs)


@register_reader('dict', line_type=str)
@register_reader('dict', line_type=bytes)
class DictReader(csv.DictReader[str]):
    """:func:`csv23.reader` yielding dicts of :func:`py:unicode` strings (PY3: :class:`py3:str`)."""

    def __init__(self, f: Iterable[str] | Iterable[bytes],
                 fieldnames: Sequence[str] | None = None,
                 restkey: str | None = None,
                 restval: str | None = None,
                 dialect: DialectLike = DIALECT,
                 encoding: str | Literal[False] | None = False,
                 **kwargs: Any) -> None:
        super().__init__([], fieldnames, restkey, restval)
        self.reader = reader(f, dialect, encoding, **kwargs)  # type: ignore[assignment]


@register_reader('namedtuple', line_type=str)
@register_reader('namedtuple', line_type=bytes)
class NamedTupleReader(Reader[tuple[str, ...]]):
    r""":func:`csv23.reader` yielding namedtuples of :func:`py:unicode` strings (PY3: :class:`py3:str`).

    Args:
        stream: Iterable of text (:func:`py:unicode`, PY3: :class:`py3:str`) lines.
            If an ``encoding`` is given, iterable of encoded (:class:`py:str`, PY3: :class:`py3:bytes`)
            lines in the given (8-bit clean) ``encoding``.
        dialect: Dialect argument for the :func:`csv23.reader`.
        rename: rename argument for :func:`py:collections.namedtuple`, or a
            function that is mapped to the first row to turn it into the
            ``field_names`` of the namedtuple.
        row_name: The ``typename`` for the row :func:`py:collections.namedtuple`.
        encoding: If not ``False`` (default): name of the encoding needed to
            decode the encoded (:class:`py:str`, PY3: :class:`py3:bytes`) lines from ``stream``.
        \**kwargs: Keyword arguments for the :func:`csv23.reader`.

    Raises:
        NotImplementedError: If ``encoding`` is not 8-bit clean.

    Notes:
        - Creates a :func:`py:collections.namedtuple` when reading the first row (header).
        - Uses the first row as ``field_names``. They must be valid Python identifiers
          (e.g. no hyphen or dot, they cannot be Python keywords like `class`).
          They cannot start with an underscore.
        - ``rename=True`` replaces invalid ``field_names`` with positional names (``_0``, ``_1``, etc.).
        - If ``rename`` is callable, it is applied to turn the first row strings into ``field_names``.

    >>> import io
    >>> text = 'coordinate.x,coordinate.y\r\n11,22\r\n'
    >>> with io.StringIO(text, newline='') as f:
    ...     for row in NamedTupleReader(f, rename=lambda x: x.replace('.', '_')):
    ...         print(row.coordinate_x, row.coordinate_y)
    11 22
    """

    ROW_NAME = 'Row'

    def __init__(self, stream: Iterable[str] | Iterable[bytes],
                 dialect: DialectLike = DIALECT,
                 rename: bool | Callable[[str], str] = False,
                 row_name: str = ROW_NAME,
                 encoding: str | Literal[False] | None = False,
                 **kwargs: Any) -> None:
        super().__init__(stream, dialect=dialect, encoding=encoding, **kwargs)
        self._rename = rename
        self._row_name = row_name
        self._row_cls: type[tuple[str, ...]] | None = None

    def __next__(self) -> tuple[str, ...]:
        """Return the next row of the reader's iterable object as a namedtuple,
        parsed according to the current dialect.
        Usually you should call this as next(reader)."""
        make_row = self._make_row
        return make_row(next(self._reader))

    @functools.cached_property
    def _make_row(self) -> Callable[[Iterable[str]], tuple[str, ...]]:
        assert self._row_cls is None
        try:
            header: Iterable[str] = next(self._reader)
        except StopIteration:
            raise RuntimeError('missing header line for namedtuple fields')
        if callable(self._rename):
            header = map(self._rename, header)
            rename = False
        else:
            rename = self._rename
        self._row_cls = collections.namedtuple(self._row_name, header, rename=rename)  # type: ignore[misc]
        return cast(Callable[[Iterable[str]], tuple[str, ...]], self._row_cls._make)  # type: ignore[attr-defined]

    @property
    def row_cls(self) -> type[tuple[str, ...]] | None:
        """The row tuple subclass from :func:`py:collections.namedtuple` (``None`` before the first row is read)."""
        return self._row_cls
