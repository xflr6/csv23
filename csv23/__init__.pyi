import _csv
from _typeshed import FileDescriptorOrPath
from collections.abc import Iterator, Sequence
from contextlib import AbstractContextManager
from typing import Any, Literal, overload

from csv import (
    QUOTE_ALL as QUOTE_ALL, QUOTE_MINIMAL as QUOTE_MINIMAL,
    QUOTE_NONE as QUOTE_NONE, QUOTE_NONNUMERIC as QUOTE_NONNUMERIC,
    Dialect as Dialect, Error as Error, excel as excel, excel_tab as excel_tab,
    field_size_limit as field_size_limit, get_dialect as get_dialect,
    list_dialects as list_dialects, register_dialect as register_dialect,
    unix_dialect as unix_dialect, unregister_dialect as unregister_dialect,
)
from .extras import NamedTupleReader as NamedTupleReader, NamedTupleWriter as NamedTupleWriter, _Row
from .openers import open_reader as open_reader, open_writer as open_writer
from .readers import DictReader as DictReader, reader as reader
from .shortcuts import read_csv as read_csv, write_csv as write_csv
from .writers import DictWriter as DictWriter, writer as writer

__all__ = ['open_csv',
           'open_reader', 'open_writer',
           'iterrows',
           'reader', 'writer',
           'DictReader', 'DictWriter',
           'NamedTupleReader', 'NamedTupleWriter',
           'read_csv', 'write_csv']

__all__ += ['QUOTE_MINIMAL', 'QUOTE_ALL', 'QUOTE_NONNUMERIC', 'QUOTE_NONE',
            'Error', 'Dialect', 'excel', 'excel_tab', 'unix_dialect',
            'field_size_limit',
            'register_dialect', 'get_dialect', 'list_dialects',
            'unregister_dialect']

ENCODING: str
DIALECT: str
ROWTYPE: str

__title__: str
__version__: str
__author__: str
__license__: str
__copyright__: str

@overload
def open_csv(filename: FileDescriptorOrPath, mode: Literal['r'] = ...,
             encoding: str | None = ..., dialect: _csv._DialectLike = ...,
             rowtype: Literal['list'] = ...,
             **fmtparams: Any) -> AbstractContextManager[_csv.Reader]: ...
@overload
def open_csv(filename: FileDescriptorOrPath, mode: Literal['r'] = ...,
             encoding: str | None = ..., dialect: _csv._DialectLike = ...,
             *, rowtype: Literal['dict'],
             **fmtparams: Any) -> AbstractContextManager[DictReader]: ...
@overload
def open_csv(filename: FileDescriptorOrPath, mode: Literal['r'],
             encoding: str | None, dialect: _csv._DialectLike,
             rowtype: Literal['dict'],
             **fmtparams: Any) -> AbstractContextManager[DictReader]: ...
@overload
def open_csv(filename: FileDescriptorOrPath, mode: Literal['r'] = ...,
             encoding: str | None = ..., dialect: _csv._DialectLike = ...,
             *, rowtype: Literal['namedtuple'],
             **fmtparams: Any) -> AbstractContextManager[NamedTupleReader]: ...
@overload
def open_csv(filename: FileDescriptorOrPath, mode: Literal['r'],
             encoding: str | None, dialect: _csv._DialectLike,
             rowtype: Literal['namedtuple'],
             **fmtparams: Any) -> AbstractContextManager[NamedTupleReader]: ...
@overload
def open_csv(filename: FileDescriptorOrPath, mode: Literal['w'],
             encoding: str | None = ..., dialect: _csv._DialectLike = ...,
             rowtype: Literal['list'] = ...,
             **fmtparams: Any) -> AbstractContextManager[_csv.Writer]: ...
@overload
def open_csv(filename: FileDescriptorOrPath, mode: Literal['w'],
             encoding: str | None = ..., dialect: _csv._DialectLike = ...,
             *, rowtype: Literal['dict'], fieldnames: Sequence[str],
             **fmtparams: Any) -> AbstractContextManager[DictWriter]: ...
@overload
def open_csv(filename: FileDescriptorOrPath, mode: Literal['w'],
             encoding: str | None, dialect: _csv._DialectLike,
             rowtype: Literal['dict'], *, fieldnames: Sequence[str],
             **fmtparams: Any) -> AbstractContextManager[DictWriter]: ...
@overload
def open_csv(filename: FileDescriptorOrPath, mode: Literal['w'],
             encoding: str | None = ..., dialect: _csv._DialectLike = ...,
             *, rowtype: Literal['namedtuple'],
             **fmtparams: Any) -> AbstractContextManager[NamedTupleWriter]: ...
@overload
def open_csv(filename: FileDescriptorOrPath, mode: Literal['w'],
             encoding: str | None, dialect: _csv._DialectLike,
             rowtype: Literal['namedtuple'],
             **fmtparams: Any) -> AbstractContextManager[NamedTupleWriter]: ...

@overload
def iterrows(filename: FileDescriptorOrPath,
             encoding: str | None = ..., dialect: _csv._DialectLike = ...,
             rowtype: Literal['list'] = ...,
             **fmtparams: Any) -> Iterator[list[str]]: ...
@overload
def iterrows(filename: FileDescriptorOrPath,
             encoding: str | None = ..., dialect: _csv._DialectLike = ...,
             *, rowtype: Literal['dict'],
             **fmtparams: Any) -> Iterator[dict[str, Any]]: ...
@overload
def iterrows(filename: FileDescriptorOrPath,
             encoding: str | None, dialect: _csv._DialectLike,
             rowtype: Literal['dict'],
             **fmtparams: Any) -> Iterator[dict[str, Any]]: ...
@overload
def iterrows(filename: FileDescriptorOrPath,
             encoding: str | None = ..., dialect: _csv._DialectLike = ...,
             *, rowtype: Literal['namedtuple'],
             **fmtparams: Any) -> Iterator[_Row]: ...
@overload
def iterrows(filename: FileDescriptorOrPath,
             encoding: str | None, dialect: _csv._DialectLike,
             rowtype: Literal['namedtuple'],
             **fmtparams: Any) -> Iterator[_Row]: ...
