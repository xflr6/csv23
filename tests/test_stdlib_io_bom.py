"""Verify stdlib io.TextIOWrapper BOM-related behavior relevant for shortcuts.

References:
    - https://docs.python.org/3/library/io.html#io.TextIOWrapper
    - https://github.com/python/cpython/blob/main/Modules/_io/textio.c
    - https://github.com/python/cpython/blob/main/Lib/test/test_io/test_textio.py
    - https://docs.python.org/3/library/codecs.html#codecs.BOM
"""

import codecs
import io
import sys

import pytest

CHARSET_BOM = {'utf-8-sig': codecs.BOM_UTF8,
               'utf-16': codecs.BOM_UTF16,
               'utf-32': codecs.BOM_UTF32}

NO_BOM_ENCODING = {'utf-8-sig': 'utf-8',
                   'utf-16': {'little': 'utf-16-le',
                              'big': 'utf-16-be'}[sys.byteorder],
                   'utf-32': {'little': 'utf-32-le',
                              'big': 'utf-32-be'}[sys.byteorder]}


@pytest.mark.parametrize('charset, bom',
                         CHARSET_BOM.items())
def test_textio_seek_zero_prepends_bom(charset, bom):
    with io.TextIOWrapper(io.BytesIO(), encoding=charset) as writer:
        assert writer.write('spam') == 4
        writer.flush()

        assert (value := writer.buffer.getvalue()) == 'spam'.encode(charset)
        assert value.startswith(bom)

        # https://github.com/python/cpython/blob/3c7d52302456f47c2f19e1444c599c705d65358a/Lib/test/test_io/test_textio.py#L889-L902
        assert writer.seek(0) == 0
        assert writer.truncate() == 0
        assert writer.write('eggs') == 4
        writer.flush()

        assert (value := writer.buffer.getvalue()) == 'eggs'.encode(charset)
        assert value.startswith(bom)

    assert writer.closed and writer.buffer.closed


@pytest.mark.parametrize('charset, bom',
                         CHARSET_BOM.items())
def test_textio_buffer_seek_zero_does_not_prepend_bom(charset, bom):
    with io.TextIOWrapper(io.BytesIO(), encoding=charset) as writer:
        assert writer.write('spam') == 4
        writer.flush()

        assert (value := writer.buffer.getvalue()) == 'spam'.encode(charset)
        assert value.startswith(bom)

        assert writer.buffer.seek(0) == 0
        assert writer.truncate() == 0
        assert writer.write('eggs') == 4
        writer.flush()

        encoding = NO_BOM_ENCODING[charset]
        assert (value := writer.buffer.getvalue()) == 'eggs'.encode(encoding)
        assert not value.startswith(bom)


@pytest.mark.parametrize('charset, bom',
                         CHARSET_BOM.items())
def test_codecs_seek_zero_prepends_bom(charset, bom):
    with codecs.getwriter(charset)(io.BytesIO()) as writer:
        assert writer.write('spam') is None
        writer.flush()

        assert (value := writer.stream.getvalue()) == 'spam'.encode(charset)
        assert value.startswith(bom)

        # https://github.com/python/cpython/blob/a07be03aaa4fb1905cd4c4b978f6bb6c049202c7/Lib/codecs.py#L402-L406
        # calls https://docs.python.org/3/library/codecs.html#codecs.StreamWriter.reset
        assert writer.seek(0) is None
        assert writer.truncate() == 0
        assert writer.write('eggs') is None
        writer.flush()

        assert (value := writer.stream.getvalue()) == 'eggs'.encode(charset)
        assert value.startswith(bom)

    assert writer.closed and writer.stream.closed


@pytest.mark.parametrize('charset, bom',
                         CHARSET_BOM.items())
def test_codecs_stream_seek_zero_does_not_prepend_bom(charset, bom):
    with codecs.getwriter(charset)(io.BytesIO()) as writer:
        assert writer.write('spam') is None
        writer.flush()

        assert (value := writer.stream.getvalue()) == 'spam'.encode(charset)
        assert value.startswith(bom)

        assert writer.stream.seek(0) == 0
        assert writer.truncate() == 0
        assert writer.write('eggs') is None
        writer.flush()

        encoding = NO_BOM_ENCODING[charset]
        assert (value := writer.stream.getvalue()) == 'eggs'.encode(encoding)
        assert not value.startswith(bom)
