"""Grid protection settings — the country data set and its thresholds.

These are the parameters that decide when the inverter disconnects from the
grid. They are set during commissioning to match the local grid code, and in
most jurisdictions changing them is regulated work.

Every writable field here is doubly guarded:

- It carries ``grid_guard=True``, so a write is refused until the installer's
  personal SMA Grid Guard code has unlocked the session.
- It is classified as a stored setting, so it is not reachable from the
  ordinary write path at all.

The library models them so an application can *display* what a device is
configured to do. Changing them from an automation is not a supported use.
"""

from __future__ import annotations

from ..data_model import SmaComponent, duration, tag_enum, u32
from ..enums import CountryStandard, OnOff
from ..metadata import AccessLevel, WriteClass

# Every threshold below shares these: installer-level, Grid Guard-protected,
# and a stored setting rather than a cyclic setpoint.
_GUARDED = {
    "read_level": AccessLevel.INSTALLER,
    "write_level": AccessLevel.INSTALLER,
    "grid_guard": True,
    "write_class": WriteClass.SETTING,
}


class GridGuard(SmaComponent):
    """Voltage, frequency and reconnection limits of the grid protection."""

    country_standard = tag_enum(
        40109,
        CountryStandard,
        channel="GridGuard.Cntry",
        name="Country standard set",
        read_level=AccessLevel.USER,
    )
    """The grid code the device is commissioned against. Read-only."""

    nominal_voltage = u32(
        40133,
        unit="V",
        channel="GridGuard.Cntry.VRtg",
        name="Grid nominal voltage",
        **_GUARDED,
    )

    nominal_frequency = u32(
        40135,
        scale=0.01,
        unit="Hz",
        channel="GridGuard.Cntry.HzRtg",
        name="Nominal frequency",
        **_GUARDED,
    )

    # -- voltage monitoring --------------------------------------------------

    voltage_max = u32(
        40095,
        scale=0.01,
        unit="V",
        channel="GridGuard.Cntry.VolCtl.Max",
        name="Voltage monitoring upper maximum threshold",
        **_GUARDED,
    )

    voltage_max_trip_time = u32(
        40446,
        scale=0.001,
        unit="ms",
        channel="GridGuard.Cntry.VolCtl.MaxTmms",
        name="Voltage monitoring upper max. threshold trip. time",
        **_GUARDED,
    )

    voltage_upper_median = u32(
        40448,
        scale=0.01,
        unit="V",
        channel="GridGuard.Cntry.VolCtl.hhLim",
        name="Voltage monitoring median maximum threshold",
        **_GUARDED,
    )

    voltage_upper_median_trip_time = u32(
        40450,
        unit="ms",
        channel="GridGuard.Cntry.VolCtl.hhLimTmms",
        name="Voltage monitoring, median max. threshold trip. time",
        **_GUARDED,
    )

    voltage_lower_max = u32(
        40452,
        scale=0.01,
        unit="V",
        channel="GridGuard.Cntry.VolCtl.hLim",
        name="Voltage monitoring lower maximum threshold",
        **_GUARDED,
    )

    voltage_lower_max_trip_time = u32(
        40456,
        unit="ms",
        channel="GridGuard.Cntry.VolCtl.hLimTmms",
        name="Voltage monitoring, lower max. threshold trip. time",
        **_GUARDED,
    )

    voltage_upper_min = u32(
        40458,
        scale=0.01,
        unit="V",
        channel="GridGuard.Cntry.VolCtl.lLim",
        name="Voltage monitoring upper minimum threshold",
        **_GUARDED,
    )

    voltage_upper_min_trip_time = u32(
        40462,
        unit="ms",
        channel="GridGuard.Cntry.VolCtl.lLimTmms",
        name="Voltage monitoring, lower min. threshold trip. time",
        **_GUARDED,
    )

    voltage_lower_median = u32(
        40464,
        scale=0.01,
        unit="V",
        channel="GridGuard.Cntry.VolCtl.llLim",
        name="Voltage monitoring of median minimum threshold",
        **_GUARDED,
    )

    voltage_lower_median_trip_time = u32(
        40466,
        unit="ms",
        channel="GridGuard.Cntry.VolCtl.llLimTmms",
        name="Voltage monitoring, median min. threshold trip. time",
        **_GUARDED,
    )

    voltage_min_rms = u32(
        41111,
        scale=0.01,
        unit="V",
        channel="GridGuard.Cntry.VolCtl.MinEff",
        name="Voltage monitoring of lower minimum threshold as RMS value",
        **_GUARDED,
    )

    voltage_min_rms_trip_time = u32(
        41113,
        unit="ms",
        channel="GridGuard.Cntry.VolCtl.MinEffTmms",
        name="Voltage monitoring of lower min. threshold as RMS value trip time",
        **_GUARDED,
    )

    voltage_max_rms = u32(
        41115,
        scale=0.01,
        unit="V",
        channel="GridGuard.Cntry.VolCtl.MaxEff",
        name="Voltage monitoring of upper maximum threshold as RMS value",
        **_GUARDED,
    )

    voltage_max_rms_trip_time = u32(
        41117,
        unit="ms",
        channel="GridGuard.Cntry.VolCtl.MaxEffTmms",
        name="Voltage monitoring of upper max. thresh. as RMS value trip time",
        **_GUARDED,
    )

    # -- frequency monitoring ------------------------------------------------

    frequency_min = u32(
        40101,
        scale=0.01,
        unit="Hz",
        channel="GridGuard.Cntry.FrqCtl.Min",
        name="Frequency monitoring, lower minimum threshold",
        **_GUARDED,
    )

    frequency_max = u32(
        40103,
        scale=0.01,
        unit="Hz",
        channel="GridGuard.Cntry.FrqCtl.Max",
        name="Frequency monitoring upper maximum threshold",
        **_GUARDED,
    )

    frequency_max_trip_time = u32(
        40426,
        unit="ms",
        channel="GridGuard.Cntry.FrqCtl.MaxTmms",
        name="Frequency monitoring upper max. threshold tripping time",
        **_GUARDED,
    )

    frequency_lower_max = u32(
        40432,
        scale=0.01,
        unit="Hz",
        channel="GridGuard.Cntry.FrqCtl.hLim",
        name="Frequency monitoring, lower maximum threshold",
        **_GUARDED,
    )

    frequency_lower_max_trip_time = u32(
        40434,
        unit="ms",
        channel="GridGuard.Cntry.FrqCtl.hLimTmms",
        name="Frequency monitoring, lower max. threshold tripping time",
        **_GUARDED,
    )

    frequency_upper_min = u32(
        40436,
        scale=0.01,
        unit="Hz",
        channel="GridGuard.Cntry.FrqCtl.lLim",
        name="Frequency monitoring upper minimum threshold",
        **_GUARDED,
    )

    frequency_upper_min_trip_time = u32(
        40438,
        unit="ms",
        channel="GridGuard.Cntry.FrqCtl.lLimTmms",
        name="Frequency monitoring, upper min. threshold tripping time",
        **_GUARDED,
    )

    frequency_min_trip_time = u32(
        40444,
        unit="ms",
        channel="GridGuard.Cntry.FrqCtl.MinTmms",
        name="Frequency monitoring, lower min. threshold tripping time",
        **_GUARDED,
    )

    # -- reconnection --------------------------------------------------------

    reconnect_voltage_min = u32(
        41123,
        scale=0.01,
        unit="V",
        channel="GridGuard.Cntry.VolCtl.ReconMin",
        name="Min. voltage for reconnection",
        **_GUARDED,
    )

    reconnect_voltage_max = u32(
        41125,
        scale=0.01,
        unit="V",
        channel="GridGuard.Cntry.VolCtl.ReconMax",
        name="Max. voltage for reconnection",
        **_GUARDED,
    )

    reconnect_frequency_min = u32(
        41127,
        scale=0.01,
        unit="Hz",
        channel="GridGuard.Cntry.FrqCtl.ReconMin",
        name="Minimum switching frequency",
        **_GUARDED,
    )

    reconnect_frequency_max = u32(
        41129,
        scale=0.01,
        unit="Hz",
        channel="GridGuard.Cntry.FrqCtl.ReconMax",
        name="Maximum switching frequency",
        **_GUARDED,
    )

    min_insulation_resistance = u32(
        41169,
        unit="Ω",
        channel="GridGuard.Cntry.LeakRisMin",
        name="Minimum insulation resistance",
        **_GUARDED,
    )

    restart_time = u32(
        44009,
        scale=0.001,
        unit="s",
        channel="GridGuard.Cntry.GriStrTms",
        name="Reconnection time upon restart",
        **_GUARDED,
    )

    grid_fault_monitoring_time = u32(
        44015,
        scale=0.001,
        unit="s",
        channel="GridGuard.Cntry.GriFltMonTms",
        name="Reconnection time after grid fault",
        **_GUARDED,
    )

    short_interruption_reconnect_time = u32(
        44017,
        scale=0.001,
        unit="s",
        channel="GridGuard.Cntry.GriFltReConTms",
        name="Reconnection time upon short interruption",
        **_GUARDED,
    )

    short_interruption_max_duration = u32(
        44019,
        scale=0.001,
        unit="s",
        channel="GridGuard.Cntry.GriFltTms",
        name="Maximum duration of a short interruption",
        **_GUARDED,
    )

    # -- islanding detection -------------------------------------------------

    islanding_frequency_monitor = tag_enum(
        44377,
        OnOff,
        channel="GridGuard.Cntry.Aid.HzMon.Stt",
        name="Islanding detection, status of frequency monitor",
        **_GUARDED,
    )

    islanding_frequency_trip_time = u32(
        44379,
        unit="ms",
        channel="GridGuard.Cntry.Aid.HzMon.HzMonTmms",
        name="Islanding detection, tripping time of the frequency monitor",
        **_GUARDED,
    )

    # -- soft start ----------------------------------------------------------

    soft_start_rate = u32(
        44001,
        unit="%/min",
        channel="Inverter.WGraConn",
        name="Soft start-up rate P",
        **_GUARDED,
    )

    reconnect_gradient = u32(
        44011,
        unit="%/min",
        channel="Inverter.WGraRecon",
        name="Reconnect gradient after grid fault",
        **_GUARDED,
    )

    reconnect_gradient_enabled = tag_enum(
        44013,
        OnOff,
        channel="Inverter.WGraReconEna",
        name="Soft start-up P after grid fault",
        **_GUARDED,
    )

    grid_connection_start_delay = duration(
        41173,
        unit="h",
        channel="Metering.TotOpTmhSet",
        name="Set total operating time at grid connection point",
        read_level=AccessLevel.INSTALLER,
        write_level=AccessLevel.INSTALLER,
        write_class=WriteClass.SETTING,
    )
