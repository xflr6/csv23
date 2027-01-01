from collections.abc import Iterator
import contextlib
import functools
import hashlib
import importlib
import io
import pathlib
import sys
import zipfile

import pytest

from csv23.shortcuts import read_csv, write_csv

ROWS = [['sp\xe4m', 'eggs']]

STRING = 'sp\xe4m,eggs\r\n'

ENCODING = 'utf-8'

BYTES = b'sp\xc3\xa4m,eggs\r\n'

HEADER = ['key', 'value']

H_STRING = 'key,value\r\n'

H_BYTES = b'key,value\r\n'


@pytest.mark.parametrize('src, encoding, expected',
                         [(BYTES, ENCODING, ROWS),
                          (H_BYTES + BYTES, ENCODING, [HEADER] + ROWS),
                          (BYTES, None, (TypeError,
                                         r'need encoding')),
                          (STRING, None, ROWS),
                          (H_STRING + STRING, None, [HEADER] + ROWS),
                          (STRING, ENCODING, (TypeError,
                                              r'bytes-like object expected'))])
def test_read_csv_iobase(tmp_path,
                         src, encoding, expected):
    kwargs = {'encoding': encoding}
    with (io.BytesIO if isinstance(src, bytes) else io.StringIO)(src) as buf:
        if isinstance(expected, tuple):
            (exception, match) = expected
            with pytest.raises(exception, match=match):
                read_csv(buf, **kwargs)
            assert not buf.closed, 'leave passed buffer open for the caller'
            return

        assert read_csv(buf, as_list=True, **kwargs) == expected
        assert not buf.closed, 'leave passed buffer open for the caller'
        buf.seek(0)
        rows = read_csv(buf, **kwargs)
        assert isinstance(rows, Iterator)
        assert list(rows) == expected
        del rows
        assert not buf.closed

    source = tmp_path / 'spam.csv'
    if isinstance(src, bytes) and encoding is not None:
        source.write_bytes(src)
        open_kwargs = {'mode': 'rb'}
    elif isinstance(src, str) and encoding is None:
        source.write_text(src, encoding='utf-8', newline='')
        open_kwargs = {'mode': 'rt', 'encoding': 'utf-8', 'newline': ''}
        kwargs['encoding'] = None
    else:
        raise RuntimeError('impossible combination')
    with source.open(**open_kwargs) as f:
        assert read_csv(f, as_list=True, **kwargs) == expected
        assert not f.closed
        f.seek(0)
        assert list(read_csv(f, **kwargs)) == expected
        assert not f.closed


@pytest.mark.parametrize('src, encoding, expected',
                         [(BYTES, ENCODING, ROWS),
                          (STRING, None, ROWS)])
def test_read_csv_iobase_reuse(src, encoding, expected):
    kwargs = {'encoding': encoding}
    with (io.BytesIO if isinstance(src, bytes) else io.StringIO)(src) as buf:
        for _ in range(2):
            assert read_csv(buf, as_list=True, **kwargs) == expected
            buf.seek(0)
        for _ in range(2):
            read_csv(buf, **kwargs).close()
            assert not buf.closed
        for _ in range(2):
            assert next(read_csv(buf, **kwargs)) == expected[0]
            buf.seek(0)
        for _ in range(2):
            assert list(read_csv(buf, **kwargs)) == expected
            buf.seek(0)
        assert not buf.closed


@pytest.mark.parametrize('raw, encoding, expected',
                         [(BYTES, ENCODING, ROWS),
                          (H_BYTES + BYTES, ENCODING, [HEADER] + ROWS),
                          (BYTES, None, (TypeError,
                                         r'need encoding'))])
def test_read_csv_filename(tmp_path,
                           raw, encoding, expected):
    target = tmp_path / 'spam.csv'
    target.write_bytes(raw)

    kwargs = {'encoding': encoding}

    if isinstance(expected, tuple):
        (exception, match) = expected
        with pytest.raises(exception, match=match):
            read_csv(target, **kwargs)
        return

    assert read_csv(target, as_list=True, **kwargs) == expected
    assert list(read_csv(target, **kwargs)) == expected


@pytest.mark.parametrize('after_use', [False,
                                       True])
