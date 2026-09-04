"""Active and reactive power control.

This is the one area of the profile SMA builds for repeated writing. The
manufacturer's warning about flash wear carries an explicit exception:
"Parameters for grid management services to control and limit the nominal PV
system power ... can be changed cyclically." Those live in
:class:`PowerControlCommands` and are classified ``CYCLIC``, so they pass the
write guard without ceremony.

The split here follows the register map's own division:

- :class:`PowerControl` holds what can be **read** — the configured operating
  modes and the setpoints currently in force.
- :class:`PowerControlCommands` holds the **write-only** setpoint registers.
  SMA raises a Modbus exception on any read of these, so they are kept off
  every read plan; the class refuses to be polled at all.
"""

from __future__ import annotations

from typing import Any, Never

from ..data_model import SmaComponent, duration, s16, s32, tag_enum, u16, u32
from ..enums import (
    ActivePowerMode,
    ControlActivation,
    ControlMeasurementSource,
    DynamicGridSupportMode,
    Excitation,
    FallbackBehaviour,
    FastStop,
    OnOff,
    OverfrequencyMode,
    ReactivePowerMode,
)
from ..metadata import AccessLevel, AccessMode, WriteClass

# The grid-code parameters proper: changing one alters how the inverter behaves
# towards the grid, so SMA puts them behind the installer's Grid Guard code.
_GRID_SETTING = {
    "read_level": AccessLevel.INSTALLER,
    "write_level": AccessLevel.INSTALLER,
    "grid_guard": True,
    "write_class": WriteClass.SETTING,
}

# Plant-level control settings. Installer-level, but the parameter list does not
# mark them Grid Guard-protected: they shape how the inverter follows an
# external setpoint rather than how it protects the grid.
_PLANT_SETTING = {
    "read_level": AccessLevel.INSTALLER,
    "write_level": AccessLevel.INSTALLER,
    "write_class": WriteClass.SETTING,
}


