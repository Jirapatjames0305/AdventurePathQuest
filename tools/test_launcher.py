#!/usr/bin/env python3
"""Plays a player's visits to the launcher against a web server on this
computer: install, nothing new, patch, broken downloads, no connection.

  python tools/test_launcher.py /path/to/Godot
"""
import functools, http.server, json, os, random, re, shutil, subprocess, sys, tempfile, threading
from build_release import ROOT, publish

GODOT = sys.argv[1]
work = tempfile.mkdtemp(prefix="launcher_test_")
source, release, home = (os.path.join(work, name) for name in ("source", "release", "home"))
pack = os.path.join(source, "Game.app", "game.pck")
os.makedirs(os.path.dirname(pack))
os.makedirs(home)
noise = random.Random(7)
asked, failed, whole_only = [], [], []


class Server(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        asked.append(self.path)
        if self.path.startswith("/there/"):  # GitHub too answers with another address
            self.send_response(302)
            self.send_header("Location", self.path[6:])
            self.end_headers()
            return
        part = re.fullmatch(r"bytes=(\d+)-(\d+)", self.headers.get("Range", ""))
        if not part or whole_only:
            return super().do_GET()
        first, last = map(int, part.groups())
        with open(self.translate_path(self.path), "rb") as file:
            file.seek(first)
            data = file.read(last - first + 1)
        self.send_response(206)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Server, directory=release))
server.handle_error = lambda *_: None  # the launcher hangs up on purpose
threading.Thread(target=server.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{server.server_port}"


def visit(url=URL + "/there"):
    asked.clear()
    out = subprocess.run([GODOT, "--headless", "--path", os.path.join(ROOT, "launcher"), "res://tests/patch_test.tscn", "--", url, home],
                         capture_output=True, text=True, timeout=60)
    line = next((l for l in out.stdout.splitlines() if l.startswith("RESULT ")), None)
    if "SCRIPT ERROR" in out.stderr or not line:
        sys.exit(out.stdout + out.stderr)
    return json.loads(line[7:])


def expect(what, truth, seen=""):
    print("ok  " if truth else "FAIL", what, "" if truth else seen)
    if not truth:
        failed.append(what)


def same():
    """The installed game is the source, byte for byte, with nothing left over."""
    there = {os.path.relpath(os.path.join(b, f), source) for b, _, fs in os.walk(source) for f in fs}
    here = {os.path.relpath(os.path.join(b, f), home + "/game") for b, _, fs in os.walk(home + "/game") for f in fs}
    return here == there | {"release.json"} and os.listdir(home) == ["game"] and all(
        open(os.path.join(source, f), "rb").read() == open(os.path.join(home, "game", f), "rb").read() for f in there)


def make(version, data):
    open(pack, "wb").write(data)
    publish(source, release, "test", version, "run.sh")


def listing(change=None):
    path = os.path.join(release, "test.json")
    data = json.load(open(path))
    if change:
        change(data)
        json.dump(data, open(path, "w"))
    return data


with open(os.path.join(source, "run.sh"), "w") as script:
    script.write("#!/bin/sh\n")
os.chmod(script.name, 0o755)
open(os.path.join(source, "empty.txt"), "w").close()

one = noise.randbytes(12 << 20)
make("1", one)
seen = visit()
expect("a first visit installs the game", seen["version"] == "1" and same(), seen)
expect("the game may be run", os.access(home + "/game/run.sh", os.X_OK))

seen = visit()
expect("nothing new: nothing is downloaded", seen["newest"] and asked == ["/there/test.json", "/test.json"], (seen, asked))

two = one[:5 << 20] + noise.randbytes(3000) + one[5 << 20:]
make("2", two)
seen = visit()
expect("a patch brings the new version", seen["version"] == "2" and same(), seen)
expect("a patch downloads only what changed", 0 < seen["downloaded"] < len(two) / 2, seen)

seen = visit("http://127.0.0.1:1")
expect("no connection: the game stays playable", not seen["reached"] and seen["version"] == "2" and same(), seen)
seen = visit("http://example.com")
expect("an address without encryption is refused", not seen["reached"] and "safe" in seen["problem"], seen)

with open(home + "/game/Game.app/game.pck", "r+b") as file:
    file.truncate(6 << 20)
seen = visit()
expect("a damaged game is repaired", seen["version"] == "2" and same() and 0 < seen["downloaded"] < len(two), seen)

make("3", noise.randbytes(12 << 20))
_, _, size, name, start = next(f for f in listing()["files"] if f["path"].endswith(".pck"))["pieces"][0]
bad = os.path.join(release, name)
whole = open(bad, "rb").read()
open(bad, "wb").write(whole[:start + size - 500] + bytes(500) + whole[start + size:])
seen = visit()
expect("a damaged piece never reaches the game", not seen["updated"] and seen["version"] == "2", seen)
open(bad, "wb").write(whole)
whole_only.append(True)
seen = visit()
expect("a web server that can't send parts is noticed", not seen["updated"] and seen["version"] == "2", seen)
whole_only.clear()
seen = visit()
expect("the next visit carries on from there", seen["version"] == "3" and same() and seen["downloaded"] < 12 << 20, seen)

os.rename(home + "/game", home + "/game.new")
seen = visit()
expect("a swap that was cut off is finished", seen["newest"] and same(), seen)

listing(lambda data: data["files"][0].update(path="../outside.txt"))
seen = visit()
expect("a file outside the game's folder is refused", not seen["reached"] and seen["version"] == "3", seen)
make("3", open(pack, "rb").read())
listing(lambda data: data.update(format=99))
seen = visit()
expect("a newer kind of release asks for a new launcher", "too old" in seen["problem"], seen)

shutil.rmtree(work)
sys.exit(f"{len(failed)} failed" if failed else 0)
