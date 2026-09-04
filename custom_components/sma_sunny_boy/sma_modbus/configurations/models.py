"""The inverter models this parameter list covers.

The register map in ``PARAMETER-HTML_SBxx-1AV-41-V16`` is shared by the whole
``SBx.x-1AV-41`` family. A device identifies itself at register 30053, and the
table here turns that code into the name printed on the enclosure.

Rated power is deliberately **not** tabulated. The inverter reports it itself at
register 30231 (``Inverter.WLim``), so reading it is both simpler and correct
for a device whose limit has been configured down.
"""

from __future__ import annotations

from types import MappingProxyType
from typing import Final

from ..enums import DeviceModel

#: Model code (register 30053) to the manufacturer's product name.
MODEL_NAMES: Final[MappingProxyType[DeviceModel, str]] = MappingProxyType(
    {
        DeviceModel.SB3_0_1AV_41: "Sunny Boy 3.0",
        DeviceModel.SB3_6_1AV_41: "Sunny Boy 3.6",
        DeviceModel.SB4_0_1AV_41: "Sunny Boy 4.0",
        DeviceModel.SB5_0_1AV_41: "Sunny Boy 5.0",
        DeviceModel.SB6_0_1AV_41: "Sunny Boy 6.0",
    }
)

#: The type designation, as it appears on the type label.
MODEL_TYPES: Final[MappingProxyType[DeviceModel, str]] = MappingProxyType(
    {
        DeviceModel.SB3_0_1AV_41: "SB3.0-1AV-41",
        DeviceModel.SB3_6_1AV_41: "SB3.6-1AV-41",
        DeviceModel.SB4_0_1AV_41: "SB4.0-1AV-41",
        DeviceModel.SB5_0_1AV_41: "SB5.0-1AV-41",
        DeviceModel.SB6_0_1AV_41: "SB6.0-1AV-41",
    }
)

#: Every model in this family is single-phase — the ``1AV`` in the type name.
#: The profile still defines the L2 and L3 registers; they read as NaN, and so
#: decode to ``None``.
AC_PHASES: Final[int] = 1

#: Every model in this family has two MPP trackers, input A and input B.
MPPT_INPUTS: Final[int] = 2

#: The default Modbus unit ID for an SMA device. It is configurable between
#: 3 and 123, and can be discovered by reading four registers at 42109 with
#: unit ID 1.
DEFAULT_UNIT_ID: Final[int] = 3

#: The TCP port SMA's Modbus interface listens on by default.
DEFAULT_PORT: Final[int] = 502


def model_name(model: DeviceModel | None) -> str:
    """Return the product name for a model code, or a family fallback."""
    if model is None:
        return "Sunny Boy"
    return MODEL_NAMES.get(model, "Sunny Boy")


def model_type(model: DeviceModel | None) -> str | None:
    """Return the type designation for a model code, or None if unknown."""
    if model is None:
        return None
    return MODEL_TYPES.get(model)
