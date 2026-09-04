"""Exceptions raised by this library.

Transport and protocol failures keep their ``modbus_connection`` types
(``ModbusError`` and its subclasses) so a consumer handles one hierarchy for
everything that happens on the wire. The exceptions here cover conditions that
are specific to the SMA profile and are decided *before* a request goes out.
"""

from __future__ import annotations


class SmaError(Exception):
    """Base class for every SMA-specific error."""


class SmaValueValidationError(SmaError, ValueError):
    """A value is outside the range the manufacturer documents for the field.

    Raised by a field's write validator before anything reaches the device.
    """


class SmaWriteProtectionError(SmaError):
    """A write was refused by this library's own guard rails.

    SMA warns that the parameters behind read/write registers are held in flash
    and are meant for long-term settings: writing them on a schedule destroys
    the flash. Parameters intended for grid management services are exempt and
    may be written cyclically.

    A field the manufacturer does not mark as cyclically writable therefore
    needs an explicit opt-in. See :mod:`sma_modbus.data_model`.
    """


class SmaGridGuardError(SmaError):
    """A Grid Guard-protected parameter was written without an unlocked session.

    Grid-protection settings are locked behind the installer's personal SMA
    Grid Guard code. Unlock the device with
    :func:`sma_modbus.data_model.async_login_grid_guard` first.
    """
