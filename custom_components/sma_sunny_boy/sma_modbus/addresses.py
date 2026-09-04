"""Address conventions of the SMA Modbus profile.

Modbus register addresses are written two different ways in the wild:

-   **Protocol addresses** start at 0. This is what goes on the wire, and what
    Modbus libraries expect.
-   **Register references** such as ``40001`` are the human-readable numbers
    printed in many device manuals. They are offset by one from the protocol
    address (reference 40001 is protocol address 0) and are never transmitted.

The SMA Modbus profile does **not** use references. The numbers in the
manufacturer's parameter list — ``30775`` for AC power, ``40009`` for the
operating mode — are protocol addresses and go on the wire unchanged. SMA's own
documentation confirms this where it describes reading the unit ID: "requested
via the Modbus command Read Holding Registers on the register address 42109".

So there is no arithmetic to do, and this module deliberately provides no
"convert the reference" helper: adding one would silently read the neighbouring
register. What it does provide is validation, so a typo in a component
declaration fails loudly at import rather than reading whatever sits at the
mistyped address.

Some Modbus client tools present a 1-based view and expect ``30776`` for AC
power. That is a property of the tool, not of the device.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

# The profile's registers all live in these decades. The lower ones hold
# measured values, the upper ones parameters; see `configurations.address_ranges`
# for the blocks the device actually answers.
ADDRESS_MIN = 30000
ADDRESS_MAX = 49999

# A Modbus register is 16 bits; wider SMA data types span consecutive registers.
REGISTERS_PER_WORD = 1

# The Modbus per-request ceiling for FC03/FC04, and SMA's documented limit.
MAX_READ_REGISTERS = 125

# The widest write SMA accepts in one FC16 request.
MAX_WRITE_REGISTERS = 123


def register_address(address: int) -> int:
    """Return *address* after checking it is a plausible SMA register.

    The SMA profile uses protocol addresses directly, so this is the identity
    function with a guard. Declaring a field through it documents that the
    number came from the manufacturer's list and keeps a mistyped address from
    reaching the device.
    """
    if not ADDRESS_MIN <= address <= ADDRESS_MAX:
        raise ValueError(
            f"Expected an SMA Modbus register address in "
            f"{ADDRESS_MIN}..{ADDRESS_MAX}, got {address}"
        )
    return address


def address_range(start: int, end: int) -> tuple[int, int]:
    """Create one inclusive readable address range from SMA addresses."""
    if end < start:
        raise ValueError(f"Invalid SMA register range: {start}..{end}")
    return register_address(start), register_address(end)


def is_span_readable(
    address: int, count: int, ranges: Iterable[tuple[int, int]]
) -> bool:
    """Return whether every register of a span falls inside one readable range.

    A span that straddles two ranges is *not* readable: the device serves the
    two blocks but refuses a request that bridges the hole between them.
    """
    last = address + count - 1
    return any(low <= address and last <= high for low, high in ranges)
