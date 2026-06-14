#!/usr/bin/env python3
"""Parser unit tests for touchmap. Run with: python3 -m unittest test_touchmap

Fixtures are real outputs captured on the dev machine (Acer notebook with
built-in GTCH7503 touchscreen + external WingCool USB touch monitor).
"""

import importlib.machinery
import importlib.util
import os
import tempfile
import unittest

_loader = importlib.machinery.SourceFileLoader(
    "touchmap", os.path.join(os.path.dirname(__file__), "touchmap"))
_spec = importlib.util.spec_from_loader("touchmap", _loader)
touchmap = importlib.util.module_from_spec(_spec)
_loader.exec_module(touchmap)

XINPUT_LIST_OUTPUT = """\
⎡ Virtual core pointer                    \tid=2\t[master pointer  (3)]
⎜   ↳ Virtual core XTEST pointer              \tid=4\t[slave  pointer  (2)]
⎜   ↳ WingCoolTouch WingCoolTouch             \tid=8\t[slave  pointer  (2)]
⎜   ↳ WingCoolTouch WingCoolTouch             \tid=9\t[slave  pointer  (2)]
⎜   ↳ PIXA3848:00 093A:3848 Mouse             \tid=10\t[slave  pointer  (2)]
⎜   ↳ PIXA3848:00 093A:3848 Touchpad          \tid=11\t[slave  pointer  (2)]
⎜   ↳ 1025174B:00 1025:174B Keyboard          \tid=13\t[slave  pointer  (2)]
⎜   ↳ GTCH7503:00 2A94:A84A                   \tid=14\t[slave  pointer  (2)]
⎣ Virtual core keyboard                   \tid=3\t[master keyboard (2)]
    ↳ Virtual core XTEST keyboard             \tid=5\t[slave  keyboard (3)]
    ↳ Video Bus                               \tid=6\t[slave  keyboard (3)]
    ↳ AT Translated Set 2 keyboard            \tid=17\t[slave  keyboard (3)]
"""

XRANDR_OUTPUT = """\
Screen 0: minimum 320 x 200, current 3072 x 864, maximum 16384 x 16384
eDP-1 connected primary 1536x864+0+0 (normal left inverted right x axis y axis) 344mm x 194mm
   1920x1080     60.03 +  60.01    59.97    59.96    59.93
HDMI-1 connected 1536x864+1536+0 (normal left inverted right x axis y axis) 345mm x 194mm
   1920x1080     60.00*   50.00    59.94
DP-1 disconnected (normal left inverted right x axis y axis)
DP-2 connected (normal left inverted right x axis y axis)
"""

PROC_INPUT_DEVICES = """\
I: Bus=0011 Vendor=0001 Product=0001 Version=ab83
N: Name="AT Translated Set 2 keyboard"
P: Phys=isa0060/serio0/input0
S: Sysfs=/devices/platform/i8042/serio0/input/input2
U: Uniq=
H: Handlers=sysrq kbd event2 leds
B: PROP=0
B: EV=120013

I: Bus=0018 Vendor=093a Product=3848 Version=0100
N: Name="PIXA3848:00 093A:3848 Mouse"
P: Phys=i2c-PIXA3848:00
S: Sysfs=/devices/pci0000:00/0000:00:15.1/i2c_designware.1/i2c-1/i2c-PIXA3848:00/0018:093A:3848.0001/input/input14
U: Uniq=
H: Handlers=mouse0 event3
B: PROP=0
B: EV=17

I: Bus=0018 Vendor=093a Product=3848 Version=0100
N: Name="PIXA3848:00 093A:3848 Touchpad"
P: Phys=i2c-PIXA3848:00
S: Sysfs=/devices/pci0000:00/0000:00:15.1/i2c_designware.1/i2c-1/i2c-PIXA3848:00/0018:093A:3848.0001/input/input15
U: Uniq=
H: Handlers=mouse1 event4
B: PROP=5
B: EV=1b

I: Bus=0018 Vendor=2a94 Product=a84a Version=0100
N: Name="GTCH7503:00 2A94:A84A"
P: Phys=i2c-GTCH7503:00
S: Sysfs=/devices/pci0000:00/0000:00:19.0/i2c_designware.3/i2c-3/i2c-GTCH7503:00/0018:2A94:A84A.0002/input/input16
U: Uniq=
H: Handlers=mouse2 event5
B: PROP=2
B: EV=1b

I: Bus=0003 Vendor=27c0 Product=0858 Version=0110
N: Name="WingCoolTouch WingCoolTouch"
P: Phys=usb-0000:00:14.0-3/input0
S: Sysfs=/devices/pci0000:00/0000:00:14.0/usb3/3-3/3-3:1.0/0003:27C0:0858.0004/input/input18
U: Uniq=9LQ0172005164
H: Handlers=mouse3 event11
B: PROP=2
B: EV=1b

I: Bus=0003 Vendor=27c0 Product=0858 Version=0110
N: Name="WingCoolTouch WingCoolTouch"
P: Phys=usb-0000:00:14.0-3/input2
S: Sysfs=/devices/pci0000:00/0000:00:14.0/usb3/3-3/3-3:1.2/0003:27C0:0858.0006/input/input20
U: Uniq=9LQ0172005164
H: Handlers=mouse4 event12
B: PROP=0
B: EV=1f

I: Bus=0019 Vendor=0000 Product=0006 Version=0000
N: Name="Video Bus"
P: Phys=LNXVIDEO/video/input0
S: Sysfs=/devices/LNXSYSTM:00/LNXSYBUS:00/PNP0A08:00/LNXVIDEO:00/input/input24
U: Uniq=
H: Handlers=kbd event16
B: PROP=0
B: EV=3
"""


