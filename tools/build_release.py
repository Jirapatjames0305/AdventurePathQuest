#!/usr/bin/env python3
"""Builds the game and the launcher, and cuts the game into the pieces the
launcher downloads (see launcher/patcher.gd). Needs numpy. With `linux` among
the systems it also builds the game server, into `out/server` (see deploy/).

  python tools/build_release.py --version 0.1.0 --url https://example.com/frontier \\
      --godot /path/to/Godot --templates /folder/with/macos.zip --out /some/folder

`out/release` is what goes on the web, always to the same place as the releases
before it: each build adds one pack with the pieces the last one didn't have.
Keep `out/release` and `out/stage` between builds, or players download more.
With `macos` it also makes `out/server_mac`, the server to run on a Mac.
`out/launcher` is what players download by hand, once.
"""
import argparse, gzip, hashlib, json, os, re, shutil, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FORMAT = 1  # see Patcher.FORMAT
SMALLEST, LARGEST, MASK = 256 << 10, 4 << 20, (1 << 20) - 1  # about 1.2 MB a piece
TABLE = np.random.default_rng(1).integers(0, 1 << 32, 256, dtype=np.uint32)
SYSTEMS = {
    "macos": ("macOS", "macos.zip", ".app"),
    "windows": ("Windows Desktop", "windows_release_x86_64.exe", ".exe"),
    "linux": ("Linux", "linux_release.x86_64", ".x86_64"),
}
LEAVE_OUT = [".git", ".godot", "__pycache__", "launcher", "tools", "tests", "docs", "assets/source", ".DS_Store", "*.key", "*.db", "*.db-*"]


def cuts(data):
    """Where to cut. The places follow from the bytes around them, so a change
    in the middle of a file moves only the cuts next to it."""
    found, step = [], 16 << 20
    for start in range(0, len(data), step):
        lead = min(start, 31)
        mix = TABLE[np.frombuffer(data, np.uint8, min(step, len(data) - start) + lead, start - lead)]
        for shift in (1, 2, 4, 8, 16):  # each byte mixed with the 31 before it
            mix[shift:] = mix[shift:] + (mix[:-shift] << np.uint32(shift))
        found += (np.flatnonzero((mix[lead:] >> np.uint32(12)) & MASK == 0) + start + 1).tolist()
    ends, last = [], 0
    for cut in found + [len(data)]:
        while cut - last > LARGEST:
            last += LARGEST
            ends.append(last)
        if cut - last >= SMALLEST or (cut == len(data) and cut > last):
            ends.append(cut)
            last = cut
    return ends


def publish(folder, release, system, version, run):
    """Writes one system's new pieces as a pack, and its list. The list goes last, and in one step."""
    os.makedirs(release, exist_ok=True)
    known = {}  # id -> its piece in the newest lists
    for name in os.listdir(release):
        if name.endswith(".json"):
            for file in json.load(open(os.path.join(release, name)))["files"]:
                known.update({piece[0]: piece for piece in file["pieces"] if os.path.exists(os.path.join(release, piece[3]))})
    files, new, total = [], [], 0
    pack = open(os.path.join(release, "pack.tmp"), "wb")
    for base, folders, names in os.walk(folder):
        folders.sort()
        for name in sorted(names):
            path = os.path.join(base, name)
            if os.path.islink(path):
                sys.exit(f"{path} is a link: the launcher can't make those")
            data, pieces, start = open(path, "rb").read(), [], 0
            for end in cuts(data):
                part, start = data[start:end], end
                digest = hashlib.sha256(part).hexdigest()
                if digest not in known:
                    packed = gzip.compress(part, 6, mtime=0)
                    known[digest] = [digest, len(part), len(packed), "", pack.tell()]
                    new.append(known[digest])
                    pack.write(packed)
                pieces.append(known[digest])
                total += known[digest][2]
            files.append({"path": os.path.relpath(path, folder).replace(os.sep, "/"), "size": len(data),
                          "runs": os.access(path, os.X_OK), "pieces": pieces})
    size = pack.tell()
    pack.close()
    if new:
        name = f"pack-{hashlib.sha256(open(pack.name, 'rb').read()).hexdigest()[:16]}.bin"
        os.replace(pack.name, os.path.join(release, name))
        for piece in new:
            piece[3] = name
    else:
        os.remove(pack.name)
    path = os.path.join(release, system + ".json")
    with open(path + ".tmp", "w") as out:
        json.dump({"format": FORMAT, "version": version, "run": run, "files": files}, out)
    os.replace(path + ".tmp", path)
    print(f"{system} {version}: {total / 1e6:.1f} MB whole, {size / 1e6:.1f} MB new")


