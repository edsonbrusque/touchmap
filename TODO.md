# TODO

## Plan: persistence & hotplug integration (Phase 2)

### Goal

Make saved rules survive login and USB/monitor hotplug without anyone running `touchmap apply` by hand, and retire the hand-written predecessor on the dev machine.

### Approach

Ship an autostart `.desktop` entry that runs `inputplug -c 'touchmap apply'` when `inputplug` is installed, falling back to a plain `touchmap apply` at login when it is not. No daemon of our own — `apply` is already the cheap, idempotent hot path that no-ops before spawning anything when no configured device is attached, so running it on every hierarchy event is fine. Add install/uninstall instructions, including removing the predecessor `~/.local/bin/map-touchscreens.sh` and its autostart entry.

### Out of scope

- Wayland (compositors own the mapping; detect and exit with a clear message).
- Touch *calibration* (corner accuracy) — that's xinput_calibrator's job.
- GUI of any kind.
- Rotation/transformation matrices beyond what `map-to-output` already handles.

---

## Reference — findings from the 2026-06-12 session

### Prior-art research (why this tool should exist)

- No existing open-source tool covers interactive assignment + persistence + hotplug. People hand-write the same script (gists, blog posts).
- `xinput map-to-output <id> <output>` is the underlying primitive; X11 only.
- [xinput_calibrator](https://github.com/tias/xinput_calibrator) / [xlibinput_calibrator](https://github.com/kreijack/xlibinput_calibrator): calibration accuracy only, adjacent problem, not mapping.
- [inputplug](https://github.com/andrewshadura/inputplug): daemon that runs a command on XInput hierarchy events (device added/removed). Packaged in Debian/Ubuntu. Solves the replug problem; use it instead of writing our own watcher.
- Cinnamon (6.6.7) has **no GUI** for touchscreen mapping — confirmed by enumerating `/usr/share/cinnamon/cinnamon-settings/modules/` (only `cs_mouse`, `cs_display`, no touchscreen module). KDE Plasma (Wayland) and GNOME (Wayland) handle this; X11 desktops don't.
- ArchWiki Touchscreen page confirms script + udev/autostart is the state of the art.

### xinput behaviour learned the hard way

- `xinput list --id-only '<name>'` **fails outright** when two devices share a name, even with the `pointer:` prefix the error message suggests. Must parse `xinput list` output to get IDs.
- One physical USB touchscreen can register as **two identical slave pointers** (separate USB interfaces) — both must be mapped.
- Mappings are lost on reboot **and** on USB replug of the touch device.

### Reference hardware (dev machine, Acer notebook + external touch monitor)

| Device | Identity | Connection | Maps to |
|---|---|---|---|
| Built-in touchscreen | `GTCH7503:00 2A94:A84A` | I2C HID | `eDP-1` (1920x1080) |
| External touch monitor | `WingCoolTouch WingCoolTouch`, USB `27c0:0858` (two slave pointers) | USB | `HDMI-1` (1920x1080) |

Useful inspection commands: `xinput list`, `xrandr --query | grep -w connected`, `grep -B5 -A5 -i touch /proc/bus/input/devices`, `echo $XDG_SESSION_TYPE`.

### Current workaround to be replaced

- `~/.local/bin/map-touchscreens.sh` — hardcoded name-to-output mapping, parses `xinput list` for IDs.
- `~/.config/autostart/map-touchscreens.desktop` — runs it at login (3 s delay). No hotplug handling.
