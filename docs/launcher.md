# Launcher, updates and releases

Players download only the launcher. It looks for the game, installs it, and checks for an update every time it opens.

| What it finds | What the player sees |
|---|---|
| No game | **Install**, with the size |
| A newer release | The update downloads by itself, then **Play** |
| The newest release | **Play** |
| No connection, game installed | **Play** (the game server still turns away a version whose `Net.PROTOCOL` is too old) |
| Files missing or damaged in size | Repairs itself: downloads the broken parts only |

The launcher is a Godot project of its own in `launcher/` and is not part of the game's export. `patcher.gd` does the work, `launcher.gd` is the window.

## How an update works

- `tools/build_release.py` cuts every file of the game into pieces of about 1 MB, named by their SHA-256, and writes one list per system (`macos.json`, `windows.json`). Pieces that the release before didn't have go into one new pack (`pack-<id>.bin`) per system; the list says where in which pack each piece lies. Where to cut follows from the content, so a change moves only the cuts next to it.
- The launcher downloads only pieces it doesn't have, each as a part of its pack (an HTTP range request), checks each against its name, builds the new version beside the old one and swaps the folders at the end. A download that stops carries on next time; the old game stays whole until the swap.
- Mac and Windows share most pieces, as the game's data is the same file.

Measured on 2027-01-01: the whole game is 159 MB to download on a Mac and 136 MB on Windows; a patch that changes one line of script is about 10 MB on a Mac.

## Making a release

```
python tools/build_release.py --version 0.1.0 --url https://<where the files will be> \
    --godot <Godot> --templates <folder with macos.zip and windows_release_x86_64.exe> --out <folder outside the project>
python tools/test_launcher.py <Godot>
```

1. To play online, add `--server <address> --cert <server.crt>` ([server.md](server.md)); without them the game looks for a server on the player's own computer. Python needs numpy. The templates are the official export templates of the same Godot version.
2. Put it on GitHub Releases, always under the one tag `live`, so that the address stays `https://github.com/<owner>/<repo>/releases/download/live` (the `--url` of the build). The packs go first and the lists last:
   ```
   gh release create live --title "THE FRONTIER" --notes "Game files for the launcher"   # only the first time
   gh release upload live <the new pack-*.bin files>
   gh release upload live macos.json windows.json --clobber
   ```
   Never delete a pack that a list still names. The repository must be public, or the launcher can't read the files.
3. Give players what is in `launcher/` once, zipped per system; on a Mac use `ditto -c -k --keepParent "THE FRONTIER Launcher.app" launcher_mac.zip`, which keeps the signature. The players' guide is [guide/install_th.html](guide/install_th.html), one file with its pictures and fonts inside: its download links point to `launcher_windows.zip` and `launcher_mac.zip` in the same release; after a change print it from a browser to `install_th.pdf` (A4, background graphics on). The address is built into it, so choose one that can stay.
4. Keep the `--out` folder between releases, `release/` and `stage/` above all: without them the next patch is bigger.

## Before players get it

- **Where to host:** GitHub Releases: free, no limit on traffic, up to 1000 files of 2 GB each. Ours is public since 2027-01-02, version 0.2.1. Any other web server must use https and support range requests.
- **Signing:** without an Apple Developer ID and notarization, and a Windows certificate, both systems warn players that the program is from an unknown maker.
- **Windows:** the files are built but have not been run on a Windows computer.
- The launcher trusts its web address. Signing the lists with a key of our own would also protect players if the host is broken into.
- The launcher can't update itself: raise `FORMAT` in both files and it asks players to download the new one.
- `launcher/theme.tres` is a copy of `themes/frontier_theme.tres`. The icon is a copy of `icon.png`. The background is the user's own picture, from a screenshot of 910 × 594 enlarged with [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) (`realesrgan-x4plus-anime`).
