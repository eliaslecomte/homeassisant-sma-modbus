"""The device's sub-systems, one :class:`~sma_modbus.data_model.SmaComponent` each.

Each module groups the registers of one functional area, following the
manufacturer's own grouping. A component reads only its own registers, so a
sub-system a given installation does not have — no battery, no external meter,
no environmental sensors — fails or reads empty on its own without taking the
rest of the poll with it.
"""

from .battery import Battery
from .curves import CharacteristicCurve
from .dc import DcInput, DcSide
from .device import Device
from .environment import Environment
from .external_metering import ExternalMetering
from .grid import GridMeasurements
from .grid_guard import GridGuard
from .metering import Metering
from .nameplate import Nameplate
from .operation import Operation
from .power_control import PowerControl, PowerControlCommands
from .settings import DeviceSettings
from .speedwire import Speedwire

__all__ = [
    "Battery",
    "CharacteristicCurve",
    "DcInput",
    "DcSide",
    "Device",
    "DeviceSettings",
    "Environment",
    "ExternalMetering",
    "GridGuard",
    "GridMeasurements",
    "Metering",
    "Nameplate",
    "Operation",
    "PowerControl",
    "PowerControlCommands",
    "Speedwire",
]
