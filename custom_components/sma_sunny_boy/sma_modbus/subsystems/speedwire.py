"""Network configuration and link status of the Speedwire interface.

The ``ActlIp`` family of registers reports the address the device is actually
using; the ``Spdwr.Ip`` family holds the statically configured one. Both are
stored as text despite SMA calling the format ``IP4``.

These are settings, not measurements. Changing a device's IP over Modbus is a
good way to lose contact with it, so the writable fields here are classified as
stored settings and are not available on the ordinary write path.
"""

from __future__ import annotations

from ..data_model import SmaComponent, ip_address, tag_enum, text
from ..enums import ConnectionSpeed, DuplexMode, SpeedwireStatus, YesNo
from ..metadata import AccessLevel, WriteClass


class Speedwire(SmaComponent):
    """Ethernet link state and IP configuration."""

    socket_a_speed = tag_enum(
        30925,
        ConnectionSpeed,
        channel="Spdwr.ComSocA.ConnSpd",
        name="Connection speed of SMACOM A",
        group="System communication > Speedwire > SMACOM A > Connection speed",
        read_level=AccessLevel.USER,
    )

    socket_a_duplex = tag_enum(
        30927,
        DuplexMode,
        channel="Spdwr.ComSocA.DpxMode",
        name="Duplex mode of SMACOM A",
        group="System communication > Speedwire > SMACOM A > Duplex mode",
        read_level=AccessLevel.USER,
    )

    socket_a_status = tag_enum(
        30929,
        SpeedwireStatus,
        channel="Spdwr.ComSocA.Stt",
        name="Speedwire connection status of SMACOM A",
        group="System communication > Speedwire > SMACOM A > Status",
        read_level=AccessLevel.USER,
    )

    socket_b_speed = tag_enum(
        30931,
        ConnectionSpeed,
        channel="Spdwr.ComSocB.ConnSpd",
        name="Connection speed of SMACOM B",
        group="System communication > Speedwire > SMACOM B > Connection speed",
        read_level=AccessLevel.USER,
    )

    socket_b_duplex = tag_enum(
        30933,
        DuplexMode,
        channel="Spdwr.ComSocB.DpxMode",
        name="Duplex mode of SMACOM B",
        group="System communication > Speedwire > SMACOM B > Duplex mode",
        read_level=AccessLevel.USER,
    )

    socket_b_status = tag_enum(
        30935,
        SpeedwireStatus,
        channel="Spdwr.ComSocB.Stt",
        name="Speedwire connection status of SMACOM B",
        group="System communication > Speedwire > SMACOM B > Status",
        read_level=AccessLevel.USER,
    )

    current_ip = text(
        31017,
        8,
        channel="Spdwr.ActlIp",
        name="Current IP address",
        read_level=AccessLevel.USER,
    )

    current_subnet_mask = text(
        31025,
        8,
        channel="Spdwr.ActlSnetMsk",
        name="Current subnet mask",
        read_level=AccessLevel.USER,
    )

    current_gateway = text(
        31033,
        8,
        channel="Spdwr.ActlGwIp",
        name="Current gateway address",
        read_level=AccessLevel.USER,
    )

    current_dns = text(
        31041,
        8,
        channel="Spdwr.ActlDnsSrvIp",
        name="Current DNS server address",
        read_level=AccessLevel.USER,
    )

    auto_configuration = tag_enum(
        40157,
        YesNo,
        channel="Spdwr.AutoCfgIsOn",
        name="Automatic speedwire configuration switched on",
        read_level=AccessLevel.INSTALLER,
        write_level=AccessLevel.INSTALLER,
        write_class=WriteClass.SETTING,
    )
    """Whether the device takes its address from DHCP."""

    configured_ip = ip_address(
        40159,
        channel="Spdwr.Ip",
        name="Configured IP address",
        read_level=AccessLevel.INSTALLER,
        write_level=AccessLevel.INSTALLER,
        write_class=WriteClass.SETTING,
    )

    configured_subnet_mask = ip_address(
        40167,
        channel="Spdwr.SnetMsk",
        name="Configured subnet mask",
        read_level=AccessLevel.INSTALLER,
        write_level=AccessLevel.INSTALLER,
        write_class=WriteClass.SETTING,
    )

    configured_gateway = ip_address(
        40175,
        channel="Spdwr.GwIp",
        name="Configured gateway address",
        read_level=AccessLevel.INSTALLER,
        write_level=AccessLevel.INSTALLER,
        write_class=WriteClass.SETTING,
    )

    configured_dns = ip_address(
        40513,
        channel="Spdwr.DnsSrvIp",
        name="Configured DNS server address",
        read_level=AccessLevel.INSTALLER,
        write_level=AccessLevel.INSTALLER,
        write_class=WriteClass.SETTING,
    )
