"""Check the public API with mypy, without opening files at runtime."""

import io
from pathlib import Path
from typing import TYPE_CHECKING, assert_type

import csv23

if TYPE_CHECKING:
    from collections.abc import Iterator

    assert_type(next(csv23.reader(io.StringIO('a,b'))), list[str])
    assert_type(next(csv23.reader(io.BytesIO(b'a,b'), encoding='ascii')), list[str])
    assert_type(csv23.read_csv('a.csv'), Iterator[list[str]])
    assert_type(csv23.read_csv(Path('a.csv'), as_list=True), list[list[str]])
    assert_type(csv23.read_csv(io.StringIO('a,b'), encoding=None, as_list=True), list[list[str]])
    assert_type(csv23.write_csv(None, [['a']]), bytes)
    assert_type(csv23.write_csv(None, [['a']], encoding=None), str)
    assert_type(csv23.write_csv('a.csv', [['a']]), Path)
    assert_type(csv23.write_csv(io.BytesIO(), [['a']]), io.BytesIO)
    assert_type(csv23.write_csv(io.StringIO(), [['a']], encoding=None), io.StringIO)
    assert_type(next(csv23.iterrows('a.csv')), list[str])
    with csv23.open_csv('a.csv') as r:
        assert_type(next(r), list[str])
    with csv23.open_reader('a.csv', rowtype='dict') as records:
        assert_type(records, csv23.DictReader)
    with csv23.open_csv('a.csv', 'w', rowtype='dict', fieldnames=['a']) as w:
        assert_type(w, csv23.DictWriter)
        w.writeheader()
        w.writerow({'a': 1})
    with csv23.open_reader('a.csv', rowtype='namedtuple') as named:
        assert_type(named, csv23.NamedTupleReader)
        assert_type(next(named).a, str)
