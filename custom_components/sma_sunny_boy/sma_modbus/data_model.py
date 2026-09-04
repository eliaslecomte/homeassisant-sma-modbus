"""The SMA-flavoured layer over ``modbus_connection.model``.

Two things live here.

**Field helpers.** The generic helpers in ``modbus_connection.model`` take an
address and a codec. The SMA parameter list states each register as a *data
type* plus a *data format* — ``U32``/``FIX2``, ``S32``/``TEMP``, ``STR32``/``IP4``
— and each data type has its own reserved "not a number" value. Declaring a
register as ``u32(30775, scale=0.01)`` rather than assembling the sentinel by
hand at every site means an unimplemented register decodes to ``None``
consistently, and the declaration reads like the row it came from.

**Write protection.** SMA warns that the parameters behind read/write registers
are held in flash and are meant for long-term device settings: writing them on
a schedule destroys the flash. Only the grid-management setpoints are built for
repeated writing. :class:`SmaComponent` therefore refuses a plain ``write()``
to anything classified as a stored setting, and to any Grid Guard-protected
parameter while the session is locked. Both refusals happen before a request
leaves the process.
"""

from __future__ import annotations

import datetime as dt
from contextlib import contextmanager
from typing import TYPE_CHECKING, Any

from modbus_connection.model import (
    Component,
    NumberField,
    RawField,
    RegisterField,
    StringField,
    enum as _enum,
    gauge as _gauge,
    int32 as _int32,
    integer as _integer,
    raw_register as _raw_register,
    uint32 as _uint32,
    uint64 as _uint64,
)

from .addresses import register_address
from .configurations.address_ranges import REGISTER_RANGES
from .enums import STATUS_NOT_AVAILABLE
from .exceptions import (
    SmaGridGuardError,
    SmaValueValidationError,
    SmaWriteProtectionError,
)
from .metadata import (
    AccessLevel,
    AccessMode,
    DataFormat,
    DatapointMetadata,
    DataType,
    EnumMetadata,
    NumberMetadata,
    OptionMetadata,
    WriteClass,
    attach_metadata,
    step_from_digits,
)
from .utils import decode_firmware, decode_revision, decode_timestamp

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator
    from enum import IntEnum

    from modbus_connection import ModbusUnit

# ---------------------------------------------------------------------------
# NaN sentinels, from "SMA Data Types and NaN Values" in the Technical
# Information. These are matched against the *raw* unsigned value, before the
# sign is applied, which is how modbus-connection compares them.
# ---------------------------------------------------------------------------

NAN_S16 = 0x8000
NAN_S32 = 0x8000_0000
NAN_U16 = 0xFFFF
NAN_U32 = 0xFFFF_FFFF
NAN_U64 = 0xFFFF_FFFF_FFFF_FFFF

#: A status register carries its "value unknown" code as well as the plain U32
#: sentinel, so coded values accept both.
NAN_STATUS = (NAN_U32, STATUS_NOT_AVAILABLE)

# ---------------------------------------------------------------------------
# Grid Guard
# ---------------------------------------------------------------------------

#: Writing the personal SMA Grid Guard code here unlocks the protected
#: parameters; writing zero logs out again.
GRID_GUARD_REGISTER = 43090
GRID_GUARD_LOGOUT_CODE = 0


class _SmaStringField(StringField):
    """A ``STR32`` text field whose all-zero "not set" state decodes to None.

    The generic ``StringField`` returns the decoded text, which for SMA's
    all-zero sentinel is an empty string. Every other field type in this
    library reports "no value" as ``None``, so this keeps text consistent with
    them.
    """

    def decode(self, words: list[int], scale_exponent: int | None = None) -> str | None:  # type: ignore[override]
        text = super().decode(words, scale_exponent)
        return text or None


class _FirmwareField(RegisterField[str]):
    """An SMA ``FW`` double word, decoded to e.g. ``"1.05.10.R"``."""

    def __init__(self, address: int) -> None:
        super().__init__(address, count=2)

    def decode(self, words: list[int], scale_exponent: int | None = None) -> str | None:
        raw = (words[0] << 16) | words[1]
        if raw in (0, NAN_U32):
            return None
        return decode_firmware(raw)


