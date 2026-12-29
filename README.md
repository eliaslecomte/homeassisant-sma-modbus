# SMA Sunny Boy (Modbus) — Home Assistant custom integration

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz)
[![Lint](https://github.com/sma-modbus/sma-sunny-boy-hacs/actions/workflows/lint.yml/badge.svg)](https://github.com/sma-modbus/sma-sunny-boy-hacs/actions/workflows/lint.yml)
[![Validate](https://github.com/sma-modbus/sma-sunny-boy-hacs/actions/workflows/validate.yml/badge.svg)](https://github.com/sma-modbus/sma-sunny-boy-hacs/actions/workflows/validate.yml)

Reads an **SMA Sunny Boy** photovoltaic inverter over Modbus TCP, on your local
network. Nothing leaves the house and no SMA account is involved.

This is the community test build of an integration intended for Home Assistant
Core. It bundles a copy of the [`sma-modbus`](https://github.com/sma-modbus/sma-modbus)
library so it can be installed before that library is published to PyPI.

## Supported inverters

Modelled from SMA's parameter list for the `SBxx-1AV-41` family, revision V16
(valid from firmware 4.01.15.R):

`SB3.0-1AV-41` · `SB3.6-1AV-41` · `SB4.0-1AV-41` · `SB5.0-1AV-41` · `SB6.0-1AV-41`

Other SMA inverters share much of the SMA Modbus profile and may partly work,
but they are not covered by this parameter list and are untested. If you try one,
a diagnostics download attached to an issue is genuinely useful.

## Requirements

- **Home Assistant 2026.9.0 or newer.** The integration borrows its connection
  from the built-in `modbus` integration, and the API it uses for that
  (`async_get_unit`) first shipped in 2026.9.0.
- **Modbus enabled on the inverter.** It is off by default. In the inverter's
  web interface, go to *Device parameters → External Communication → Modbus →
  TCP Server* and switch it on. Note the port (502 by default) and the unit ID
  (3 by default).

## Installation

### HACS (custom repository)

1. HACS → three-dot menu → **Custom repositories**.
2. Add `https://github.com/sma-modbus/sma-sunny-boy-hacs` with category
   **Integration**.
3. Find "SMA Sunny Boy (Modbus)" in HACS and download it.
4. Restart Home Assistant.
5. **Settings → Devices & Services → Add Integration → SMA Sunny Boy**.

### Manual

Copy `custom_components/sma_sunny_boy` into your Home Assistant `config/custom_components`
directory and restart.

## What you get

**Energy** — total yield and daily yield, both suitable for the energy
dashboard. They keep their value overnight rather than going unavailable, so
long-term statistics stay unbroken.

**Live power** — AC power, grid voltage, current and frequency, DC power, and
per-MPP-tracker voltage, current and power for both inputs.

**Diagnostics** — internal temperature, insulation resistance, rated power,
reactive and apparent power, power factor, and the inverter's condition,
operating status, grid relay state and derating reason. Several are disabled by
default; enable the ones you want from the device page.

**Battery** — capacity and temperature, added only if the inverter reports a
battery.

Values the inverter does not implement read as *unknown* rather than zero. On
these single-phase models that includes every L2 and L3 register, which the
Modbus profile defines but the hardware does not have.

## Diagnostics

The device page's **Download diagnostics** gives the raw register map — every
register read, with the value the inverter returned. That is the single most
useful thing to attach to a bug report: it distinguishes a decoding bug from a
device that is genuinely reporting something odd, and it replays directly into
the library's test suite. The serial number and network addresses are removed
before the file is written.

## Curtailment control

The **Active power limit** number entity is disabled by default. Enable it from
the device's entity list only when the inverter has already been configured to
accept external active-power control.

It accepts whole values from 0 to 100%, and writes SMA's cyclic-safe
grid-management command. Use its standard `number.set_value` action in an
automation rather than a raw Modbus register write.

SMA states that most writable Modbus parameters are persistent settings held
in flash, and cyclic writes to them can destroy that flash. This integration
does not expose those settings or Grid Guard-protected parameters. It exposes
only this control command, which SMA explicitly permits to be written
cyclically. The inverter's separately configured communication timeout and
fallback behaviour still apply if Home Assistant stops sending commands.

## Relationship to the built-in `sma` integration

Home Assistant's built-in **SMA Solar** integration talks Speedwire/webconnect
to the inverter's web interface. This one talks Modbus. They read overlapping
data by different means, and they can be used together.

## Development

```bash
scripts/setup     # install dependencies
scripts/develop   # run Home Assistant with this integration loaded
scripts/lint      # format and lint
scripts/vendor    # rebuild the bundled library from its source
```

The contents of `custom_components/sma_sunny_boy/` are **generated**. The library
comes from [`sma-modbus`](https://github.com/sma-modbus/sma-modbus) and the
integration modules from the Home Assistant Core tree; `scripts/vendor.py` copies
both in and rewrites the library import. Fix things in their source repository
and re-run the script; `scripts/vendor --check` reports whether the copy has drifted.

Only `manifest.json` and `strings.json` are maintained here, because they differ
from the Core versions on purpose.

## Licence

Apache-2.0. Independent project — not affiliated with, endorsed by, or
supported by SMA Solar Technology AG.
