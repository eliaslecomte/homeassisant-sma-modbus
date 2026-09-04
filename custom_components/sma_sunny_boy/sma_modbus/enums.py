"""The coded values (TAGLIST) of the SMA Modbus profile.

SMA encodes every discrete value as a **tag** — a number from one global
namespace, shared across all their products. Tag 303 means "Off" wherever it
appears, whether it is a relay state or a control mode. The parameter list
prints the tags a given register may take directly beneath it.

Each register that takes a small, closed set of tags is modelled here as an
``IntEnum``. The member names follow SMA's own short keys (the parenthesised
name in the parameter list), upper-cased: tag 307 is ``Condition.OK``, from
"307: Ok (Ok)".

Registers whose tag set is open-ended — event numbers, messages, and fault
correction measures, which run to thousands of codes — are **not** enumerated.
They are read as plain integers, and :mod:`sma_modbus.tags` resolves the ones
this device family documents.

A code the device reports that is not a member decodes to ``None`` rather than
raising, so a firmware that adds a tag does not break a poll.
"""

from __future__ import annotations

from enum import IntEnum

# The value SMA sends for a status register whose value is unknown. It is a
# sentinel, not a state, so it is never an enum member: fields pass it as
# `nan=` and it decodes to None.
STATUS_NOT_AVAILABLE = 0x00FFFFFD  # 16777213


class OnOff(IntEnum):
    """A feature that is switched on or off."""

    OFF = 303
    ON = 308


class YesNo(IntEnum):
    """A yes/no setting."""

    YES = 1129
    NO = 1130


class Condition(IntEnum):
    """The overall condition of the device or one of its parts.

    Reported by ``Operation.Health`` (30201) and ``Operation.Inverter.Health``
    (32385).
    """

    FAULT = 35
    OFF = 303
    OK = 307
    WARNING = 455


class RecommendedAction(IntEnum):
    """What SMA recommends doing about the current event (30211)."""

    CONTACT_MANUFACTURER = 336
    CONTACT_INSTALLER = 337
    INVALID = 338
    NONE = 887


class GridRelayStatus(IntEnum):
    """State of the grid relay / contactor (30217)."""

    CLOSED = 51
    OPEN = 311


class DeratingReason(IntEnum):
    """Why the inverter is currently limiting its output (30219)."""

    OVERTEMPERATURE = 557
    NOT_ACTIVE = 884
    FREQUENCY_DEVIATION = 1705
    VOLTAGE_DEVIATION = 3520


class BackupStatus(IntEnum):
    """Backup (off-grid) mode status (30235)."""

    GRID_MODE = 1440
    SEPARATE_NETWORK_MODE = 1441


class PlantMainsConnection(IntEnum):
    """What the plant is connected to (30881)."""

    SEPARATED = 1779
    PUBLIC_GRID = 1780
    ISLAND_GRID = 1781


class OperatingMode(IntEnum):
    """The general operating mode the device is set to (40009)."""

    MPP = 295
    STOP = 381
    CONSTANT_VOLTAGE = 443
    STAND_ALONE = 1855


class OperatingStatus(IntEnum):
    """The general operating status the device reports (40029)."""

    MPP = 295
    STOP = 381
    CONSTANT_VOLTAGE = 443
    FAULT = 1392
    WAITING_FOR_PV_VOLTAGE = 1393
    START = 1467
    SHUT_DOWN = 1469
    WAITING_FOR_UTILITY = 1480
    STAND_ALONE = 1855
    DERATING = 2119


class FastStop(IntEnum):
    """Fast shut-down command (40018, 41253)."""

    STOP = 381
    START = 1467
    FULL_STOP = 1749


class DeviceRestart(IntEnum):
    """The single code that triggers a device restart (40077)."""

    EXECUTE = 1146


class ResetOperatingData(IntEnum):
    """Which operating counter to reset (44021).

    Every one of these is destructive and irreversible on the device.
    """

    GRID_CONNECTION_COUNTER = 237
    EVENTS = 353
    ENERGY_LOGGER = 355
    OPERATION_INHIBITION = 356
    OPERATING_TIME = 409
    FEED_IN_TIME = 411
    TOTAL_YIELD = 418
    ALL = 568
    NETWORK_PARAMETERS = 720


class Excitation(IntEnum):
    """Excitation type of the displacement power factor cos φ."""

    OVEREXCITED = 1041
    UNDEREXCITED = 1042


class ReactivePowerMode(IntEnum):
    """Operating mode of the static voltage stability (30825, 40200)."""

    OFF = 303
    Q_V_CURVE = 1069
    Q_MANUAL_PERCENT = 1070
    Q_EXTERNAL = 1072
    PF_MANUAL = 1074
    PF_EXTERNAL = 1075
    PF_P_CURVE = 1076
    REACTIVE_POWER_CURVE = 2269
    PF_OR_Q_VIA_PLANT_CONTROL = 2270


class ActivePowerMode(IntEnum):
    """Operating mode of the active power setting (30835, 40210)."""

    OFF = 303
    MANUAL_W = 1077
    MANUAL_PERCENT = 1078
    EXTERNAL_SETPOINT = 1079


