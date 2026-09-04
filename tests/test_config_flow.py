"""Tests for the SMA Sunny Boy config flow."""

from contextlib import AbstractContextManager, asynccontextmanager
from unittest.mock import patch

from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import HomeAssistantError
from modbus_connection import ModbusTimeoutError
from modbus_connection.mock import MockModbusUnit
from pytest_homeassistant_custom_component.common import MockConfigEntry

from .conftest import CONF_UNIT_ID, DOMAIN, HOST, PORT, SERIAL, UNIT_ID

USER_INPUT = {CONF_HOST: HOST, CONF_PORT: PORT, CONF_UNIT_ID: UNIT_ID}


def _patch_temporary_unit(
    unit: MockModbusUnit | None = None, *, error: Exception | None = None
) -> AbstractContextManager[None]:
    """Patch the temporary unit the flow probes through."""

    @asynccontextmanager
    async def _context(*args: object, **kwargs: object):
        if error is not None:
            raise error
        yield unit

    return patch(
        "custom_components.sma_sunny_boy.config_flow.async_get_temporary_unit",
        _context,
    )


async def test_user_flow(hass: HomeAssistant, mock_modbus_unit: MockModbusUnit) -> None:
    """A valid inverter is identified and added."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"

    with (
        _patch_temporary_unit(mock_modbus_unit),
        patch("custom_components.sma_sunny_boy.async_setup_entry", return_value=True),
    ):
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], USER_INPUT
        )
        await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    # The title comes off the type label, not from the user.
    assert result["title"] == "Sunny Boy 5.0"
    assert result["result"].unique_id == SERIAL


async def test_cannot_connect_then_recovers(
    hass: HomeAssistant, mock_modbus_unit: MockModbusUnit
) -> None:
    """An unreachable inverter is reported, and the form can be retried."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )

    with _patch_temporary_unit(error=ModbusTimeoutError()):
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], USER_INPUT
        )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "cannot_connect"}

    with (
        _patch_temporary_unit(mock_modbus_unit),
        patch("custom_components.sma_sunny_boy.async_setup_entry", return_value=True),
    ):
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], USER_INPUT
        )

    assert result["type"] is FlowResultType.CREATE_ENTRY


async def test_connection_conflict(hass: HomeAssistant) -> None:
    """The modbus integration refuses a device held over other link settings."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )

    with _patch_temporary_unit(error=HomeAssistantError("in use")):
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], USER_INPUT
        )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "connection_conflict"}


async def test_no_serial_number(
    hass: HomeAssistant, mock_modbus_unit: MockModbusUnit
) -> None:
    """A device that answers but reports no serial cannot be identified."""
    mock_modbus_unit.holding[30057] = [0xFFFF, 0xFFFF]  # U32 NaN

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    with _patch_temporary_unit(mock_modbus_unit):
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], USER_INPUT
        )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "no_serial_number"}


async def test_already_configured(
    hass: HomeAssistant,
    mock_modbus_unit: MockModbusUnit,
    mock_config_entry: MockConfigEntry,
) -> None:
    """The same inverter cannot be added twice, even at a new address."""
    mock_config_entry.add_to_hass(hass)

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    with _patch_temporary_unit(mock_modbus_unit):
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], {**USER_INPUT, CONF_HOST: "5.6.7.8"}
        )

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"
