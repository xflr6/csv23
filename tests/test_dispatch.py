import csv

import pytest

from csv23._dispatch import get_reader, get_writer
from csv23.readers import UnicodeBytesReader, DictReader
from csv23.writers import UnicodeTextWriter, UnicodeBytesWriter, DictWriter
from csv23.extras import NamedTupleReader, NamedTupleWriter


@pytest.mark.parametrize(
    'rowtype, linetype, expected',
    [('list', 'text', csv.reader),
     ('list', 'bytes', UnicodeBytesReader),
     ('dict', 'text', DictReader),
     ('dict', 'bytes', DictReader),
     ('namedtuple', 'text', NamedTupleReader),
     ('namedtuple', 'bytes', NamedTupleReader)])
def test_get_reader(rowtype, linetype, expected):
    assert get_reader(rowtype, linetype) is expected


@pytest.mark.parametrize(
    'rowtype, linetype, expected',
    [('list', 'text', UnicodeTextWriter),
     ('list', 'bytes', UnicodeBytesWriter),
     ('dict', 'text', DictWriter),
     ('dict', 'bytes', DictWriter),
     ('namedtuple', 'text', NamedTupleWriter),
     ('namedtuple', 'bytes', NamedTupleWriter)])
def test_get_writer(rowtype, linetype, expected):
    assert get_writer(rowtype, linetype) is expected
