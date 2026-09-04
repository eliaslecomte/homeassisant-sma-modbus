"""DC-side measurements: the MPP trackers and insulation monitoring.

Every model in this family has two MPP trackers. SMA gives each one the same
three channels — ``DcMs.Amp``, ``DcMs.Vol``, ``DcMs.Watt`` — at addresses 188
registers apart: input A at 30769 and input B at 30957. That is a repeating
layout, so it is declared once and instantiated twice rather than written out
under two sets of names.
"""

from __future__ import annotations

from modbus_connection.model import repeating_group

from ..data_model import SmaComponent, s32, u32
from ..metadata import AccessLevel

#: Registers between input A's block and input B's.
INPUT_STRIDE = 188


class DcInput(SmaComponent):
    """One MPP tracker's current, voltage and power.

    Instances are read from :class:`DcSide`'s plan, so this leaves the readable
    ranges unset and lets the parent's map cover both blocks. Inheriting them
    would shift the whole family map by the instance offset, which describes a
    device that does not exist.
    """

    register_ranges = None

    current = s32(
        30769,
        scale=0.001,
        unit="A",
        channel="DcMs.Amp",
        name="DC current input",
        group="DC Side > DC measurements > Current",
        read_level=AccessLevel.USER,
        stride=INPUT_STRIDE,
    )

    voltage = s32(
        30771,
        scale=0.01,
        unit="V",
        channel="DcMs.Vol",
        name="DC voltage input",
        group="DC Side > DC measurements > Voltage",
        read_level=AccessLevel.USER,
        stride=INPUT_STRIDE,
    )

    power = s32(
        30773,
        unit="W",
        channel="DcMs.Watt",
        name="DC power input",
        group="DC Side > DC measurements > Power",
        read_level=AccessLevel.USER,
        stride=INPUT_STRIDE,
    )


class DcSide(SmaComponent):
    """The DC side as a whole: both trackers, plus insulation monitoring."""

    inputs = repeating_group(2, DcInput, stride=INPUT_STRIDE)
    """Input A and input B, in that order."""

    insulation_resistance = u32(
        30225,
        unit="Ω",
        channel="Isolation.LeakRis",
        name="Insulation resistance",
        group="DC Side > Insulation monitoring > Insulation resistance",
        read_level=AccessLevel.USER,
    )

    residual_current = s32(
        31247,
        scale=0.001,
        unit="A",
        channel="Isolation.FltA",
        name="Residual current",
        read_level=AccessLevel.USER,
    )

    dc_link_voltage = s32(
        30975,
        scale=0.01,
        unit="V",
        channel="Inverter.DclVol",
        name="Intermediate circuit voltage",
        group="Device > Inverter > Intermediate circuit voltage",
        read_level=AccessLevel.INSTALLER,
    )

    # SMA documents these two only as "DC current input", in the same group as
    # the tracker currents above but at their own addresses. Their meaning is
    # not stated further in the parameter list, so they are exposed under
    # neutral names rather than guessed at.
    string_current_a = s32(
        31793,
        scale=0.001,
        unit="A",
        channel="DcMs.Amp",
        name="DC current input",
        group="DC Side > DC measurements > Current",
        read_level=AccessLevel.USER,
    )

    string_current_b = s32(
        31795,
        scale=0.001,
        unit="A",
        channel="DcMs.Amp",
        name="DC current input",
        group="DC Side > DC measurements > Current",
        read_level=AccessLevel.USER,
    )

    @property
    def total_power(self) -> float | None:
        """Combined DC power of both trackers, or None if neither answered."""
        values = [i.power for i in self.inputs if i.power is not None]
        return sum(values) if values else None
