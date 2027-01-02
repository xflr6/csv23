import collections
import csv

import pytest

import csv23.dialects
from csv23.openers import open_writer
from csv23.writers import writer, ListBytesWriter, NamedTupleWriter

EXCEL = {}

QSLASH = {'quoting': csv.QUOTE_MINIMAL, 'escapechar': '\\'}

SLASH = {'quoting': csv.QUOTE_NONE, 'escapechar': '\\'}

ASCII = {'dialect': 'ascii'}

ROW_FORMAT_LINE = [(['spam', 'spam spam', 'eggs, eggs'], EXCEL,
                    'spam,spam spam,"eggs, eggs"\r\n'),
                   (['spam\n eggs', '"spam"', 'eggs "eggs" eggs'], EXCEL,
                    '"spam\n eggs","""spam""","eggs ""eggs"" eggs"\r\n'),
                   (['sp\u00e4m', '\u00ebggs'], EXCEL,
                    'sp\u00e4m,\u00ebggs\r\n'),
                   (['sp\u00e5m', '\u20acggs'], EXCEL,
                    'sp\u00e5m,\u20acggs\r\n'),
                   (['spam', 'e\U0001d11e\U0001d11es'], EXCEL,
                    'spam,e\U0001d11e\U0001d11es\r\n'),
                   (['spam\\eggs'], QSLASH,
                    'spam\\\\eggs\r\n'),
                   (['spam\\eggs'], SLASH,
                    'spam\\\\eggs\r\n'),
                   (['spam', 'spam spam', 'eggs, eggs'], ASCII,
                    'spam\x1fspam spam\x1feggs, eggs\x1e')]


@pytest.mark.parametrize('row, fmtparams, expected',
                         ROW_FORMAT_LINE)
def test_open_writer(filepath, encoding,
                     row, fmtparams, expected,
                     n=12):
    try:
        expected.encode(encoding)
    except UnicodeEncodeError:
        pytest.skip('impossible combination of row and encoding')

    write_n = len(expected)

    with open_writer(filepath, encoding=encoding, **fmtparams) as w:
        written = w.writerow(row)
        w.writerows([row] * (n - 1))

    line = filepath.read_bytes().decode(encoding)
    assert line == expected * n
    assert written == write_n


@pytest.mark.parametrize('row, fmtparams, expected, match',
                         [(['spam', 'spam spam', 'eggs\x1f eggs'], ASCII,
                           csv.Error, r'need to escape'),
                          (['spam', 'spam spam', 'eggs\x1e eggs'], ASCII,
                           csv.Error, r'need to escape')])
def test_open_writer_fail(filepath, encoding,
                          row, fmtparams, expected, match):
    with open_writer(filepath, encoding=encoding, **fmtparams) as w:
        with pytest.raises(expected, match=match):
            w.writerow(row)


@pytest.mark.parametrize('row, fmtparams, expected',
                         ROW_FORMAT_LINE)
def test_writer(mocker, filepath, inner_encoding,
                row, fmtparams, expected,
                n=12):
    encoding = inner_encoding
    if encoding is False:
        expected_type = type(csv.writer(mocker.mock_open()()))
        write_n = len(expected)
        file_encoding = 'utf-8'
        open_kwargs = {'mode': 'w', 'encoding': file_encoding, 'newline': ''}
    else:
        expected_type = ListBytesWriter
        try:
            write_n = len(expected.encode(encoding))
        except UnicodeEncodeError:
            pytest.skip('impossible combination of row and encoding')
        file_encoding = encoding
        open_kwargs = {'mode': 'wb'}

    with open(filepath, **open_kwargs) as f:
        w = writer(f, encoding=encoding, **fmtparams)
        assert isinstance(w, expected_type)
        written = w.writerow(row)
        w.writerows([row] * (n - 1))

    line = filepath.read_bytes().decode(file_encoding)
    assert line == expected * n
    assert written == write_n


Row = collections.namedtuple('Row', field_names=['column_1', 'column_2'])


@pytest.mark.parametrize('rows, lines',
                         [([Row('spam', 'spam spam'),
                            Row('eggs', 'eggs, eggs')],  # noqa: N802
                           ['column_1,column_2\r\n',
                            'spam,spam spam\r\n',
                            'eggs,"eggs, eggs"\r\n'])])
def test_named_tuple_writer(mocker,
                            rows, lines):
    mock_open = mocker.mock_open()
    with mock_open('spam.csv', mode='w') as f:
        writer = NamedTupleWriter(f)
        assert writer.dialect.delimiter == ','
        writer.writerows(rows)

    expected = ([mocker.call.write(l) for l in lines]  # noqa: E741
                + [mocker.call.close()])
    assert f.method_calls == expected
