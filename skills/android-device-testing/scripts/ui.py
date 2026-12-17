#!/usr/bin/env python3
"""ui.py - dependency-free adb helper for driving an Android UI blind.

Commands:
  boot    wait for the device to finish booting, wake it, dismiss the keyguard
  dump    print the current uiautomator XML (or --xml FILE)
  list    print labelled nodes: ref, class, label, center
  tap     tap the first match for --text/--desc/--id, or --xy X,Y
  exists  exit 0 when a match exists, 1 when it does not (quiet unless --verbose)
  text    type --value into the focused field (spaces become %s)
  shot    save a PNG screenshot to --out FILE

Every command that reads the UI accepts --xml FILE to parse a saved dump
offline, so the tool is testable without a device. adb is only ever invoked
as an argv list, never through a shell. The runner is injectable
(run_adb(argv, runner=None)) so tests can record calls instead.

Exit codes: 0 ok, 1 not found or device command failed, 2 parse error.
"""
import argparse
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

BOUNDS_RE = re.compile(r"^\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]$")
XY_RE = re.compile(r"^\s*(-?\d+)\s*,\s*(-?\d+)\s*$")
DUMP_NOISE_RE = re.compile(r"UI hierchary dumped to:.*", re.IGNORECASE)


class CommandError(RuntimeError):
    """An adb command failed; carries the argv and exit code."""

    def __init__(self, argv, code):
        self.argv = [str(a) for a in argv]
        self.code = int(code)
        super().__init__("%s failed (exit %d)" % (" ".join(self.argv), self.code))


class ParseError(ValueError):
    """A UI dump (or the file given to --xml) is missing or not well-formed XML."""


# -- adb plumbing --------------------------------------------------------
def default_runner(argv):
    """Run an argv list with subprocess; returns (exit code, stdout bytes)."""
    proc = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return proc.returncode, proc.stdout


def run_adb(argv, runner=None):
    """Run one adb argv list through the injectable runner.

    ``runner`` is any callable ``argv -> (exit code, stdout bytes)``;
    the default shells out to subprocess. Nothing else in this module
    spawns a process, so passing a recording runner keeps tests offline.
    """
    runner = runner or default_runner
    return runner(list(argv))


def build_argv(adb, serial, *args):
    """Full argv for one adb command: [adb, -s serial, ...args]."""
    argv = [adb or "adb"]
    if serial:
        argv += ["-s", str(serial)]
    return argv + [str(a) for a in args]


def adb(args, *cmd, **kwargs):
    """Run one adb command for the parsed CLI args; raise CommandError on failure."""
    runner = kwargs.get("runner")
    argv = build_argv(args.adb, args.serial, *cmd)
    code, out = run_adb(argv, runner)
    if code != 0:
        raise CommandError(argv, code)
    return out


def _text(data):
    """Runner output as text: bytes are decoded, strings pass through."""
    if isinstance(data, bytes):
        return data.decode("utf-8", "replace")
    return str(data)


# -- UI dump parsing -----------------------------------------------------
def parse_bounds(value):
    """'[x1,y1][x2,y2]' -> [x, y, width, height]; None when malformed."""
    match = BOUNDS_RE.match((value or "").strip())
    if match is None:
        return None
    x1, y1, x2, y2 = (int(part) for part in match.groups())
    return [x1, y1, max(0, x2 - x1), max(0, y2 - y1)]


def center(bounds):
    """Centre point of [x, y, width, height]."""
    x, y, w, h = bounds
    return x + w // 2, y + h // 2


def parse_nodes(xml_text):
    """Labelled uiautomator nodes in document order, refs renumbered 1..N.

    A node is kept only when it has a parseable bounds and at least one of
    text / content-desc / resource-id. Malformed or truncated XML raises
    ParseError rather than returning a partial tree.
    """
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        raise ParseError("malformed UI XML: %s" % exc) from exc
    nodes = []
    for el in root.iter():
        bounds = parse_bounds(el.get("bounds", ""))
        if bounds is None:
            continue
        text = el.get("text") or ""
        desc = el.get("content-desc") or ""
        rid = el.get("resource-id") or ""
        if not (text or desc or rid):
            continue
        cls = el.get("class") or ""
        nodes.append({
            "ref": len(nodes) + 1,
            "class": cls.rsplit(".", 1)[-1] if cls else "",
            "text": text,
            "desc": desc,
            "id": rid,
            "bounds": bounds,
            "center": center(bounds),
        })
    return nodes


