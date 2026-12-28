"""Verify stdlib io.BytesIO.truncate(0) behaviour relevant for writers.py and shortcuts.py.

References:
    - https://docs.python.org/3/library/io.html#io.BytesIO
    - https://github.com/python/cpython/blob/main/Modules/_io/bytesio.c
    - https://bugs.python.org/issue8840
    - https://bugs.python.org/issue32228
    - https://bugs.python.org/issue30250
    - https://bugs.python.org/issue27261
    - https://bugs.python.org/issue26158
"""

import io


def test_truncate_zero_prepends_null_bytes():
    with io.BytesIO() as f:
        assert f.write(b'spam') == 4
        assert f.tell() == 4

        # https://docs.python.org/3/library/io.html#io.IOBase.truncate
        assert f.truncate(0) == 0
        assert f.tell() == 4

        assert f.write(b'eggs') == 4
        assert f.tell() == 8
        assert f.getvalue() == b'\x00\x00\x00\x00eggs'


def test_seek_zero_truncate_does_not_prepend_null_bytes():
    with io.BytesIO() as f:
        assert f.write(b'spam') == 4
        assert f.tell() == 4

        # https://docs.python.org/3/library/io.html#io.IOBase.seek
        assert f.seek(0) == 0
        assert f.truncate() == 0
        assert f.tell() == 0

        assert f.write(b'eggs') == 4
        assert f.tell() == 4
        assert f.getvalue() == b'eggs'
