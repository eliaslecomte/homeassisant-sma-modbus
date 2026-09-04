"""Readings from optional external environmental sensors.

These registers belong to SMA's meteorology block. They carry values only where
a sensor is actually wired to the plant — an irradiance sensor, an ambient or
module temperature probe, an anemometer. On a plain domestic installation the
whole block reads NaN.

SMA defines several of these channels more than once (three ambient
temperatures, three module temperatures, three wind speeds) without saying in
the parameter list which sensor is which. They are exposed under numbered names
rather than invented ones.
"""

from __future__ import annotations

from ..data_model import SmaComponent, temperature, u32
from ..metadata import AccessLevel


class Environment(SmaComponent):
    """External irradiance, temperature and wind sensors, where fitted."""

    ambient_temperature = temperature(
        34609,
        channel="Env.TmpVal",
        name="Ambient temperature",
        read_level=AccessLevel.USER,
    )

    ambient_temperature_max = temperature(
        34611,
        channel="Env.TmpValMax",
        name="Highest measured ambient temperature",
        read_level=AccessLevel.USER,
    )

    wind_speed = u32(
        34615,
        scale=0.01,
        unit="m/s",
        channel="Env.HorWSpd",
        name="Wind speed",
        read_level=AccessLevel.USER,
    )

    module_temperature = temperature(
        34621,
        channel="Mdul.TmpVal",
        name="Module temperature",
        read_level=AccessLevel.USER,
    )

    irradiance = u32(
        34623,
        unit="W/m²",
        channel="Env.ExInsol",
        name="Insolation on external sensor",
        read_level=AccessLevel.USER,
    )

    ambient_temperature_2 = temperature(
        34625,
        channel="Env.TmpVal",
        name="Ambient temperature",
        read_level=AccessLevel.USER,
    )

    ambient_temperature_3 = temperature(
        34627,
        channel="Env.TmpVal",
        name="Ambient temperature",
        read_level=AccessLevel.USER,
    )

    module_temperature_2 = temperature(
        34629,
        channel="Mdul.TmpVal",
        name="Module temperature",
        read_level=AccessLevel.USER,
    )

    module_temperature_3 = temperature(
        34631,
        channel="Mdul.TmpVal",
        name="Module temperature",
        read_level=AccessLevel.USER,
    )

    wind_speed_2 = u32(
        34633,
        scale=0.01,
        unit="m/s",
        channel="Env.HorWSpd",
        name="Wind speed",
        read_level=AccessLevel.USER,
    )

    wind_speed_3 = u32(
        34635,
        scale=0.01,
        unit="m/s",
        channel="Env.HorWSpd",
        name="Wind speed",
        read_level=AccessLevel.USER,
    )

    @property
    def is_present(self) -> bool:
        """Whether any environmental sensor answered."""
        return any(
            getattr(self, name) is not None for name in type(self).declared_fields
        )
