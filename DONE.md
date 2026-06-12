# DONE

## 2026-06-12 15:40 UTC — Phase 1: core plumbing (`list`, `map`, `apply`)

Implemented the `touchmap` script (single file, Python 3 stdlib only) with the first three subcommands, plus `test_touchmap.py` (15 unittest cases for the pure parsing/grouping layer, using outputs captured from the reference hardware as fixtures).

Settled the open identity-matching question with live inspection of the dev machine:

- xinput device names equal the kernel `N: Name=` strings in `/proc/bus/input/devices` exactly, so the join between the two layers is by exact name. This collapses a physical device's multiple slave pointers (the WingCool exposes two ids under one name) into one group that a single rule maps.
- Touch capability comes from the kernel `B: PROP=` bitmask: `INPUT_PROP_DIRECT` (bit 1, 0x2) is set on touchscreens and clear on touchpads (`PROP=5`) and mice — no xinput long-format parsing needed. A group is touch-capable if any of its kernel records has the bit; the WingCool's second interface is a `PROP=0` mouse-emulation node and rides along via the shared name.
- Stable identity = `vendor:product` (lowercase, from the kernel record) + device name. xinput numeric ids are resolved fresh on every run and never persisted.

Key implementation choices:

- Config is INI via configparser. The identity lives in the section header (`[27c0:0858 WingCoolTouch WingCoolTouch]`), identity-first because device names can themselves embed `VVVV:PPPP` substrings; the only key is `output`. Unknown keys survive a rewrite (forward compatibility); hand-written comments do not (configparser limitation).
- Layering: pure parsers (testable without hardware) -> thin shell-out readers -> name-join grouping -> config -> argument resolution -> commands. `map_group_to_output` returns errors instead of dying so `apply` can warn-and-continue while `map` fails without saving an unverified rule.
- `apply` is the hotplug/autostart hot path: with no rules it spawns nothing, and when no configured device appears in `/proc/bus/input/devices` (a free read) it returns before spawning `xinput`/`xrandr` at all.
- Exit codes: 0 OK, 1 runtime (xinput/xrandr failure), 2 usage (argparse), 3 bad environment (Wayland / no DISPLAY / missing tool), 4 unknown or ambiguous device/output argument.
- `parse_xinput_slave_pointers` strips non-ASCII to dodge the unicode tree glyphs in `xinput list` output rather than matching them, since kernel device names are ASCII.

Verified on the reference hardware: both touchscreens mapped via `map` (by `vendor:product` and by substring), resulting Coordinate Transformation Matrices matched the values computed from xrandr geometry exactly, `apply` restored a deliberately reset matrix on both WingCool ids silently with exit 0, and a fabricated rule for absent hardware was skipped by `apply` and listed by `list` under "not currently present".