class _RevisionField(RegisterField[str]):
    """An SMA ``REV`` double word, decoded to e.g. ``"2.3.4.5"``."""

    def __init__(self, address: int) -> None:
        super().__init__(address, count=2)

    def decode(self, words: list[int], scale_exponent: int | None = None) -> str | None:
        raw = (words[0] << 16) | words[1]
        if raw in (0, NAN_U32):
            return None
        return decode_revision(raw)


class _TimestampField(RegisterField[dt.datetime]):
    """An SMA ``DT`` double word: UTC seconds since the epoch."""

    def __init__(self, address: int) -> None:
        super().__init__(address, count=2)

    def decode(
        self, words: list[int], scale_exponent: int | None = None
    ) -> dt.datetime | None:
        raw = (words[0] << 16) | words[1]
        if raw == NAN_U32:
            return None
        return decode_timestamp(raw)


def _number_validator(
    *,
    minimum: float | None,
    maximum: float | None,
) -> Callable[[Any], Any]:
    """Return a write validator enforcing the manufacturer's documented range."""

    def validate(value: Any) -> Any:
        number = float(value)
        if minimum is not None and number < minimum:
            raise SmaValueValidationError(f"Value {value} is below minimum {minimum}")
        if maximum is not None and number > maximum:
            raise SmaValueValidationError(f"Value {value} is above maximum {maximum}")
        return value

    return validate


def _writable_arg(
    write_class: WriteClass,
    *,
    minimum: float | None = None,
    maximum: float | None = None,
) -> bool | Callable[[Any], Any]:
    """Translate a write class into the framework's ``writable`` argument."""
    if write_class is WriteClass.NOT_WRITABLE:
        return False
    if minimum is None and maximum is None:
        return True
    return _number_validator(minimum=minimum, maximum=maximum)


def _metadata(
    *,
    value_kind: str,
    address: int,
    data_type: DataType | None,
    data_format: DataFormat | None,
    channel: str | None,
    name: str | None,
    group: str | None,
    access: AccessMode,
    read_level: AccessLevel,
    write_level: AccessLevel,
    grid_guard: bool,
    write_class: WriteClass,
    number: NumberMetadata | None = None,
    enum_meta: EnumMetadata | None = None,
) -> DatapointMetadata:
    """Assemble the metadata record attached to a field.

    A declaration states *how* a field may be written (its
    :class:`~sma_modbus.metadata.WriteClass`) and lets the access mode follow
    from that, rather than repeating the same fact twice at every site. A
    write-only register is the one case that must say so explicitly, since
    nothing about its write class distinguishes it from a read/write one.
    """
    if access is AccessMode.READ_ONLY and write_class is not WriteClass.NOT_WRITABLE:
        access = AccessMode.READ_WRITE
    return DatapointMetadata(
        value_kind=value_kind,  # type: ignore[arg-type]
        address=address,
        channel=channel,
        name=name,
        group=group,
        data_type=data_type,
        data_format=data_format,
        access=access,
        read_level=read_level,
        write_level=write_level,
        grid_guard=grid_guard,
        write_class=write_class,
        number=number,
        enum=enum_meta,
    )


def _number(
    address: int,
    *,
    data_type: DataType,
    scale: float,
    unit: str | None,
    signed: bool,
    nan: int,
    builder: Callable[..., NumberField[Any]],
    data_format: DataFormat | None,
    channel: str | None,
    name: str | None,
    group: str | None,
    access: AccessMode,
    read_level: AccessLevel,
    write_level: AccessLevel,
    grid_guard: bool,
    write_class: WriteClass,
    minimum: float | None,
    maximum: float | None,
    digits: int | None,
    step: float | None,
    stride: int,
) -> NumberField[Any]:
    """Build one numeric SMA field with its metadata attached."""
    resolved = register_address(address)
    kwargs: dict[str, Any] = {
        "nan": nan,
        "stride": stride,
        "unit": unit,
        "writable": _writable_arg(write_class, minimum=minimum, maximum=maximum),
    }
    args: tuple[Any, ...] = ()

    if builder is _integer:
        # The 16-bit helpers carry the sign as an argument; the 32- and 64-bit
        # ones bake it into the helper name. And `integer` is unscaled by
        # definition, so a scaled single register is a `gauge`, whose scale is
        # a required positional.
        kwargs["signed"] = signed
        if scale != 1.0:
            builder = _gauge
            args = (scale,)
    elif scale != 1.0:
        kwargs["scale"] = scale

    field = builder(resolved, *args, **kwargs)
    effective_digits = digits if digits is not None else _digits_for(scale)
    return attach_metadata(
        field,
        _metadata(
            value_kind="number",
            address=resolved,
            data_type=data_type,
            data_format=data_format,
            channel=channel,
            name=name,
            group=group,
            access=access,
            read_level=read_level,
            write_level=write_level,
            grid_guard=grid_guard,
            write_class=write_class,
            number=NumberMetadata(
                min_value=minimum,
                max_value=maximum,
                step=step if step is not None else step_from_digits(effective_digits),
                digits=effective_digits,
                unit=unit,
                scale=scale,
            ),
        ),
    )


