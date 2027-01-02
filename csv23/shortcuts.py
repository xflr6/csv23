"""Overloaded functions."""

import builtins
import bz2
from collections.abc import Callable, Generator, Iterable, Iterator
import contextlib
import functools
import gzip
import io
import itertools
import lzma
import pathlib
import platform
import sys
from typing import Any, IO, Literal, Protocol, TypeAlias, TypeVar, cast, overload
import warnings

from ._common import DIALECT, ENCODING, DialectLike, PathLikeStr
from .readers import reader as csv23_reader
from .writers import writer as csv23_writer

__all__ = ['read_csv',
           'write_csv']

_T = TypeVar('_T')


class _SupportsRead(Protocol):
    def read(self, size: int = ..., /) -> Any:
        ...


class _SupportsWrite(Protocol):
    def write(self, data: Any, /) -> Any:
        ...


class _SupportsHash(Protocol):
    def update(self, data: Any, /) -> None:
        ...

    def hexdigest(self) -> str:
        ...


_ReadSource: TypeAlias = PathLikeStr | _SupportsRead

_WriteTargetT = TypeVar('_WriteTargetT', bound=_SupportsWrite | _SupportsHash)

SUFFIX_OPEN_MODULE: dict[str, Any] = {'.bz2': bz2,
                                      '.gz': gzip,
                                      '.xz': lzma}

HASH_UPDATE_BATCH_SIZE = 1_000


@overload
def read_csv(file: _ReadSource,
             dialect: DialectLike = ...,
             encoding: str | None = ...,
             as_list: Literal[False] = ...,
             autocompress: bool = ...) -> Generator[list[str], None, None]:
    ...


@overload
def read_csv(file: _ReadSource,
             dialect: DialectLike = ...,
             encoding: str | None = ..., *,
             as_list: Literal[True],
             autocompress: bool = ...) -> list[list[str]]:
    ...


@overload
def read_csv(file: _ReadSource,
             dialect: DialectLike,
             encoding: str | None,
             as_list: Literal[True],
             autocompress: bool = ...) -> list[list[str]]:
    ...


@overload
def read_csv(file: _ReadSource,
             dialect: DialectLike = ...,
             encoding: str | None = ...,
             as_list: bool = ...,
             autocompress: bool = ...) -> Generator[list[str], None, None] | list[list[str]]:
    ...


