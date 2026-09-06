"""End-to-end tests for the assembled custom integration."""

from datetime import timedelta

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.components.number import DOMAIN as NUMBER_DOMAIN
from homeassistant.components.number import SERVICE_SET_VALUE
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import ATTR_ENTITY_ID, STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from modbus_connection import IllegalDataAddressError, ModbusTimeoutError
from modbus_connection.mock import MockModbusUnit
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)

from .conftest import DOMAIN, SERIAL

ACTIVE_POWER_LIMIT = "number.sunny_boy_5_0_active_power_limit"


async def test_setup_and_unload(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    """The entry loads and unloads cleanly."""
    assert init_integration.state is ConfigEntryState.LOADED

    assert await hass.config_entries.async_unload(init_integration.entry_id)
    await hass.async_block_till_done()

    assert init_integration.state is ConfigEntryState.NOT_LOADED


async def test_device_registry_entry(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    device_registry: dr.DeviceRegistry,
) -> None:
    """The device is registered with the identity read off the type label."""
    device = device_registry.async_get_device_by_identifier(
        (DOMAIN, SERIAL), init_integration.entry_id
    )

    assert device is not None
    assert device.manufacturer == "SMA Solar Technology AG"
    assert device.model == "Sunny Boy 5.0"
    assert device.model_id == "SB5.0-1AV-41"
    assert device.serial_number == SERIAL
    assert device.sw_version == "1.04.15.R"


@pytest.mark.parametrize(
    ("entity_id", "expected"),
    [
        ("sensor.sunny_boy_5_0_ac_power", "3210"),
        ("sensor.sunny_boy_5_0_grid_voltage", "230.12"),
        ("sensor.sunny_boy_5_0_grid_current", "13.956"),
        ("sensor.sunny_boy_5_0_dc_power", "3250"),
        ("sensor.sunny_boy_5_0_dc_voltage_a", "300.0"),
        ("sensor.sunny_boy_5_0_dc_voltage_b", "250.0"),
        ("sensor.sunny_boy_5_0_dc_power_a", "1650"),
        ("sensor.sunny_boy_5_0_dc_power_b", "1600"),
        ("sensor.sunny_boy_5_0_condition", "ok"),
        ("sensor.sunny_boy_5_0_operating_status", "mpp"),
        ("sensor.sunny_boy_5_0_grid_relay", "closed"),
        ("sensor.sunny_boy_5_0_internal_temperature", "-33.0"),
        # Stored in Wh, displayed in kWh.
        ("sensor.sunny_boy_5_0_total_yield", "100.0"),
        ("sensor.sunny_boy_5_0_daily_yield", "5.0"),
    ],
)
async def test_sensor_values(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    entity_id: str,
    expected: str,
) -> None:
    """Each sensor reports the value decoded from the register image."""
    state = hass.states.get(entity_id)

    assert state is not None, f"{entity_id} was not created"
    assert state.state == expected


async def test_binary_sensors(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    """The derived boolean states follow the inverter's condition."""
    assert hass.states.get("binary_sensor.sunny_boy_5_0_fault").state == "off"
    assert hass.states.get("binary_sensor.sunny_boy_5_0_derating").state == "off"
    assert hass.states.get("binary_sensor.sunny_boy_5_0_feeding_in").state == "on"


async def test_active_power_limit_writes_the_cyclic_command(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    mock_modbus_unit: MockModbusUnit,
    entity_registry: er.EntityRegistry,
) -> None:
    """The opt-in control writes SMA's safe curtailment command."""
    assert hass.states.get(ACTIVE_POWER_LIMIT) is None

    entity_registry.async_update_entity(ACTIVE_POWER_LIMIT, disabled_by=None)
    await hass.async_block_till_done()
    # Home Assistant only reloads the entry after enabling a disabled entity on
    # a debounce timer (to batch several such changes); force it here rather
    # than waiting on that timer in the test.
    await hass.config_entries.async_reload(init_integration.entry_id)
    await hass.async_block_till_done()

    assert hass.states.get(ACTIVE_POWER_LIMIT).state == "50.0"

    await hass.services.async_call(
        NUMBER_DOMAIN,
        SERVICE_SET_VALUE,
        {ATTR_ENTITY_ID: ACTIVE_POWER_LIMIT, "value": 70},
        blocking=True,
    )

    assert await mock_modbus_unit.read_holding_registers(40016, 1) == [70]


async def test_battery_sensors_absent_without_a_battery(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    """A PV-only inverter gets no battery entities."""
    assert hass.states.get("sensor.sunny_boy_5_0_battery_capacity") is None


async def test_setup_retries_when_the_inverter_is_asleep(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    mock_modbus: None,
    mock_modbus_unit: MockModbusUnit,
) -> None:
    """An unreachable inverter leaves the entry retrying, not failed."""
    mock_modbus_unit.fail_requests(ModbusTimeoutError())
    mock_config_entry.add_to_hass(hass)

    assert not await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()

    assert mock_config_entry.state is ConfigEntryState.SETUP_RETRY


async def test_a_failing_subsystem_only_affects_its_own_entities(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    mock_modbus_unit: MockModbusUnit,
    freezer: FrozenDateTimeFactory,
) -> None:
    """An inverter refusing one block keeps the rest of the entities live."""
    mock_modbus_unit.fail_read(30769, IllegalDataAddressError())

    freezer.tick(timedelta(minutes=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()

    assert hass.states.get("sensor.sunny_boy_5_0_dc_power").state == STATE_UNAVAILABLE
    assert hass.states.get("sensor.sunny_boy_5_0_ac_power").state == "3210"


async def test_energy_totals_survive_the_inverter_sleeping(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    mock_modbus_unit: MockModbusUnit,
    freezer: FrozenDateTimeFactory,
) -> None:
    """A total holds its last value rather than going unavailable at night.

    An unavailable TOTAL_INCREASING sensor puts a gap in long-term statistics
    and the energy dashboard, which is why these stay available.
    """
    mock_modbus_unit.fail_read(30513, IllegalDataAddressError())

    freezer.tick(timedelta(minutes=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()

    state = hass.states.get("sensor.sunny_boy_5_0_total_yield")
    assert state.state == "100.0"


async def test_diagnostics_include_the_register_map(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    """Diagnostics carry the raw registers, with identifying values removed."""
    from custom_components.sma_sunny_boy.diagnostics import (
        async_get_config_entry_diagnostics,
    )

    diagnostics = await async_get_config_entry_diagnostics(hass, init_integration)

    assert diagnostics["device"]["model"] == "Sunny Boy 5.0"
    assert diagnostics["registers"]["holding"][30776] == 3210
    # The serial number registers are dropped.
    assert 30057 not in diagnostics["registers"]["holding"]
    assert 30058 not in diagnostics["registers"]["holding"]
    # As is the host address.
    assert diagnostics["entry"]["host"] != "1.2.3.4"