def test_read_csv_filename_close_iterator(mocker, after_use):
    mock_open = mocker.mock_open(read_data=STRING)
    if sys.version_info < (3, 15):
        enter_args = [mocker.ANY]
        exit_args = [mocker.ANY] * 4
        # work around https://github.com/python/cpython/issues/150484
        cm = mock_open.return_value

        def _exit_side_effect(*_):
            cm.close()

        cm.__exit__.side_effect = _exit_side_effect
    else:
        enter_args = []
        exit_args = [mocker.ANY] * 3
    mock_get_open = mocker.patch('csv23.shortcuts._get_open_func',
                                 autospec=True,
                                 return_value=mock_open)

    filename = 'spam.csv'
    rows = read_csv(filename)
    assert isinstance(rows, Iterator)

    mock_get_open.assert_called_once_with(filename, autocompress=False)
    expected_calls = [
        mocker.call(filename, mode='rt', encoding='utf-8', newline=''),
        mocker.call().__enter__(*enter_args),
        mocker.call().__iter__()]
    assert mock_open.mock_calls == expected_calls

    if after_use:
        (expected,) = ROWS
        assert next(rows) == expected
        assert mock_open.mock_calls == expected_calls

    rows.close()
    expected_calls += [mocker.call().__exit__(*exit_args),
                       mocker.call().close()]
    assert mock_open.mock_calls == expected_calls


@pytest.mark.parametrize('raw, encoding, expected',
                         [(BYTES, ENCODING, ROWS),
                          (H_BYTES + BYTES, ENCODING, [HEADER] + ROWS),
                          (BYTES, None, (TypeError,
                                         r'need encoding'))])
def test_read_csv_zipfile(tmp_path,
                          raw, encoding, expected):
    archive = tmp_path / 'spam.zip'
    filename = 'spam.csv'
    with (zipfile.ZipFile(archive, mode='w') as z,
          z.open(filename, mode='w') as f):
        f.write(raw)
    assert archive.exists()
    assert archive.stat().st_size

    kwargs = {'encoding': encoding}

    with zipfile.ZipFile(archive) as z, z.open(filename) as f:
        assert z.namelist() == [filename]
        z.read(filename) == raw
        if isinstance(expected, tuple):
            assert encoding is None
            (exception, match) = expected
            with pytest.raises(exception, match=match):
                read_csv(f, **kwargs)
            assert not f.closed
            return

        assert read_csv(f, as_list=True, **kwargs) == expected
        assert not f.closed
        f.seek(0)
        assert list(read_csv(f, **kwargs)) == expected
        assert not f.closed


def test_read_csv_autocompress_warning(tmp_path):
    target = tmp_path / 'spam.csv.gz'
    target.touch()
    with pytest.warns(UserWarning, match=r'has suffix='):
        read_csv(target)


@pytest.mark.parametrize('rows, header, encoding, expected',
                         [(ROWS, None, ENCODING, BYTES),
                          (ROWS, HEADER, ENCODING, H_BYTES + BYTES),
                          (ROWS, None, None, STRING),
                          (ROWS, HEADER, None, H_STRING + STRING)])
def test_write_csv_none(rows, header, encoding, expected):
    result = write_csv(None, rows, header=header, encoding=encoding)
    assert result == expected


@pytest.mark.parametrize('cls, rows, header, encoding, expected',
                         [(io.BytesIO, ROWS, None, ENCODING, BYTES),
                          (io.BytesIO, ROWS, HEADER, ENCODING, H_BYTES + BYTES),
                          (io.BytesIO, ROWS, None, None, (TypeError,
                                                          r'bytes-like object is required')),
                          (io.StringIO, ROWS, None, None, STRING),
                          (io.StringIO, ROWS, HEADER, None, H_STRING + STRING),
                          (io.StringIO, ROWS, None, ENCODING, (TypeError,
                                                               (r'(string|unicode)'
                                                                r' argument expected')))])
def test_write_csv_iobase(cls, rows, header, encoding, expected):
    kwargs = {'header': header, 'encoding': encoding}
    with cls() as buf:
        if isinstance(expected, tuple):
            (exception, match) = expected
            with pytest.raises(exception, match=match):
                write_csv(buf, rows, **kwargs)
            assert not buf.closed, 'leave passed buffer open for the caller'
            return

        result = write_csv(buf, rows, **kwargs)
        assert result is buf
        assert result.getvalue() == expected


