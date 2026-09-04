"""Static tables describing the device family.

Nothing here talks to a device: these are the parts of the manufacturer's
documentation that never change at runtime — which addresses the inverter
answers, and which models the parameter list covers.
"""

from .address_ranges import REGISTER_RANGES, WRITE_ONLY_SPANS
from .models import (
    AC_PHASES,
    DEFAULT_PORT,
    DEFAULT_UNIT_ID,
    MODEL_NAMES,
    MODEL_TYPES,
    MPPT_INPUTS,
    model_name,
    model_type,
)

__all__ = [
    "AC_PHASES",
    "DEFAULT_PORT",
    "DEFAULT_UNIT_ID",
    "MODEL_NAMES",
    "MODEL_TYPES",
    "MPPT_INPUTS",
    "REGISTER_RANGES",
    "WRITE_ONLY_SPANS",
    "model_name",
    "model_type",
]