def _digits_for(scale: float) -> int:
    """Return the decimal places a FIXn scale implies."""
    if scale >= 1.0:
        return 0
    return len(f"{scale:.10f}".rstrip("0").split(".")[1])


def _fixed_point_kwargs(
    channel: str | None,
    name: str | None,
    group: str | None,
    access: AccessMode,
    read_level: AccessLevel,
    write_level: AccessLevel,
    grid_guard: bool,
    write_class: WriteClass,
) -> dict[str, Any]:
    """Bundle the metadata-only arguments shared by every helper."""
    return {
        "channel": channel,
        "name": name,
        "group": group,
        "access": access,
        "read_level": read_level,
        "write_level": write_level,
        "grid_guard": grid_guard,
        "write_class": write_class,
    }


# ---------------------------------------------------------------------------
# Field helpers, one per SMA data type / format combination in the list
# ---------------------------------------------------------------------------


def u16(
    address: int,
    *,
    scale: float = 1.0,
    unit: str | None = None,
    channel: str | None = None,
    name: str | None = None,
    group: str | None = None,
    access: AccessMode = AccessMode.READ_ONLY,
    read_level: AccessLevel = AccessLevel.NONE,
    write_level: AccessLevel = AccessLevel.NONE,
    grid_guard: bool = False,
    write_class: WriteClass = WriteClass.NOT_WRITABLE,
    minimum: float | None = None,
    maximum: float | None = None,
    digits: int | None = None,
    step: float | None = None,
    stride: int = 0,
) -> NumberField[Any]:
    """An unsigned 16-bit SMA register."""
    return _number(
        address,
        data_type=DataType.U16,
        scale=scale,
        unit=unit,
        signed=False,
        nan=NAN_U16,
        builder=_integer,
        data_format=None,
        minimum=minimum,
        maximum=maximum,
        digits=digits,
        step=step,
        stride=stride,
        **_fixed_point_kwargs(
            channel,
            name,
            group,
            access,
            read_level,
            write_level,
            grid_guard,
            write_class,
        ),
    )


def s16(
    address: int,
    *,
    scale: float = 1.0,
    unit: str | None = None,
    channel: str | None = None,
    name: str | None = None,
    group: str | None = None,
    access: AccessMode = AccessMode.READ_ONLY,
    read_level: AccessLevel = AccessLevel.NONE,
    write_level: AccessLevel = AccessLevel.NONE,
    grid_guard: bool = False,
    write_class: WriteClass = WriteClass.NOT_WRITABLE,
    minimum: float | None = None,
    maximum: float | None = None,
    digits: int | None = None,
    step: float | None = None,
    stride: int = 0,
) -> NumberField[Any]:
    """A signed 16-bit SMA register."""
    return _number(
        address,
        data_type=DataType.S16,
        scale=scale,
        unit=unit,
        signed=True,
        nan=NAN_S16,
        builder=_integer,
        data_format=None,
        minimum=minimum,
        maximum=maximum,
        digits=digits,
        step=step,
        stride=stride,
        **_fixed_point_kwargs(
            channel,
            name,
            group,
            access,
            read_level,
            write_level,
            grid_guard,
            write_class,
        ),
    )


