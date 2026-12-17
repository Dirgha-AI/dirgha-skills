"""ui.py tests: offline XML parsing, list/tap/exists argv through a fake runner.

No device and no adb process: UI reads go through --xml (a temp dump) and
writes go through a recording runner, so every assertion is about the argv
ui.py would have run. Expected centers are computed by hand from the fixture
bounds, not with ui.py's own helpers.
"""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ui  # noqa: E402

UI_XML = """<?xml version='1.0' encoding='UTF-8' standalone='yes' ?>
<hierarchy rotation="0">
  <node index="0" text="" resource-id="" class="android.widget.FrameLayout" package="com.example" content-desc="" clickable="false" enabled="true" bounds="[0,0][1080,2400]">
    <node index="0" text="Save" resource-id="com.example:id/save" class="android.widget.Button" content-desc="" clickable="true" enabled="true" bounds="[900,2200][1050,2320]" />
    <node index="1" text="" resource-id="com.example:id/icon" class="android.widget.ImageView" content-desc="Settings" clickable="true" enabled="false" bounds="[10,20][110,120]" />
    <node index="2" text="both" resource-id="com.example:id/both" class="android.widget.TextView" content-desc="desc" clickable="false" enabled="true" bounds="[0,100][200,200]" />
    <node index="3" text="" resource-id="" class="android.view.View" content-desc="" clickable="false" enabled="true" />
    <node index="4" text="" resource-id="com.example:id/input" class="android.widget.EditText" content-desc="" clickable="true" enabled="true" bounds="[0,300][500,400]" />
  </node>
</hierarchy>"""

# Expected centers, hand-computed from the fixture bounds:
#   Save      [900,2200][1050,2320] -> x 900+150//2=975,  y 2200+120//2=2260
#   Settings  [10,20][110,120]      -> x 60,  y 70
#   both      [0,100][200,200]      -> x 100, y 150
#   input     [0,300][500,400]      -> x 250, y 350
CENTERS = ["(975,2260)", "(60,70)", "(100,150)", "(250,350)"]


class FakeRunner:
    """Records every argv; answers like a healthy adb unless scripted."""

    def __init__(self, responses=None):
        self.responses = list(responses or [])
        self.calls = []

    def __call__(self, argv):
        self.calls.append(list(argv))
        if self.responses:
            return self.responses.pop(0)
        return 0, b""


def run_cli(argv, runner=None):
    """Run ui.main with captured streams; returns (exit code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = ui.main(argv, runner=runner)
    return code, out.getvalue(), err.getvalue()


class DumpFixture(unittest.TestCase):
    """Writes the fixture dump to a temp file for --xml."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.xml_path = self.dir / "dump.xml"
        self.xml_path.write_text(UI_XML, encoding="utf-8")


class ParsingTests(DumpFixture):
    def test_bounds_are_normalized_to_xywh(self):
        self.assertEqual(ui.parse_bounds("[900,2200][1050,2320]"), [900, 2200, 150, 120])
        self.assertEqual(ui.parse_bounds("[0,0][10,10]"), [0, 0, 10, 10])
        self.assertIsNone(ui.parse_bounds("nope"))
        self.assertIsNone(ui.parse_bounds(""))

    def test_center_from_bounds(self):
        self.assertEqual(ui.center([900, 2200, 150, 120]), (975, 2260))
        self.assertEqual(ui.center([0, 0, 11, 11]), (5, 5))

    def test_nodes_keep_only_labelled_bounds_and_renumber(self):
        nodes = ui.parse_nodes(UI_XML)
        self.assertEqual([n["ref"] for n in nodes], [1, 2, 3, 4])
        self.assertEqual([n["class"] for n in nodes],
                         ["Button", "ImageView", "TextView", "EditText"])
        self.assertEqual([n["center"] for n in nodes],
                         [(975, 2260), (60, 70), (100, 150), (250, 350)])
        # FrameLayout has bounds but no label; View has neither bounds nor label.
        self.assertNotIn("FrameLayout", [n["class"] for n in nodes])

    def test_find_prefers_exact_then_substring_in_document_order(self):
        nodes = ui.parse_nodes(UI_XML)
        self.assertEqual(ui.find_node(nodes, text="save")["ref"], 1)
        self.assertEqual(ui.find_node(nodes, desc="SETTINGS")["ref"], 2)
        self.assertEqual(ui.find_node(nodes, rid="com.example:id/input")["ref"], 4)
        self.assertEqual(ui.find_node(nodes, text="oth")["ref"], 3)  # substring
        self.assertIsNone(ui.find_node(nodes, text="Nope"))
        self.assertIsNone(ui.find_node(nodes))

    def test_malformed_xml_raises_parse_error(self):
        with self.assertRaises(ui.ParseError):
            ui.parse_nodes("<hierarchy><node text='x' bounds='[0,0][10,10]'")


