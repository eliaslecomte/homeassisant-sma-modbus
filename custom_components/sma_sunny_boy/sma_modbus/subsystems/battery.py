"""Battery and battery-management registers.

The ``SBx.x-1AV-41`` family is a plain PV inverter, but the SMA Modbus profile
is shared across their product range and defines the battery block regardless.
On a device with no battery every field here reads NaN and decodes to ``None``,
which :attr:`Battery.is_present` reports.

Keeping it in its own component means a device without a battery never fails a
poll over it: the block is read, answers NaN, and the rest of the update is
untouched.
"""

from __future__ import annotations

from ..data_model import (
    SmaComponent,
    duration,
    firmware,
    tag_enum,
    temperature,
    u32,
    u64,
)
from ..enums import BmsOperatingStatus, Condition, YesNo
from ..metadata import AccessLevel, WriteClass


class Battery(SmaComponent):
    """State of an attached battery, where one exists."""

    capacity = u32(
        30847,
        unit="%",
        channel="Bat.Diag.ActlCapacNom",
        name="Current battery capacity",
        group="Battery > Battery > Diagnosis > Current capacity",
        read_level=AccessLevel.USER,
    )

    temperature_value = temperature(
        30849,
        channel="Bat.TmpVal",
        name="Battery temperature",
        group="Battery > Battery > Temperature",
        read_level=AccessLevel.USER,
    )

    charge_control_available = tag_enum(
        31061,
        YesNo,
        channel="Bat.ChaCtlComAval",
        name="Control of battery charging via communication available",
        read_level=AccessLevel.INSTALLER,
    )

    bms_firmware = firmware(
        31389,
        channel="Nameplate.CmpBMS.SwRev",
        name="BMS firmware version",
        read_level=AccessLevel.USER,
    )

    condition = tag_enum(
        31391,
        Condition,
        channel="Operation.Bat.Health",
        name="Battery status",
        group="Status > Operation > Battery > Condition",
        read_level=AccessLevel.USER,
    )

    charged_energy = u64(
        31397,
        unit="Wh",
        channel="BatChrg.BatChrg",
        name="Battery charge",
        group="Battery > Battery charge > Battery charge",
        read_level=AccessLevel.USER,
    )

    discharged_energy = u64(
        31401,
        unit="Wh",
        channel="BatDsch.BatDsch",
        name="Battery discharge",
        group="Battery > Battery discharge > Battery discharge",
        read_level=AccessLevel.USER,
    )

    charging_energy = u64(
        32201,
        unit="Wh",
        channel="CmpBMS.GetBatChaWh",
        name="Current charging power",
        group="Battery > Battery management system > Current charging power",
        read_level=AccessLevel.USER,
    )

    discharging_energy = u64(
        32205,
        unit="Wh",
        channel="CmpBMS.GetBatDschWh",
        name="Current discharging power",
        group="Battery > Battery management system > Current discharging power",
        read_level=AccessLevel.USER,
    )

    end_of_charge_voltage = u32(
        32239,
        scale=0.01,
        unit="V",
        channel="Bat.ChaVolSptDmd",
        name="End-of-charge voltage",
        group="Battery > Battery > End-of-charge voltage",
        read_level=AccessLevel.INSTALLER,
    )

    end_of_discharge_voltage = u32(
        32245,
        scale=0.01,
        unit="V",
        channel="Bat.DschVolSptDmd",
        name="End-of-discharge voltage",
        group="Battery > Battery > End-of-discharge voltage",
        read_level=AccessLevel.INSTALLER,
    )

    max_charging_current = u32(
        32251,
        scale=0.001,
        unit="A",
        channel="Bat.ChaAmpSptDmd",
        name="Maximum charging current",
        group="Battery > Battery > Maximum charging current",
        read_level=AccessLevel.INSTALLER,
    )

    max_discharging_current = u32(
        32257,
        scale=0.001,
        unit="A",
        channel="Bat.DschAmpSptDmd",
        name="Maximum discharging current",
        group="Battery > Battery > Maximum discharging current",
        read_level=AccessLevel.INSTALLER,
    )

    bms_status = tag_enum(
        34659,
        BmsOperatingStatus,
        channel="Operation.CmpBMS.OpStt",
        name="Operating status",
        read_level=AccessLevel.USER,
    )

    charge_control_available_2 = tag_enum(
        34669,
        YesNo,
        channel="Bat.ChaCtlComAval",
        name="Control of battery charging via communication available",
        read_level=AccessLevel.INSTALLER,
    )

    rated_capacity = u32(
        40187,
        unit="Wh",
        channel="Bat.CapacRtgWh",
        name="Battery nominal capacity",
        group="Battery > Battery > Rated capacity",
        read_level=AccessLevel.USER,
    )

    charge_energy_setting = u32(
        41363,
        unit="Wh",
        channel="CmpBMS.BatChaWh",
        name="Charge energy",
        read_level=AccessLevel.INSTALLER,
        write_level=AccessLevel.INSTALLER,
        write_class=WriteClass.SETTING,
    )

    discharge_energy_setting = u32(
        41365,
        unit="Wh",
        channel="CmpBMS.BatDschWh",
        name="Discharge energy",
        read_level=AccessLevel.INSTALLER,
        write_level=AccessLevel.INSTALLER,
        write_class=WriteClass.SETTING,
    )

    restart_countdown = duration(
        32405,
        unit="s",
        channel="Operation.ComRsTms",
        name="Remaining duration until CP restart",
        read_level=AccessLevel.SERVICE,
    )

    @property
    def is_present(self) -> bool:
        """Whether a battery answered any of these registers.

        A PV-only inverter reports NaN across the whole block, so this stays
        ``False`` and a consumer can leave the battery entities out.
        """
        return any(
            getattr(self, name) is not None for name in type(self).declared_fields
        )