def u32(
    address: int,
    *,
    scale: float = 1.0,
    unit: str | None = None,
    channel: str | None = None,
    name: str | None = None,
    group: str | None = None,
    access: AccessMode = AccessMode.READ_ONLY,
    read_level: AccessLevel = AccessLevel.NONE,
    write_level: AccessLevel = AccessLevel.NONE,
    grid_guard: bool = False,
    write_class: WriteClass = WriteClass.NOT_WRITABLE,
    minimum: float | None = None,
    maximum: float | None = None,
    digits: int | None = None,
    step: float | None = None,
    stride: int = 0,
) -> NumberField[Any]:
    """An unsigned 32-bit SMA value, over two registers."""
    return _number(
        address,
        data_type=DataType.U32,
        scale=scale,
        unit=unit,
        signed=False,
        nan=NAN_U32,
        builder=_uint32,
        data_format=None,
        minimum=minimum,
        maximum=maximum,
        digits=digits,
        step=step,
        stride=stride,
        **_fixed_point_kwargs(
            channel,
            name,
            group,
            access,
            read_level,
            write_level,
            grid_guard,
            write_class,
        ),
    )


def s32(
    address: int,
    *,
    scale: float = 1.0,
    unit: str | None = None,
    channel: str | None = None,
    name: str | None = None,
    group: str | None = None,
    access: AccessMode = AccessMode.READ_ONLY,
    read_level: AccessLevel = AccessLevel.NONE,
    write_level: AccessLevel = AccessLevel.NONE,
    grid_guard: bool = False,
    write_class: WriteClass = WriteClass.NOT_WRITABLE,
    minimum: float | None = None,
    maximum: float | None = None,
    digits: int | None = None,
    step: float | None = None,
    stride: int = 0,
) -> NumberField[Any]:
    """A signed 32-bit SMA value, over two registers."""
    return _number(
        address,
        data_type=DataType.S32,
        scale=scale,
        unit=unit,
        signed=True,
        nan=NAN_S32,
        builder=_int32,
        data_format=None,
        minimum=minimum,
        maximum=maximum,
        digits=digits,
        step=step,
        stride=stride,
        **_fixed_point_kwargs(
            channel,
            name,
            group,
            access,
            read_level,
            write_level,
            grid_guard,
            write_class,
        ),
    )


def u64(
    address: int,
    *,
    scale: float = 1.0,
    unit: str | None = None,
    channel: str | None = None,
    name: str | None = None,
    group: str | None = None,
    access: AccessMode = AccessMode.READ_ONLY,
    read_level: AccessLevel = AccessLevel.NONE,
    write_level: AccessLevel = AccessLevel.NONE,
    grid_guard: bool = False,
    write_class: WriteClass = WriteClass.NOT_WRITABLE,
    minimum: float | None = None,
    maximum: float | None = None,
    digits: int | None = None,
    step: float | None = None,
    stride: int = 0,
) -> NumberField[Any]:
    """An unsigned 64-bit SMA value, over four registers."""
    return _number(
        address,
        data_type=DataType.U64,
        scale=scale,
        unit=unit,
        signed=False,
        nan=NAN_U64,
        builder=_uint64,
        data_format=None,
        minimum=minimum,
        maximum=maximum,
        digits=digits,
        step=step,
        stride=stride,
        **_fixed_point_kwargs(
            channel,
            name,
            group,
            access,
            read_level,
            write_level,
            grid_guard,
            write_class,
        ),
    )


def temperature(
    address: int,
    *,
    unit: str = "°C",
    channel: str | None = None,
    name: str | None = None,
    group: str | None = None,
    access: AccessMode = AccessMode.READ_ONLY,
    read_level: AccessLevel = AccessLevel.NONE,
    write_level: AccessLevel = AccessLevel.NONE,
    grid_guard: bool = False,
    write_class: WriteClass = WriteClass.NOT_WRITABLE,
    stride: int = 0,
) -> NumberField[Any]:
    """An SMA ``TEMP`` register: a signed 32-bit value with one decimal place."""
    field = _number(
        address,
        data_type=DataType.S32,
        scale=0.1,
        unit=unit,
        signed=True,
        nan=NAN_S32,
        builder=_int32,
        data_format=DataFormat.TEMP,
        minimum=None,
        maximum=None,
        digits=1,
        step=0.1,
        stride=stride,
        **_fixed_point_kwargs(
            channel,
            name,
            group,
            access,
            read_level,
            write_level,
            grid_guard,
            write_class,
        ),
    )
    return field


