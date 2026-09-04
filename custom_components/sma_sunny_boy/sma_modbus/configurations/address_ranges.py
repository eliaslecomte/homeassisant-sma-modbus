"""Which addresses the inverter actually answers.

SMA's rule for a block read, from the Technical Information: if the block
covers **at least one** register defined in the profile, the device answers and
fills the undefined registers with NaN. If it covers **none**, the request is
invalid and the device raises a Modbus exception.

So a read plan must never produce a block that falls entirely in a hole. The
ranges below are derived from the manufacturer's parameter list by clustering
every readable datapoint's span, merging clusters separated by 16 registers or
fewer, and then cutting out the write-only registers — reading one of those
raises an exception in its own right.

Inside a range the planner merges freely up to ``max_span``; it never bridges
two ranges however small the gap between them. ``script/check_ranges.py``
regenerates this table, and ``tests/test_address_ranges.py`` fails if it drifts
from the reference list.
"""

from __future__ import annotations

from typing import Final

#: Inclusive ``(low, high)`` spans the device serves in the holding-register
#: space. Every component in this library shares them, so a ``ComponentGroup``
#: can pool reads across sub-systems.
REGISTER_RANGES: Final[tuple[tuple[int, int], ...]] = (
    (30001, 30006),
    (30051, 30060),
    (30193, 30248),
    (30513, 30600),
    (30769, 30882),
    (30925, 30982),
    (31017, 31062),
    (31085, 31086),
    (31159, 31160),
    (31221, 31222),
    (31247, 31278),
    (31389, 31412),
    (31433, 31456),
    (31499, 31500),
    (31793, 31796),
    (32201, 32208),
    (32239, 32258),
    (32341, 32342),
    (32385, 32386),
    (32405, 32406),
    (34113, 34114),
    (34609, 34636),
    (34659, 34670),
    (35377, 35388),
    (40003, 40014),
    (40027, 40030),
    (40063, 40110),
    (40133, 40136),
    (40157, 40520),
    (40575, 40578),
    (40631, 40648),
    (40789, 40790),
    (40855, 40998),
    (41001, 41016),
    (41111, 41134),
    (41155, 41230),
    (41253, 41258),
    (41299, 41300),
    (41363, 41366),
    (41435, 41462),
    (42109, 42112),
    (43090, 43091),
    (44001, 44024),
    (44097, 44100),
    (44373, 44380),
    (44493, 44494),
)


#: The registers SMA marks write-only. Reading any of them raises a Modbus
#: exception, so they are cut out of :data:`REGISTER_RANGES` and are never part
#: of a read plan.
WRITE_ONLY_SPANS: Final[tuple[tuple[int, int], ...]] = (
    (40015, 40015),
    (40016, 40016),
    (40018, 40019),
    (40022, 40022),
    (40023, 40023),
    (40024, 40024),
    (40025, 40026),
    (40149, 40150),
    (40151, 40152),
    (40999, 41000),
    (44425, 44426),
    (44427, 44428),
)