def devices_by_name(devices):
    by_name = {}
    for device in devices:
        by_name.setdefault(device.name, []).append(device)
    return by_name


class TestParseXinputSlavePointers(unittest.TestCase):

    def setUp(self):
        self.pointers = touchmap.parse_xinput_slave_pointers(XINPUT_LIST_OUTPUT)

    def test_slave_pointer_count(self):
        self.assertEqual(len(self.pointers), 7)

    def test_names_and_ids(self):
        by_id = {p.xinput_id: p.name for p in self.pointers}
        self.assertEqual(by_id[4], "Virtual core XTEST pointer")
        self.assertEqual(by_id[8], "WingCoolTouch WingCoolTouch")
        self.assertEqual(by_id[9], "WingCoolTouch WingCoolTouch")
        self.assertEqual(by_id[11], "PIXA3848:00 093A:3848 Touchpad")
        self.assertEqual(by_id[14], "GTCH7503:00 2A94:A84A")

    def test_masters_and_keyboards_excluded(self):
        ids = {p.xinput_id for p in self.pointers}
        self.assertNotIn(2, ids)   # master pointer
        self.assertNotIn(3, ids)   # master keyboard
        self.assertNotIn(5, ids)   # slave keyboard
        self.assertNotIn(17, ids)  # slave keyboard


class TestParseConnectedOutputs(unittest.TestCase):

    def setUp(self):
        self.outputs = touchmap.parse_connected_outputs(XRANDR_OUTPUT)

    def test_disconnected_excluded(self):
        names = [o.name for o in self.outputs]
        self.assertEqual(names, ["eDP-1", "HDMI-1", "DP-2"])

    def test_primary_and_geometry(self):
        by_name = {o.name: o for o in self.outputs}
        self.assertTrue(by_name["eDP-1"].is_primary)
        self.assertEqual(by_name["eDP-1"].geometry, "1536x864+0+0")
        self.assertFalse(by_name["HDMI-1"].is_primary)
        self.assertEqual(by_name["HDMI-1"].geometry, "1536x864+1536+0")

    def test_connected_but_inactive_has_no_geometry(self):
        by_name = {o.name: o for o in self.outputs}
        self.assertIsNone(by_name["DP-2"].geometry)


class TestParseKernelDeviceBlocks(unittest.TestCase):

    def setUp(self):
        self.devices = touchmap.parse_kernel_device_blocks(PROC_INPUT_DEVICES)

    def test_record_count(self):
        self.assertEqual(len(self.devices), 7)

    def test_vendor_product_normalized(self):
        gtch = devices_by_name(self.devices)["GTCH7503:00 2A94:A84A"][0]
        self.assertEqual(gtch.vendor, "2a94")
        self.assertEqual(gtch.product, "a84a")

    def test_prop_bits(self):
        by_name = devices_by_name(self.devices)
        self.assertEqual(by_name["GTCH7503:00 2A94:A84A"][0].prop_bits, 0x2)
        self.assertEqual(by_name["PIXA3848:00 093A:3848 Touchpad"][0].prop_bits, 0x5)
        wingcool_props = sorted(d.prop_bits for d in by_name["WingCoolTouch WingCoolTouch"])
        self.assertEqual(wingcool_props, [0x0, 0x2])