def duration(
    address: int,
    *,
    unit: str = "s",
    wide: bool = False,
    channel: str | None = None,
    name: str | None = None,
    group: str | None = None,
    access: AccessMode = AccessMode.READ_ONLY,
    read_level: AccessLevel = AccessLevel.NONE,
    write_level: AccessLevel = AccessLevel.NONE,
    grid_guard: bool = False,
    write_class: WriteClass = WriteClass.NOT_WRITABLE,
    stride: int = 0,
) -> NumberField[Any]:
    """An SMA ``Dauer`` register.

    The format carries no scaling: the register's own unit column says whether
    the number is seconds, minutes or hours, so state it at the declaration.
    Pass ``wide=True`` for the 64-bit counters.
    """
    return _number(
        address,
        data_type=DataType.U64 if wide else DataType.U32,
        scale=1.0,
        unit=unit,
        signed=False,
        nan=NAN_U64 if wide else NAN_U32,
        builder=_uint64 if wide else _uint32,
        data_format=DataFormat.DURATION,
        minimum=None,
        maximum=None,
        digits=0,
        step=1,
        stride=stride,
        **_fixed_point_kwargs(
            channel,
            name,
            group,
            access,
            read_level,
            write_level,
            grid_guard,
            write_class,
        ),
    )


def tag_enum(
    address: int,
    enum_type: type[IntEnum],
    *,
    channel: str | None = None,
    name: str | None = None,
    group: str | None = None,
    access: AccessMode = AccessMode.READ_ONLY,
    read_level: AccessLevel = AccessLevel.NONE,
    write_level: AccessLevel = AccessLevel.NONE,
    grid_guard: bool = False,
    write_class: WriteClass = WriteClass.NOT_WRITABLE,
    stride: int = 0,
) -> NumberField[Any]:
    """An SMA ``TAGLIST`` register, decoded to *enum_type*.

    A code the enum does not name decodes to ``None`` rather than raising, so a
    firmware that introduces a tag does not break a poll. Both the plain U32
    sentinel and the "information not available" status code decode to ``None``
    too.
    """
    resolved = register_address(address)
    field = _enum(
        resolved,
        enum_type,
        count=2,
        signed=False,
        nan=NAN_STATUS,
        stride=stride,
        writable=_writable_arg(write_class),
    )
    return attach_metadata(
        field,
        _metadata(
            value_kind="enum",
            address=resolved,
            data_type=DataType.U32,
            data_format=DataFormat.TAGLIST,
            channel=channel,
            name=name,
            group=group,
            access=access,
            read_level=read_level,
            write_level=write_level,
            grid_guard=grid_guard,
            write_class=write_class,
            enum_meta=EnumMetadata(
                enum_type=enum_type,
                options=tuple(
                    OptionMetadata(
                        key=member.name.lower(), value=int(member), label=member.name
                    )
                    for member in enum_type
                ),
            ),
        ),
    )


def raw_number(
    address: int,
    *,
    count: int = 2,
    channel: str | None = None,
    name: str | None = None,
    group: str | None = None,
    access: AccessMode = AccessMode.READ_ONLY,
    read_level: AccessLevel = AccessLevel.NONE,
    write_level: AccessLevel = AccessLevel.NONE,
    grid_guard: bool = False,
    write_class: WriteClass = WriteClass.NOT_WRITABLE,
    data_format: DataFormat = DataFormat.RAW,
) -> RawField | NumberField[Any]:
    """An SMA ``RAW`` or ``HIDDEN`` value, exposed unscaled.

    Used for identifiers and for the undocumented internal registers, where any
    interpretation would be a guess.
    """
    resolved = register_address(address)
    field: RawField | NumberField[Any]
    if count == 1:
        field = _raw_register(resolved, writable=_writable_arg(write_class))
    else:
        field = _uint32(resolved, nan=NAN_U32, writable=_writable_arg(write_class))
    return attach_metadata(
        field,
        _metadata(
            value_kind="raw",
            address=resolved,
            data_type=DataType.U32 if count == 2 else DataType.U16,
            data_format=data_format,
            channel=channel,
            name=name,
            group=group,
            access=access,
            read_level=read_level,
            write_level=write_level,
            grid_guard=grid_guard,
            write_class=write_class,
        ),
    )


