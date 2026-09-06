"""Fixtures for the SMA Sunny Boy custom integration tests.

These run against the **assembled** component in ``custom_components/`` — the
integration modules and the vendored library together — so they check the thing
a user actually installs, including that the vendoring rewrote its imports
correctly.

``mock_modbus_connection`` / ``mock_modbus_unit`` come from the
``modbus_connection`` library's own pytest plugin, so a real inverter's register
image drives the real decoding path.
"""

import pathlib
from collections.abc import Generator
from contextlib import asynccontextmanager
from unittest.mock import patch

import pytest
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant
from modbus_connection.mock import MockModbusConnection, MockModbusUnit
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.sma_sunny_boy.sma_modbus.metadata import DataType
from custom_components.sma_sunny_boy.sma_modbus.subsystems import Battery

DOMAIN = "sma_sunny_boy"
CONF_UNIT_ID = "unit_id"

HOST = "1.2.3.4"
PORT = 502
UNIT_ID = 3
SERIAL = "12345"

# A register image of a healthy SB5.0-1AV-41 feeding in on a sunny afternoon.
# Values are the raw words the inverter puts on the wire.
HOLDING: dict[int, list[int]] = {
    30051: [0, 8001],  # device class: solar inverter
    30053: [0, 9404],  # device type: SB5.0-1AV-41
    30055: [0, 461],  # manufacturer: SMA
    30057: [0x0000, 0x3039],  # serial number 12345
    30059: [0x0104, 0x0F04],  # firmware 1.04.15.R
    30201: [0, 307],  # condition: Ok
    30217: [0, 51],  # grid relay: closed
    30219: [0, 884],  # derating: not active
    40029: [0, 295],  # operating status: MPP
    30775: [0, 3210],  # AC power 3210 W
    30783: [0, 23012],  # 230.12 V
    30795: [0, 13956],  # 13.956 A
    30803: [0, 5001],  # 50.01 Hz
    30769: [0, 5000],  # DC input A: 5.000 A
    30771: [0, 30000],  # 300.00 V
    30773: [0, 1650],  # 1650 W
    30957: [0, 4000],  # DC input B: 4.000 A
    30959: [0, 25000],  # 250.00 V
    30961: [0, 1600],  # 1600 W
    30513: [0, 0, 0x0001, 0x86A0],  # total yield 100000 Wh
    30517: [0, 0, 0, 5000],  # daily yield 5000 Wh
    30231: [0, 5000],  # rated power 5000 W
    30953: [0xFFFF, 0xFEB6],  # internal temperature -33.0 degC
    # Power-control readable mirror: 50.00% normalized active-power limit.
    41255: [5000],
}

# A PV-only inverter answers the whole battery block with the NaN sentinel for
# each register's own data type, not zero — zero is a valid reading (0% charge)
# and would make Battery.is_present see a battery that isn't there. Derived
# from the library's own field declarations so it can't drift from them.
_NAN_SENTINELS: dict[DataType, list[int]] = {
    DataType.S16: [0x8000],
    DataType.U16: [0xFFFF],
    DataType.S32: [0x8000, 0x0000],
    DataType.U32: [0xFFFF, 0xFFFF],
    DataType.U64: [0xFFFF] * 4,
}
NO_BATTERY: dict[int, list[int]] = {
    field.sma_metadata.address: _NAN_SENTINELS.get(
        field.sma_metadata.data_type, [0xFFFF] * field.count
    )
    for field in Battery.declared_fields.values()
}


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(
    enable_custom_integrations: None,
) -> None:
    """Load the component from custom_components/ in every test."""
    return


@pytest.fixture
def hass_config_dir() -> str:
    """Point Home Assistant's config dir at this repository.

    Overrides pytest_homeassistant_custom_component's default, which mounts
    its own bundled placeholder ``testing_config`` directory instead of this
    repository. ``homeassistant.loader.async_setup()`` calls
    ``_async_mount_config_dir()`` on every ``hass`` fixture instantiation,
    which inserts ``hass.config.config_dir`` at ``sys.path[0]`` and imports
    ``custom_components`` from there — caching the result in ``sys.modules``
    for every later test in the session, regardless of that test's own
    ``config_dir``. Without this override, the very first test to run mounts
    the plugin's empty placeholder package permanently, and every later
    lookup of this integration fails with ``IntegrationNotFound``.
    """
    return str(pathlib.Path(__file__).parent.parent)


@pytest.fixture
def mock_modbus_unit(
    mock_modbus_connection: MockModbusConnection,
) -> MockModbusUnit:
    """Return a seeded Sunny Boy on SMA's default unit."""
    unit = mock_modbus_connection.for_unit(UNIT_ID)
    # This test device has no battery. Seed its whole register block with the
    # NaN sentinel first, so it reads as absent; HOLDING then overlays the
    # values this device actually reports.
    for address, words in NO_BATTERY.items():
        unit.holding[address] = words
    for address, words in HOLDING.items():
        unit.holding[address] = words
    return unit


@pytest.fixture
def mock_modbus(mock_modbus_unit: MockModbusUnit) -> Generator[None]:
    """Hand out the seeded unit instead of opening a real connection."""

    @asynccontextmanager
    async def _temporary_unit(*args: object, **kwargs: object):
        yield mock_modbus_unit

    with (
        patch(
            "custom_components.sma_sunny_boy.async_get_unit",
            return_value=mock_modbus_unit,
        ),
        patch(
            "custom_components.sma_sunny_boy.config_flow.async_get_temporary_unit",
            _temporary_unit,
        ),
    ):
        yield


@pytest.fixture
def mock_config_entry() -> MockConfigEntry:
    """Return a config entry for the seeded inverter."""
    return MockConfigEntry(
        domain=DOMAIN,
        title="Sunny Boy 5.0",
        unique_id=SERIAL,
        data={CONF_HOST: HOST, CONF_PORT: PORT, CONF_UNIT_ID: UNIT_ID},
    )


@pytest.fixture
async def init_integration(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    mock_modbus: None,
) -> MockConfigEntry:
    """Set up the integration against the seeded inverter."""
    mock_config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()
    return mock_config_entry
