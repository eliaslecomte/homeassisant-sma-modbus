"""AC-side measurements: what the inverter is putting into the grid.

Every model in this family is single-phase, so only the L1 registers carry a
value. SMA still defines L2 and L3 in the profile; they read as NaN and decode
to ``None``. They are declared anyway — the profile says the device answers
them, and a consumer that hides ``None`` gets the right result without the
library having to guess the wiring.
"""

from __future__ import annotations

from ..data_model import SmaComponent, s32, tag_enum, u32
from ..enums import Excitation
from ..metadata import AccessLevel


class GridMeasurements(SmaComponent):
    """Live AC power, voltage, current and frequency."""

    power = s32(
        30775,
        unit="W",
        channel="GridMs.TotW",
        name="Power",
        group="AC Side > Grid measurements > Power",
        read_level=AccessLevel.USER,
    )
    """Total active power fed into the grid."""

    power_l1 = s32(
        30777,
        unit="W",
        channel="GridMs.W.phsA",
        name="Power L1",
        group="AC Side > Grid measurements > Active power > Phase L1",
        read_level=AccessLevel.USER,
    )

    power_l2 = s32(
        30779,
        unit="W",
        channel="GridMs.W.phsB",
        name="Power L2",
        group="AC Side > Grid measurements > Active power > Phase L2",
        read_level=AccessLevel.USER,
    )

    power_l3 = s32(
        30781,
        unit="W",
        channel="GridMs.W.phsC",
        name="Power L3",
        group="AC Side > Grid measurements > Active power > Phase L3",
        read_level=AccessLevel.USER,
    )

    voltage_l1 = u32(
        30783,
        scale=0.01,
        unit="V",
        channel="GridMs.PhV.phsA",
        name="Grid voltage phase L1",
        group="AC Side > Grid measurements > Phase voltage > Phase L1",
        read_level=AccessLevel.USER,
    )

    voltage_l2 = u32(
        30785,
        scale=0.01,
        unit="V",
        channel="GridMs.PhV.phsB",
        name="Grid voltage phase L2",
        group="AC Side > Grid measurements > Phase voltage > Phase L2",
        read_level=AccessLevel.USER,
    )

    voltage_l3 = u32(
        30787,
        scale=0.01,
        unit="V",
        channel="GridMs.PhV.phsC",
        name="Grid voltage phase L3",
        group="AC Side > Grid measurements > Phase voltage > Phase L3",
        read_level=AccessLevel.USER,
    )

    voltage_l1_l2 = u32(
        30789,
        scale=0.01,
        unit="V",
        channel="GridMs.PhV.phsA2B",
        name="Grid voltage phase L1 against L2",
        group="AC Side > Grid measurements > Phase voltage > Phase L1 against L2",
        read_level=AccessLevel.USER,
    )

    voltage_l2_l3 = u32(
        30791,
        scale=0.01,
        unit="V",
        channel="GridMs.PhV.phsB2C",
        name="Grid voltage phase L2 against L3",
        group="AC Side > Grid measurements > Phase voltage > Phase L2 against L3",
        read_level=AccessLevel.USER,
    )

    voltage_l3_l1 = u32(
        30793,
        scale=0.01,
        unit="V",
        channel="GridMs.PhV.phsC2A",
        name="Grid voltage phase L3 against L1",
        group="AC Side > Grid measurements > Phase voltage > Phase L3 against L1",
        read_level=AccessLevel.USER,
    )

    current = u32(
        30795,
        scale=0.001,
        unit="A",
        channel="GridMs.TotA",
        name="Grid current",
        group="AC Side > Grid measurements > Phase total Current",
        read_level=AccessLevel.USER,
    )

    frequency = u32(
        30803,
        scale=0.01,
        unit="Hz",
        channel="GridMs.Hz",
        name="Grid frequency",
        group="AC Side > Grid measurements > Grid frequency",
        read_level=AccessLevel.USER,
    )

    reactive_power = s32(
        30805,
        unit="var",
        channel="GridMs.TotVAr",
        name="Reactive power",
        group="AC Side > Grid measurements > Reactive power",
        read_level=AccessLevel.USER,
    )

    reactive_power_l1 = s32(
        30807,
        unit="var",
        channel="GridMs.VAr.phsA",
        name="Reactive power L1",
        group="AC Side > Grid measurements > Reactive power > Phase L1",
        read_level=AccessLevel.USER,
    )

    reactive_power_l2 = s32(
        30809,
        unit="var",
        channel="GridMs.VAr.phsB",
        name="Reactive power L2",
        group="AC Side > Grid measurements > Reactive power > Phase L2",
        read_level=AccessLevel.USER,
    )

    reactive_power_l3 = s32(
        30811,
        unit="var",
        channel="GridMs.VAr.phsC",
        name="Reactive power L3",
        group="AC Side > Grid measurements > Reactive power > Phase L3",
        read_level=AccessLevel.USER,
    )

    apparent_power = s32(
        30813,
        unit="VA",
        channel="GridMs.TotVA",
        name="Apparent power",
        group="AC Side > Grid measurements > Apparent power",
        read_level=AccessLevel.USER,
    )

    apparent_power_l1 = s32(
        30815,
        unit="VA",
        channel="GridMs.VA.phsA",
        name="Apparent power L1",
        group="AC Side > Grid measurements > Apparent power > Phase L1",
        read_level=AccessLevel.USER,
    )

    apparent_power_l2 = s32(
        30817,
        unit="VA",
        channel="GridMs.VA.phsB",
        name="Apparent power L2",
        group="AC Side > Grid measurements > Apparent power > Phase L2",
        read_level=AccessLevel.USER,
    )

    apparent_power_l3 = s32(
        30819,
        unit="VA",
        channel="GridMs.VA.phsC",
        name="Apparent power L3",
        group="AC Side > Grid measurements > Apparent power > Phase L3",
        read_level=AccessLevel.USER,
    )

    excitation_type = tag_enum(
        30823,
        Excitation,
        channel="GridMs.TotPFExt",
        name="Excitation type of cos phi",
        group="AC Side > Grid measurements > Excitation type of cos φ",
        read_level=AccessLevel.USER,
    )

    power_factor = u32(
        30949,
        scale=0.001,
        channel="GridMs.TotPFPrc",
        name="Displacement power factor",
        group="AC Side > Grid measurements > Displacement power factor",
        read_level=AccessLevel.USER,
    )

    current_l1 = s32(
        30977,
        scale=0.001,
        unit="A",
        channel="GridMs.A.phsA",
        name="Grid current phase L1",
        group="AC Side > Grid measurements > Phase currents > Phase L1",
        read_level=AccessLevel.USER,
    )

    current_l2 = s32(
        30979,
        scale=0.001,
        unit="A",
        channel="GridMs.A.phsB",
        name="Grid current phase L2",
        group="AC Side > Grid measurements > Phase currents > Phase L2",
        read_level=AccessLevel.USER,
    )

    current_l3 = s32(
        30981,
        scale=0.001,
        unit="A",
        channel="GridMs.A.phsC",
        name="Grid current phase L3",
        group="AC Side > Grid measurements > Phase currents > Phase L3",
        read_level=AccessLevel.USER,
    )

    power_factor_eei = s32(
        31221,
        scale=0.001,
        channel="GridMs.TotPFEEI",
        name="EEI displacement power factor",
        read_level=AccessLevel.USER,
    )

    @property
    def is_feeding_in(self) -> bool | None:
        """Whether the inverter is currently exporting power."""
        power = self.power
        return None if power is None else power > 0