@pytest.mark.parametrize('filename, rows, header, encoding, expected',
                         [('spam.csv', ROWS, None, ENCODING, BYTES),
                          ('spam.csv', ROWS, HEADER, ENCODING, H_BYTES + BYTES),
                          (pathlib.Path('spam.csv'), ROWS, None, ENCODING, BYTES),
                          ('nonfilename', ROWS, None, None, (TypeError,
                                                             r'need encoding'))])
def test_write_csv_filename(tmp_path,
                            filename, rows, header, encoding, expected):
    kwargs = {'header': header, 'encoding': encoding}
    filename = tmp_path / filename

    if isinstance(expected, tuple):
        assert encoding is None
        (exception, match) = expected
        with pytest.raises(exception, match=match):
            write_csv(filename, rows, **kwargs)
        return

    with contextlib.chdir(tmp_path):
        result = write_csv(filename, rows, **kwargs)
        assert result.exists()
        assert filename.exists()
        assert result.samefile(filename)

    assert filename.stat().st_size
    assert filename.read_bytes() == expected


@pytest.mark.parametrize('rows, header, encoding, expected',
                         [(ROWS, None, ENCODING, BYTES),
                          (ROWS, HEADER, ENCODING, H_BYTES + BYTES),
                          (ROWS, None, None, (TypeError,
                                              (r'bytes-like object is required'
                                               r'|does not support the buffer interface')))])
def test_write_csv_zipfile(tmp_path,
                           rows, header, encoding, expected):
    kwargs = {'header': header, 'encoding': encoding}

    archive = tmp_path / 'spam.zip'
    filename = 'spam.csv'
    with (zipfile.ZipFile(archive, mode='w') as z,
          z.open(filename, mode='w') as f):
        if encoding is None:
            (exception, match) = expected
            with pytest.raises(exception, match=match):
                write_csv(f, rows, **kwargs)
            return

        result = write_csv(f, rows, **kwargs)

    assert result is f
    assert archive.exists()
    assert archive.stat().st_size
    with zipfile.ZipFile(archive) as z:
        assert z.namelist() == [filename]
        assert z.read(filename) == expected


@pytest.mark.parametrize(
    'rows, header, encoding, hash_name, expected',
    [([], None, ENCODING, 'sha256', hashlib.sha256(b'').hexdigest()),
     ([['spam']], None, ENCODING, 'sha256', hashlib.sha256(b'spam\r\n').hexdigest()),
     ([], ['spam'], ENCODING, 'sha256', hashlib.sha256(b'spam\r\n').hexdigest()),
     (ROWS, None, ENCODING, 'sha256', 'c793b37cb2008e5591d127db8232085e'
                                      '64944cae5315ca886f57988343f5b111'),
     (ROWS, HEADER, ENCODING, 'sha256', 'ddbbcd4f1b15f3834f5a9ee59a6ee7837'
                                        '7474df6d9b017216b89129ecc394608'),
     (ROWS, None, ENCODING, 'md5', '67bac4eb7cd16ea8eaf454eafa559d34'),
     (ROWS, None, 'utf-16', 'sha1', {'little': 'b0e0578b8149619569a4f56a3e6d05fed7de788f',
                                     'big': 'cdb41df63c3c5e87ce4c87cfa6058b2e81c40112'}[sys.byteorder]),
     (ROWS, None, 'utf-16-le', 'sha1', '3f49d7d103251f7d4db79ca6eac67f239c71327a'),
     (ROWS, None, 'utf-16-be', 'sha1', '69e6b3af0972e350bbc7f6dd9bb92f13d2e9fee0'),
     (ROWS, None, None, 'sha256', (TypeError, r'need encoding'))])
def test_write_csv_hash(rows, header, encoding, hash_name, expected):
    kwargs = {'header': header, 'encoding': encoding}
    hashsum = hashlib.new(hash_name)

    if isinstance(expected, tuple):
        assert encoding is None
        (exception, match) = expected
        with pytest.raises(exception, match=match):
            write_csv(hashsum, rows, **kwargs)
        return

    result = write_csv(hashsum, rows, **kwargs)

    assert result is hashsum
    assert result.hexdigest() == expected


