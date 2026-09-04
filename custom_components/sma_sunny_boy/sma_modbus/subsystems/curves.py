"""The grid-integration characteristic curves.

The inverter holds three configurable curves, each with eight support points,
used for Q(V), cos φ(P) and similar grid-code responses. SMA lays them out at
two different strides, which is why this is one indexed component rather than a
repeating group:

- the per-curve configuration registers sit **2** apart (curve 1 at 40262,
  curve 2 at 40264, curve 3 at 40266);
- each curve's block of support points sits **48** apart (curve 1's X values
  at 40282-40296, curve 2's at 40330-40344, curve 3's at 40378-40392).

A per-field ``stride`` shifts each field on its own with the component's
``index``, which handles both spacings in one declaration. Construct one per
curve: ``CharacteristicCurve(unit, index=2)``.

These are Grid Guard-protected commissioning parameters. They are modelled so
an application can show how a device is configured; changing them is regulated
work in most jurisdictions.
"""

from __future__ import annotations

from ..data_model import SmaComponent, s32, tag_enum, u32
from ..enums import CurveXReference, CurveYReference, OnOff
from ..metadata import AccessLevel, WriteClass

#: Registers between one curve's configuration register and the next curve's.
CONFIG_STRIDE = 2

#: Registers between one curve's block of support points and the next curve's.
POINT_BLOCK_STRIDE = 48

#: Support points per curve.
POINTS_PER_CURVE = 8

#: How many curves the device holds.
CURVE_COUNT = 3

_GUARDED = {
    "read_level": AccessLevel.INSTALLER,
    "write_level": AccessLevel.INSTALLER,
    "grid_guard": True,
    "write_class": WriteClass.SETTING,
}


def _x_value(address: int, point: int) -> object:
    """Declare one support point's X value."""
    return s32(
        address,
        scale=0.001,
        channel="Inverter.UtilCrvCfg.CrvPt.XVal",
        name=f"X value of support point {point}",
        stride=POINT_BLOCK_STRIDE,
        **_GUARDED,
    )


def _y_value(address: int, point: int) -> object:
    """Declare one support point's Y value."""
    return s32(
        address,
        scale=0.001,
        channel="Inverter.UtilCrvCfg.CrvPt.YVal",
        name=f"Y value of support point {point}",
        stride=POINT_BLOCK_STRIDE,
        **_GUARDED,
    )


class CharacteristicCurve(SmaComponent):
    """One of the three grid-integration characteristic curves.

    Pass ``index=1``, ``2`` or ``3`` to select which.
    """

    # -- configuration (2 registers between curves) --------------------------

    point_count = u32(
        40262,
        channel="Inverter.UtilCrvCfg.Crv.NumPt",
        name="Number of support points to be used",
        minimum=1,
        maximum=POINTS_PER_CURVE,
        stride=CONFIG_STRIDE,
        **_GUARDED,
    )

    ramp_down = u32(
        40855,
        scale=0.1,
        unit="%",
        channel="Inverter.UtilCrvCfg.Crv.RmpDec",
        name="Down ramp for characteristic operating point",
        stride=CONFIG_STRIDE,
        **_GUARDED,
    )

    ramp_up = u32(
        40875,
        scale=0.1,
        unit="%",
        channel="Inverter.UtilCrvCfg.Crv.RmpInc",
        name="Up ramp for characteristic operating point",
        stride=CONFIG_STRIDE,
        **_GUARDED,
    )

    adjustment_time = u32(
        40895,
        scale=0.1,
        unit="s",
        channel="Inverter.UtilCrvCfg.Crv.CrvTms",
        name="Adjustment time for characteristic operating point",
        stride=CONFIG_STRIDE,
        **_GUARDED,
    )

    curve_number = u32(
        40917,
        channel="Inverter.UtilCrvCfg.CrvModCfg.CrvNum",
        name="Characteristic curve number",
        minimum=1,
        maximum=CURVE_COUNT,
        stride=CONFIG_STRIDE,
        **_GUARDED,
    )

    enabled = tag_enum(
        40937,
        OnOff,
        channel="Inverter.UtilCrvCfg.CrvModCfg.CrvEna",
        name="Activation of the characteristic curve",
        stride=CONFIG_STRIDE,
        **_GUARDED,
    )

    x_reference = tag_enum(
        40957,
        CurveXReference,
        channel="Inverter.UtilCrvCfg.Crv.XRef",
        name="X-axis reference of the characteristic",
        stride=CONFIG_STRIDE,
        **_GUARDED,
    )

    y_reference = tag_enum(
        40977,
        CurveYReference,
        channel="Inverter.UtilCrvCfg.Crv.YRef",
        name="Y-axis reference of the characteristic",
        stride=CONFIG_STRIDE,
        **_GUARDED,
    )

    # -- support points (48 registers between curves) ------------------------

    point_1_x = _x_value(40282, 1)
    point_2_x = _x_value(40284, 2)
    point_3_x = _x_value(40286, 3)
    point_4_x = _x_value(40288, 4)
    point_5_x = _x_value(40290, 5)
    point_6_x = _x_value(40292, 6)
    point_7_x = _x_value(40294, 7)
    point_8_x = _x_value(40296, 8)

    point_1_y = _y_value(40306, 1)
    point_2_y = _y_value(40308, 2)
    point_3_y = _y_value(40310, 3)
    point_4_y = _y_value(40312, 4)
    point_5_y = _y_value(40314, 5)
    point_6_y = _y_value(40316, 6)
    point_7_y = _y_value(40318, 7)
    point_8_y = _y_value(40320, 8)

    @property
    def points(self) -> list[tuple[float | None, float | None]]:
        """The curve's support points as ``(x, y)`` pairs.

        Only the points the device says are in use are returned. Before the
        first read — or where the count register itself reads NaN — this is
        empty rather than eight pairs of ``None``.
        """
        count = self.point_count
        if count is None:
            return []
        used = min(int(count), POINTS_PER_CURVE)
        return [
            (getattr(self, f"point_{n}_x"), getattr(self, f"point_{n}_y"))
            for n in range(1, used + 1)
        ]

    @property
    def is_enabled(self) -> bool | None:
        """Whether this curve is switched on."""
        state = self.enabled
        return None if state is None else state is OnOff.ON
