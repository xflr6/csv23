"""Test ``endoding`` argument for openers, readers, and writers."""

import pytest

from csv23._dispatch import REGISTRY
from csv23.openers import open_reader, open_writer
from csv23.readers import reader
from csv23.writers import writer


@pytest.fixture
def stream(mocker):
    return mocker.sentinel.stream


@pytest.mark.parametrize('func, cls_key, mode',
                         [(open_reader, ('r', 'list', str), 'r'),
                          (open_writer, ('w', 'list', str), 'w')])
def test_open_func_encoding_none(mocker, mock_open, stream, nonclean_none_encoding,
                                 func, cls_key, mode):
    mock_cls = mocker.create_autospec(REGISTRY[cls_key])
    mocker.patch.dict(REGISTRY, {cls_key: mock_cls})

    with func(stream, encoding=None) as f:
        assert f is mock_cls.return_value

    mock_cls.assert_called_once_with(mock_open.return_value, dialect='excel')
    mock_open.assert_called_once_with(stream, encoding=nonclean_none_encoding,
                                      mode=mode, newline='')


@pytest.mark.parametrize('func, cls_key',
                         [(reader, ('r', 'list', bytes)),
                          (writer, ('w', 'list', bytes))])
def test_func_encoding_none(mocker, stream, none_encoding,
                            func, cls_key):
    mock_cls = mocker.create_autospec(REGISTRY[cls_key])
    mocker.patch.dict(REGISTRY, {cls_key: mock_cls})

    assert func(stream, encoding=None) is mock_cls.return_value

    mock_cls.assert_called_once_with(stream, 'excel', none_encoding)


@pytest.mark.parametrize('func',
                         [reader,
                          writer])
def test_reader_encoding_nonclean(stream, nonclean_encoding,
                                  func):
    with pytest.raises(NotImplementedError):
        func(stream, encoding=nonclean_encoding)
