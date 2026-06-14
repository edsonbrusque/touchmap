# TODO

## Future work

### Display-only / RANDR hotplug (srandrd companion)

`inputplug` only fires on XInput hierarchy events (device add/remove/enable/disable). A monitor power-cycle that reconfigures the display *without* re-enumerating the input device fires no XInput event, so the mapping is not re-applied until the next input event or a manual `touchmap apply`. And even when inputplug does fire, it can run mid-reconfiguration and map against a transient geometry, with nothing re-triggering once the desktop settles. (Both observed live on 2026-06-13.)

Plan: have `autostart` also launch [`srandrd`](https://github.com/jceb/srandrd) → `touchmap apply` on xrandr output-change events, mirroring the inputplug delegation. Caveat: srandrd can only re-*trigger* apply; it cannot fix a display that settles in a broken state (see below). A short settle-delay or a retry before the final apply may help the transient-geometry case.

### Investigate: a monitor power-cycle can corrupt the display state

On the dev machine, powering the external monitor off/on sometimes brings the desktop back in a corrupt RANDR state: a stray `Transform: 0.8` on the outputs and a collapsed framebuffer (`Screen 0: current 1280x720` while the outputs still claim ~3072 wide). In that state `xinput map-to-output` computes garbage matrices regardless of input, so touch is wrong even after a correct `apply`. Reconnecting the HDMI cable recovered the display, after which `apply` was correct. This is a Cinnamon / monitor / EDID power-on issue a layer below touchmap — touchmap cannot fix a display that settles wrong. Investigate reproducibility, whether it is monitor-specific, and whether a fixed display profile or a `--transform none` reset avoids it.

### Smaller items

- systemd `--user` unit with `Restart=on-failure` as an alternative to the autostart `.desktop`, to re-supervise `inputplug` if X restarts mid-session without a re-login.
- Optional event-type filtering to reduce hotplug log volume (`inputplug` fires for all input devices, keyboards and mice included).

## Non-goals

- Wayland (compositors own the mapping; touchmap detects it and exits with a clear message).
- Touch *calibration* (corner accuracy) — that's xinput_calibrator's job.
- GUI of any kind.
- Rotation / transformation matrices beyond what `map-to-output` already handles.

## Reference hardware (dev machine, Acer notebook + external touch monitor)

| Device | Identity | Connection | Maps to |
|---|---|---|---|
| Built-in touchscreen | `GTCH7503:00 2A94:A84A` | I2C HID | `eDP-1` (1920x1080) |
| External touch monitor | `WingCoolTouch WingCoolTouch`, USB `27c0:0858` (two slave pointers) | USB | `HDMI-1` (1920x1080) |

Useful inspection: `xinput list`, `xrandr --query | grep -w connected`, `grep -B5 -A5 -i touch /proc/bus/input/devices`, `xinput list-props <id> | grep -i "Coordinate Transformation Matrix"`.
