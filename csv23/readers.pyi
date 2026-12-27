import _csv
import csv
from collections.abc import Iterable, Sequence
from typing import Any, Literal, Self, overload
from csv import reader as UnicodeTextReader

__all__ = ['reader', 'DictReader', 'UnicodeTextReader', 'UnicodeBytesReader']

@overload
def reader(stream: Iterable[str], dialect: _csv._DialectLike = ..., encoding: Literal[False] = ...,
           **fmtparams: Any) -> _csv.Reader: ...
@overload
def reader(stream: Iterable[bytes], dialect: _csv._DialectLike = ..., *,
           encoding: str | None, **fmtparams: Any) -> UnicodeBytesReader: ...
@overload
def reader(stream: Iterable[bytes], dialect: _csv._DialectLike,
           encoding: str | None, **fmtparams: Any) -> UnicodeBytesReader: ...

class DictReader(csv.DictReader[str]):
    def __init__(self, f: Iterable[str] | Iterable[bytes], fieldnames: Sequence[str] | None = ...,
                 restkey: str | None = ..., restval: Any = ..., dialect: _csv._DialectLike = ...,
                 encoding: str | None | Literal[False] = ..., **kwds: Any) -> None: ...

class Reader:
    def __init__(self, stream: Iterable[str], dialect: _csv._DialectLike = ..., **kwargs: Any) -> None: ...
    def __iter__(self) -> Self: ...
    @property
    def dialect(self) -> _csv.Dialect: ...
    @property
    def line_num(self) -> int: ...

class UnicodeReader(Reader):
    def __next__(self) -> list[str]: ...

class UnicodeBytesReader(UnicodeReader):
    def __init__(self, stream: Iterable[bytes], dialect: _csv._DialectLike = ...,
                 encoding: str = ..., **kwargs: Any) -> None: ...
