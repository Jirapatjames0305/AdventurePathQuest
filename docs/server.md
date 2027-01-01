# The online server

One program runs the whole online game: logins, towns, everybody's own maps, parties, monsters, rewards and stalls. Players' games only show it; they can't change their own gold or items. It is the same project, started with `--headless -- --server`.

| What | Where |
|---|---|
| Accounts, heroes, sales | `/var/lib/frontier/server.db` (SQLite) |
| Passwords | Only salted hashes, in the same file |
| The server's identity | `server.key` (secret) and `server.crt` (goes into the players' game) in the same folder |
| Backups | `/var/lib/frontier/backups`, every night at 04:00, kept 14 days |
| Program | `/opt/frontier`, service `frontier`, UDP port 24565 |

## What is needed

A Linux server, Ubuntu 22.04 or newer or Debian 12 or newer, **x86-64** (the database add-on has no ARM version), with a fixed address and UDP port 24565 open. Web hosting can't run it, and neither can services that only take HTTP, such as Cloudflare Workers.

## First time

1. Build the server: `python tools/build_release.py --version <version> --systems linux --url <any https address> --godot <Godot> --templates <folder with linux_release.x86_64 too> --out <folder>`
2. Copy `<folder>/server` to the server and run `sudo ./setup.sh` in it.
3. Open UDP 24565 in the hosting company's own firewall.
4. Copy **only** `/var/lib/frontier/server.crt` back.
5. Build the players' game with `--server <address> --cert <server.crt>` (see [launcher.md](launcher.md)). The address and the certificate are then part of the game, and players just log in.

A domain name as address is better than a number: the server can move without a new build.

## Later

| To | Do |
|---|---|
| Update | Build, copy, run `setup.sh` again: it makes a backup first. When `Net.PROTOCOL` has changed, publish the players' release at the same time: old games are turned away |
| See whether it runs | `systemctl status frontier`, `journalctl -u frontier -f` |
| Back up now | `sudo /opt/frontier/backup.sh` |
| Put a backup back | `systemctl stop frontier`; delete `server.db`, `server.db-wal` and `server.db-shm`; copy the backup's three files to `/var/lib/frontier`, owned by `frontier`; `systemctl start frontier` |

The backups lie on the same machine: copy them somewhere else regularly, or a lost server means lost heroes. They hold names and password hashes, so keep them private.

## Not done yet

- A forgotten password can't be reset: accounts have no e-mail address.
- Not tried with many players or over a slow line.
- The players' names and heroes are personal data: players need a privacy notice before a public launch.
