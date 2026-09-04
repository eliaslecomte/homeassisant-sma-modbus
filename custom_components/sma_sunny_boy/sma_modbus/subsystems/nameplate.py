"""The type label: what the device is.

Everything here is fixed for the life of the inverter, so it is read once at
setup and never polled. The properties at the end shape the raw registers into
the identity fields an application's device registry wants.
"""

from __future__ import annotations

from ..configurations.models import model_name, model_type
from ..data_model import (
    SmaComponent,
    firmware,
    raw_number,
    revision,
    tag_enum,
    text,
)
from ..enums import DeviceClass, DeviceModel, Vendor
from ..metadata import AccessLevel


class Nameplate(SmaComponent):
    """Device class, model, serial number and firmware versions."""

    profile_version = raw_number(
        30001,
        channel="-",
        name="SMA Modbus profile version",
    )
    """Version of the SMA Modbus profile the firmware implements."""

    susy_id = raw_number(
        30003,
        channel="Nameplate.SusyId",
        name="SUSyID of the module",
    )
    """SMA's internal device-type identifier, part of the Speedwire address."""

    device_class = tag_enum(
        30051,
        DeviceClass,
        channel="Nameplate.MainModel",
        name="Device class",
        group="Type Label > Type Label > Device class",
    )
    """Broad device category — always a solar inverter for this family."""

    device_model = tag_enum(
        30053,
        DeviceModel,
        channel="Nameplate.Model",
        name="Device type",
        group="Type Label > Type Label > Device type",
    )
    """Which Sunny Boy this is."""

    vendor = tag_enum(
        30055,
        Vendor,
        channel="Nameplate.Vendor",
        name="Manufacturer",
        group="Type Label > Type Label > Manufacturer",
    )

    _serial_number = raw_number(
        30057,
        channel="Nameplate.SerNum",
        name="Serial number",
        group="Type Label > Type Label > Serial number",
    )

    _firmware = firmware(
        30059,
        channel="Nameplate.PkgRev",
        name="Firmware version",
        group="Type Label > Type Label > Firmware version",
    )

    main_processor_firmware = firmware(
        40063,
        channel="Nameplate.CmpMain.SwRev",
        name="Firmware version of the main processor",
        read_level=AccessLevel.USER,
    )

    communication_version = revision(
        40789,
        channel="Nameplate.ComRev",
        name="Communication version",
        read_level=AccessLevel.USER,
    )

    mac_address = text(
        40497,
        16,
        channel="Nameplate.MacId",
        name="MAC address",
        read_level=AccessLevel.USER,
    )

    @property
    def manufacturer(self) -> str:
        """The manufacturer name, for a device registry."""
        return "SMA Solar Technology AG"

    @property
    def model(self) -> str:
        """The product name, e.g. ``"Sunny Boy 5.0"``."""
        return model_name(self.device_model)

    @property
    def model_id(self) -> str | None:
        """The type designation, e.g. ``"SB5.0-1AV-41"``."""
        return model_type(self.device_model)

    @property
    def serial_number(self) -> str | None:
        """The serial number as text, or None before the first read."""
        value = self._serial_number
        return str(value) if value is not None else None

    @property
    def firmware_version(self) -> str | None:
        """The package firmware version, e.g. ``"4.01.15.R"``."""
        return self._firmware
