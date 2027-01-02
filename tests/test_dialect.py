"""Test ``dialect`` argument for readers and writers."""

import csv

import pytest

from csv23.readers import ListBytesReader
from csv23.writers import ListBytesWriter

ATTRS = ('delimiter', 'lineterminator',
         'quoting', 'quotechar', 'doublequote',
         'escapechar',
         'skipinitialspace',
         'strict')

EXCEL = {'delimiter': ',',
         'quoting': csv.QUOTE_MINIMAL,
         'quotechar': '"',
         'doublequote': True,
         'escapechar': None}

EXCEL_TAB = EXCEL | {'delimiter': '\t'}


@pytest.mark.parametrize('args, fmtparams, expected',
                         [([], {}, csv.excel),
                          ([None], {}, csv.excel),
                          (['excel'], {}, csv.excel),
                          ([], EXCEL, csv.excel),
                          (['excel-tab'], {}, csv.excel_tab),
                          ([csv.excel_tab], {}, csv.excel_tab),
                          ([], EXCEL_TAB, csv.excel_tab)])
@pytest.mark.parametrize('cls', [ListBytesReader, ListBytesWriter])
def test_cls_dialect(mocker,
                     cls,
                     args, fmtparams, expected):
    stream = mocker.mock_open()()
    inst = cls(stream, *args, **fmtparams)
    assert dialect_attrs(inst.dialect) == dialect_attrs(expected)


def dialect_attrs(dialect):
    result = {a: getattr(dialect, a) for a in ATTRS if a != 'strict'}
    # https://docs.python.org/3/library/csv.html#csv.Dialect.strict
    result['strict'] = getattr(dialect, 'strict', False)
    return result
