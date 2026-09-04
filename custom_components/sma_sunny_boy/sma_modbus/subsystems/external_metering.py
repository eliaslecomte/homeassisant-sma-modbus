"""Readings from an external energy meter at the grid connection point.

SMA mirrors the values an SMA Energy Meter (or Sunny Home Manager) reports into
its own register map, under the ``Metering.GridMs.*`` channels. They describe
the **grid connection point**, not the inverter's own output, which is what
:class:`~sma_modbus.subsystems.grid.GridMeasurements` covers.

An installation without a meter answers this whole block with NaN, so every
field decodes to ``None``. That is why it is its own component: a device with
no meter simply reports nothing here, and the rest of the poll is unaffected.
"""

from __future__ import annotations

from ..data_model import SmaComponent, s32, u32
from ..metadata import AccessLevel


class ExternalMetering(SmaComponent):
    """What the external meter sees at the grid connection point."""

    voltage_l1 = u32(
        31253,
        scale=0.01,
        unit="V",
        channel="Metering.GridMs.PhV.phsA",
        name="Grid voltage phase L1",
        read_level=AccessLevel.USER,
    )

    voltage_l2 = u32(
        31255,
        scale=0.01,
        unit="V",
        channel="Metering.GridMs.PhV.phsB",
        name="Grid voltage phase L2",
        read_level=AccessLevel.USER,
    )

    voltage_l3 = u32(
        31257,
        scale=0.01,
        unit="V",
        channel="Metering.GridMs.PhV.phsC",
        name="Grid voltage phase L3",
        read_level=AccessLevel.USER,
    )

    power_fed_in_l1 = u32(
        31259,
        unit="W",
        channel="Metering.GridMs.W.phsA",
        name="Power grid feeding L1",
        read_level=AccessLevel.USER,
    )

    power_fed_in_l2 = u32(
        31261,
        unit="W",
        channel="Metering.GridMs.W.phsB",
        name="Power grid feeding L2",
        read_level=AccessLevel.USER,
    )

    power_fed_in_l3 = u32(
        31263,
        unit="W",
        channel="Metering.GridMs.W.phsC",
        name="Power grid feeding L3",
        read_level=AccessLevel.USER,
    )

    power_drawn_l1 = u32(
        31265,
        unit="W",
        channel="Metering.GridMs.WIn.phsA",
        name="Power drawn from grid phase L1",
        read_level=AccessLevel.USER,
    )

    power_drawn_l2 = u32(
        31267,
        unit="W",
        channel="Metering.GridMs.WIn.phsB",
        name="Power drawn from grid phase L2",
        read_level=AccessLevel.USER,
    )

    power_drawn_l3 = u32(
        31269,
        unit="W",
        channel="Metering.GridMs.WIn.phsC",
        name="Power drawn from grid phase L3",
        read_level=AccessLevel.USER,
    )

    reactive_power_l1 = s32(
        31271,
        unit="var",
        channel="Metering.GridMs.VAr.phsA",
        name="Reactive power grid feeding phase L1",
        read_level=AccessLevel.USER,
    )

    reactive_power_l2 = s32(
        31273,
        unit="var",
        channel="Metering.GridMs.VAr.phsB",
        name="Reactive power grid feeding phase L2",
        read_level=AccessLevel.USER,
    )

    reactive_power_l3 = s32(
        31275,
        unit="var",
        channel="Metering.GridMs.VAr.phsC",
        name="Reactive power grid feeding phase L3",
        read_level=AccessLevel.USER,
    )

    reactive_power = s32(
        31277,
        unit="var",
        channel="Metering.GridMs.TotVAr",
        name="Reactive power grid feeding",
        read_level=AccessLevel.USER,
    )

    power_factor = u32(
        31433,
        scale=0.01,
        channel="Metering.GridMs.TotPF",
        name="Displacement power factor",
        read_level=AccessLevel.USER,
    )

    current_l1 = s32(
        31435,
        scale=0.001,
        unit="A",
        channel="Metering.GridMs.A.phsA",
        name="Grid current phase L1",
        read_level=AccessLevel.USER,
    )

    current_l2 = s32(
        31437,
        scale=0.001,
        unit="A",
        channel="Metering.GridMs.A.phsB",
        name="Grid current phase L2",
        read_level=AccessLevel.USER,
    )

    current_l3 = s32(
        31439,
        scale=0.001,
        unit="A",
        channel="Metering.GridMs.A.phsC",
        name="Grid current phase L3",
        read_level=AccessLevel.USER,
    )

    apparent_power_l1 = s32(
        31441,
        unit="VA",
        channel="Metering.GridMs.VA.phsA",
        name="Apparent power L1",
        read_level=AccessLevel.USER,
    )

    apparent_power_l2 = s32(
        31443,
        unit="VA",
        channel="Metering.GridMs.VA.phsB",
        name="Apparent power L2",
        read_level=AccessLevel.USER,
    )

    apparent_power_l3 = s32(
        31445,
        unit="VA",
        channel="Metering.GridMs.VA.phsC",
        name="Apparent power L3",
        read_level=AccessLevel.USER,
    )

    frequency = u32(
        31447,
        scale=0.01,
        unit="Hz",
        channel="Metering.GridMs.Hz",
        name="Grid frequency",
        read_level=AccessLevel.USER,
    )

    voltage_l3_l1 = u32(
        31449,
        scale=0.01,
        unit="V",
        channel="Metering.GridMs.PhV.phsC2A",
        name="Grid voltage phase L3 against L1",
        read_level=AccessLevel.USER,
    )

    voltage_l1_l2 = u32(
        31451,
        scale=0.01,
        unit="V",
        channel="Metering.GridMs.PhV.phsA2B",
        name="Grid voltage phase L1 against L2",
        read_level=AccessLevel.USER,
    )

    voltage_l2_l3 = u32(
        31453,
        scale=0.01,
        unit="V",
        channel="Metering.GridMs.PhV.phsB2C",
        name="Grid voltage phase L2 against L3",
        read_level=AccessLevel.USER,
    )

    apparent_power = s32(
        31455,
        unit="VA",
        channel="Metering.GridMs.TotVA",
        name="Apparent power",
        read_level=AccessLevel.USER,
    )

    power_factor_eei = s32(
        31499,
        scale=0.001,
        channel="Metering.GridMs.TotPFEEI",
        name="EEI displacement power factor",
        read_level=AccessLevel.USER,
    )

    apparent_power_out = s32(
        32341,
        unit="W",
        channel="Metering.GridMs.TotWOut",
        name="Power grid feed-in",
        read_level=AccessLevel.USER,
    )

    @property
    def is_present(self) -> bool:
        """Whether the meter answered with any value at all.

        An installation without an external meter reports NaN across the whole
        block, so this stays ``False`` and a consumer can skip the readings.
        """
        return any(
            getattr(self, name) is not None for name in type(self).declared_fields
        )