class TestGroupPhysicalDevices(unittest.TestCase):

    def setUp(self):
        kernel = touchmap.parse_kernel_device_blocks(PROC_INPUT_DEVICES)
        pointers = touchmap.parse_xinput_slave_pointers(XINPUT_LIST_OUTPUT)
        self.groups = {g.name: g for g in touchmap.group_physical_devices(kernel, pointers)}

    def test_xtest_pointer_dropped_by_join(self):
        self.assertNotIn("Virtual core XTEST pointer", self.groups)

    def test_wingcool_is_one_group_with_both_ids(self):
        wingcool = self.groups["WingCoolTouch WingCoolTouch"]
        self.assertEqual(wingcool.xinput_ids, [8, 9])
        self.assertEqual(wingcool.vendor_product, "27c0:0858")
        # Second interface is PROP=0, but the DIRECT sibling makes the group touch.
        self.assertTrue(wingcool.is_touch)

    def test_builtin_touchscreen_is_touch(self):
        gtch = self.groups["GTCH7503:00 2A94:A84A"]
        self.assertEqual(gtch.xinput_ids, [14])
        self.assertEqual(gtch.vendor_product, "2a94:a84a")
        self.assertTrue(gtch.is_touch)

    def test_touchpad_and_mouse_not_touch(self):
        self.assertFalse(self.groups["PIXA3848:00 093A:3848 Touchpad"].is_touch)
        self.assertFalse(self.groups["PIXA3848:00 093A:3848 Mouse"].is_touch)


class TestSectionNameRoundTrip(unittest.TestCase):

    def test_round_trip_reference_identities(self):
        for identity in [("2a94:a84a", "GTCH7503:00 2A94:A84A"),
                         ("27c0:0858", "WingCoolTouch WingCoolTouch")]:
            section = touchmap.rule_section_name(*identity)
            self.assertEqual(touchmap.split_section_name(section), identity)

    def test_malformed_sections_rejected(self):
        self.assertIsNone(touchmap.split_section_name("no-identity-prefix here"))
        self.assertIsNone(touchmap.split_section_name("27c0:0858"))  # no name part
        self.assertIsNone(touchmap.split_section_name("27C0:0858 Uppercase Identity"))


class TestAssignableOutputs(unittest.TestCase):

    def test_inactive_output_excluded(self):
        outputs = touchmap.parse_connected_outputs(XRANDR_OUTPUT)
        names = [o.name for o in touchmap.assignable_outputs(outputs)]
        self.assertEqual(names, ["eDP-1", "HDMI-1"])  # DP-2 is connected but inactive


class TestUnassignedTouchGroups(unittest.TestCase):

    def setUp(self):
        kernel = touchmap.parse_kernel_device_blocks(PROC_INPUT_DEVICES)
        pointers = touchmap.parse_xinput_slave_pointers(XINPUT_LIST_OUTPUT)
        self.groups = touchmap.group_physical_devices(kernel, pointers)
        self.gtch_identity = ("2a94:a84a", "GTCH7503:00 2A94:A84A")
        self.wingcool_identity = ("27c0:0858", "WingCoolTouch WingCoolTouch")

    def test_initially_all_touch_groups_unassigned(self):
        names = sorted(g.name for g in touchmap.unassigned_touch_groups(self.groups, {}))
        self.assertEqual(names, ["GTCH7503:00 2A94:A84A", "WingCoolTouch WingCoolTouch"])

    def test_assigned_group_excluded(self):
        remaining = touchmap.unassigned_touch_groups(self.groups, {self.gtch_identity: "eDP-1"})
        self.assertEqual([g.name for g in remaining], ["WingCoolTouch WingCoolTouch"])

    def test_empty_when_all_assigned(self):
        assigned = {self.gtch_identity: "eDP-1", self.wingcool_identity: "HDMI-1"}
        self.assertEqual(touchmap.unassigned_touch_groups(self.groups, assigned), [])


