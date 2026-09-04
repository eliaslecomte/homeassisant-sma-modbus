"""The device itself: internal temperature, power limits, multifunction relay."""

from __future__ import annotations

from ..data_model import SmaComponent, s32, tag_enum, temperature, u32
from ..enums import MultifunctionRelayMode, OnOff
from ..metadata import AccessLevel, WriteClass


class Device(SmaComponent):
    """Hardware-level state and the inverter's configured limits."""

    rated_power = u32(
        30231,
        unit="W",
        channel="Inverter.WLim",
        name="Rated active power WMaxOutRtg",
        group="Device > Inverter > Maximum active power",
        read_level=AccessLevel.USER,
    )
    """The nameplate active power of this model, as the device reports it."""

    active_power_limit = u32(
        30233,
        unit="W",
        channel="Inverter.WMax",
        name="Set active power limit",
        group="Device > Inverter > Maximum active power output",
        read_level=AccessLevel.USER,
    )

    multifunction_relay_status = tag_enum(
        30875,
        OnOff,
        channel="MltFncSw.Stt",
        name="Multifunction relay status",
        group="Device > Multifunction relay > Status",
        read_level=AccessLevel.USER,
    )

    internal_temperature = temperature(
        30953,
        channel="Coolsys.Cab.TmpVal",
        name="Internal temperature",
        group="Device > Cooling system > Interior > Temperature",
        read_level=AccessLevel.USER,
    )

    internal_temperature_2 = temperature(
        34113,
        channel="Coolsys.Cab.TmpVal",
        name="Internal temperature",
        read_level=AccessLevel.USER,
    )

    max_apparent_power = u32(
        40185,
        unit="VA",
        channel="Inverter.VALim",
        name="Maximum apparent power device",
        read_level=AccessLevel.USER,
    )

    rated_current = u32(
        40480,
        scale=0.001,
        unit="A",
        channel="Nameplate.ARtg",
        name="Nominal current of all phases",
        read_level=AccessLevel.USER,
    )

    reactive_power_limit_q1 = s32(
        41001,
        unit="var",
        channel="Inverter.VArLimQ1",
        name="Maximum achievable reactive power quadrant 1",
        read_level=AccessLevel.INSTALLER,
    )

    reactive_power_limit_q4 = s32(
        41007,
        unit="var",
        channel="Inverter.VArLimQ4",
        name="Maximum achievable reactive power quadrant 4",
        read_level=AccessLevel.INSTALLER,
    )

    power_factor_limit_q1 = s32(
        41009,
        scale=0.001,
        channel="Inverter.PFLimQ1",
        name="Minimum achievable cos(phi) quadrant 1",
        read_level=AccessLevel.INSTALLER,
    )

    power_factor_limit_q4 = s32(
        41015,
        scale=0.001,
        channel="Inverter.PFLimQ4",
        name="Minimum achievable cos(phi) quadrant 4",
        read_level=AccessLevel.INSTALLER,
    )

    multifunction_relay_mode = tag_enum(
        40575,
        MultifunctionRelayMode,
        channel="MltFncSw.OpMode",
        name="Operating mode of multifunction relay",
        group="Device > Multifunction relay > Operating mode",
        read_level=AccessLevel.INSTALLER,
        write_level=AccessLevel.INSTALLER,
        write_class=WriteClass.SETTING,
    )

    multifunction_relay_mode_2 = tag_enum(
        40577,
        MultifunctionRelayMode,
        channel="MltFncSw.OpMode",
        name="Operating mode of multifunction relay",
        group="Device > Multifunction relay > Operating mode",
        read_level=AccessLevel.INSTALLER,
        write_level=AccessLevel.INSTALLER,
        write_class=WriteClass.SETTING,
    )
