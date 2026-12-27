import _csv
from _typeshed import StrPath
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import IO, Literal, Protocol, TypeVar, overload

__all__ = ['read_csv', 'write_csv']

class _Hash(Protocol):
    def update(self, data: bytes, /) -> None: ...
    def hexdigest(self) -> str: ...

_Output = TypeVar('_Output', bound=IO[bytes] | _Hash)
_TextOutput = TypeVar('_TextOutput', bound=IO[str])
_Input = StrPath | IO[bytes]
_Rows = Iterable[Iterable[object]]
_Header = Iterable[object] | None

@overload
def read_csv(file: _Input, dialect: _csv._DialectLike = ..., encoding: str = ...,
             as_list: Literal[False] = ..., autocompress: bool = ...) -> Iterator[list[str]]: ...
@overload
def read_csv(file: _Input, dialect: _csv._DialectLike = ..., encoding: str = ..., *,
             as_list: Literal[True], autocompress: bool = ...) -> list[list[str]]: ...
@overload
def read_csv(file: _Input, dialect: _csv._DialectLike, encoding: str,
             as_list: Literal[True], autocompress: bool = ...) -> list[list[str]]: ...
@overload
def read_csv(file: _Input, dialect: _csv._DialectLike = ..., encoding: str = ...,
             as_list: bool = ..., autocompress: bool = ...) -> Iterator[list[str]] | list[list[str]]: ...

@overload
def read_csv(file: IO[str], dialect: _csv._DialectLike = ..., *, encoding: None,
             as_list: Literal[False] = ..., autocompress: bool = ...) -> Iterator[list[str]]: ...
@overload
def read_csv(file: IO[str], dialect: _csv._DialectLike, encoding: None,
             as_list: Literal[False] = ..., autocompress: bool = ...) -> Iterator[list[str]]: ...
@overload
def read_csv(file: IO[str], dialect: _csv._DialectLike = ..., *, encoding: None,
             as_list: Literal[True], autocompress: bool = ...) -> list[list[str]]: ...
@overload
def read_csv(file: IO[str], dialect: _csv._DialectLike, encoding: None,
             as_list: Literal[True], autocompress: bool = ...) -> list[list[str]]: ...
@overload
def read_csv(file: IO[str], dialect: _csv._DialectLike = ..., *, encoding: None,
             as_list: bool, autocompress: bool = ...) -> Iterator[list[str]] | list[list[str]]: ...
@overload
def read_csv(file: IO[str], dialect: _csv._DialectLike, encoding: None,
             as_list: bool, autocompress: bool = ...) -> Iterator[list[str]] | list[list[str]]: ...

@overload
def write_csv(file: None, rows: _Rows, header: _Header = ..., dialect: _csv._DialectLike = ...,
              encoding: str = ..., autocompress: bool = ...) -> bytes: ...
@overload
def write_csv(file: None, rows: _Rows, header: _Header = ..., dialect: _csv._DialectLike = ..., *,
              encoding: None, autocompress: bool = ...) -> str: ...
@overload
def write_csv(file: None, rows: _Rows, header: _Header, dialect: _csv._DialectLike,
              encoding: None, autocompress: bool = ...) -> str: ...
@overload
def write_csv(file: StrPath, rows: _Rows, header: _Header = ..., dialect: _csv._DialectLike = ...,
              encoding: str = ..., autocompress: bool = ...) -> Path: ...
@overload
def write_csv(file: _Output, rows: _Rows, header: _Header = ..., dialect: _csv._DialectLike = ...,
              encoding: str = ..., autocompress: bool = ...) -> _Output: ...
@overload
def write_csv(file: _TextOutput, rows: _Rows, header: _Header = ..., dialect: _csv._DialectLike = ..., *,
              encoding: None, autocompress: bool = ...) -> _TextOutput: ...
@overload
def write_csv(file: _TextOutput, rows: _Rows, header: _Header, dialect: _csv._DialectLike,
              encoding: None, autocompress: bool = ...) -> _TextOutput: ...
