# CLAUDE.md — touchmap

## Overview

CLI utility that maps touchscreen input devices to the correct monitor on X11. Wraps `xinput map-to-output` with: stable device identification, a config file of persistent rules, an interactive no-GUI assignment flow (tap the prompted monitor), and hotplug re-application.

**Status: pre-implementation.** The plan and all design decisions live in TODO.md. Read it before writing any code.

## Architecture (planned)

- Single Python 3 script (`touchmap`), stdlib only — no third-party packages.
- Gets device/output state by shelling out to `xinput` and `xrandr` and parsing their output. No python-xlib.
- Config: `~/.config/touchmap.conf`, rules keyed by stable device identity (USB `vendor:product` + device name), never by xinput numeric ID.
- Hotplug: delegated to `inputplug` running `touchmap apply` (optional external package); no daemon code of our own.

## Run / test

No build step. Target platform: Linux Mint / Cinnamon on X11 (developed on Cinnamon 6.6.7, X11 only — must fail gracefully with a clear message on Wayland).

Manual testing requires real touch hardware; the dev machine has two touchscreens (see "Reference hardware" in TODO.md).

## Project-specific gotchas

- **xinput name lookup fails on duplicate names.** `xinput list --id-only '<name>'` errors out (even with a `pointer:` prefix) when two devices share a name — and real hardware does this: one USB touchscreen can register as two identical slave pointers. Always resolve IDs by parsing `xinput list` output, then operate on numeric IDs.
- **xinput numeric IDs are volatile.** They change across reboots and replugs. IDs are runtime-resolution only; never store them in config.
- **`map-to-output` state is volatile.** Lost on reboot and whenever the device is removed/re-added (USB replug, monitor power-cycle). This is the whole reason the tool exists — `apply` must be cheap and idempotent.
- A device may expose several event nodes / slave pointers (the WingCoolTouch exposes two); a rule must map **all** of them to the output.

## Related local files

The hand-written predecessor of this tool runs on the dev machine: `~/.local/bin/map-touchscreens.sh` + autostart entry `~/.config/autostart/map-touchscreens.desktop`. touchmap replaces both; remove them when touchmap is installed.
