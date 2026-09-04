"""The top-level device object.

Construct :class:`SunnyBoy` from a ``ModbusUnit`` and read its sub-systems as
plain Python attributes::

    device = SunnyBoy(unit)
    await device.async_update()

    device.grid.power           # W
    device.metering.total_yield # Wh
    device.dc.inputs[0].voltage # V

The library never opens or closes a connection: the caller owns the link and
hands over a unit, so the same code runs over tmodbus, pymodbus, or the
in-memory mock.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from modbus_connection import (
    IllegalDataAddressError,
    IllegalFunctionError,
    ModbusConnectionError,
    ModbusError,
    ModbusTimeoutError,
)

from .data_model import async_login_grid_guard, async_logout_grid_guard
from .subsystems import (
    Battery,
    CharacteristicCurve,
    DcSide,
    Device,
    DeviceSettings,
    Environment,
    ExternalMetering,
    GridGuard,
    GridMeasurements,
    Metering,
    Nameplate,
    Operation,
    PowerControl,
    PowerControlCommands,
    Speedwire,
)
from .subsystems.curves import CURVE_COUNT

if TYPE_CHECKING:
    from modbus_connection import ModbusUnit

    from .data_model import SmaComponent

_LOGGER = logging.getLogger(__name__)


@dataclass
class UpdateReport:
    """What one poll managed to refresh.

    A Modbus device answers one sub-system at a time, and an installation
    without a battery or an external meter legitimately refuses those blocks.
    Reporting per sub-system lets a consumer mark just those values unknown
    instead of the whole device.
    """

    updated: list[str] = field(default_factory=list)
    """Names of the sub-systems that answered."""

    failed: dict[str, ModbusError] = field(default_factory=dict)
    """Sub-systems that did not answer, and why."""

    def __bool__(self) -> bool:
        """Whether anything at all refreshed."""
        return bool(self.updated)


class SunnyBoy:
    """An SMA Sunny Boy ``SBx.x-1AV-41`` reached through a ``ModbusUnit``."""

    def __init__(self, unit: ModbusUnit) -> None:
        """Build the sub-systems. Performs no I/O."""
        self._unit = unit

        # Identity: read once at setup, never polled.
        self.nameplate = Nameplate(unit)

        # Live measurements.
        self.operation = Operation(unit)
        self.grid = GridMeasurements(unit)
        self.dc = DcSide(unit)
        self.metering = Metering(unit)
        self.device = Device(unit)

        # Optional sub-systems: present only on some installations. Whether
        # they answered is settled by the first update, not guessed.
        self.battery = Battery(unit)
        self.external_metering = ExternalMetering(unit)
        self.environment = Environment(unit)

        # Configuration: changes rarely, so it is polled on its own schedule.
        self.settings = DeviceSettings(unit)
        self.speedwire = Speedwire(unit)
        self.grid_guard = GridGuard(unit)
        self.power_control = PowerControl(unit)
        self.curves = [
            CharacteristicCurve(unit, index=n) for n in range(1, CURVE_COUNT + 1)
        ]

        # Write-only grid-management setpoints. Never polled — SMA rejects a
        # read of these registers.
        self.commands = PowerControlCommands(unit)

        self._setup_done = False

    # -- sub-system groupings ------------------------------------------------

    #: Polled on the fast interval: what the inverter is doing right now.
    READINGS: tuple[str, ...] = (
        "operation",
        "grid",
        "dc",
        "metering",
        "device",
        "battery",
        "external_metering",
        "environment",
    )

    #: Polled on a slow interval: how the inverter is configured.
    SETTINGS: tuple[str, ...] = (
        "settings",
        "speedwire",
        "grid_guard",
        "power_control",
    )

    @property
    def modbus_unit(self) -> ModbusUnit:
        """The unit this device reads from and writes to."""
        return self._unit

    # -- setup ---------------------------------------------------------------

    async def _async_setup(self) -> None:
        """Read what never changes.

        Runs from the first update, and again on the next one if the device was
        unreachable, so a device that is asleep at first poll still identifies
        itself later.
        """
        await self.nameplate.async_update()
        self._setup_done = True

    async def _async_ensure_setup(self) -> None:
        """Run setup if it has not succeeded yet."""
        if not self._setup_done:
            await self._async_setup()

    # -- polling -------------------------------------------------------------

    async def _async_poll(
        self, names: tuple[str, ...], report: UpdateReport
    ) -> UpdateReport:
        """Read each named sub-system on its own, recording what happened."""
        for name in names:
            component: SmaComponent = getattr(self, name)
            try:
                await component.async_update(notify=False)
            except ModbusConnectionError:
                # The link is down. Trying the rest only waits for timeouts.
                raise
            except ModbusTimeoutError as err:
                if not report.updated and not report.failed:
                    # Nothing has answered yet, so assume the device is absent
                    # rather than spending a timeout on every sub-system.
                    raise
                report.failed[name] = err
            except (IllegalDataAddressError, IllegalFunctionError) as err:
                # This installation does not serve the block — no battery, no
                # external meter. Expected, and not worth a warning.
                _LOGGER.debug("%s is not available on this device: %s", name, err)
                report.failed[name] = err
            except ModbusError as err:
                report.failed[name] = err
            else:
                report.updated.append(name)
        return report

    def _notify(self, report: UpdateReport) -> None:
        """Fire the listeners of everything this update refreshed.

        The curves report under synthetic names (``curve_1``) and notify
        themselves, so anything that is not an attribute of this object is
        already handled.
        """
        for name in report.updated:
            component = getattr(self, name, None)
            if component is not None:
                component.notify()

    async def async_update_readings(self) -> UpdateReport:
        """Refresh what the inverter is measuring."""
        await self._async_ensure_setup()
        report = await self._async_poll(self.READINGS, UpdateReport())
        self._notify(report)
        return report

    async def async_update_settings(self) -> UpdateReport:
        """Refresh how the inverter is configured."""
        await self._async_ensure_setup()
        report = await self._async_poll(self.SETTINGS, UpdateReport())
        for number, curve in enumerate(self.curves, start=1):
            name = f"curve_{number}"
            try:
                await curve.async_update(notify=False)
            except ModbusError as err:  # noqa: PERF203 - a curve may be absent
                report.failed[name] = err
            else:
                report.updated.append(name)
                curve.notify()
        self._notify(report)
        return report

    async def async_update(self) -> UpdateReport:
        """Refresh every readable sub-system."""
        await self._async_ensure_setup()
        report = await self._async_poll(self.READINGS, UpdateReport())
        await self._async_poll(self.SETTINGS, report)
        self._notify(report)
        return report

    async def async_read_raw(self) -> dict[str, dict[int, int | bool]]:
        """Every register this device reads, undecoded — for diagnostics.

        A snapshot from here replays straight into ``modbus_connection``'s mock
        backend, so a register dump attached to a bug report can back a
        regression test with no hardware.
        """
        await self._async_ensure_setup()
        raw: dict[str, dict[int, int | bool]] = {}
        for name in ("nameplate", *self.READINGS, *self.SETTINGS):
            component: SmaComponent = getattr(self, name)
            try:
                read = await component.async_read_raw(notify=False)
            except ModbusError as err:
                _LOGGER.debug("Skipping %s in raw read: %s", name, err)
                continue
            for space, values in read.items():
                raw.setdefault(space, {}).update(values)
        return raw

    # -- Grid Guard ----------------------------------------------------------

    async def async_login_grid_guard(self, code: int) -> None:
        """Unlock the Grid Guard-protected parameters.

        The session is bound to the IP address it was opened from, only one
        client may hold it, and a device restart drops it. Call
        :meth:`async_logout_grid_guard` when finished.
        """
        await async_login_grid_guard(self._unit, code)
        self._set_grid_guard(unlocked=True)

    async def async_logout_grid_guard(self) -> None:
        """End the Grid Guard session."""
        await async_logout_grid_guard(self._unit)
        self._set_grid_guard(unlocked=False)

    def _set_grid_guard(self, *, unlocked: bool) -> None:
        """Record the session state on every component that can be write-guarded."""
        for name in (*self.READINGS, *self.SETTINGS, "commands"):
            getattr(self, name).grid_guard_unlocked = unlocked
        for curve in self.curves:
            curve.grid_guard_unlocked = unlocked

    # -- identity ------------------------------------------------------------

    @property
    def serial_number(self) -> str | None:
        """The inverter's serial number, once setup has run."""
        return self.nameplate.serial_number

    @property
    def model(self) -> str:
        """The product name, e.g. ``"Sunny Boy 5.0"``."""
        return self.nameplate.model

    @property
    def manufacturer(self) -> str:
        """The manufacturer name."""
        return self.nameplate.manufacturer

    @property
    def firmware_version(self) -> str | None:
        """The package firmware version."""
        return self.nameplate.firmware_version
