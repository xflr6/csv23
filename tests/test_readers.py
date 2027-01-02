import csv
import pytest
import warnings

import csv23.dialects
from csv23.openers import open_reader
from csv23.readers import reader, ListBytesReader, NamedTupleReader

EXCEL = {}

QSLASH = {'quoting': csv.QUOTE_MINIMAL, 'escapechar': '\\'}

SLASH = {'quoting': csv.QUOTE_NONE, 'escapechar': '\\'}

ASCII = {'dialect': 'ascii'}

xfail_ascii_reader = pytest.mark.xfail(
    reason='https://docs.python.org/3/library/csv.html#csv.Dialect.lineterminator',
    raises=AssertionError)

LINE_FORMAT_ROW = [('spam,"eggs",spam spam,"eggs eggs"\r\n', EXCEL,
                    ['spam', 'eggs', 'spam spam', 'eggs eggs']),
                   ('"spam, spam","eggs\n eggs"\r\n', EXCEL,
                    ['spam, spam', 'eggs\n eggs']),
                   ('"""spam""","eggs ""eggs"" eggs"\r\n', EXCEL,
                    ['"spam"', 'eggs "eggs" eggs']),
                   ('sp\u00e4m,\u00ebggs\r\n', EXCEL,
                    ['sp\u00e4m', '\u00ebggs']),
                   ('sp\u00e5m,\u20acggs\r\n', EXCEL,
                    ['sp\u00e5m', '\u20acggs']),
                   ('spam,e\U0001d11e\U0001d11es\r\n', EXCEL,
                    ['spam', 'e\U0001d11e\U0001d11es']),
                   ('spam\r\n', SLASH,
                    ['spam']),
                   ('"spam\\\\eggs"\r\n', QSLASH,
                    ['spam\\eggs']),
                   ('spam\\\\eggs\r\n', QSLASH,
                    ['spam\\eggs']),
                   pytest.param('spam\x1fspam spam\x1feggs, eggs\x1e', ASCII,
                                ['spam', 'spam spam', 'eggs, eggs'],
                                marks=xfail_ascii_reader)]


@pytest.mark.parametrize('line, fmtparams, expected',
                         LINE_FORMAT_ROW)
def test_open_reader(filepath, encoding,
                     line, fmtparams, expected,
                     n=12):
    try:
        data = (line * n).encode(encoding)
    except UnicodeEncodeError:
        pytest.skip('impossible combination of line and encoding')

    filepath.write_bytes(data)

    with warnings.catch_warnings():
        warnings.simplefilter('error')
        with open_reader(filepath, encoding=encoding, **fmtparams) as r:
            assert list(r) == [expected] * n


@pytest.mark.parametrize('line, fmtparams, expected',
                         LINE_FORMAT_ROW)
def test_reader(inner_encoding,
                line, fmtparams, expected,
                n=12):
    encoding = inner_encoding
    if encoding is False:
        expected_type = type(csv.reader([]))
    else:
        expected_type = ListBytesReader
        try:
            line = line.encode(encoding)
        except UnicodeEncodeError:
            pytest.skip('impossible combination of line and encoding')

    with warnings.catch_warnings():
        warnings.simplefilter('error')
        r = reader([line] * n, encoding=encoding, **fmtparams)
    assert isinstance(r, expected_type)
    assert hasattr(r, '__next__')
    assert iter(r) is r
    assert r.line_num == 0
    assert next(r) == expected
    assert r.line_num == 1
    assert list(r) == [expected] * (n - 1)
    with pytest.raises(StopIteration):
        next(r)


def test_named_tuple_reader():  # noqa: N802
    reader = NamedTupleReader(['spam,eggs\r\n', '1,2\r\n'])
    assert reader.dialect.delimiter == ','
    assert reader.line_num == 0
    assert reader.row_cls is None

    row = next(reader)
    assert row == ('1', '2')
    assert row == type(row)(spam='1', eggs='2')
    assert type(row) is reader.row_cls
    assert issubclass(reader.row_cls, tuple)
    assert reader.row_cls.__name__ == 'Row'
    assert reader.row_cls._fields == ('spam', 'eggs')
    for _ in range(2):
        assert reader.line_num == 2
        assert not list(reader)


def test_named_tuple_reader_empty():  # noqa: N802
    reader = NamedTupleReader([])
    with pytest.raises(RuntimeError, match=r'missing header'):
        next(reader)


@pytest.mark.parametrize('header, match',
                         [('1spam,eggs\r\n',
                           r'start with a number|valid identifiers'),  # noqa: N802
                          ('spam spam,eggs\r\n',
                           r'alphanumeric|valid identifiers'),
                          ('spam.spam,eggs\r\n',
                           r'alphanumeric|valid identifiers'),
                          ('spam-spam,eggs\r\n',
                           r'alphanumeric|valid identifiers'),
                          ('class,eggs,\r\n',
                           r'keyword'),
                          ('_spam,eggs\r\n',
                           r'underscore')])
def test_named_tuple_reader_invalid_fieldname(header, match):
    reader = NamedTupleReader([header, '1,2\r\n'])
    with pytest.raises(ValueError, match=match):
        next(reader)


def test_named_tuple_reader_rename():  # noqa: N802
    lines = ['def,spam.eggs,spam\r\n', '1,2,3\r\n']
    reader = NamedTupleReader(lines, rename=True)
    (row,) = reader

    assert row == ('1', '2', '3')
    assert row == type(row)(_0='1', _1='2', spam='3')
    assert type(row) is reader.row_cls
    assert reader.row_cls._fields == ('_0', '_1', 'spam')


def test_named_tuple_reader_rename_callable():  # noqa: N802
    lines = ['spam.eggs,spam\r\n', '1,2\r\n']
    reader = NamedTupleReader(lines, rename=lambda x: x.replace('.', '_'))
    (row,) = reader

    assert row == ('1', '2')
    assert row == type(row)(spam_eggs='1', spam='2')
    assert type(row) is reader.row_cls
    assert reader.row_cls._fields == ('spam_eggs', 'spam')


def test_named_tuple_reader_row_name(row_name='Spam'):  # noqa: N802
    lines = ['spam,eggs\r\n', '1,2\r\n']
    reader = NamedTupleReader(lines, row_name=row_name)
    (row,) = reader

    assert row == ('1', '2')
    assert row == type(row)(spam='1', eggs='2')
    assert type(row) is reader.row_cls
    assert reader.row_cls.__name__ == row_name
