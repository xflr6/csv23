from collections.abc import Iterator

import pytest

from csv23 import iterrows

LINE = 'Wonderful Spam,Lovely Spam\r\n'

ROW = ['Wonderful Spam', 'Lovely Spam']


def test_iterrows(filepath, encoding,
                  line=LINE, expected=ROW):
    text = ''.join(f'{i:d},{line}' for i in range(1, 4))
    filepath.write_text(text, encoding=encoding, newline='')

    rows = iterrows(filepath, encoding=encoding)
    assert isinstance(rows, Iterator)

    assert next(rows) == ['1'] + expected
    assert next(rows) == ['2'] + expected
    assert list(rows) == [['3'] + expected]

    with pytest.raises(StopIteration):
        next(rows)