def preset(number, system, template, version, identifier):
    """export_presets.cfg is written fresh each time: the editor keeps passwords in it."""
    name = SYSTEMS[system][0]
    options = {"custom_template/release": template, "application/version": version, "application/short_version": version}
    if system == "macos":
        options |= {"application/bundle_identifier": identifier, "binary_format/architecture": "universal",
                    "codesign/codesign": 1, "notarization/notarization": 0,
                    "texture_format/s3tc_bptc": True, "texture_format/etc2_astc": True}
    else:
        options = {"custom_template/release": template, "binary_format/architecture": "x86_64", "texture_format/s3tc_bptc": True}
    return (f'[preset.{number}]\n\nname="{system}"\nplatform="{name}"\nrunnable=true\nexport_filter="all_resources"\n'
            f'include_filter=""\nexclude_filter="tests/*"\n\n[preset.{number}.options]\n\n'
            + "".join(f"{key}={json.dumps(value)}\n" for key, value in options.items()) + "\n")


def export(args, source, title, slug, out, edit, systems):
    stage = os.path.join(args.out, "stage", slug)
    os.makedirs(stage, exist_ok=True)
    # Keeps the stage's own newer .import files: without them Godot imports the
    # models again, never twice to the same bytes, and patches grow.
    subprocess.run(["rsync", "-au", "--delete", *(f"--exclude={name}" for name in (LEAVE_OUT if source == ROOT else [".godot", "tests"])),
                    source + "/", stage + "/"], check=True)
    path = os.path.join(stage, "project.godot")
    settings = edit(open(os.path.join(source, "project.godot")).read())
    # Macs want their own kind of packed textures.
    settings = re.sub(r"(\[rendering\]\n)", r"\1\ntextures/vram_compression/import_etc2_astc=true", settings)
    open(path, "w").write(settings)
    open(os.path.join(stage, "export_presets.cfg"), "w").write("".join(
        preset(i, system, os.path.join(os.path.abspath(args.templates), SYSTEMS[system][1]), args.version, "com.thefrontier." + slug)
        for i, system in enumerate(systems)))
    subprocess.run([args.godot, "--headless", "--path", stage, "--import"], check=True, stdout=subprocess.DEVNULL)
    for system in systems:
        folder = os.path.join(out, system)
        shutil.rmtree(folder, ignore_errors=True)
        os.makedirs(folder)
        target = os.path.join(folder, title + SYSTEMS[system][2])
        subprocess.run([args.godot, "--headless", "--path", stage, "--export-release", system, target], check=True)
        if not os.path.exists(target):
            sys.exit(f"{target} was not made")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--url", required=True, help="where out/release will be on the web")
    parser.add_argument("--godot", required=True)
    parser.add_argument("--templates", required=True, help="folder with the files of the official export templates")
    parser.add_argument("--out", required=True)
    parser.add_argument("--systems", nargs="+", default=["macos", "windows"], choices=list(SYSTEMS))
    parser.add_argument("--server", default="127.0.0.1", help="address of the game server")
    parser.add_argument("--cert", help="that server's server.crt; never its server.key")
    args = parser.parse_args()
    args.out = os.path.abspath(args.out)
    if not re.match(r"https://|http://127\.0\.0\.1:", args.url):
        sys.exit("The launcher only accepts https")
    if args.server != "127.0.0.1" and not args.cert:
        sys.exit("Players can't connect to a server on another computer without its --cert")
    if args.cert and "PRIVATE KEY" in open(args.cert).read():
        sys.exit("That is the server's secret key, not its certificate")

    def address(text):
        if args.cert:
            shutil.copy(args.cert, os.path.join(args.out, "stage", "game", "server.crt"))
        return re.sub(r'server_address=".*"', f'server_address="{args.server}"', text)

    title = "THE FRONTIER"
    players = [system for system in args.systems if system != "linux"]
    built = os.path.join(args.out, "game")
    export(args, ROOT, title, "game", built, address, args.systems)
    if "linux" in args.systems:
        server = os.path.join(args.out, "server")
        shutil.rmtree(server, ignore_errors=True)
        shutil.copytree(os.path.join(built, "linux"), os.path.join(server, "game"))
        shutil.copytree(os.path.join(ROOT, "deploy"), server, dirs_exist_ok=True, ignore=shutil.ignore_patterns("*.command"))
    if "macos" in args.systems:
        server = os.path.join(args.out, "server_mac")
        shutil.rmtree(server, ignore_errors=True)
        shutil.copytree(os.path.join(built, "macos"), server)
        for name in ("start_server.command", "backup.sh"):
            shutil.copy(os.path.join(ROOT, "deploy", name), server)
    for system in players:
        run = title + (".app/Contents/MacOS/" + title if system == "macos" else ".exe")
        publish(os.path.join(built, system), os.path.join(args.out, "release"), system, args.version, run)
    if players:
        export(args, os.path.join(ROOT, "launcher"), title + " Launcher", "launcher", os.path.join(args.out, "launcher"),
               lambda text: re.sub(r'release_url=".*"', f'release_url="{args.url}"', text), players)


if __name__ == "__main__":
    main()
