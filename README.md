# touchmap

Map touchscreens to the right monitor on X11, interactively, with persistence and hotplug support.

## What it is

On X11, a touchscreen's input is stretched across the whole virtual desktop by default — with two or more monitors, touches land on the wrong screen. The standard fix (`xinput map-to-output`) is manual, forgets everything on reboot or USB replug, and breaks when xinput device IDs change.

`touchmap` is a small command-line utility that assigns each touch device to its monitor with a "tap the screen I tell you to" flow — no GUI needed — then saves the rules and re-applies them automatically at login and on hotplug.

## Status

**Pre-implementation.** The design is settled (see [TODO.md](TODO.md)); code is not written yet.

## Planned usage

```
touchmap list                  # show touch devices, outputs, current mappings
touchmap assign                # interactive: tap each monitor when prompted
touchmap apply                 # re-apply all saved rules
touchmap map <device> <output> # manual one-shot, also saves the rule
```

Rules are stored in `~/.config/touchmap.conf`, keyed by stable device identity (USB vendor:product + name), not by volatile xinput IDs.

## Requirements

- X11 session (Wayland is out of scope — compositors handle mapping themselves)
- Python 3 (stdlib only)
- `xinput`, `xrandr`
- Optional: [`inputplug`](https://github.com/andrewshadura/inputplug) for automatic re-mapping on hotplug

## Deeper docs

- [TODO.md](TODO.md) — implementation plan and design notes
- [CLAUDE.md](CLAUDE.md) — architecture and conventions for contributors/AI assistants
