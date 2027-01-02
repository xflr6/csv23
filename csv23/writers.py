"""Re/encoding csv.writer wrappers."""

import csv
import io

from ._common import DIALECT, ENCODING, none_encoding, is_8bit_clean
from ._dispatch import register_writer, make_writer

from unittest import mock

__all__ = ['writer',
           'ListBytesWriter',
           'DictWriter',
           'NamedTupleWriter']


def writer(stream, dialect=DIALECT, encoding=False, **fmtparams):
    r"""CSV writer for rows where string values are :func:`py2:unicode` strings (PY3: :class:`py3:str`).

    Args:
        stream: File-like object (in binary mode if ``encoding`` is given).
        dialect: Dialect argument for the underlying :func:`py3:csv.writer`.
        encoding: If not ``False`` (default): name of the encoding used to
            encode the output lines.
        \**fmtparams: Keyword arguments (formatting parameters) for the
            underlying :func:`py3:csv.writer`.

    Returns:
        A Python 3 :func:`py3:csv.writer` stand-in taking  a list of :func:`py2:unicode` strings
        (PY3: :class:`py3:str`) for each row.

    >>> import io
    >>> with io.StringIO(newline='') as f:  # doctest: +SKIP
    ...     w = writer(f)
    ...     w.writerow(['Wonderful Spam', 'Lovely Spam'])
    ...     w.writerow(['Spam!', 'Spam!', 'Spam!'])
    ...     f.getvalue()
    'Spam!,Spam!,Spam!\r\nWonderful Spam,Lovely Spam\r\n'

    Raises:
        NotImplementedError: If ``encoding`` is not 8-bit clean.
    """
    kwargs = {'dialect': dialect} | fmtparams
    if encoding is False:
        return make_writer(stream, rowtype='list', line_type=str, **kwargs)
    if encoding is None:
        encoding = none_encoding()
    if not is_8bit_clean(encoding):
        raise NotImplementedError(encoding)
    kwargs['encoding'] = encoding
    return make_writer(stream, rowtype='list', line_type=bytes, **kwargs)


register_writer('list', line_type=str)(csv.writer)


class Writer:
    """Proxy for wrapped ``csv.writer``."""

    def __init__(self, stream, **kwargs):
        self._writer = writer(stream, **kwargs)

    def writerow(self, row):
        raise NotImplementedError  # pragma: no cover

    def writerows(self, rows):
        """Write all rows to the writer's file object, formatted according to the current ``dialect``."""
        for r in rows:
            self.writerow(r)

    @property
    def dialect(self):
        """A read-only description of the ``dialect`` in use by the writer."""
        return self._writer.dialect


@register_writer('list', line_type=bytes)
class ListBytesWriter(Writer):
    """CSV writer for writing 8-bit clean encoded (``bytes``) lines."""

    def __init__(self, stream, dialect=DIALECT, encoding=ENCODING, **kwargs):
        buf = io.StringIO(newline='')
        super().__init__(buf, dialect=dialect, **kwargs)
        self._buffer = buf
        self._stream = stream
        self._encoding = encoding

    def writerow(self, row):
        self._writer.writerow(row)
        line = self._buffer.getvalue().encode(self._encoding)
        # NOTE: self._buffer.truncate(0) would prepend null bytes (\x00)
        self._buffer.seek(0)
        self._buffer.truncate()
        return self._stream.write(line)


@register_writer('dict', line_type=str)
@register_writer('dict', line_type=bytes)
class DictWriter(csv.DictWriter):
    """:func:`csv23.writer` for dicts where string values are :func:`py2:unicode` strings (PY3: :class:`py3:str`)."""

    def __init__(self, f, fieldnames, restval='', extrasaction='raise',
                 dialect=DIALECT, encoding=False, **kwargs):
        super().__init__(mock.mock_open()(), fieldnames, restval, extrasaction)
        self.writer = writer(f, dialect, encoding, **kwargs)


@register_writer('namedtuple', line_type=str)
@register_writer('namedtuple', line_type=bytes)
class NamedTupleWriter(Writer):
    r""":func:`csv23.writer` for namedtuples where string values are :func:`py2:unicode` strings (PY3: :class:`py3:str`).  # noqa: E501

    Args:
        stream: File-like object (in binary mode if ``encoding`` is given).
        dialect: Dialect argument for the :func:`csv23.writer`.
        encoding: If not ``False`` (default): name of the encoding used to
            encode the output lines.
        \**kwargs: Keyword arguments for the :func:`csv23.writer`.

    Raises:
        NotImplementedError: If ``encoding`` is not 8-bit clean.
    """

    def __init__(self, stream, dialect=DIALECT, encoding=False, **kwargs):
        super().__init__(stream, dialect=dialect, encoding=encoding, **kwargs)

    def writerow(self, row):
        """Write the row to the writer's file object, formatted according to the current ``dialect``."""
        self._writer.writerow(row._fields)
        self._writer.writerow(row)
        self.writerow = self._writer.writerow