class PowerControl(SmaComponent):
    """Configured power-control modes and the setpoints in force."""

    # -- what the device is currently being told to do (read-only) -----------

    active_power_setpoint = u32(
        31405,
        unit="W",
        channel="Operation.Dmd.WCtl",
        name="Current spec. active power limitation P",
        read_level=AccessLevel.USER,
    )

    power_factor_setpoint = u32(
        31407,
        scale=0.0001,
        channel="Operation.Dmd.PFCtl",
        name="Current spec. cos phi",
        read_level=AccessLevel.USER,
    )

    power_factor_excitation = tag_enum(
        31409,
        Excitation,
        channel="Operation.Dmd.PFExtCtl",
        name="Current spec. stimulation type cos phi",
        read_level=AccessLevel.USER,
    )

    reactive_power_setpoint = s32(
        31411,
        unit="var",
        channel="Operation.Dmd.VArCtl",
        name="Current spec. reactive power Q",
        read_level=AccessLevel.USER,
    )

    # -- read-only readback of the configuration ----------------------------
    #
    # SMA publishes the reactive- and active-power configuration twice: once
    # read-only in the 308xx block, and once writable in the 402xx block. The
    # pairs are the same settings, so these carry the same names with a
    # ``_readback`` suffix.

    reactive_power_mode_readback = tag_enum(
        30825,
        ReactivePowerMode,
        channel="Inverter.VArModCfg.VArMod",
        name="Operating mode of static voltage stability",
        read_level=AccessLevel.INSTALLER,
        grid_guard=True,
    )

    reactive_power_manual_readback = s32(
        30829,
        scale=0.1,
        unit="%",
        channel="Inverter.VArModCfg.VArCnstCfg.VArNom",
        name="Manual reactive power setting for active power output",
        read_level=AccessLevel.INSTALLER,
        grid_guard=True,
    )

    power_factor_manual_readback = s32(
        30831,
        scale=0.01,
        channel="Inverter.VArModCfg.PFCnstCfg.PF",
        name="cos phi setpoint, direct specification",
        read_level=AccessLevel.INSTALLER,
        grid_guard=True,
    )

    power_factor_manual_excitation_readback = tag_enum(
        30833,
        Excitation,
        channel="Inverter.VArModCfg.PFCnstCfg.PFExt",
        name="cos phi excitation type, direct specification",
        read_level=AccessLevel.INSTALLER,
        grid_guard=True,
    )

    active_power_mode_readback = tag_enum(
        30835,
        ActivePowerMode,
        channel="Inverter.WModCfg.WMod",
        name="Operating mode active power setting",
        read_level=AccessLevel.INSTALLER,
        grid_guard=True,
    )

    active_power_manual_readback = u32(
        30837,
        unit="W",
        channel="Inverter.WModCfg.WCnstCfg.W",
        name="Active power limitation P",
        read_level=AccessLevel.INSTALLER,
        grid_guard=True,
    )

    active_power_manual_percent_readback = u32(
        30839,
        unit="%",
        channel="Inverter.WModCfg.WCnstCfg.WNom",
        name="Active power limitation P, standardised",
        read_level=AccessLevel.INSTALLER,
        grid_guard=True,
    )

    # -- reactive power configuration ---------------------------------------

    reactive_power_mode = tag_enum(
        40200,
        ReactivePowerMode,
        channel="Inverter.VArModCfg.VArMod",
        name="Operating mode of static voltage stability",
        **_GRID_SETTING,
    )

    reactive_power_manual = s32(
        40204,
        scale=0.1,
        unit="%",
        channel="Inverter.VArModCfg.VArCnstCfg.VArNom",
        name="Manual reactive power setting for active power output",
        **_GRID_SETTING,
    )

    power_factor_manual = s32(
        40206,
        scale=0.01,
        channel="Inverter.VArModCfg.PFCnstCfg.PF",
        name="cos phi setpoint, direct specification",
        minimum=0.8,
        maximum=1.0,
        **_GRID_SETTING,
    )

    power_factor_manual_excitation = tag_enum(
        40208,
        Excitation,
        channel="Inverter.VArModCfg.PFCnstCfg.PFExt",
        name="cos phi excitation type, direct specification",
        **_GRID_SETTING,
    )

    # -- active power configuration -----------------------------------------

    active_power_mode = tag_enum(
        40210,
        ActivePowerMode,
        channel="Inverter.WModCfg.WMod",
        name="Operating mode active power setting",
        **_GRID_SETTING,
    )

    active_power_manual = u32(
        40212,
        unit="W",
        channel="Inverter.WModCfg.WCnstCfg.W",
        name="Active power limitation P",
        **_GRID_SETTING,
    )

    active_power_manual_percent = u32(
        40214,
        unit="%",
        channel="Inverter.WModCfg.WCnstCfg.WNom",
        name="Active power limitation P, standardised",
        minimum=0,
        maximum=100,
        **_GRID_SETTING,
    )

    active_power_gradient = u32(
        40234,
        unit="%",
        channel="Inverter.WGra",
        name="Active power gradient",
        **_GRID_SETTING,
    )

    active_power_gradient_enabled = tag_enum(
        40484,
        OnOff,
        channel="Inverter.WGraEna",
        name="Activation of active power gradient",
        **_GRID_SETTING,
    )

    apparent_power_limit = u32(
        40195,
        unit="VA",
        channel="Inverter.VAMax",
        name="Currently set apparent power limit",
        **_PLANT_SETTING,
    )

    max_active_power = u32(
        40915,
        unit="W",
        channel="Inverter.WMax",
        name="Set active power limit",
        **_PLANT_SETTING,
    )

    # -- overfrequency response P(f) ----------------------------------------

    overfrequency_mode = tag_enum(
        40216,
        OverfrequencyMode,
        channel="Inverter.WCtlHzModCfg.WCtlHzMod",
        name="Operating mode of active power reduction on overfrequency",
        **_GRID_SETTING,
    )

    overfrequency_start_offset = u32(
        40218,
        scale=0.01,
        unit="Hz",
        channel="Inverter.WCtlHzModCfg.WCtlHzCfg.HzStr",
        name="Difference between starting frequency and grid frequency",
        **_GRID_SETTING,
    )

    overfrequency_reset_offset = u32(
        40220,
        scale=0.01,
        unit="Hz",
        channel="Inverter.WCtlHzModCfg.WCtlHzCfg.HzStop",
        name="Difference between reset frequency and grid frequency",
        **_GRID_SETTING,
    )

    overfrequency_trip_delay = u32(
        44373,
        unit="ms",
        channel="Inverter.WCtlHzModCfg.WCtlHzCfg.WGraTmms",
        name="P(f), tripping delay",
        **_GRID_SETTING,
    )

    overfrequency_lag_time = duration(
        44375,
        unit="s",
        channel="Inverter.WCtlHzModCfg.WCtlHzCfg.HzStopTms",
        name="P(f), lag time",
        **_GRID_SETTING,
    )

    # -- dynamic grid support ------------------------------------------------

    dynamic_grid_support = tag_enum(
        40250,
        DynamicGridSupportMode,
        channel="Inverter.DGSModCfg.DGSMod",
        name="Dynamic grid support, operating mode",
        **_GRID_SETTING,
    )

    # -- external control ----------------------------------------------------

    measurement_source = tag_enum(
        41187,
        ControlMeasurementSource,
        channel="Inverter.CtlComCfg.CtlMsSrc",
        name="Source of reference measurement for power reduction",
        **_PLANT_SETTING,
    )

    active_power_fallback_mode = tag_enum(
        41193,
        FallbackBehaviour,
        channel="Inverter.CtlComCfg.WCtlCom.CtlComMssMod",
        name="External active power setting, fallback behavior",
        **_PLANT_SETTING,
    )

    active_power_timeout = duration(
        41195,
        unit="s",
        channel="Inverter.CtlComCfg.WCtlCom.TmsOut",
        name="External active power setting, timeout",
        **_PLANT_SETTING,
    )

    active_power_fallback_percent = u32(
        41197,
        scale=0.01,
        unit="%",
        channel="Inverter.CtlComCfg.WCtlCom.FlbWNom",
        name="Fallback active power limit P in % of WMax",
        **_PLANT_SETTING,
    )

    reactive_power_fallback_mode = tag_enum(
        41219,
        FallbackBehaviour,
        channel="Inverter.CtlComCfg.VArCtlCom.CtlComMssMod",
        name="External reactive power setting, fallback behavior",
        **_PLANT_SETTING,
    )

    reactive_power_timeout = duration(
        41221,
        unit="s",
        channel="Inverter.CtlComCfg.VArCtlCom.TmsOut",
        name="External reactive power setting, timeout",
        **_PLANT_SETTING,
    )

    reactive_power_fallback = s32(
        41223,
        scale=0.01,
        unit="%",
        channel="Inverter.CtlComCfg.VArCtlCom.FlbVArNom",
        name="External reactive power setting, fallback value",
        **_PLANT_SETTING,
    )

    power_factor_fallback_mode = tag_enum(
        41225,
        FallbackBehaviour,
        channel="Inverter.CtlComCfg.PFCtlCom.CtlComMssMod",
        name="External cos phi setting, fallback behavior",
        **_PLANT_SETTING,
    )

    power_factor_timeout = duration(
        41227,
        unit="s",
        channel="Inverter.CtlComCfg.PFCtlCom.TmsOut",
        name="External cos phi setting, timeout",
        **_PLANT_SETTING,
    )

    grid_point_limit_percent = u32(
        41199,
        unit="%",
        channel="PCC.WMaxNom",
        name="Set active power limit at grid connection point",
        minimum=0,
        maximum=100,
        **_PLANT_SETTING,
    )

    grid_point_limit = u32(
        41217,
        unit="W",
        channel="PCC.WMax",
        name="Set active power limit at grid connection point",
        **_PLANT_SETTING,
    )

    plant_power = u32(
        41203,
        unit="W",
        channel="Plnt.DcWRtg",
        name="Nominal PV system power",
        **_PLANT_SETTING,
    )

    external_active_power = s32(
        44493,
        unit="W",
        channel="Inverter.WModCfg.WCtlComCfg.W",
        name="Active power limitation by PV system control",
        **_PLANT_SETTING,
    )

    # -- cos phi(P) characteristic ------------------------------------------

    pf_curve_start = u32(
        40222,
        scale=0.01,
        channel="Inverter.VArModCfg.PFCtlWCfg.PFStr",
        name="cos phi at start point of the cos phi(P) characteristic",
        minimum=0.8,
        maximum=1.0,
        **_GRID_SETTING,
    )

    pf_curve_start_excitation = tag_enum(
        40224,
        Excitation,
        channel="Inverter.VArModCfg.PFCtlWCfg.PFExtStr",
        name="Excitation type at start point of the cos phi(P) characteristic",
        **_GRID_SETTING,
    )

    pf_curve_stop = u32(
        40226,
        scale=0.01,
        channel="Inverter.VArModCfg.PFCtlWCfg.PFStop",
        name="cos phi at end point of the cos phi(P) characteristic",
        minimum=0.8,
        maximum=1.0,
        **_GRID_SETTING,
    )

    pf_curve_stop_excitation = tag_enum(
        40228,
        Excitation,
        channel="Inverter.VArModCfg.PFCtlWCfg.PFExtStop",
        name="Excitation type at end point of the cos phi(P) characteristic",
        **_GRID_SETTING,
    )

    pf_curve_start_power = u32(
        40230,
        unit="%",
        channel="Inverter.VArModCfg.PFCtlWCfg.WNomStr",
        name="Active power at start point of the cos phi(P) characteristic",
        minimum=0,
        maximum=100,
        **_GRID_SETTING,
    )

    pf_curve_stop_power = u32(
        40232,
        unit="%",
        channel="Inverter.VArModCfg.PFCtlWCfg.WNomStop",
        name="Active power at end point of the cos phi(P) characteristic",
        minimum=0,
        maximum=100,
        **_GRID_SETTING,
    )

    # -- instantaneous power gradient ---------------------------------------

    instantaneous_power_gradient = u32(
        40238,
        unit="%",
        channel="Inverter.WCtlHzModCfg.WCtlHzCfg.WGra",
        name="Active power gradient, linear instantaneous power",
        **_GRID_SETTING,
    )

    stay_set_indicator = tag_enum(
        40240,
        OnOff,
        channel="Inverter.WCtlHzModCfg.WCtlHzCfg.HystEna",
        name="Activation of stay-set indicator function",
        **_GRID_SETTING,
    )

    power_recovery_rate = u32(
        40242,
        unit="%/min",
        channel="Inverter.WCtlHzModCfg.WCtlHzCfg.HzStopWGra",
        name="P(f), active power change rate after fault end",
        **_GRID_SETTING,
    )

    # -- dynamic grid support detail ----------------------------------------

    dgs_inverse_voltage = u32(
        40256,
        unit="%",
        channel="Inverter.DGSModCfg.PwrCirInopVolNom",
        name="PWM inverse voltage, dynamic grid support",
        **_GRID_SETTING,
    )

    dgs_inversion_delay = u32(
        40258,
        scale=0.01,
        unit="s",
        channel="Inverter.DGSModCfg.PwrCirInopTms",
        name="PWM inversion delay, dynamic grid support",
        **_GRID_SETTING,
    )

    dgs_hysteresis_voltage = u32(
        40997,
        unit="%",
        channel="Inverter.DGSModCfg.HystVolNom",
        name="Hysteresis voltage, dynamic grid support",
        **_GRID_SETTING,
    )

    # -- plant control -------------------------------------------------------

    plant_reference_voltage = u32(
        40472,
        unit="V",
        channel="Inverter.PlntCtl.VRef",
        name="Grid nominal voltage, PV system control",
        **_GRID_SETTING,
    )

    plant_reference_voltage_offset = s32(
        40474,
        unit="V",
        channel="Inverter.PlntCtl.VRefOfs",
        name="Reference correction voltage, PV system control",
        **_GRID_SETTING,
    )

    reactive_power_gradient = u32(
        40482,
        unit="%",
        channel="Inverter.VArGra",
        name="Reactive power gradient",
        **_GRID_SETTING,
    )

    voltage_curve_gradient = u32(
        40490,
        scale=0.1,
        unit="%",
        channel="Inverter.VArModCfg.VArCtlVolCfg.VArGra",
        name="Reactive power gradient, reactive power/voltage characteristic",
        **_GRID_SETTING,
    )

    voltage_curve_adjustment_time = u32(
        41299,
        unit="s",
        channel="Inverter.VArModCfg.VArCtlVolCfg.VArCtlVolTms",
        name="Adjustment time for characteristic operating point",
        **_GRID_SETTING,
    )

    insolation_change_rate = u32(
        41201,
        unit="%/min",
        channel="Inverter.WGraMpp",
        name="Increase rate in case of insolation change",
        **_GRID_SETTING,
    )

    insolation_change_rate_2 = u32(
        44023,
        unit="%/min",
        channel="Inverter.WGraMpp",
        name="Increase rate in case of insolation change",
        **_GRID_SETTING,
    )

    active_power_fallback_watts = s32(
        41215,
        unit="W",
        channel="Inverter.WModCfg.WCtlComCfg.FlbWSpt",
        name="External active power setpoint, fallback value",
        **_GRID_SETTING,
    )

    power_factor_fallback = s32(
        41229,
        scale=0.0001,
        channel="Inverter.CtlComCfg.PFCtlCom.FlbPF",
        name="External cos phi setpoint, fallback value",
        **_PLANT_SETTING,
    )

    power_factor_fallback_excitation = tag_enum(
        41435,
        Excitation,
        channel="Inverter.CtlComCfg.PFCtlCom.FlbPFExt",
        name="External cos phi setpoint, fallback excitation type",
        **_PLANT_SETTING,
    )

    power_factor_fallback_mode_2 = tag_enum(
        44097,
        FallbackBehaviour,
        channel="Inverter.CtlComCfg.PFCtlCom.CtlComMssMod",
        name="External cos phi setting, fallback behavior",
        **_PLANT_SETTING,
    )

    power_factor_timeout_2 = duration(
        44099,
        unit="s",
        channel="Inverter.CtlComCfg.PFCtlCom.TmsOut",
        name="External cos phi setting, timeout",
        **_PLANT_SETTING,
    )

    # -- read/write mirrors of the write-only setpoints ----------------------
    #
    # SMA exposes a few of the communication setpoints a second time as
    # read/write registers, so their current value can be read back.

    fast_stop = tag_enum(
        41253,
        FastStop,
        channel="Inverter.FstStop",
        name="Fast shut-down",
        **_PLANT_SETTING,
    )

    active_power_percent_rw = s16(
        41255,
        scale=0.01,
        unit="%",
        channel="Inverter.WModCfg.WCtlComCfg.WNomPrc",
        name="Normalized active power limitation by PV system control",
        minimum=0,
        maximum=100,
        **_PLANT_SETTING,
    )

    reactive_power_percent_rw = s16(
        41256,
        scale=0.01,
        unit="%",
        channel="Inverter.VArModCfg.VArCtlComCfg.VArNom",
        name="External reactive power mode",
        minimum=-100,
        maximum=100,
        **_PLANT_SETTING,
    )

    power_factor_eei_rw = s32(
        41257,
        scale=0.0001,
        channel="Inverter.VArModCfg.PFCtlComCfg.PFEEI",
        name="Setpoint cos(phi) as per EEI convention",
        **_PLANT_SETTING,
    )


