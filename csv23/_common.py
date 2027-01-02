import codecs
import csv
import locale
import os
from typing import Literal, TypeAlias

DIALECT: Literal['excel'] = 'excel'

ROWTYPE: Literal['list'] = 'list'

ENCODING: Literal['utf-8'] = 'utf-8'

DialectLike: TypeAlias = str | csv.Dialect | type[csv.Dialect]

Mode: TypeAlias = Literal['r', 'w']

RowType: TypeAlias = Literal['list', 'dict', 'namedtuple']

OpenFile: TypeAlias = str | bytes | os.PathLike[str] | os.PathLike[bytes] | int

PathLikeStr: TypeAlias = str | os.PathLike[str]

EIGHT_BIT_CLEAN: set[str] = {
    'ascii',
    'cp437', 'cp720', 'cp737', 'cp775',
    'cp850', 'cp852', 'cp855', 'cp856', 'cp857', 'cp858',
    'cp860', 'cp861', 'cp862', 'cp863', 'cp864', 'cp865', 'cp866', 'cp869',
    'cp1006', 'cp1125',
    'cp1250', 'cp1251', 'cp1252', 'cp1253', 'cp1254', 'cp1255', 'cp1256', 'cp1257', 'cp1258',
    'cp65001',
    'iso8859-1', 'iso8859-2', 'iso8859-3', 'iso8859-4', 'iso8859-5', 'iso8859-6',
    'iso8859-7', 'iso8859-8', 'iso8859-9', 'iso8859-10', 'iso8859-11', 'iso8859-13',
    'iso8859-14', 'iso8859-15', 'iso8859-16',
    'mac-cyrillic', 'mac-greek', 'mac-iceland', 'mac-latin2', 'mac-roman', 'mac-turkish',
    'utf-8',
}


def none_encoding() -> str:
    return locale.getpreferredencoding()


def is_8bit_clean(encoding: str) -> bool:
    return codecs.lookup(encoding).name in EIGHT_BIT_CLEAN