class ListTests(DumpFixture):
    def test_list_prints_refs_classes_labels_and_centers(self):
        code, out, err = run_cli(["list", "--xml", str(self.xml_path)], FakeRunner())
        self.assertEqual((code, err), (0, ""))
        lines = out.splitlines()
        self.assertEqual(len(lines), 4)
        for expected in CENTERS:
            self.assertIn(expected, out)
        self.assertIn("Button", lines[0])
        self.assertIn("text='Save'", lines[0])
        self.assertIn("desc='Settings'", lines[1])   # content-desc when no text
        self.assertIn("text='both'", lines[2])       # text wins over desc
        self.assertIn("id='com.example:id/input'", lines[3])  # resource-id last
        self.assertTrue(lines[0].startswith("#1"))
        self.assertTrue(lines[3].startswith("#4"))

    def test_list_without_device_never_runs_adb(self):
        runner = FakeRunner()
        code, _, _ = run_cli(["list", "--xml", str(self.xml_path)], runner)
        self.assertEqual(code, 0)
        self.assertEqual(runner.calls, [])


class DumpTests(DumpFixture):
    def test_dump_xml_file_is_echoed_unchanged(self):
        code, out, _ = run_cli(["dump", "--xml", str(self.xml_path)])
        self.assertEqual(code, 0)
        self.assertEqual(out, UI_XML)

    def test_dump_strips_uiautomator_noise(self):
        runner = FakeRunner([(0, ("UI hierchary dumped to: /dev/tty\n" + UI_XML)
                              .encode("utf-8"))])
        code, out, _ = run_cli(["dump"], runner)
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("<?xml"))
        self.assertNotIn("hierchary", out)
        self.assertEqual(runner.calls, [["adb", "exec-out", "uiautomator",
                                         "dump", "/dev/tty"]])


class TapTests(DumpFixture):
    def test_tap_xy_builds_argv_list(self):
        runner = FakeRunner()
        code, out, _ = run_cli(["tap", "--xy", "10,20"], runner)
        self.assertEqual(code, 0)
        self.assertEqual(runner.calls, [["adb", "shell", "input", "tap", "10", "20"]])
        self.assertIn("(10,20)", out)

    def test_tap_xy_respects_serial_and_custom_adb(self):
        runner = FakeRunner()
        run_cli(["--adb", "/opt/platform-tools/adb", "--serial", "emulator-5554",
                 "tap", "--xy", "5,6"], runner)
        self.assertEqual(runner.calls, [["/opt/platform-tools/adb", "-s", "emulator-5554",
                                         "shell", "input", "tap", "5", "6"]])

    def test_tap_text_taps_first_match_center(self):
        runner = FakeRunner()
        code, out, _ = run_cli(["tap", "--xml", str(self.xml_path),
                               "--text", "Save"], runner)
        self.assertEqual(code, 0)
        self.assertEqual(runner.calls, [["adb", "shell", "input", "tap",
                                         "975", "2260"]])
        self.assertIn("#1", out)

    def test_tap_missing_node_exits_1_and_taps_nothing(self):
        runner = FakeRunner()
        code, _, err = run_cli(["tap", "--xml", str(self.xml_path),
                               "--text", "Nope"], runner)
        self.assertEqual(code, 1)
        self.assertIn("no matching node", err)
        self.assertEqual(runner.calls, [])

    def test_tap_bad_xy_exits_2(self):
        runner = FakeRunner()
        code, _, err = run_cli(["tap", "--xy", "10;20"], runner)
        self.assertEqual(code, 2)
        self.assertIn("--xy wants X,Y", err)
        self.assertEqual(runner.calls, [])


