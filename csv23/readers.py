"""Re/decoding csv.reader wrappers."""

import collections
import csv
import functools

from ._common import DIALECT, ENCODING, none_encoding, is_8bit_clean
from ._dispatch import register_reader, get_reader

__all__ = ['reader',
           'DictReader',
           'NamedTupleReader',
           'UnicodeBytesReader']

ROW_NAME = 'Row'


def reader(stream, dialect=DIALECT, encoding=False, **fmtparams):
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
    if encoding is False:
        return get_reader('list', 'text')(stream, dialect, **fmtparams)
    if encoding is None:
        encoding = none_encoding()
    if not is_8bit_clean(encoding):
        raise NotImplementedError(encoding)
    return get_reader('list', 'bytes')(stream, dialect, encoding, **fmtparams)


register_reader('list', 'text')(csv.reader)


@register_reader('dict', 'bytes', 'text')
class DictReader(csv.DictReader):
    """:func:`csv23.reader` yielding dicts of :func:`py:unicode` strings (PY3: :class:`py3:str`)."""

    def __init__(self, f, fieldnames=None, restkey=None, restval=None,
                 dialect=DIALECT, encoding=False, **kwds):
        super().__init__([], fieldnames, restkey, restval)
        self.reader = reader(f, dialect, encoding, **kwds)


@register_reader('namedtuple', 'bytes', 'text')
class NamedTupleReader:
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

    def __init__(self, stream, dialect=DIALECT, rename=False, row_name=ROW_NAME,
                 encoding=False, **kwargs):
        self._reader = reader(stream, dialect, encoding, **kwargs)
        self._rename = rename
        self._row_name = row_name
        self._row_cls = None

    def __iter__(self):
        return self

    def __next__(self):
        """Return the next row of the reader's iterable object as a namedtuple,
        parsed according to the current dialect.
        Usually you should call this as next(reader)."""
        make_row = self._make_row
        return make_row(next(self._reader))

    @functools.cached_property
    def _make_row(self):
        assert self._row_cls is None
        try:
            header = next(self._reader)
        except StopIteration:
            raise RuntimeError('missing header line for namedtuple fields')
        if callable(self._rename):
            header = map(self._rename, header)
            rename = False
        else:
            rename = self._rename
        self._row_cls = collections.namedtuple(self._row_name, header, rename=rename)
        return self._row_cls._make

    @property
    def dialect(self):
        """A read-only description of the dialect in use by the parser."""
        return self._reader.dialect

    @property
    def line_num(self):
        """The number of lines read from the source iterator.
        This is not the same as the number of records returned,
        as records can span multiple lines."""
        return self._reader.line_num

    @property
    def row_cls(self):
        """The row tuple subclass from :func:`py:collections.namedtuple` (``None`` before the first row is read)."""
        return self._row_cls


class Reader:
    """Proxy for ``csv.reader``."""

    def __init__(self, stream, dialect=DIALECT, **kwargs):
        self._reader = csv.reader(stream, dialect, **kwargs)

    def __iter__(self):
        return self

    @property
    def dialect(self):
        return self._reader.dialect

    @property
    def line_num(self):
        return self._reader.line_num


class UnicodeReader(Reader):
    """CSV reader yielding lists of :func:`py:unicode` strings (PY3: :class:`py3:str`)."""

    def __next__(self):
        return next(self._reader)


@register_reader('list', 'bytes')
class UnicodeBytesReader(UnicodeReader):
    """Unicode CSV reader for iterables of 8-bit clean encoded (``bytes``) lines."""

    def __init__(self, stream, dialect=DIALECT, encoding=ENCODING, **kwargs):
        text_stream = (str(line, encoding) for line in stream)
        super(UnicodeBytesReader, self).__init__(text_stream, dialect, **kwargs)
