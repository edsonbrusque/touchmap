# TODO

## Plan: initial implementation

### Goal

A CLI tool that makes touchscreen-to-monitor mapping on X11 a one-time interactive setup instead of a hand-maintained script. Rules persist across reboots and USB replugs.

### Approach

Single Python 3 script, stdlib only, shelling out to `xinput`/`xrandr`. Subcommands:

- `touchmap list` — enumerate touch-capable devices and connected outputs; show current and configured mappings.
- `touchmap assign` — interactive flow: for each connected output, prompt "tap the screen on <output> now", listen for events on all touch devices (`xinput test-xi2` or per-device `xinput test`), and map whichever device fires to that output. Save rules.
- `touchmap apply` — resolve each saved rule to current xinput IDs and run `map-to-output`. Idempotent, silent on success, safe to run from autostart/hotplug hooks.
- `touchmap map <device> <output>` — manual mapping for scripted/headless use; also saves the rule.

Config at `~/.config/touchmap.conf`. Rule key: USB `vendor:product` (from `/proc/bus/input/devices` or sysfs) plus device name — never xinput numeric IDs (volatile). One rule must cover all slave pointers belonging to the physical device.

Hotplug/persistence: ship an autostart `.desktop` that runs `inputplug -c 'touchmap apply'` when inputplug is installed, falling back to a plain `touchmap apply` at login.

### Phase outline

1. **Core plumbing** — device/output enumeration, config read/write, `list`, `map`, `apply`.
2. **Interactive assign** — touch-event detection loop, `assign` subcommand.
3. **Persistence integration** — autostart entry, inputplug hook, install instructions; replace the hand-written script on the dev machine.

### Out of scope

- Wayland (compositors own the mapping; detect and exit with a clear message).
- Touch *calibration* (corner accuracy) — that's xinput_calibrator's job.
- GUI of any kind.
- Rotation/transformation matrices beyond what `map-to-output` already handles.

### Risks / open questions

- Exact parsing strategy for matching xinput devices to `/proc/bus/input/devices` entries (needed for stable vendor:product keys) — decide in phase 1.
- `assign` must ignore the laptop touchpad and mice while listening — filter to touch-capable devices (ABS axes / touch classes) before listening.
- Behaviour when a configured monitor is not connected: skip silently (the same panel may be plugged in later).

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
