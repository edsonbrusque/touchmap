# touchmap

Map touchscreens to the right monitor on X11, interactively, with persistence and hotplug support.

## What it is

On X11, a touchscreen's input is stretched across the whole virtual desktop by default — with two or more monitors, touches land on the wrong screen. The standard fix (`xinput map-to-output`) is manual, forgets everything on reboot or USB replug, and breaks when xinput device IDs change.

`touchmap` is a small command-line utility that assigns each touch device to its monitor with a "tap the screen I tell you to" flow — no GUI needed — then saves the rules and re-applies them automatically at login and on hotplug.

## Status

**In development.** `list`, `map`, `apply`, the interactive `assign` flow, and one-command setup (`install`) with login + hotplug re-mapping all work. Remaining future work (display-only / RANDR hotplug) is tracked in [TODO.md](TODO.md).

## Usage

```
touchmap assign                # interactive: tap each monitor when prompted
touchmap install               # symlink to ~/.local/bin + autostart (login + hotplug)
touchmap list                  # show touch devices, outputs, current mappings
touchmap map <device> <output> # manual one-shot, also saves the rule
touchmap apply                 # re-apply all saved rules
touchmap uninstall             # remove install + autostart (--purge also drops rules/log)
```

`<device>` can be the exact device name, its `vendor:product` (e.g. `27c0:0858`), or any unique substring of the name.

Rules are stored in `~/.config/touchmap.conf`, keyed by stable device identity (vendor:product + name), not by volatile xinput IDs.

### Persistence and hotplug

Run `touchmap install` once. It symlinks the script into `~/.local/bin` and adds an XDG autostart entry that re-applies your rules at login and — if [`inputplug`](https://github.com/andrewshadura/inputplug) is installed — on every device hotplug (USB replug, monitor power-cycle that drops the device). Without `inputplug` you still get login mapping; install it for automatic re-mapping on replug. `touchmap uninstall` removes the install and autostart entry, keeping your rules unless you pass `--purge`.

Diagnostics (login runs, hotplug events, what was mapped) go to a rotated log at `~/.local/state/touchmap/touchmap.log`.

## Requirements

- X11 session (Wayland is out of scope — compositors handle mapping themselves)
- Python 3.9+ (stdlib only)
- `xinput`, `xrandr`
- Optional: [`inputplug`](https://github.com/andrewshadura/inputplug) for automatic re-mapping on hotplug

## Deeper docs

- [TODO.md](TODO.md) — implementation plan and design notes
- [CHANGELOG.md](CHANGELOG.md) — version history
- [CLAUDE.md](CLAUDE.md) — architecture and conventions for contributors/AI assistants
