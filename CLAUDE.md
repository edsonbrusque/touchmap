# CLAUDE.md — touchmap

## Overview

CLI utility that maps touchscreen input devices to the correct monitor on X11. Wraps `xinput map-to-output` with: stable device identification, a config file of persistent rules, an interactive no-GUI assignment flow (tap the prompted monitor), and hotplug re-application.

**Status: in development.** `list`, `map`, `apply`, the interactive `assign` flow, and login + hotplug integration (`install`/`uninstall`/`autostart`) are implemented. Remaining future work is in TODO.md (chiefly RANDR/display-only hotplug via `srandrd`).

## Architecture

- Single Python 3 script (`touchmap`, executable, repo root), stdlib only — no third-party packages.
- Gets device/output state by shelling out to `xinput` and `xrandr` and parsing their output. No python-xlib.
- Layering inside the script, top to bottom: pure parsers (testable without hardware) -> thin shell-out readers -> name-join grouping -> config -> argument resolution -> `cmd_*` functions. The interactive `assign` flow reuses these layers rather than duplicating them; future hotplug work should too.
- Device identity: xinput names equal the kernel `N: Name=` strings in `/proc/bus/input/devices`, so the two layers are joined by exact name; a physical device's several slave pointers share one name and form one `DeviceGroup`. Touch capability = `INPUT_PROP_DIRECT` (bit 0x2) in the kernel `B: PROP=` bitmask on any record of the group.
- Config: `~/.config/touchmap.conf` (INI/configparser), one section per rule, identity in the section header (`[vvvv:pppp Device Name]`, identity-first because names can embed `VVVV:PPPP`), single key `output`. Never store xinput numeric IDs.
- Login + hotplug: an XDG autostart entry runs `touchmap autostart`, which applies saved rules once (login mapping) then `exec`s `inputplug` (optional external package) to re-apply on every XInput hierarchy event. No daemon code of our own. inputplug's `-c` token is `execvp`'d with no shell splitting, so it is given touchmap's own path; inputplug appends the event args (`<event-type> <id> <type> <name>`), which `main()` detects (first arg starts with `XI`) *before* argparse and routes to `apply`. `apply` is the hot path — it stays cheap, exiting before any subprocess spawn when no configured device is attached.
- Install: `cmd_install` symlinks (or `--copy`s) the script to `~/.local/bin/touchmap` and writes the autostart `.desktop` (`desktop_entry_text`); `cmd_uninstall` reverses it (`--purge` also removes config + log). No root. Paths come from pure, injectable XDG resolvers (`xdg_config_home`/`xdg_state_dir`/`xdg_bin_dir`, with `installed_script_path`/`autostart_desktop_path`/`log_file_path` built on them).
- Logging: a rotating file at `~/.local/state/touchmap/touchmap.log` (stdlib `logging`, `setup_logging`). Attached lazily and only on the apply/autostart/hotplug paths, so interactive commands stay silent and a direct `apply` step with no matching device writes nothing (`delay=True` + called after the cheap guard). The hotplug path logs each inputplug event *before* that guard, so a running watcher always keeps a log (every hierarchy event, keyboards and mice included); each `apply` logs the output geometry it mapped against; device names pass through `strip_non_ascii`.
- Environment handling: `environment_problem()` is the pure predicate; `check_environment()` is the hard `die` (exit 3) used by interactive commands, while `autostart`/hotplug log the problem and exit 0 (no terminal at login). Subcommands declare whether they need X via `needs_env` on their subparser (`install`/`uninstall`/`autostart` set it `False`).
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
- **inputplug sees input-device events, not display changes.** A monitor power-cycle that reconfigures the display (RANDR) *without* re-enumerating the input device fires no XInput event, so inputplug does not re-apply and touch stays mapped to the stale geometry until the next input event or a manual `apply`. Closing this needs a RANDR watcher (`srandrd`); see TODO.md. Separately, if the display itself settles in a broken/scaled state, `map-to-output` computes a wrong matrix regardless — that is a layer below touchmap.
