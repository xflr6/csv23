import _csv
import csv
from _typeshed import SupportsWrite
from collections.abc import Iterable, Sequence
from typing import Any, Literal, overload

__all__ = ['writer', 'DictWriter', 'UnicodeTextWriter', 'UnicodeBytesWriter']

@overload
def writer(stream: SupportsWrite[str], dialect: _csv._DialectLike = ..., encoding: Literal[False] = ...,
           **fmtparams: Any) -> _csv.Writer: ...
@overload
def writer(stream: SupportsWrite[bytes], dialect: _csv._DialectLike = ..., *,
           encoding: str | None, **fmtparams: Any) -> UnicodeBytesWriter: ...
@overload
def writer(stream: SupportsWrite[bytes], dialect: _csv._DialectLike,
           encoding: str | None, **fmtparams: Any) -> UnicodeBytesWriter: ...

class DictWriter(csv.DictWriter[str]):
    def __init__(self, f: SupportsWrite[str] | SupportsWrite[bytes], fieldnames: Sequence[str],
                 restval: Any = ..., extrasaction: str = ..., dialect: _csv._DialectLike = ...,
                 encoding: str | None | Literal[False] = ..., **kwds: Any) -> None: ...

class Writer:
    def __init__(self, stream: SupportsWrite[str], dialect: _csv._DialectLike = ..., **kwargs: Any) -> None: ...
    @property
    def dialect(self) -> _csv.Dialect: ...

class UnicodeWriter(Writer):
    def writerows(self, rows: Iterable[Iterable[object]]) -> None: ...

def UnicodeTextWriter(stream: SupportsWrite[str], dialect: _csv._DialectLike = ..., **kwargs: Any) -> _csv.Writer: ...

class UnicodeBytesWriter(UnicodeWriter):
    def __init__(self, stream: SupportsWrite[bytes], dialect: _csv._DialectLike = ...,
                 encoding: str = ..., **kwargs: Any) -> None: ...
    def writerow(self, row: Iterable[object]) -> Any: ...