class TestFormatAssignPrompt(unittest.TestCase):

    def setUp(self):
        outputs = touchmap.parse_connected_outputs(XRANDR_OUTPUT)
        self.by_name = {o.name: o for o in outputs}

    def test_primary_output_prompt(self):
        prompt = touchmap.format_assign_prompt(self.by_name["eDP-1"])
        self.assertIn("eDP-1", prompt)
        self.assertIn("1536x864+0+0", prompt)
        self.assertIn("primary", prompt)
        self.assertIn("Enter", prompt)

    def test_non_primary_output_prompt(self):
        prompt = touchmap.format_assign_prompt(self.by_name["HDMI-1"])
        self.assertIn("HDMI-1", prompt)
        self.assertIn("1536x864+1536+0", prompt)
        self.assertNotIn("primary", prompt)

    def test_prompt_is_plain_ascii(self):
        # Runtime strings must survive any console encoding.
        for name in ("eDP-1", "HDMI-1"):
            prompt = touchmap.format_assign_prompt(self.by_name[name])
            self.assertEqual(prompt, prompt.encode("ascii", "ignore").decode())


class TestFormatAssignSummary(unittest.TestCase):

    def test_lines_carry_identity_and_output_in_order(self):
        kernel = touchmap.parse_kernel_device_blocks(PROC_INPUT_DEVICES)
        pointers = touchmap.parse_xinput_slave_pointers(XINPUT_LIST_OUTPUT)
        groups = {g.name: g for g in touchmap.group_physical_devices(kernel, pointers)}
        assignments = [(groups["WingCoolTouch WingCoolTouch"], "HDMI-1"),
                       (groups["GTCH7503:00 2A94:A84A"], "eDP-1")]
        lines = touchmap.format_assign_summary(assignments)
        self.assertEqual(len(lines), 2)
        self.assertIn("WingCoolTouch WingCoolTouch", lines[0])
        self.assertIn("[27c0:0858]", lines[0])
        self.assertIn("HDMI-1", lines[0])
        self.assertIn("GTCH7503:00 2A94:A84A", lines[1])
        self.assertIn("[2a94:a84a]", lines[1])
        self.assertIn("eDP-1", lines[1])


class TestXdgPaths(unittest.TestCase):

    def test_honors_xdg_env_vars(self):
        env = {"HOME": "/home/u", "XDG_CONFIG_HOME": "/cfg", "XDG_STATE_HOME": "/state"}
        self.assertEqual(touchmap.xdg_config_home(env), "/cfg")
        self.assertEqual(touchmap.xdg_state_dir(env), "/state/touchmap")
        self.assertEqual(touchmap.log_file_path(env), "/state/touchmap/touchmap.log")
        self.assertEqual(touchmap.autostart_desktop_path(env), "/cfg/autostart/touchmap.desktop")

    def test_falls_back_to_home(self):
        env = {"HOME": "/home/u"}
        self.assertEqual(touchmap.xdg_config_home(env), "/home/u/.config")
        self.assertEqual(touchmap.xdg_state_dir(env), "/home/u/.local/state/touchmap")
        self.assertEqual(touchmap.xdg_bin_dir(env), "/home/u/.local/bin")
        self.assertEqual(touchmap.installed_script_path(env), "/home/u/.local/bin/touchmap")
        self.assertEqual(touchmap.autostart_desktop_path(env), "/home/u/.config/autostart/touchmap.desktop")


class TestDesktopEntryText(unittest.TestCase):

    def setUp(self):
        self.text = touchmap.desktop_entry_text("/home/u/.local/bin/touchmap")

    def test_required_fields_present(self):
        self.assertIn("Type=Application", self.text)
        self.assertIn("Exec=\"/home/u/.local/bin/touchmap\" autostart", self.text)
        self.assertIn("Terminal=false", self.text)
        self.assertIn("X-GNOME-Autostart-enabled=true", self.text)

    def test_omits_restrictive_fields(self):
        self.assertNotIn("OnlyShowIn", self.text)
        self.assertNotIn("NoDisplay", self.text)
        self.assertNotIn("X-GNOME-Autostart-Delay", self.text)

    def test_is_plain_ascii(self):
        self.assertEqual(self.text, self.text.encode("ascii", "ignore").decode())


