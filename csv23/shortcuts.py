"""Overloaded functions."""

import builtins
import bz2
import contextlib
import functools
import gzip
import io
import itertools
import lzma
import pathlib
import platform
import sys
import warnings

from ._common import DIALECT, ENCODING
from .readers import reader as csv23_reader
from .writers import writer as csv23_writer

__all__ = ['read_csv',
           'write_csv']

SUFFIX_OPEN_MODULE = {'.bz2': bz2,
                      '.gz': gzip,
                      '.xz': lzma}

HASH_UPDATE_BATCH_SIZE = 1_000


def read_csv(file, dialect=DIALECT, encoding=ENCODING, as_list=False,
             autocompress=False):
    r"""Iterator yielding rows from a file-like object with CSV data.

    Args:
        file: Source as readable file-like object or filename/:class:`py3:os.PathLike`.
        dialect: CSV dialect argument for the :func:`csv23.reader`.
        encoding (str): Name of the encoding used to decode the file content.
        as_list (bool): Return a :class:`py3:list` of rows instead of an iterator.
        autocompress(bool): Decompress if ``file`` is a path that ends in
            ``'.bz2'``, ``'.gz'``, or ``'.xz'``.

    Returns:
        An iterator yielding a :class:`py3:list` of row values for each row.

    >>> read_csv(io.BytesIO(b'spam,eggs\r\n'), encoding='ascii', as_list=True)
    [['spam', 'eggs']]

    Raises:
        TypeError: If ``file`` is a binary buffer or filename/path
            and ``encoding`` is ``None``. Also if ``file`` is a text buffer
            and ``encoding`` is not ``None``.

    Warns:
        UserWarning: If file is a path that ends in
            ``'.bz2'``, ``'.gz'``, or ``'.xz'`` but ``autocompress=False`` is given.

    Notes:
        - ``encoding`` is required if ``file`` is binary or a filesystem path.
        - if ``file`` is a text stream, ``encoding`` needs to be ``None``.
    """
    open_kwargs = {'encoding': encoding, 'newline': ''}
    with contextlib.ExitStack() as stack:
        if hasattr(file, 'read'):
            if encoding is not None:
                if isinstance(file, io.TextIOBase):
                    raise TypeError('bytes-like object expected')
                f = io.TextIOWrapper(file, **open_kwargs)
                stack.callback(f.detach)
            elif isinstance(file, io.TextIOBase):
                f = file
            else:
                raise TypeError('need encoding to read from byte-stream')
        elif encoding is not None:
            open_func = _get_open_func(file, autocompress=autocompress)
            f = stack.enter_context(open_func(file, mode='rt', **open_kwargs))
        else:
            raise TypeError('need encoding for opening file by path')
        del encoding

        reader = csv23_reader(f, dialect=dialect, encoding=False)
        if as_list:
            return list(reader)

        def iter_rows():
            with stack.pop_all():
                yield
                yield from reader

        rows = iter_rows()
        next(rows)
        return rows


def _get_open_func(filepath, /, *, autocompress: bool):
    suffix = ''.join(str(filepath).rpartition('.')[1:]).lower()
    if autocompress:
        return SUFFIX_OPEN_MODULE.get(suffix, builtins).open
    if suffix in SUFFIX_OPEN_MODULE:
        warnings.warn(f'{filepath=} has {suffix=} but autocompress=False')
    return builtins.open


def write_csv(file, rows, header=None, dialect=DIALECT, encoding=ENCODING,
              autocompress=False):
    r"""Write rows into a file-like object using CSV format.

    Args:
        file: Target as writeable file-like object, or as filename
            or :class:`py3:os.Pathlike`, or as updateable hash,
            or ``None`` for string output.
        rows: CSV values to write as iterable of row value iterables.
        header: Iterable of first row values or ``None`` for no header.
        dialect: Dialect argument for the :func:`csv23.writer`.
        encoding (str): Name of the encoding used to encode the file content.
        autocompress(bool): Compress if ``file`` is a path that ends in
            ``'.bz2'``, ``'.gz'``, or ``'.xz'``.

    Returns:
        If ``file`` is a filename/path, return it as :class:`py3:pathlib.Path`.
        If ``file`` is a file-like object or a hash return it (without closing).
        If ``file`` is ``None`` return the CSV data as :class:`py3:str`.

    >>> write_csv(io.BytesIO(), iter([('spam', 'eggs')]), encoding='ascii').getvalue()
    b'spam,eggs\r\n'

    Raises:
        TypeError: If ``file`` is a binary buffer or filename/path
            and ``encoding`` is ``None``. Also if ``file`` is a text buffer
            and ``encoding`` is not ``None``.

    Warns:
        UserWarning: If file is a path that ends in
            ``'.bz2'``, ``'.gz'``, or ``'.xz'`` but ``autocompress=False`` is given.

    Notes:
        - ``encoding`` is required if ``file`` is binary or a filesystem path.
        - if ``file`` is a text stream, ``encoding`` needs to be ``None``.
    """
    open_kwargs = {'encoding': encoding, 'newline': ''}
    textio_kwargs = open_kwargs | {'write_through': True}
    hashsum = None
    with contextlib.ExitStack() as stack:
        if file is None:
            if encoding is not None:
                f = stack.enter_context(io.TextIOWrapper(io.BytesIO(), **textio_kwargs))
                result = f.buffer
            else:
                result = f = stack.enter_context(io.StringIO())
        elif hasattr(file, 'write'):
            if encoding is not None:
                if isinstance(file, io.TextIOBase):
                    raise TypeError('bytes-like object expected')
                f = io.TextIOWrapper(file, **textio_kwargs)
                stack.callback(f.detach)
            elif isinstance(file, io.TextIOBase):
                f = file
            else:
                raise TypeError('need encoding to write to byte-stream')
            result = file
        elif hasattr(file, 'hexdigest'):
            if encoding is None:
                raise TypeError('need encoding for generating byte-stream')
            f = stack.enter_context(io.TextIOWrapper(io.BytesIO(), **textio_kwargs))
            result = hashsum = file
        elif encoding is not None:
            open_func = _get_open_func(file, autocompress=autocompress)
            f = stack.enter_context(open_func(file, mode='wt', **open_kwargs))
            result = pathlib.Path(file)
        else:
            raise TypeError('need encoding for opening file by path')
        del encoding

        writer = csv23_writer(f, dialect=dialect, encoding=False)
        if header is not None:
            writer.writerow(header)

        if hashsum is not None:
            buf = f.buffer
            # work around https://github.com/pypy/pypy/issues/3217
            _get_update_bytes = (buf.getvalue
                                 if platform.python_implementation() == 'PyPy'
                                 else buf.getbuffer)

            def update_hashsum():
                hashsum.update(_get_update_bytes())
                # NOTE: f.truncate(0) would prepend null bytes (\x00)
                buf.seek(0)  # f.seek(0) would reset encoder possibly adding BOM
                f.truncate()

            if header is not None:
                update_hashsum()
            for rows in itertools_batched(rows, n=HASH_UPDATE_BATCH_SIZE):
                writer.writerows(rows)
                update_hashsum()
        else:
            writer.writerows(rows)

        if file is None:
            result = result.getvalue()
    return result


if sys.version_info < (3, 12):
    def itertools_batched(iterable, /, *, n):
        iterable = iter(iterable)
        next_slice = functools.partial(itertools.islice, iterable, n)
        return iter(lambda: list(next_slice()), [])
else:
    itertools_batched = itertools.batched