def text(
    address: int,
    length: int,
    *,
    channel: str | None = None,
    name: str | None = None,
    group: str | None = None,
    access: AccessMode = AccessMode.READ_ONLY,
    read_level: AccessLevel = AccessLevel.NONE,
    write_level: AccessLevel = AccessLevel.NONE,
    grid_guard: bool = False,
    write_class: WriteClass = WriteClass.NOT_WRITABLE,
) -> StringField:
    """An SMA ``STR32``/``UTF8`` text field over *length* registers."""
    resolved = register_address(address)
    field = _SmaStringField(resolved, count=length, writable=_writable_arg(write_class))
    return attach_metadata(
        field,
        _metadata(
            value_kind="string",
            address=resolved,
            data_type=DataType.STR32,
            data_format=DataFormat.UTF8,
            channel=channel,
            name=name,
            group=group,
            access=access,
            read_level=read_level,
            write_level=write_level,
            grid_guard=grid_guard,
            write_class=write_class,
        ),
    )


def ip_address(
    address: int,
    *,
    length: int = 8,
    channel: str | None = None,
    name: str | None = None,
    group: str | None = None,
    access: AccessMode = AccessMode.READ_ONLY,
    read_level: AccessLevel = AccessLevel.NONE,
    write_level: AccessLevel = AccessLevel.NONE,
    grid_guard: bool = False,
    write_class: WriteClass = WriteClass.NOT_WRITABLE,
) -> StringField:
    """An SMA ``IP4`` field.

    Despite the format name, SMA stores these as ``STR32`` text — the dotted
    quad in UTF-8, not four packed bytes — so this is a text field with the
    format recorded for the record.
    """
    resolved = register_address(address)
    field = _SmaStringField(resolved, count=length, writable=_writable_arg(write_class))
    return attach_metadata(
        field,
        _metadata(
            value_kind="ip",
            address=resolved,
            data_type=DataType.STR32,
            data_format=DataFormat.IP4,
            channel=channel,
            name=name,
            group=group,
            access=access,
            read_level=read_level,
            write_level=write_level,
            grid_guard=grid_guard,
            write_class=write_class,
        ),
    )


def firmware(
    address: int,
    *,
    channel: str | None = None,
    name: str | None = None,
    group: str | None = None,
    read_level: AccessLevel = AccessLevel.NONE,
) -> RegisterField[str]:
    """An SMA ``FW`` register, decoded to a version string like ``1.05.10.R``."""
    resolved = register_address(address)
    return attach_metadata(
        _FirmwareField(resolved),
        _metadata(
            value_kind="version",
            address=resolved,
            data_type=DataType.U32,
            data_format=DataFormat.FW,
            channel=channel,
            name=name,
            group=group,
            access=AccessMode.READ_ONLY,
            read_level=read_level,
            write_level=AccessLevel.NONE,
            grid_guard=False,
            write_class=WriteClass.NOT_WRITABLE,
        ),
    )


def revision(
    address: int,
    *,
    channel: str | None = None,
    name: str | None = None,
    group: str | None = None,
    read_level: AccessLevel = AccessLevel.NONE,
) -> RegisterField[str]:
    """An SMA ``REV`` register, decoded to a four-part revision string."""
    resolved = register_address(address)
    return attach_metadata(
        _RevisionField(resolved),
        _metadata(
            value_kind="version",
            address=resolved,
            data_type=DataType.U32,
            data_format=DataFormat.REV,
            channel=channel,
            name=name,
            group=group,
            access=AccessMode.READ_ONLY,
            read_level=read_level,
            write_level=AccessLevel.NONE,
            grid_guard=False,
            write_class=WriteClass.NOT_WRITABLE,
        ),
    )


def timestamp(
    address: int,
    *,
    channel: str | None = None,
    name: str | None = None,
    group: str | None = None,
    read_level: AccessLevel = AccessLevel.NONE,
) -> RegisterField[dt.datetime]:
    """An SMA ``DT`` register: UTC seconds, decoded to an aware ``datetime``."""
    resolved = register_address(address)
    return attach_metadata(
        _TimestampField(resolved),
        _metadata(
            value_kind="datetime",
            address=resolved,
            data_type=DataType.U32,
            data_format=DataFormat.DT,
            channel=channel,
            name=name,
            group=group,
            access=AccessMode.READ_ONLY,
            read_level=read_level,
            write_level=AccessLevel.NONE,
            grid_guard=False,
            write_class=WriteClass.NOT_WRITABLE,
        ),
    )


