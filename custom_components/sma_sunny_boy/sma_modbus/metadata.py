"""Neutral datapoint metadata carried alongside every modelled field.

``modbus_connection`` fields carry the codec and a ``unit`` label. The SMA
parameter list documents rather more per register: which manufacturer channel
it belongs to, the data type and format it is stated in, who may read and write
it, whether it sits behind the Grid Guard code, and whether it is one of the
few parameters SMA permits writing cyclically.

An application needs that to present a datapoint sensibly — a unit and a step
for a number input, the option list for a selector, a diagnostic category for
an installer-level value. Keeping it on the field means the model *is* the
datasheet, and no consumer has to re-derive it from the manufacturer's HTML.

The dataclasses here are deliberately framework-neutral: no Home Assistant, no
UI vocabulary, just what the manufacturer states.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum, StrEnum
from typing import Any, Literal

ValueKind = Literal["number", "enum", "string", "raw", "datetime", "version", "ip"]


class AccessLevel(StrEnum):
    """The user level SMA requires for a datapoint.

    The parameter list shows these as the icons in its "Read Level" and
    "Write Level" columns.
    """

    NONE = "none"
    """Not applicable — the column shows a dash."""

    USER = "user"
    INSTALLER = "installer"
    SERVICE = "service"


class AccessMode(StrEnum):
    """The manufacturer's "SMA Modbus Access" column."""

    READ_ONLY = "ro"
    READ_WRITE = "rw"
    WRITE_ONLY = "wo"

    @property
    def readable(self) -> bool:
        """Whether the register answers a read request."""
        return self is not AccessMode.WRITE_ONLY

    @property
    def writable(self) -> bool:
        """Whether the register accepts a write request."""
        return self is not AccessMode.READ_ONLY


class DataType(StrEnum):
    """An SMA data type, from the parameter list's "SMA Modbus Data Type"."""

    S16 = "S16"
    S32 = "S32"
    S64 = "S64"
    U16 = "U16"
    U32 = "U32"
    U64 = "U64"
    STR32 = "STR32"


class DataFormat(StrEnum):
    """An SMA data format, from the "SMA Modbus Data Format" column.

    The format says how to interpret the value the data type carries: how many
    decimal places, whether it is a coded tag, a duration, an address, and so
    on.
    """

    FIX0 = "FIX0"
    FIX1 = "FIX1"
    FIX2 = "FIX2"
    FIX3 = "FIX3"
    FIX4 = "FIX4"
    DURATION = "Dauer"
    """Time in seconds, minutes or hours depending on the register."""

    TAGLIST = "TAGLIST"
    """A coded numerical value; the codes are listed with the register."""

    TEMP = "TEMP"
    """A temperature with one decimal place."""

    RAW = "RAW"
    UTF8 = "UTF8"
    IP4 = "IP4"
    FW = "FW"
    """A packed firmware version — see `sma_modbus.utils.decode_firmware`."""

    REV = "REV"
    """A packed four-part revision number."""

    DT = "DT"
    """A UTC timestamp in seconds."""

    FUNCTION_SEC = "FUNKTION_SEC"
    """Writing the register triggers a function rather than storing a value."""

    HIDDEN = "HIDDEN"
    """Undocumented internal value; exposed raw, for diagnostics only."""


class WriteClass(StrEnum):
    """How often a writable register may safely be written.

    SMA is explicit that this matters: the parameters behind most read/write
    registers live in flash and are intended for long-term device settings.
    Writing them on a schedule destroys the flash. The registers for grid
    management services are built for exactly that and carry no such limit.
    """

    NOT_WRITABLE = "not_writable"

    SETTING = "setting"
    """A stored device setting. Write on user action only, never on a timer."""

    CYCLIC = "cyclic"
    """A grid-management setpoint. Safe to write repeatedly."""

    FUNCTION = "function"
    """A command register: writing it performs an action."""


@dataclass(frozen=True)
class NumberMetadata:
    """Metadata for numeric SMA values."""

    min_value: float | int | None = None
    max_value: float | int | None = None
    step: float | int | None = None
    digits: int | None = None
    unit: str | None = None
    scale: float = 1.0


@dataclass(frozen=True)
class OptionMetadata:
    """One option of a coded (TAGLIST) value."""

    key: str
    """The SMA short key, lowercased — e.g. ``"ok"`` for tag 307."""

    value: int
    """The SMA tag number."""

    label: str | None = None
    """The manufacturer's display text — e.g. ``"Ok"``."""


@dataclass(frozen=True)
class EnumMetadata:
    """Metadata for a coded SMA value."""

    enum_type: type[IntEnum] | None
    options: tuple[OptionMetadata, ...] = ()


@dataclass(frozen=True)
class DatapointMetadata:
    """What the manufacturer states about one SMA datapoint."""

    value_kind: ValueKind
    address: int
    """The SMA Modbus register address, as printed in the parameter list."""

    channel: str | None = None
    """The SMA Speedwire channel name, e.g. ``"GridMs.TotW"``."""

    name: str | None = None
    """The manufacturer's English description of the register."""

    group: str | None = None
    """The manufacturer's menu path for the datapoint."""

    data_type: DataType | None = None
    data_format: DataFormat | None = None
    access: AccessMode = AccessMode.READ_ONLY
    read_level: AccessLevel = AccessLevel.NONE
    write_level: AccessLevel = AccessLevel.NONE
    grid_guard: bool = False
    """Whether changing this parameter needs an unlocked Grid Guard session."""

    write_class: WriteClass = WriteClass.NOT_WRITABLE
    number: NumberMetadata | None = None
    enum: EnumMetadata | None = None

    @property
    def writable(self) -> bool:
        """Whether this library exposes the datapoint for writing."""
        return self.write_class is not WriteClass.NOT_WRITABLE


def step_from_digits(digits: int | None) -> float | int | None:
    """Return the natural input step for a decimal precision."""
    if digits is None:
        return None
    if digits <= 0:
        return 1
    return 10**-digits


def attach_metadata(field: Any, metadata: DatapointMetadata) -> Any:
    """Attach SMA metadata to a ``modbus_connection`` field and return it."""
    field.sma_metadata = metadata
    return field
