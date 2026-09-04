"""Decoders for the SMA data formats no generic field helper covers.

Three of SMA's formats pack several values into one double word, and one is a
timestamp. Each is decoded here as a plain function over the raw integer, so
the logic is testable on its own and the field classes in
:mod:`sma_modbus.data_model` stay thin.
"""

from __future__ import annotations

import datetime as dt

# The release-type byte of a packed firmware version. SMA documents codes above
# 5 as carrying no special meaning, so they render as the number itself.
_RELEASE_TYPES = {
    0: "N",
    1: "E",
    2: "A",
    3: "B",
    4: "R",
    5: "S",
}


def _from_bcd(byte: int) -> int | None:
    """Decode one packed binary-coded-decimal byte, or None if malformed.

    Each nibble must be a decimal digit. A firmware register that has not been
    written yet can hold 0xFF bytes, which are not valid BCD.
    """
    high, low = byte >> 4, byte & 0x0F
    if high > 9 or low > 9:
        return None
    return high * 10 + low


def decode_firmware(value: int) -> str | None:
    """Decode an SMA ``FW`` double word into a version string.

    The four bytes are, from the most significant: ``Major`` and ``Minor`` as
    BCD, ``Build`` as a plain byte, and a release type. SMA's own example is
    ``0x01 0x05 0x0A 0x04`` for firmware ``1.05.10.R``.

    Returns ``None`` for a word whose BCD bytes are not decimal, which is what
    an unwritten register looks like.
    """
    major = _from_bcd((value >> 24) & 0xFF)
    minor = _from_bcd((value >> 16) & 0xFF)
    if major is None or minor is None:
        return None
    build = (value >> 8) & 0xFF
    release = value & 0xFF
    suffix = _RELEASE_TYPES.get(release, str(release))
    return f"{major}.{minor:02d}.{build}.{suffix}"


def decode_revision(value: int) -> str | None:
    """Decode an SMA ``REV`` double word into a four-part revision string.

    Each byte is one part, most significant first: ``0x02030405`` is
    ``"2.3.4.5"``.
    """
    parts = (
        (value >> 24) & 0xFF,
        (value >> 16) & 0xFF,
        (value >> 8) & 0xFF,
        value & 0xFF,
    )
    return ".".join(str(part) for part in parts)


def decode_timestamp(value: int) -> dt.datetime | None:
    """Decode an SMA ``DT`` / ``TM`` value: UTC seconds since the epoch.

    Zero means "not set" rather than 1970, so it decodes to ``None``. So does a
    value outside what :mod:`datetime` can represent, which is what a partly
    written register looks like.
    """
    if value == 0:
        return None
    try:
        return dt.datetime.fromtimestamp(value, tz=dt.UTC)
    except (OSError, OverflowError, ValueError):
        return None


def decode_duration(value: int, unit: str) -> int:
    """Return an SMA ``Dauer`` value unchanged.

    The format carries no scaling of its own: the register's own unit column
    says whether the number is seconds, minutes or hours. This exists so a
    duration field states its unit explicitly at the declaration site rather
    than leaving the reader to guess.
    """
    del unit  # documentation only; the raw value is already in that unit
    return value