# ---------------------------------------------------------------------------
# The component base
# ---------------------------------------------------------------------------


class SmaComponent(Component):
    """One sub-system of an SMA device, with the profile's write guards.

    Subclasses declare fields with the helpers above. Reads need nothing
    further. Writes pass through :meth:`write`, which enforces two rules the
    manufacturer states:

    - A **stored setting** may not be written by the ordinary path, because
      doing so on a schedule wears out the device's flash. Use
      :meth:`async_write_setting`, which is deliberately harder to call by
      accident. Grid-management setpoints are classified ``CYCLIC`` and pass
      straight through.
    - A **Grid Guard-protected** parameter may not be written until the session
      is unlocked. Set :attr:`grid_guard_unlocked` after a successful
      :func:`async_login_grid_guard`.
    """

    #: The whole family shares one address map, so every component declares the
    #: same ranges. That lets a ``ComponentGroup`` pool reads across sub-systems
    #: without the members disagreeing about what the device serves.
    register_ranges = REGISTER_RANGES

    #: The Modbus per-request ceiling, which is also SMA's documented limit.
    max_span = 125

    #: Set by the device object once the Grid Guard code has been accepted.
    grid_guard_unlocked: bool = False

    # Flipped for the duration of one deliberate settings write.
    _setting_write_allowed: bool = False

    def metadata_for(self, field: str) -> DatapointMetadata | None:
        """Return the manufacturer's metadata for a declared field."""
        descriptor = type(self).declared_fields.get(field)
        if descriptor is None:
            return None
        return getattr(descriptor, "sma_metadata", None)

    def require_metadata_for(self, field: str) -> DatapointMetadata:
        """Return the metadata for a declared field, or raise."""
        metadata = self.metadata_for(field)
        if metadata is None:
            raise AttributeError(f"unknown or untyped SMA field {field!r}")
        return metadata

    @contextmanager
    def _permit_setting_write(self) -> Iterator[None]:
        """Allow one stored-setting write inside this block."""
        previous = self._setting_write_allowed
        self._setting_write_allowed = True
        try:
            yield
        finally:
            self._setting_write_allowed = previous

    async def write(self, field: str, value: Any) -> None:
        """Write a field, enforcing the profile's write rules first."""
        metadata = self.metadata_for(field)
        if metadata is not None:
            if metadata.grid_guard and not self.grid_guard_unlocked:
                raise SmaGridGuardError(
                    f"{field!r} is protected by the SMA Grid Guard code. "
                    "Call async_login_grid_guard() before writing it."
                )
            if (
                metadata.write_class is WriteClass.SETTING
                and not self._setting_write_allowed
            ):
                raise SmaWriteProtectionError(
                    f"{field!r} is a stored device setting. Writing it "
                    "repeatedly destroys the inverter's flash memory, so it is "
                    "not available on the ordinary write path. Use "
                    "async_write_setting() if this is a deliberate, "
                    "user-initiated change."
                )
        await super().write(field, value)

    async def async_write_setting(self, field: str, value: Any) -> None:
        """Write a stored device setting.

        Call this only for a change a person asked for. SMA's parameters live
        in flash with a finite write endurance: an automation that calls this
        on a schedule will eventually destroy the inverter.
        """
        with self._permit_setting_write():
            await self.write(field, value)


async def async_login_grid_guard(unit: ModbusUnit, code: int) -> None:
    """Unlock the Grid Guard-protected parameters on *unit*.

    The code is the installer's personal SMA Grid Guard code. Note the
    manufacturer's constraints: the login is bound to the IP address it came
    from, only one client may hold it at a time, and a device restart drops it.
    """
    await unit.write_registers(
        GRID_GUARD_REGISTER, [(code >> 16) & 0xFFFF, code & 0xFFFF]
    )


async def async_logout_grid_guard(unit: ModbusUnit) -> None:
    """End the Grid Guard session on *unit*."""
    await async_login_grid_guard(unit, GRID_GUARD_LOGOUT_CODE)