class OverfrequencyMode(IntEnum):
    """Active power reduction on overfrequency, P(f) (40216)."""

    OFF = 303
    FREQUENCY_DEPENDENT = 1132
    LINEAR_GRADIENT = 3175


class DynamicGridSupportMode(IntEnum):
    """Dynamic grid support operating mode (40250)."""

    FULL = 1264
    LIMITED = 1265


class FallbackBehaviour(IntEnum):
    """What to do when an external setpoint stops arriving."""

    MAINTAIN_VALUES = 2506
    APPLY_FALLBACK = 2507


class ControlActivation(IntEnum):
    """Whether power control via communication is active (40151, 44427)."""

    ACTIVE = 802
    INACTIVE = 803


class ControlMeasurementSource(IntEnum):
    """Where the reference measurement for power control comes from (41187)."""

    ENERGY_METER = 3053
    INVERTER = 3547


class MultifunctionRelayMode(IntEnum):
    """What the multifunction relay switches on (40575, 40577)."""

    GRID_RELAY_STATUS = 258
    FAULT_INDICATION = 1341
    FAN_CONTROL = 1342
    SELF_CONSUMPTION = 1343
    CONTROL_VIA_COMMUNICATION = 1349
    BATTERY_BANK = 1359


class CurveXReference(IntEnum):
    """The quantity a characteristic curve's X axis is stated in (40957+)."""

    VOLTAGE_V = 1975
    VOLTAGE_PERCENT = 1976
    ACTIVE_POWER_PERCENT = 3158
    FREQUENCY_HZ = 3420
    FREQUENCY_DIFFERENCE_HZ = 3421


class CurveYReference(IntEnum):
    """The quantity a characteristic curve's Y axis is stated in (40977+)."""

    VAR_PERCENT_OF_PMAX = 1977
    W_PERCENT_OF_PMAX = 1978
    W_PERCENT_OF_FROZEN_P = 1979
    COS_PHI_EEI = 2272


class PhaseAssignment(IntEnum):
    """Which grid phase a single-phase device is wired to (40183)."""

    L1 = 325
    L2 = 327
    L3 = 329


class ConnectionSpeed(IntEnum):
    """Negotiated Ethernet speed of a Speedwire socket (30925, 30931)."""

    NONE = 302
    SPEED_10 = 1720
    SPEED_100 = 1721


class DuplexMode(IntEnum):
    """Negotiated Ethernet duplex mode of a Speedwire socket (30927, 30933)."""

    NONE = 302
    HALF = 1726
    FULL = 1727


class SpeedwireStatus(IntEnum):
    """Speedwire connection status of a socket (30929, 30935)."""

    FAULT = 35
    OK = 307
    WARNING = 455
    NO_CONNECTION = 1725


class BmsOperatingStatus(IntEnum):
    """Operating status of the battery management system (34659)."""

    DEVICE_FAULT = 71
    OFF = 303
    OPERATION = 388
    STANDBY = 1295
    BATTERY_STANDBY = 2291


class DeviceClass(IntEnum):
    """The device class this family reports (30051)."""

    SOLAR_INVERTER = 8001


class Vendor(IntEnum):
    """The manufacturer this family reports (30055)."""

    SMA = 461


class DeviceModel(IntEnum):
    """The Sunny Boy models covered by this parameter list (30053)."""

    SB3_0_1AV_41 = 9401
    SB3_6_1AV_41 = 9402
    SB4_0_1AV_41 = 9403
    SB5_0_1AV_41 = 9404
    SB6_0_1AV_41 = 9405


class Language(IntEnum):
    """Language of the device's own user interface (40013)."""

    DE = 777
    EN = 778
    IT = 779
    ES = 780
    FR = 781
    EL = 782
    KO = 783
    CS = 784
    PT = 785
    NL = 786
    SL = 796
    BG = 797
    PL = 798
    JA = 799


class CountryStandard(IntEnum):
    """The grid country data set the device is configured for (40109, 41121).

    Member names keep SMA's own identifiers, so ``VDE_AR_N4105`` is
    "[DE] VDE-AR-N4105". :data:`sma_modbus.tags.TAGS` holds the display text.
    """

    SPECIAL_SETTING = 27
    OFF_GRID_60 = 306
    OFF_GRID_50 = 313
    PPC = 333
    VDE0126_1_1 = 438
    PPDS = 1199
    VDE_AR_N4105 = 7510
    VDE_AR_N4105_MP = 7513
    VDE_AR_N4105_HP = 7514
    CEI_0_21_INT = 7517
    CEI_0_21_EXT = 7518
    C10_11_2012 = 7523
    VFR2014 = 7527
    EN50438_2013 = 7532
    NEN_EN50438_2013 = 7533
    SMA_DEFAULT = 7536
    SI4777_HS131_13 = 7538
    RD1699_413 = 7539
    AS4777_2_2015 = 7549
    NRS_097_2_1 = 7550
    NT_LEY20571 = 7551
    MEA2016 = 7556
    PEA2016 = 7557
    ABNT_NBR_16149_2013 = 7565
    IE_EN50438_2013 = 7566
    DEWA_2016_INTERN = 7567
    DEWA_2016_EXTERN = 7568
    TOR_D4_2016 = 7569
    G83_2_1_2018 = 7573
    G59_3_4_2018 = 7574
