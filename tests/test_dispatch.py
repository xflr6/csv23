import csv

import pytest

from csv23._dispatch import get_reader, get_writer
from csv23.readers import ListBytesReader, DictReader, NamedTupleReader
from csv23.writers import ListBytesWriter, DictWriter, NamedTupleWriter


@pytest.mark.parametrize('rowtype, line_type, expected',
                         [('list', str, csv.reader),
                          ('list', bytes, ListBytesReader),
                          ('dict', str, DictReader),
                          ('dict', bytes, DictReader),
                          ('namedtuple', str, NamedTupleReader),
                          ('namedtuple', bytes, NamedTupleReader)])
def test_get_reader(rowtype, line_type, expected):
    assert get_reader(rowtype, line_type) is expected


@pytest.mark.parametrize('rowtype, line_type, expected',
                         [('list', str, csv.writer),
                          ('list', bytes, ListBytesWriter),
                          ('dict', str, DictWriter),
                          ('dict', bytes, DictWriter),
                          ('namedtuple', str, NamedTupleWriter),
                          ('namedtuple', bytes, NamedTupleWriter)])
def test_get_writer(rowtype, line_type, expected):
    assert get_writer(rowtype, line_type) is expected
