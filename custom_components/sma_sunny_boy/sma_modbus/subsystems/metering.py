"""Energy counters: yield, operating time and feed-in time.

SMA offers the yield counters at several widths and scalings — a 64-bit value
in Wh, and 32-bit values in Wh, kWh and MWh. The 64-bit registers are the ones
modelled: they carry the full resolution and cannot wrap. The narrower aliases
are deliberately left out, because exposing the same quantity four times only
invites a consumer to pick the wrong one.

Everything here is a monotonic total. A consumer feeding long-term statistics
should keep these available across an inverter that sleeps overnight rather
than letting them go unknown.
"""

from __future__ import annotations

from ..data_model import SmaComponent, duration, s32, u32, u64
from ..metadata import AccessLevel


class Metering(SmaComponent):
    """Lifetime and daily energy counters."""

    total_yield = u64(
        30513,
        unit="Wh",
        channel="Metering.TotWhOut",
        name="Total yield",
        group="AC Side > Measured values > Total yield",
        read_level=AccessLevel.USER,
    )
    """Lifetime energy fed into the grid."""

    daily_yield = u64(
        30517,
        unit="Wh",
        channel="Metering.DyWhOut",
        name="Daily yield",
        group="AC Side > Measured values > Daily yield",
        read_level=AccessLevel.USER,
    )
    """Energy fed in since midnight. Resets daily, so it is not a total."""

    operating_time = duration(
        30521,
        unit="s",
        wide=True,
        channel="Metering.TotOpTms",
        name="Operating time",
        group="AC Side > Measured values > Operating time",
        read_level=AccessLevel.USER,
    )

    feed_in_time = duration(
        30525,
        unit="s",
        wide=True,
        channel="Metering.TotFeedTms",
        name="Feed-in time",
        group="AC Side > Measured values > Feed-in time",
        read_level=AccessLevel.USER,
    )

    grid_energy_drawn = u32(
        30581,
        unit="Wh",
        channel="Metering.GridMs.TotWhIn",
        name="Counter reading of power drawn counter",
        group="AC Side > Measured values > Grid measurements > Absorbed energy",
        read_level=AccessLevel.USER,
    )

    grid_energy_fed_in = u32(
        30583,
        unit="Wh",
        channel="Metering.GridMs.TotWhOut",
        name="Grid feed-in counter reading",
        group="AC Side > Measured values > Grid measurements > Total yield",
        read_level=AccessLevel.USER,
    )

    power_drawn = s32(
        30865,
        unit="W",
        channel="Metering.GridMs.TotWIn",
        name="Power drawn",
        group="AC Side > Measured values > Grid measurements > Power absorbed",
        read_level=AccessLevel.USER,
    )
    """Instantaneous import at the grid connection point, if a meter is fitted."""

    power_fed_in = s32(
        30867,
        unit="W",
        channel="Metering.GridMs.TotWOut",
        name="Power grid feed-in",
        group="AC Side > Measured values > Grid measurements > Supplied power",
        read_level=AccessLevel.USER,
    )
    """Instantaneous export at the grid connection point, if a meter is fitted."""
