# CLAUDE.md — touchmap

## Overview

CLI utility that maps touchscreen input devices to the correct monitor on X11. Wraps `xinput map-to-output` with: stable device identification, a config file of persistent rules, an interactive no-GUI assignment flow (tap the prompted monitor), and hotplug re-application.

**Status: in development.** `list`, `map`, `apply`, and the interactive `assign` flow are implemented; autostart/hotplug integration is planned in TODO.md.

## Architecture

- Single Python 3 script (`touchmap`, executable, repo root), stdlib only — no third-party packages.
- Gets device/output state by shelling out to `xinput` and `xrandr` and parsing their output. No python-xlib.
- Layering inside the script, top to bottom: pure parsers (testable without hardware) -> thin shell-out readers -> name-join grouping -> config -> argument resolution -> `cmd_*` functions. The interactive `assign` flow reuses these layers rather than duplicating them; future hotplug work should too.
- Device identity: xinput names equal the kernel `N: Name=` strings in `/proc/bus/input/devices`, so the two layers are joined by exact name; a physical device's several slave pointers share one name and form one `DeviceGroup`. Touch capability = `INPUT_PROP_DIRECT` (bit 0x2) in the kernel `B: PROP=` bitmask on any record of the group.
- Config: `~/.config/touchmap.conf` (INI/configparser), one section per rule, identity in the section header (`[vvvv:pppp Device Name]`, identity-first because names can embed `VVVV:PPPP`), single key `output`. Never store xinput numeric IDs.
- Hotplug: delegated to `inputplug` running `touchmap apply` (optional external package); no daemon code of our own. `apply` is the hot path — it must stay cheap (it already exits before any subprocess spawn when no configured device is attached).
- Exit codes: 0 OK, 1 runtime failure, 2 usage, 3 bad environment (Wayland/no DISPLAY/missing tool), 4 bad device/output argument.

## Run / test

No build step. Unit tests (pure parser/grouping layer, fixtures captured from real hardware): `python3 -m unittest test_touchmap`.

Target platform: Linux Mint / Cinnamon on X11 (developed on Cinnamon 6.6.7, X11 only — fails gracefully with a clear message on Wayland).

Full manual testing requires real touch hardware; the dev machine has two touchscreens (see "Reference hardware" in TODO.md).

## Project-specific gotchas

- **xinput name lookup fails on duplicate names.** `xinput list --id-only '<name>'` errors out (even with a `pointer:` prefix) when two devices share a name — and real hardware does this: one USB touchscreen can register as two identical slave pointers. Always resolve IDs by parsing `xinput list` output, then operate on numeric IDs.
- **xinput numeric IDs are volatile.** They change across reboots and replugs. IDs are runtime-resolution only; never store them in config.
- **`map-to-output` state is volatile.** Lost on reboot and whenever the device is removed/re-added (USB replug, monitor power-cycle). This is the whole reason the tool exists — `apply` must be cheap and idempotent.
- A device may expose several event nodes / slave pointers (the WingCoolTouch exposes two); a rule must map **all** of them to the output.
- Floated devices (`xinput float`) are invisible to touchmap by design: they show as `[floating slave]` in `xinput list`, send no core events, and are skipped by the slave-pointer parser.
- **`xinput test` does not report device removal on this X server.** An `xinput test <id>` child keeps running silently when its device is unplugged — its pipe never reaches EOF. The listener-retire-on-EOF path in `assign` is therefore dormant on the dev machine (it is defensive for X servers that do close the pipe); never build device-removal detection on `xinput test` exiting. This is why hotplug is delegated to `inputplug`.

## Related local files

The hand-written predecessor of this tool runs on the dev machine: `~/.local/bin/map-touchscreens.sh` + autostart entry `~/.config/autostart/map-touchscreens.desktop`. touchmap replaces both; remove them when touchmap is installed.