class PowerControlCommands(SmaComponent):
    """The write-only grid-management setpoints.

    SMA raises a Modbus exception on a read of any register here, so this
    component is never polled — :meth:`async_update` refuses outright rather
    than letting a caller discover that against a live inverter.

    These are the registers the manufacturer explicitly permits writing
    cyclically, so they carry ``WriteClass.CYCLIC`` and pass the flash-wear
    guard. Everything else in the profile does not.
    """

    #: Nothing here is readable, so there is no read plan to build.
    register_ranges = ()

    reactive_power_percent = s16(
        40015,
        scale=0.1,
        unit="%",
        channel="Inverter.VArModCfg.VArCtlComCfg.VArNom",
        name="Standardized reactive power setpoint by system control",
        access=AccessMode.WRITE_ONLY,
        write_level=AccessLevel.INSTALLER,
        write_class=WriteClass.CYCLIC,
        minimum=-100,
        maximum=100,
    )

    active_power_percent = s16(
        40016,
        unit="%",
        channel="Inverter.WModCfg.WCtlComCfg.WNom",
        name="Normalized active power limitation by PV system control",
        access=AccessMode.WRITE_ONLY,
        write_level=AccessLevel.INSTALLER,
        write_class=WriteClass.CYCLIC,
        minimum=0,
        maximum=100,
    )

    fast_stop = tag_enum(
        40018,
        FastStop,
        channel="Inverter.FstStop",
        name="Fast shut-down",
        access=AccessMode.WRITE_ONLY,
        write_level=AccessLevel.INSTALLER,
        write_class=WriteClass.CYCLIC,
    )

    reactive_power_percent_fine = s16(
        40022,
        scale=0.01,
        unit="%",
        channel="Inverter.VArModCfg.VArCtlComCfg.VArNom",
        name="External reactive power mode",
        access=AccessMode.WRITE_ONLY,
        write_level=AccessLevel.INSTALLER,
        write_class=WriteClass.CYCLIC,
        minimum=-100,
        maximum=100,
    )

    active_power_percent_fine = s16(
        40023,
        scale=0.01,
        unit="%",
        channel="Inverter.WModCfg.WCtlComCfg.WNomPrc",
        name="Normalized active power limitation by PV system control",
        access=AccessMode.WRITE_ONLY,
        write_level=AccessLevel.INSTALLER,
        write_class=WriteClass.CYCLIC,
        minimum=0,
        maximum=100,
    )

    power_factor = u16(
        40024,
        scale=0.0001,
        channel="Inverter.VArModCfg.PFCtlComCfg.PF",
        name="External cos phi setpoint specification",
        access=AccessMode.WRITE_ONLY,
        write_level=AccessLevel.INSTALLER,
        write_class=WriteClass.CYCLIC,
        minimum=0,
        maximum=1,
    )

    power_factor_excitation = tag_enum(
        40025,
        Excitation,
        channel="Inverter.VArModCfg.PFCtlComCfg.PFExt",
        name="External cos phi setpoint specification, excitation type",
        access=AccessMode.WRITE_ONLY,
        write_level=AccessLevel.INSTALLER,
        write_class=WriteClass.CYCLIC,
    )

    active_power_watts = s32(
        40149,
        unit="W",
        channel="Inverter.WModCfg.WCtlComCfg.WSpt",
        name="Active power setpoint",
        access=AccessMode.WRITE_ONLY,
        write_level=AccessLevel.INSTALLER,
        write_class=WriteClass.CYCLIC,
    )

    control_active = tag_enum(
        40151,
        ControlActivation,
        channel="Inverter.WModCfg.WCtlComCfg.WCtlComAct",
        name="Effective/reactive power control via communication",
        access=AccessMode.WRITE_ONLY,
        write_level=AccessLevel.INSTALLER,
        write_class=WriteClass.CYCLIC,
    )

    power_factor_eei = s32(
        40999,
        scale=0.0001,
        channel="Inverter.VArModCfg.PFCtlComCfg.PFEEI",
        name="Setpoint cos(phi) as per EEI convention",
        access=AccessMode.WRITE_ONLY,
        write_level=AccessLevel.INSTALLER,
        write_class=WriteClass.CYCLIC,
    )

    active_power_watts_2 = s32(
        44425,
        unit="W",
        channel="Inverter.WModCfg.WCtlComCfg.WSpt",
        name="Active power setpoint",
        access=AccessMode.WRITE_ONLY,
        write_level=AccessLevel.INSTALLER,
        write_class=WriteClass.CYCLIC,
    )

    control_active_2 = tag_enum(
        44427,
        ControlActivation,
        channel="Inverter.WModCfg.WCtlComCfg.WCtlComAct",
        name="Effective/reactive power control via communication",
        access=AccessMode.WRITE_ONLY,
        write_level=AccessLevel.INSTALLER,
        write_class=WriteClass.CYCLIC,
    )

    async def async_update(self, *, notify: bool = True) -> Never:
        """Always raises: every register here is write-only.

        SMA answers a read of a write-only register with a Modbus exception.
        Refusing here turns that into a clear programming error rather than a
        confusing failure partway through a poll.
        """
        raise NotImplementedError(
            "PowerControlCommands holds write-only registers; SMA rejects any "
            "read of them. Write to it, and read the setpoints in force from "
            "PowerControl instead."
        )

    async def async_read_raw(self, *, notify: bool = True) -> Never:
        """Always raises, for the same reason as :meth:`async_update`."""
        raise NotImplementedError(
            "PowerControlCommands holds write-only registers and cannot be read."
        )

    async def write(self, field: str, value: Any) -> None:
        """Write one grid-management setpoint."""
        await super().write(field, value)
