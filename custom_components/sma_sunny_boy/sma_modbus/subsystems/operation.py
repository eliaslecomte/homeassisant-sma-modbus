"""Operating state: condition, current event, grid relay, derating.

These are the registers that say what the inverter is doing and whether it is
happy. The event registers report a code from SMA's open tag space rather than
a closed set, so they stay integers; :func:`sma_modbus.tags.describe_tag`
renders the ones this family documents.
"""

from __future__ import annotations

from ..data_model import SmaComponent, duration, tag_enum, timestamp, u32
from ..enums import (
    BackupStatus,
    Condition,
    DeratingReason,
    GridRelayStatus,
    OperatingStatus,
    PlantMainsConnection,
    RecommendedAction,
)
from ..metadata import AccessLevel
from ..tags import describe_tag


class Operation(SmaComponent):
    """What the inverter is currently doing."""

    system_time = timestamp(
        30193,
        channel="DtTm.Tm",
        name="System time",
    )
    """The inverter's own clock, in UTC."""

    waiting_time = duration(
        30199,
        unit="s",
        channel="Operation.RmgTms",
        name="Waiting time until feed-in",
        group="Status > Operation > Waiting time until feed-in",
        read_level=AccessLevel.USER,
    )

    condition = tag_enum(
        30201,
        Condition,
        channel="Operation.Health",
        name="Condition",
        group="Status > Operation > Condition",
        read_level=AccessLevel.USER,
    )
    """Overall device condition: ok, warning, fault or off."""

    nominal_power_ok = u32(
        30203,
        unit="W",
        channel="Operation.HealthStt.Ok",
        name="Nominal power in Ok Mode",
        group="Status > Operation > Device status > Ok",
        read_level=AccessLevel.USER,
    )

    nominal_power_warning = u32(
        30205,
        unit="W",
        channel="Operation.HealthStt.Wrn",
        name="Nominal power in Warning Mode",
        group="Status > Operation > Device status > Warning",
        read_level=AccessLevel.USER,
    )

    nominal_power_fault = u32(
        30207,
        unit="W",
        channel="Operation.HealthStt.Alm",
        name="Nominal power in Fault Mode",
        group="Status > Operation > Device status > Fault",
        read_level=AccessLevel.USER,
    )

    recommended_action = tag_enum(
        30211,
        RecommendedAction,
        channel="Operation.Evt.Prio",
        name="Recommended action",
        group="Status > Operation > Current event > Recommended action",
        read_level=AccessLevel.USER,
    )

    _event_message = u32(
        30213,
        channel="Operation.Evt.Msg",
        name="Message",
        group="Status > Operation > Current event > Message",
        read_level=AccessLevel.USER,
    )

    _event_correction = u32(
        30215,
        channel="Operation.Evt.Dsc",
        name="Fault correction measure",
        group="Status > Operation > Current event > Fault correction measure",
        read_level=AccessLevel.USER,
    )

    grid_relay = tag_enum(
        30217,
        GridRelayStatus,
        channel="Operation.GriSwStt",
        name="Grid relay/contactor",
        group="Status > Operation > Grid relay status",
        read_level=AccessLevel.USER,
    )

    derating_reason = tag_enum(
        30219,
        DeratingReason,
        channel="Operation.DrtStt",
        name="Reason for derating",
        group="Status > Operation > Reason for derating",
        read_level=AccessLevel.USER,
    )
    """Why the inverter is limiting its output, if it is."""

    backup_status = tag_enum(
        30235,
        BackupStatus,
        channel="Operation.BckStt",
        name="Backup mode status",
        group="Device > Operation > Backup mode status",
        read_level=AccessLevel.USER,
    )

    event_number = u32(
        30247,
        channel="Operation.Evt.EvtNo",
        name="Current event number for manufacturer",
        group="Status > Operation > Current event > Event number manufacturer",
        read_level=AccessLevel.USER,
    )
    """The manufacturer's event number, for quoting in a support case."""

    events_for_user = u32(
        30559,
        channel="Operation.EvtCntUsr",
        name="Number of events for user",
        group="Status > Operation > Events for user",
        read_level=AccessLevel.USER,
    )

    events_for_installer = u32(
        30561,
        channel="Operation.EvtCntIstl",
        name="Number of events for installer",
        group="Status > Operation > Events for installer",
        read_level=AccessLevel.INSTALLER,
    )

    events_for_service = u32(
        30563,
        channel="Operation.EvtCntSvc",
        name="Number of events for service",
        group="Status > Operation > Events for service",
        read_level=AccessLevel.SERVICE,
    )

    grid_connections = u32(
        30599,
        channel="Operation.GriSwCnt",
        name="Number of grid connections",
        group="AC Side > Operation > Energy meter of grid connection",
        read_level=AccessLevel.USER,
    )

    mains_connection = tag_enum(
        30881,
        PlantMainsConnection,
        channel="Operation.PvGriConn",
        name="Plant mains connection",
        group="AC Side > Operation > Mains connection",
        read_level=AccessLevel.USER,
    )

    inverter_condition = tag_enum(
        32385,
        Condition,
        channel="Operation.Inverter.Health",
        name="Inverter status",
        read_level=AccessLevel.USER,
    )

    operating_status = tag_enum(
        40029,
        OperatingStatus,
        channel="Operation.OpStt",
        name="General operating status",
        read_level=AccessLevel.USER,
    )
    """What the inverter reports it is doing — MPP, derating, waiting, stopped."""

    @property
    def event_message(self) -> str | None:
        """The current event's message, rendered from the tag table."""
        code = self._event_message
        return describe_tag(code) if code is not None else None

    @property
    def fault_correction(self) -> str | None:
        """The suggested correction for the current event."""
        code = self._event_correction
        return describe_tag(code) if code is not None else None

    @property
    def has_fault(self) -> bool | None:
        """Whether the device reports a fault condition."""
        condition = self.condition
        return None if condition is None else condition is Condition.FAULT

    @property
    def is_derating(self) -> bool | None:
        """Whether the inverter is currently limiting its output."""
        reason = self.derating_reason
        return None if reason is None else reason is not DeratingReason.NOT_ACTIVE
