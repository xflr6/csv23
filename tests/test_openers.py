from collections.abc import Iterator
import csv
import functools
import itertools
import sys

import pytest

from csv23.openers import open_csv, _open_csv_file

LINE = 'Wonderful Spam,Lovely Spam\r\n'

ROW = ['Wonderful Spam', 'Lovely Spam']


def test_open_csv(filepath, row=ROW):
    with open_csv(filepath, mode='w') as w:
        w.writerow(row)

    with open_csv(filepath) as r:
        assert list(r) == [row]

    with open_csv(filepath, 'r') as r:
        assert list(r) == [row]


@pytest.mark.parametrize('mode',
                         ['nonmode',
                          None,
                          object(),
                          []])
def test_open_csv_mode_invalid(mode,
                               filename='nonfile'):
    with pytest.raises(ValueError, match=r'invalid mode'):
        open_csv(filename, mode)


xfail_pypy = pytest.mark.xfail(sys.implementation.name == 'pypy',
                               reason='missing .close() on gc under PyPy',
                               raises=AssertionError)


@pytest.mark.parametrize('event',
                         ['close',
                          pytest.param('gc', marks=[xfail_pypy]),
                          RuntimeError])
def test_open_csv_file(mocker, mock_open,
                       event):
    stream = mock_open.return_value
    csv_func = mocker.create_autospec(csv.reader, return_value=itertools.count())
    filename = mocker.sentinel.filename
    dialect = mocker.sentinel.dialect
    kwargs = {'mode': mocker.sentinel.mode,
              'csv_func': functools.partial(csv_func, dialect=dialect),
              'encoding': mocker.sentinel.encoding}

    def iter_rows():
        with _open_csv_file(filename, **kwargs) as reader:
            yield from reader

    r = iter_rows()
    assert isinstance(r, Iterator)
    assert next(r) == 0
    mock_open.assert_called_once_with(filename, mode=kwargs['mode'],
                                      encoding=kwargs['encoding'],
                                      newline='')
    csv_func.assert_called_once_with(stream, dialect=dialect)
    stream.close.assert_not_called()

    assert next(r) == 1
    mock_open.assert_called_once()
    stream.close.assert_not_called()

    if event == 'close':
        r.close()
    elif event == 'gc':
        del r
    else:
        with pytest.raises(event):
            raise event

    mock_open.assert_called_once()
    if event in ('close', 'gc'):
        stream.close.assert_called_once_with()