class TestIsInputplugInvocation(unittest.TestCase):

    def test_true_for_xinput_events(self):
        for event in ("XISlaveAdded", "XISlaveRemoved", "XIDeviceEnabled", "XIMasterAdded"):
            self.assertTrue(touchmap.is_inputplug_invocation([event, "8", "XISlavePointer", "Name"]))

    def test_false_for_subcommands_and_empty(self):
        for command in ("list", "apply", "map", "assign", "install", "uninstall", "autostart"):
            self.assertFalse(touchmap.is_inputplug_invocation([command]))
        self.assertFalse(touchmap.is_inputplug_invocation([]))


class TestParseInputplugEvent(unittest.TestCase):

    def test_parses_four_args(self):
        event = touchmap.parse_inputplug_event(
            ["XISlaveAdded", "8", "XISlavePointer", "WingCoolTouch WingCoolTouch"])
        self.assertEqual(event.event_type, "XISlaveAdded")
        self.assertEqual(event.device_id, "8")
        self.assertEqual(event.device_type, "XISlavePointer")
        self.assertEqual(event.device_name, "WingCoolTouch WingCoolTouch")

    def test_tolerates_short_argv(self):
        event = touchmap.parse_inputplug_event(["XISlaveRemoved", "8"])
        self.assertEqual(event.event_type, "XISlaveRemoved")
        self.assertEqual(event.device_id, "8")
        self.assertEqual(event.device_type, "")
        self.assertEqual(event.device_name, "")


class TestFormatEventLogLine(unittest.TestCase):

    def test_carries_event_details(self):
        event = touchmap.parse_inputplug_event(
            ["XISlaveAdded", "8", "XISlavePointer", "WingCoolTouch WingCoolTouch"])
        line = touchmap.format_event_log_line(event)
        self.assertIn("XISlaveAdded", line)
        self.assertIn("id=8", line)
        self.assertIn("WingCoolTouch WingCoolTouch", line)

    def test_is_plain_ascii_even_with_unicode_name(self):
        event = touchmap.parse_inputplug_event(["XISlaveAdded", "8", "XISlavePointer", "Télé Touch"])
        line = touchmap.format_event_log_line(event)
        self.assertEqual(line, line.encode("ascii", "ignore").decode())


class TestFormatOutputsSnapshot(unittest.TestCase):

    def test_carries_geometry_and_primary_marker(self):
        outputs = touchmap.parse_connected_outputs(XRANDR_OUTPUT)
        snapshot = touchmap.format_outputs_snapshot(outputs)
        self.assertIn("eDP-1*=1536x864+0+0", snapshot)   # primary marked with *
        self.assertIn("HDMI-1=1536x864+1536+0", snapshot)
        self.assertIn("DP-2=(inactive)", snapshot)        # connected but no geometry

    def test_empty(self):
        self.assertEqual(touchmap.format_outputs_snapshot([]), "(none)")


class TestEnvironmentProblem(unittest.TestCase):

    def test_wayland_rejected(self):
        problem = touchmap.environment_problem({"XDG_SESSION_TYPE": "wayland", "DISPLAY": ":0"})
        self.assertIsNotNone(problem)
        self.assertIn("Wayland", problem)

    def test_missing_display_rejected(self):
        problem = touchmap.environment_problem({"XDG_SESSION_TYPE": "x11"})
        self.assertIsNotNone(problem)
        self.assertIn("DISPLAY", problem)


class TestLooksLikeTouchmap(unittest.TestCase):

    def test_real_script_recognized(self):
        script = os.path.join(os.path.dirname(__file__), "touchmap")
        self.assertTrue(touchmap.looks_like_touchmap(script))

    def test_unrelated_file_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            other = os.path.join(tmp, "touchmap")
            with open(other, "w") as f:
                f.write("#!/bin/sh\necho not us\n")
            self.assertFalse(touchmap.looks_like_touchmap(other))
        self.assertFalse(touchmap.looks_like_touchmap("/nonexistent/path/xyz"))

    def test_symlink_recognized(self):
        with tempfile.TemporaryDirectory() as tmp:
            link = os.path.join(tmp, "touchmap")
            os.symlink("/anything/at/all", link)
            self.assertTrue(touchmap.looks_like_touchmap(link))


if __name__ == "__main__":
    unittest.main()
