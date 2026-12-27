import _csv
from _typeshed import FileDescriptorOrPath
from collections.abc import Sequence
from contextlib import AbstractContextManager
from typing import Any, Literal, overload
from .readers import DictReader
from .writers import DictWriter
from .extras import NamedTupleReader, NamedTupleWriter

__all__ = ['open_reader', 'open_writer']

@overload
def open_reader(filename: FileDescriptorOrPath,
                encoding: str | None = ..., dialect: _csv._DialectLike = ...,
                rowtype: Literal['list'] = ...,
                **fmtparams: Any) -> AbstractContextManager[_csv.Reader]: ...
@overload
def open_reader(filename: FileDescriptorOrPath,
                encoding: str | None = ..., dialect: _csv._DialectLike = ...,
                *, rowtype: Literal['dict'],
                **fmtparams: Any) -> AbstractContextManager[DictReader]: ...
@overload
def open_reader(filename: FileDescriptorOrPath,
                encoding: str | None, dialect: _csv._DialectLike,
                rowtype: Literal['dict'],
                **fmtparams: Any) -> AbstractContextManager[DictReader]: ...
@overload
def open_reader(filename: FileDescriptorOrPath,
                encoding: str | None = ..., dialect: _csv._DialectLike = ...,
                *, rowtype: Literal['namedtuple'],
                **fmtparams: Any) -> AbstractContextManager[NamedTupleReader]: ...
@overload
def open_reader(filename: FileDescriptorOrPath,
                encoding: str | None, dialect: _csv._DialectLike,
                rowtype: Literal['namedtuple'],
                **fmtparams: Any) -> AbstractContextManager[NamedTupleReader]: ...

@overload
def open_writer(filename: FileDescriptorOrPath,
                encoding: str | None = ..., dialect: _csv._DialectLike = ...,
                rowtype: Literal['list'] = ...,
                **fmtparams: Any) -> AbstractContextManager[_csv.Writer]: ...
@overload
def open_writer(filename: FileDescriptorOrPath,
                encoding: str | None = ..., dialect: _csv._DialectLike = ...,
                *, rowtype: Literal['dict'], fieldnames: Sequence[str],
                **fmtparams: Any) -> AbstractContextManager[DictWriter]: ...
@overload
def open_writer(filename: FileDescriptorOrPath,
                encoding: str | None, dialect: _csv._DialectLike,
                rowtype: Literal['dict'], *, fieldnames: Sequence[str],
                **fmtparams: Any) -> AbstractContextManager[DictWriter]: ...
@overload
def open_writer(filename: FileDescriptorOrPath,
                encoding: str | None = ..., dialect: _csv._DialectLike = ...,
                *, rowtype: Literal['namedtuple'],
                **fmtparams: Any) -> AbstractContextManager[NamedTupleWriter]: ...
@overload
def open_writer(filename: FileDescriptorOrPath,
                encoding: str | None, dialect: _csv._DialectLike,
                rowtype: Literal['namedtuple'],
                **fmtparams: Any) -> AbstractContextManager[NamedTupleWriter]: ...