def read_csv(file: _ReadSource, dialect: DialectLike = DIALECT,
             encoding: str | None = ENCODING, as_list: bool = False,
             autocompress: bool = False) -> Generator[list[str], None, None] | list[list[str]]:
    r"""Iterator yielding rows from a file-like object with CSV data.

    Args:
        file: Source as readable file-like object or filename/:class:`py:os.PathLike`.
        dialect: CSV dialect argument for the :func:`csv23.reader`.
        encoding (str): Name of the encoding used to decode the file content.
        as_list (bool): Return a :class:`py:list` of rows instead of an iterator.
        autocompress(bool): Decompress if ``file`` is a path that ends in
            ``'.bz2'``, ``'.gz'``, or ``'.xz'``.

    Returns:
        An iterator yielding a :class:`py:list` of row values for each row.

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
    open_kwargs: dict[str, Any] = {'encoding': encoding, 'newline': ''}
    f: Iterable[str]
    with contextlib.ExitStack() as stack:
        if hasattr(file, 'read'):
            if encoding is not None:
                if isinstance(file, io.TextIOBase):
                    raise TypeError('bytes-like object expected')
                wrapper = io.TextIOWrapper(cast(IO[bytes], file), **open_kwargs)
                stack.callback(wrapper.detach)
                f = wrapper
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

        def iter_rows() -> Generator[list[str] | None, None, None]:
            with stack.pop_all():
                yield None
                yield from reader

        rows = iter_rows()
        next(rows)
        return cast(Generator[list[str], None, None], rows)


def _get_open_func(filepath: PathLikeStr, /, *, autocompress: bool) -> Callable[..., Any]:
    suffix = ''.join(str(filepath).rpartition('.')[1:]).lower()
    if autocompress:
        return cast(Callable[..., Any], SUFFIX_OPEN_MODULE.get(suffix, builtins).open)
    if suffix in SUFFIX_OPEN_MODULE:
        warnings.warn(f'{filepath=} has {suffix=} but autocompress=False')
    return builtins.open


@overload
def write_csv(file: None,
              rows: Iterable[Iterable[Any]],
              header: Iterable[Any] | None = ...,
              dialect: DialectLike = ...,
              encoding: str = ...,
              autocompress: bool = ...) -> bytes:
    ...


@overload
def write_csv(file: None,
              rows: Iterable[Iterable[Any]],
              header: Iterable[Any] | None = ...,
              dialect: DialectLike = ..., *,
              encoding: None,
              autocompress: bool = ...) -> str:
    ...


@overload
def write_csv(file: None,
              rows: Iterable[Iterable[Any]],
              header: Iterable[Any] | None,
              dialect: DialectLike,
              encoding: None,
              autocompress: bool = ...) -> str:
    ...


@overload
def write_csv(file: PathLikeStr,
              rows: Iterable[Iterable[Any]],
              header: Iterable[Any] | None = ...,
              dialect: DialectLike = ...,
              encoding: str | None = ...,
              autocompress: bool = ...) -> pathlib.Path:
    ...


@overload
def write_csv(file: _WriteTargetT,
              rows: Iterable[Iterable[Any]],
              header: Iterable[Any] | None = ...,
              dialect: DialectLike = ...,
              encoding: str | None = ...,
              autocompress: bool = ...) -> _WriteTargetT:
    ...


def write_csv(file: PathLikeStr | _SupportsWrite | _SupportsHash | None,
              rows: Iterable[Iterable[Any]],
              header: Iterable[Any] | None = None,
              dialect: DialectLike = DIALECT,
              encoding: str | None = ENCODING,
              autocompress: bool = False) -> pathlib.Path | _SupportsWrite | _SupportsHash | bytes | str:
    r"""Write rows into a file-like object using CSV format.

    Args:
        file: Target as writeable file-like object, or as filename
            or :class:`py:os.Pathlike`, or as updateable hash,
            or ``None`` for string output.
        rows: CSV values to write as iterable of row value iterables.
        header: Iterable of first row values or ``None`` for no header.
        dialect: Dialect argument for the :func:`csv23.writer`.
        encoding (str): Name of the encoding used to encode the file content.
        autocompress(bool): Compress if ``file`` is a path that ends in
            ``'.bz2'``, ``'.gz'``, or ``'.xz'``.

    Returns:
        If ``file`` is a filename/path, return it as :class:`py:pathlib.Path`.
        If ``file`` is a file-like object or a hash return it (without closing).
        If ``file`` is ``None`` return the CSV data as :class:`py:str`.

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
    open_kwargs: dict[str, Any] = {'encoding': encoding, 'newline': ''}
    textio_kwargs: dict[str, Any] = open_kwargs | {'write_through': True}
    hashsum: _SupportsHash | None = None
    f: Any
    result: Any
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
                f = io.TextIOWrapper(cast(IO[bytes], file), **textio_kwargs)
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
            result = hashsum = cast(_SupportsHash, file)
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

            def update_hashsum() -> None:
                assert hashsum is not None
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
    return cast(pathlib.Path | _SupportsWrite | _SupportsHash | bytes | str, result)


if sys.version_info < (3, 12):
    def itertools_batched(iterable: Iterable[_T], /, *, n: int) -> Iterator[list[_T]]:
        iterator = iter(iterable)
        next_slice = functools.partial(itertools.islice, iterator, n)
        return iter(lambda: list(next_slice()), [])
else:
    itertools_batched = itertools.batched