def find_node(nodes, text=None, desc=None, rid=None):
    """First node matching a label, exact (case-insensitive) before substring."""
    if text is not None:
        key, needle = "text", text
    elif desc is not None:
        key, needle = "desc", desc
    elif rid is not None:
        key, needle = "id", rid
    else:
        return None
    needle = str(needle).strip().casefold()
    if not needle:
        return None
    loose = None
    for node in nodes:
        value = str(node.get(key) or "")
        if value.strip().casefold() == needle:
            return node
        if loose is None and needle in value.casefold():
            loose = node
    return loose


def read_xml(args, runner=None):
    """UI XML from --xml FILE when given, else straight off the device."""
    path = getattr(args, "xml", None)
    if path:
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                return fh.read()
        except OSError as exc:
            raise ParseError("cannot read %s: %s" % (path, exc)) from exc
    raw = _text(adb(args, "exec-out", "uiautomator", "dump", "/dev/tty",
                    runner=runner))
    raw = DUMP_NOISE_RE.sub("", raw)
    start = raw.find("<?xml")
    if start < 0:
        start = raw.find("<hierarchy")
    if start < 0:
        raise ParseError("uiautomator dump produced no XML (screen busy? retry)")
    end = raw.rfind(">")
    return raw[start:end + 1]


def load_nodes(args, runner=None):
    """(nodes, 0) or (None, exit code) with the failure already reported."""
    try:
        return parse_nodes(read_xml(args, runner)), 0
    except CommandError as exc:
        print("ui.py: %s" % exc, file=sys.stderr)
        return None, 1
    except ParseError as exc:
        print("ui.py: %s" % exc, file=sys.stderr)
        return None, 2


def format_node(node):
    """One-line description: ref, class, label, center."""
    if node["text"]:
        label = "text=%r" % node["text"]
    elif node["desc"]:
        label = "desc=%r" % node["desc"]
    else:
        label = "id=%r" % node["id"]
    x, y = node["center"]
    return "#%-3d %-14s %-36s center=(%d,%d)" % (
        node["ref"], node["class"] or "-", label, x, y)


# -- commands ------------------------------------------------------------
def cmd_boot(args, runner=None):
    """Poll sys.boot_completed, then wake the screen and dismiss the keyguard."""
    deadline = time.monotonic() + args.timeout
    while True:
        code, out = run_adb(build_argv(args.adb, args.serial,
                                      "shell", "getprop", "sys.boot_completed"),
                            runner)
        if code == 0 and _text(out).strip() == "1":
            break
        if time.monotonic() >= deadline:
            print("ui.py: device not booted after %gs" % args.timeout,
                  file=sys.stderr)
            return 1
        time.sleep(args.interval)
    try:
        adb(args, "shell", "input", "keyevent", "224", runner=runner)  # wake
        adb(args, "shell", "wm", "dismiss-keyguard", runner=runner)
        model = _text(adb(args, "shell", "getprop", "ro.product.model",
                          runner=runner)).strip()
    except CommandError as exc:
        print("ui.py: %s" % exc, file=sys.stderr)
        return 1
    print(model or "(unknown model)")
    return 0


def cmd_dump(args, runner=None):
    """Print the UI XML, cleaned of uiautomator chatter."""
    try:
        print(read_xml(args, runner), end="")
    except CommandError as exc:
        print("ui.py: %s" % exc, file=sys.stderr)
        return 1
    except ParseError as exc:
        print("ui.py: %s" % exc, file=sys.stderr)
        return 2
    return 0


def cmd_list(args, runner=None):
    """Pretty-print every labelled node."""
    nodes, code = load_nodes(args, runner)
    if nodes is None:
        return code
    for node in nodes:
        print(format_node(node))
    return 0


def cmd_tap(args, runner=None):
    """Tap --xy, or the centre of the first node matching --text/--desc/--id."""
    if args.xy:
        match = XY_RE.match(args.xy)
        if match is None:
            print("ui.py: --xy wants X,Y, got %r" % args.xy, file=sys.stderr)
            return 2
        x, y = (int(part) for part in match.groups())
        what = "(%d,%d)" % (x, y)
    else:
        nodes, code = load_nodes(args, runner)
        if nodes is None:
            return code
        node = find_node(nodes, text=args.text, desc=args.desc, rid=args.id)
        if node is None:
            print("ui.py: no matching node", file=sys.stderr)
            return 1
        x, y = node["center"]
        what = "#%d %s at (%d,%d)" % (node["ref"], node["class"] or "-", x, y)
    print("tapping %s" % what)
    try:
        adb(args, "shell", "input", "tap", str(x), str(y), runner=runner)
    except CommandError as exc:
        print("ui.py: %s" % exc, file=sys.stderr)
        return 1
    return 0


