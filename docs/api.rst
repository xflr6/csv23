.. _api:

API Reference
=============

Shortcuts
---------

.. autosummary::
    :nosignatures:

    csv23.read_csv
    csv23.write_csv
    csv23.iterrows


High level interface
--------------------

.. autosummary::
    :nosignatures:

    csv23.open_csv
    csv23.open_reader
    csv23.open_writer


CSV readers and writers
-----------------------

.. autosummary::
    :nosignatures:

    csv23.reader
    csv23.writer
    csv23.DictReader
    csv23.DictWriter
    csv23.NamedTupleReader
    csv23.NamedTupleWriter


``read_csv()``, ``write_csv()``, and ``iterrows()``
---------------------------------------------------

.. autofunction:: csv23.read_csv
.. autofunction:: csv23.write_csv
.. autofunction:: csv23.iterrows


``open_csv()``, ``open_reader()``, and ``open_writer()``
--------------------------------------------------------

.. autofunction:: csv23.open_csv
.. autofunction:: csv23.open_reader
.. autofunction:: csv23.open_writer


``reader()``  and ``writer()``
------------------------------

.. autofunction:: csv23.reader
.. autofunction:: csv23.writer


``DictReader``  and ``DictWriter``
----------------------------------

.. autoclass:: csv23.DictReader
.. autoclass:: csv23.DictWriter


``NamedTupleReader``  and ``NamedTupleWriter``
----------------------------------------------

.. autoclass:: csv23.NamedTupleReader
    :members:
        __next__,
        dialect, line_num,
        row_cls

.. autoclass:: csv23.NamedTupleWriter
    :members:
        writerow, writerows,
        dialect