def test_write_csv_hash_bom_encoding(monkeypatch, mocker, hash_name='sha256'):
    monkeypatch.setattr('csv23.shortcuts.HASH_UPDATE_BATCH_SIZE', 5)

    class HashSpy:
        """Replacement for mock.create_autospec(<hash object>) with delegation."""

        def __init__(self, hash_name):
            self.hashsum = hashlib.new(hash_name)
            self.mock_calls = []

        def hexdigest(self):
            self.mock_calls.append(mocker.call.hexdigest())
            return self.hashsum.hexdigest()

        def update(self, data):
            # Make a copy of the bytes in the memoryview-object returned by
            # https://docs.python.org/3/library/io.html#io.BytesIO.getbuffer
            # to avoid a
            # 'BufferError: Existing exports of data: object cannot be re-sized'.
            self.mock_calls.append(mocker.call.update(bytes(data)))
            self.hashsum.update(data)

    result = write_csv(HashSpy(hash_name), [(i,) for i in range(10)],
                       encoding='utf-8-sig')

    assert isinstance(result, HashSpy)
    assert result.mock_calls == [
        mocker.call.update(b'\xef\xbb\xbf0\r\n1\r\n2\r\n3\r\n4\r\n'),
        mocker.call.update(b'5\r\n6\r\n7\r\n8\r\n9\r\n')]

    expected_data = b'\xef\xbb\xbf0\r\n1\r\n2\r\n3\r\n4\r\n5\r\n6\r\n7\r\n8\r\n9\r\n'
    expected = hashlib.new(hash_name, expected_data).hexdigest()
    assert result.hashsum.hexdigest() == expected


@pytest.mark.parametrize('rows, header, encoding, hash_name',
                         [([], None, ENCODING, 'sha256'),
                          ([['spam']], None, ENCODING, 'sha256'),
                          ([], ['spam'], ENCODING, 'sha256'),
                          (ROWS, HEADER, ENCODING, 'sha256'),
                          (ROWS, HEADER, 'utf-16', 'sha1'),
                          ([(i,) for i in range(10)], None, 'utf-8-sig', 'sha256')])
def test_write_csv_equivalence(monkeypatch, tmp_path,
                               rows, header, encoding, hash_name):
    if len(rows) > 5:
        # lower batch size to cover *multiple* batched update_hashsum() calls
        monkeypatch.setattr('csv23.shortcuts.HASH_UPDATE_BATCH_SIZE', 5)

    make_hash = functools.partial(hashlib.new, hash_name)
    kwargs = {'header': header, 'encoding': encoding}
    r_hash = write_csv(make_hash(), rows, **kwargs)

    r_none = write_csv(None, rows, **kwargs)
    r_write = write_csv(io.BytesIO(), rows, **kwargs).getvalue()
    r_filename = write_csv(tmp_path / 'spam.csv', rows, **kwargs).read_bytes()

    assert (r_hash.hexdigest()
            == make_hash(r_none).hexdigest()
            == make_hash(r_write).hexdigest()
            == make_hash(r_filename).hexdigest())


@pytest.mark.parametrize('filename, open_module, raw, encoding, rows',
                         [('spam.csv.bz2', 'bz2', BYTES, ENCODING, ROWS),
                          ('spam.csv.gz', 'gzip', BYTES, ENCODING, ROWS),
                          ('spam.csv.xz', 'lzma', BYTES, ENCODING, ROWS)])
def test_roundtrip_csv_autocompress(tmp_path,
                                    filename, open_module, raw, encoding,
                                    rows):
    filename = tmp_path / filename
    open_module = importlib.import_module(open_module)
    with open_module.open(filename, mode='wb') as f:
        f.write(raw)

    kwargs = {'encoding': encoding, 'autocompress': True}
    assert read_csv(filename, as_list=True, **kwargs) == rows
    filename.unlink()

    result = write_csv(filename, rows, **kwargs)
    assert result.exists()
    assert result.samefile(filename)

    assert read_csv(filename, as_list=True, **kwargs) == rows
    assert list(read_csv(filename, **kwargs)) == rows
