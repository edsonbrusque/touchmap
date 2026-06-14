# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- `touchmap list` — shows touch devices (with stable identity and current xinput ids), configured rules including ones for absent devices, and connected outputs.
- `touchmap map <device> <output>` — maps a touch device to a monitor and saves a persistent rule; the device can be given by exact name, `vendor:product`, or a unique name substring.
- `touchmap apply` — re-applies all saved rules, silently skipping absent devices and disconnected outputs; idempotent and silent on success, safe for autostart and hotplug hooks.
- `touchmap assign` — interactive setup with no GUI: for each connected monitor it briefly flashes the screen so you can tell which one it means, prompts you to tap it, then maps whichever touch device responds and saves the rule. Press Enter to skip a monitor that isn't a touchscreen; Ctrl-C leaves the config untouched.
- `touchmap install` / `touchmap uninstall` — one-command setup and teardown: `install` puts `touchmap` on your PATH (`~/.local/bin`) and adds a login autostart entry; `uninstall` removes them, keeping your saved rules unless you pass `--purge`. `install --copy` installs a standalone copy instead of a symlink.
- Automatic re-mapping at login and on hotplug — saved rules are re-applied when you log in, and (when the optional `inputplug` package is installed) every time a touch device is plugged, unplugged, or its monitor is power-cycled. No manual `touchmap apply` needed.
- Diagnostic log at `~/.local/state/touchmap/touchmap.log` (rotated) recording login runs, hotplug events, and what was mapped.
- Rules persist in `~/.config/touchmap.conf`, keyed by stable device identity (`vendor:product` + device name); one rule covers every input device a physical touchscreen exposes.
- Clear failure messages with distinct exit codes on Wayland sessions, missing `DISPLAY`, missing `xinput`/`xrandr`, and unknown or ambiguous device/output arguments.
- `--version` flag.
