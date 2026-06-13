# DONE

## 2026-06-13 13:06 UTC — Interactive `assign` (tap-to-map flow)

Added the `touchmap assign` subcommand. For each active output it flashes the monitor (dim then restore via `xrandr --brightness`) and prompts the user to tap it, detects which touch device responds, maps it immediately with `map-to-output`, and writes all rules in one save at the end. Enter skips a monitor that is not a touchscreen, and the loop ends early once every touch device has been assigned.

Detection avoids parsing event text entirely: `assign` spawns one `xinput test` child per slave-pointer id (so the WingCool's two ids are both watched) and polls their pipes with `selectors` — the first pipe to emit any byte identifies its device group. Each child is wrapped in `stdbuf -oL` because xinput block-buffers stdout when it is a pipe, which would otherwise hold a tap's events invisibly. `stdbuf` is needed only by `assign`, so it is checked in `cmd_assign` rather than `check_environment()`, leaving the `apply` hot path untouched.

stdin (Enter-to-skip) and the device pipes share a single `selectors` loop — no threads. The fds are read with `os.read` rather than `sys.stdin`, since a buffered reader can swallow bytes the selector then never reports; the terminal stays in canonical mode so reads return whole lines. Trailing finger-lift events and the sibling slave pointer of a multi-interface device are swallowed by a short drain after each detection, and a zero-length drain before each prompt discards idle touches and stray keystrokes from between prompts — so input given at or after the prompt is always intentional (an Enter during the flash still counts as a skip). Mappings apply immediately for tactile feedback, but rules are saved only on clean completion: Ctrl-C and Ctrl-D save nothing. Listeners are spawned once and terminated/reaped in a `finally`, so no `xinput test` children or zombies outlive the session.

The new code reuses the existing layers throughout (`touch_groups`, `group_identity`, `read_connected_outputs`, `map_group_to_output`, `load_rules`/`store_rule`/`save_rules`); the `list` and `assign` rule-line summaries now share a `format_rule_line` helper so their formatting cannot drift apart. Eight unit tests were added for the new pure helpers (active-output filtering, the unassigned-group completion predicate, prompt and summary formatting), bringing the suite to 23.

One platform constraint matters for the hotplug phase: on the dev machine's X server, `xinput test` does not exit or close its pipe when its device is unplugged — the child keeps running silently on the dead id. The pipe-EOF path that retires a listener is therefore dormant here (it is defensive for X servers that do close the pipe), and removal detection must not be built on `xinput test` exiting. This is why Phase 2 delegates hotplug to `inputplug` (XInput hierarchy events) rather than watching test pipes.

Verified on the reference hardware: happy-path assignment of both touchscreens; Enter-skip preserving an absent device's existing rule; the "already assigned" notice on a duplicate tap; correct drain behaviour against rapid multi-taps; Ctrl-C and Ctrl-D saving nothing with brightness restored and no orphaned listeners; non-tty stdin rejected with the usage exit code; and a single-output run.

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