class ExistsTests(DumpFixture):
    def test_exists_true_is_quiet(self):
        runner = FakeRunner()
        code, out, err = run_cli(["exists", "--xml", str(self.xml_path),
                                 "--desc", "Settings"], runner)
        self.assertEqual((code, out, err), (0, "", ""))
        self.assertEqual(runner.calls, [])

    def test_exists_false_exits_1(self):
        code, out, _ = run_cli(["exists", "--xml", str(self.xml_path),
                               "--text", "Nope"], FakeRunner())
        self.assertEqual((code, out), (1, ""))

    def test_exists_verbose_prints_match_or_miss(self):
        code, out, _ = run_cli(["exists", "--xml", str(self.xml_path),
                               "--desc", "Settings", "--verbose"], FakeRunner())
        self.assertEqual(code, 0)
        self.assertIn("#2", out)
        code, out, _ = run_cli(["exists", "--xml", str(self.xml_path),
                               "--text", "Nope", "--verbose"], FakeRunner())
        self.assertEqual(code, 1)
        self.assertIn("not found", out)

    def test_exists_by_resource_id(self):
        code, _, _ = run_cli(["exists", "--xml", str(self.xml_path),
                             "--id", "com.example:id/input"], FakeRunner())
        self.assertEqual(code, 0)


class ErrorPathTests(DumpFixture):
    def test_malformed_xml_exits_2(self):
        bad = self.dir / "bad.xml"
        bad.write_text("<hierarchy><node text='x' bounds='[0,0][10,10]'", encoding="utf-8")
        code, out, err = run_cli(["list", "--xml", str(bad)])
        self.assertEqual((code, out), (2, ""))
        self.assertIn("malformed UI XML", err)

    def test_missing_xml_file_exits_2(self):
        code, _, err = run_cli(["list", "--xml", str(self.dir / "missing.xml")])
        self.assertEqual(code, 2)
        self.assertIn("cannot read", err)

    def test_device_failure_exits_1(self):
        runner = FakeRunner([(1, b"error: no devices")])
        code, _, err = run_cli(["tap", "--xy", "1,2"], runner)
        self.assertEqual(code, 1)
        self.assertIn("exit 1", err)


class TextAndShotTests(DumpFixture):
    def test_spaces_become_percent_s(self):
        runner = FakeRunner()
        code, _, _ = run_cli(["text", "--value", "hello world"], runner)
        self.assertEqual(code, 0)
        self.assertEqual(runner.calls, [["adb", "shell", "input", "text",
                                         "hello%sworld"]])

    def test_text_without_spaces_is_verbatim(self):
        runner = FakeRunner()
        run_cli(["text", "--value", "Save"], runner)
        self.assertEqual(runner.calls[0][-1], "Save")

    def test_shot_writes_png_bytes(self):
        png = b"\x89PNG\r\n\x1a\nfake-body"
        runner = FakeRunner([(0, png)])
        out_path = self.dir / "shot.png"
        code, _, _ = run_cli(["shot", "--out", str(out_path)], runner)
        self.assertEqual(code, 0)
        self.assertEqual(out_path.read_bytes(), png)
        self.assertEqual(runner.calls, [["adb", "exec-out", "screencap", "-p"]])

    def test_shot_empty_screenshot_exits_1(self):
        out_path = self.dir / "shot.png"
        code, _, err = run_cli(["shot", "--out", str(out_path)], FakeRunner([(0, b"")]))
        self.assertEqual(code, 1)
        self.assertFalse(out_path.exists())
        self.assertIn("empty screenshot", err)


class NoSpawnTests(unittest.TestCase):
    def test_injected_runner_means_no_real_process(self):
        runner = FakeRunner()
        with mock.patch.object(ui.subprocess, "run") as run:
            run_cli(["tap", "--xy", "1,2"], runner)
            run_cli(["text", "--value", "hi there"], runner)
            run.assert_not_called()
        self.assertEqual(len(runner.calls), 2)


if __name__ == "__main__":
    unittest.main()
