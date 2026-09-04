"""Device settings and the command registers that trigger an action.

Everything writable here is a **stored setting** — held in flash, meant to be
changed when a person changes it, never on a schedule. They are all classified
``WriteClass.SETTING`` and so are unreachable from the ordinary write path; use
:meth:`~sma_modbus.data_model.SmaComponent.async_write_setting`.

The command registers at the end are SMA's ``FUNKTION_SEC`` format: writing a
code performs an action rather than storing a value. Two of them are
destructive — a device restart drops the grid connection and any Grid Guard
session, and resetting the operating data erases counters that cannot be
recovered.
"""

from __future__ import annotations

from ..data_model import SmaComponent, duration, raw_number, tag_enum, text, u32
from ..enums import (
    CountryStandard,
    DeviceRestart,
    Language,
    OperatingMode,
    PhaseAssignment,
    ResetOperatingData,
    YesNo,
)
from ..metadata import AccessLevel, DataFormat, WriteClass
from ..tags import describe_tag

_SETTING = {
    "read_level": AccessLevel.INSTALLER,
    "write_level": AccessLevel.INSTALLER,
    "write_class": WriteClass.SETTING,
}


class DeviceSettings(SmaComponent):
    """Stored device configuration."""

    _time_zone = u32(
        40003,
        channel="DtTm.TmZn",
        name="Time zone",
        read_level=AccessLevel.USER,
        write_level=AccessLevel.USER,
        write_class=WriteClass.SETTING,
    )
    """The device's configured time zone, as an SMA tag code.

    SMA defines nearly a hundred codes for this one register. They are left as
    numbers rather than enumerated; :attr:`time_zone` renders the label.
    """

    daylight_saving = tag_enum(
        40005,
        YesNo,
        channel="DtTm.DlSvIsOn",
        name="Standard/Daylight saving time conversion on",
        read_level=AccessLevel.USER,
        write_level=AccessLevel.USER,
        write_class=WriteClass.SETTING,
    )

    operating_mode = tag_enum(
        40009,
        OperatingMode,
        channel="Operation.OpMod",
        name="General operating mode",
        **_SETTING,
    )
    """What the inverter has been told to do — MPP tracking, or stopped."""

    language = tag_enum(
        40013,
        Language,
        channel="CntrySettings.Lang",
        name="Language of the user interface",
        read_level=AccessLevel.USER,
        write_level=AccessLevel.USER,
        write_class=WriteClass.SETTING,
    )

    serial_number = raw_number(
        40067,
        channel="Nameplate.SerNum",
        name="Serial number",
        read_level=AccessLevel.USER,
    )

    phase_assignment = tag_enum(
        40183,
        PhaseAssignment,
        channel="Inverter.OutPhs",
        name="Phase assignment",
        **_SETTING,
    )
    """Which grid phase this single-phase inverter is wired to."""

    location = text(
        40631,
        12,
        channel="Nameplate.Location",
        name="Device location",
        read_level=AccessLevel.USER,
        write_level=AccessLevel.USER,
        write_class=WriteClass.SETTING,
    )

    automatic_updates = tag_enum(
        40647,
        YesNo,
        channel="Upd.AutoUpdIsOn",
        name="Automatic updates activated",
        read_level=AccessLevel.USER,
        write_level=AccessLevel.USER,
        write_class=WriteClass.SETTING,
    )

    # -- DC input configuration ---------------------------------------------

    start_voltage_a = u32(
        41131,
        scale=0.01,
        unit="V",
        channel="DcCfg.StrVol",
        name="Minimum voltage input A",
        **_SETTING,
    )

    start_voltage_b = u32(
        41133,
        scale=0.01,
        unit="V",
        channel="DcCfg.StrVol",
        name="Minimum voltage input B",
        **_SETTING,
    )

    start_delay_a = u32(
        41155,
        unit="s",
        channel="DcCfg.StrTms",
        name="Start delay input A",
        **_SETTING,
    )

    start_delay_b = u32(
        41157,
        unit="s",
        channel="DcCfg.StrTms",
        name="Start delay input B",
        **_SETTING,
    )

    total_yield_preset = u32(
        41171,
        unit="kWh",
        channel="Metering.TotkWhOutSet",
        name="Set total yield",
        **_SETTING,
    )
    """Seeds the lifetime yield counter, e.g. after a board replacement."""

    operating_time_preset = duration(
        41173,
        unit="h",
        channel="Metering.TotOpTmhSet",
        name="Set total operating time at grid connection point",
        **_SETTING,
    )

    # -- command registers ---------------------------------------------------

    restart_device = tag_enum(
        40077,
        DeviceRestart,
        channel="Sys.DevRstr",
        name="Initiate device restart",
        **_SETTING,
    )
    """Writing ``DeviceRestart.EXECUTE`` restarts the inverter.

    This drops the grid connection and any Grid Guard session.
    """

    set_country_standard = tag_enum(
        41121,
        CountryStandard,
        channel="GridGuard.CntrySet",
        name="Set country standard",
        read_level=AccessLevel.INSTALLER,
        write_level=AccessLevel.INSTALLER,
        grid_guard=True,
        write_class=WriteClass.SETTING,
    )
    """Applies a whole grid code. Regulated work in most jurisdictions."""

    reset_operating_data = tag_enum(
        44021,
        ResetOperatingData,
        channel="Operation.ValRsIstl",
        name="Reset operating data",
        **_SETTING,
    )
    """Erases a counter permanently. There is no undo on the device."""

    # -- undocumented internals ---------------------------------------------

    _adapt_curve_request = raw_number(
        41437,
        channel="Inverter.CtlComCfg.AdptCrvReq",
        name="Apply configuration of curve parameters",
        read_level=AccessLevel.INSTALLER,
        data_format=DataFormat.HIDDEN,
    )

    _adapt_curve_result = raw_number(
        41439,
        channel="Inverter.CtlComCfg.AdptCrvRsl",
        name="Result of application of curve parameter configuration",
        read_level=AccessLevel.INSTALLER,
        data_format=DataFormat.HIDDEN,
    )

    _sunspec_var_mode_ref = raw_number(
        41457,
        channel="Mb.SunSpec.VarModDeptRef",
        name="Dependent reference, reactive power setpoint",
        read_level=AccessLevel.INSTALLER,
        data_format=DataFormat.HIDDEN,
    )

    _sunspec_volt_var_ref = raw_number(
        41459,
        channel="Mb.SunSpec.VoltVarDeptRef",
        name="Dependent reference, Q(V) reactive power curve",
        read_level=AccessLevel.INSTALLER,
        data_format=DataFormat.HIDDEN,
    )

    _sunspec_watt_var_ref = raw_number(
        41461,
        channel="Mb.SunSpec.WattVarDeptRef",
        name="Dependent reference, Q(P) reactive power curve",
        read_level=AccessLevel.INSTALLER,
        data_format=DataFormat.HIDDEN,
    )

    @property
    def time_zone(self) -> str | None:
        """The configured time zone's label, e.g. ``"(UTC+01:00) Amsterdam..."``."""
        code = self._time_zone
        return describe_tag(code) if code is not None else None