def cmd_exists(args, runner=None):
    """Exit 0 when a match exists, 1 when not; print only with --verbose."""
    nodes, code = load_nodes(args, runner)
    if nodes is None:
        return code
    node = find_node(nodes, text=args.text, desc=args.desc, rid=args.id)
    if node is None:
        if args.verbose:
            print("not found")
        return 1
    if args.verbose:
        print(format_node(node))
    return 0


def cmd_text(args, runner=None):
    """Type --value into the focused field; spaces are sent as %s."""
    value = args.value.replace(" ", "%s")
    try:
        adb(args, "shell", "input", "text", value, runner=runner)
    except CommandError as exc:
        print("ui.py: %s" % exc, file=sys.stderr)
        return 1
    return 0


def cmd_shot(args, runner=None):
    """Save `exec-out screencap -p` bytes to --out FILE."""
    try:
        data = adb(args, "exec-out", "screencap", "-p", runner=runner)
    except CommandError as exc:
        print("ui.py: %s" % exc, file=sys.stderr)
        return 1
    if not data:
        print("ui.py: empty screenshot", file=sys.stderr)
        return 1
    with open(args.out, "wb") as fh:
        fh.write(data)
    print("wrote %d bytes to %s" % (len(data), args.out))
    return 0


# -- CLI -----------------------------------------------------------------
def build_parser():
    parser = argparse.ArgumentParser(
        prog="ui.py",
        description="Drive an Android UI over adb, or parse a saved dump with --xml.",
    )
    parser.add_argument("--adb", default="adb", help="adb executable (default: adb)")
    parser.add_argument("--serial", default=None, help="device serial (-s)")
    sub = parser.add_subparsers(dest="command", required=True)

    def command(name, func, help_text):
        p = sub.add_parser(name, help=help_text)
        p.set_defaults(func=func)
        return p

    p = command("boot", cmd_boot, "wait for boot, wake and unlock the device")
    p.add_argument("--timeout", type=float, default=180.0,
                   help="boot deadline in seconds (default: 180)")
    p.add_argument("--interval", type=float, default=1.0,
                   help="poll interval in seconds (default: 1)")

    p = command("dump", cmd_dump, "print the uiautomator XML")
    p.add_argument("--xml", metavar="FILE", help="print this dump instead of the device's")

    p = command("list", cmd_list, "list labelled nodes with refs and centers")
    p.add_argument("--xml", metavar="FILE", help="parse this dump instead of the device's")

    p = command("tap", cmd_tap, "tap a node's centre or explicit coordinates")
    target = p.add_mutually_exclusive_group(required=True)
    target.add_argument("--text", help="match node text")
    target.add_argument("--desc", help="match node content-desc")
    target.add_argument("--id", help="match node resource-id")
    target.add_argument("--xy", metavar="X,Y", help="tap these screen coordinates")
    p.add_argument("--xml", metavar="FILE", help="parse this dump instead of the device's")

    p = command("exists", cmd_exists, "exit 0 if a node matches, 1 if not")
    target = p.add_mutually_exclusive_group(required=True)
    target.add_argument("--text", help="match node text")
    target.add_argument("--desc", help="match node content-desc")
    target.add_argument("--id", help="match node resource-id")
    p.add_argument("--xml", metavar="FILE", help="parse this dump instead of the device's")
    p.add_argument("--verbose", action="store_true", help="print the match or 'not found'")

    p = command("text", cmd_text, "type into the focused field")
    p.add_argument("--value", required=True, help="text to type (spaces become %%s)")

    p = command("shot", cmd_shot, "save a PNG screenshot")
    p.add_argument("--out", required=True, metavar="FILE", help="PNG path to write")
    return parser


def main(argv=None, runner=None):
    """Parse argv and run one command; returns its exit code."""
    args = build_parser().parse_args(argv)
    return args.func(args, runner)


if __name__ == "__main__":
    sys.exit(main())
