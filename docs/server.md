# The online server

One program runs the whole online game: logins, towns, everybody's own maps, parties, monsters, rewards and stalls. Players' games only show it; they can't change their own gold or items. It is the same project, started with `--headless -- --server`.

| What | Where |
|---|---|
| Accounts, heroes, sales | `/var/lib/frontier/server.db` (SQLite) |
| Passwords | Only salted hashes, in the same file |
| The server's identity | `server.key` (secret) and `server.crt` (goes into the players' game) in the same folder |
| Backups | `/var/lib/frontier/backups`, every night at 04:00, kept 14 days |
| Program | `/opt/frontier`, service `frontier`, UDP port 24565 |

## On a Mac at home, for free

For playing with friends. The server is open only while the Mac is on and its window is open.

1. Build with `--systems macos`; `<folder>/server_mac` is the server. Double-click `start_server.command` in it. Close the window or press Ctrl+C to stop.
2. Heroes are in `~/Library/Application Support/THE FRONTIER Server`. They survive an update: stop the server, replace the `server_mac` folder, open it again.
3. Backups are made at every start and every 6 hours and kept 14 days, in `backups` in the same folder. They lie on the same disk: copy them to another one now and then.
4. The server only listens to programs on the same Mac. [playit.gg](https://playit.gg) brings the players in, free, with an account whose e-mail is confirmed: put `playitd` from `playit-macos-universal.tar.gz` of its [official releases](https://github.com/playit-cloud/playit-agent/releases) in the folder of 2, and its key in `playit.secret` there (`playit claim generate`, `url`, `exchange`; the last line of the last one is the key, secret like a password). On the website make a tunnel: custom UDP, 1 port, local address `127.0.0.1`, port 24565. `start_server.command` then opens and closes playit with the server.
5. Copy `server.crt` (never `server.key`) from the folder in 2 and build the players' game with `--server <tunnel address>:<port> --cert <server.crt>`.

- The Mac stays awake while the server runs, but closing a laptop's lid still puts it to sleep.
- Through a tunnel all players may seem to come from one address. Then the limit of 10 logins a minute (`Net.MAX_TRIES`) counts for everybody together.
- Measured through playit on 2027-01-02, from the same house (so the home line counts twice): 130 to 260 ms there and back, 3 to 5 % lost packets, about 8 s to log in; one of eight logins didn't get through and had to be tried again. Three players at once worked. Nobody has tried it from another house yet.
- playit's programs carry no Apple signature: compare the SHA-256 with the one GitHub shows.
- To move to a rented server, copy `server.db`, `server.key` and `server.crt` there while the server is stopped.

## On a rented server

A Linux server, Ubuntu 22.04 or newer or Debian 12 or newer, **x86-64** (the database add-on has no ARM version), with a fixed address and UDP port 24565 open. Web hosting can't run it, and neither can services that only take HTTP, such as Cloudflare Workers.

### First time

1. Build the server: `python tools/build_release.py --version <version> --systems linux --url <any https address> --godot <Godot> --templates <folder with linux_release.x86_64 too> --out <folder>`
2. Copy `<folder>/server` to the server and run `sudo ./setup.sh` in it.
3. Open UDP 24565 in the hosting company's own firewall.
4. Copy **only** `/var/lib/frontier/server.crt` back.
5. Build the players' game with `--server <address> --cert <server.crt>` (see [launcher.md](launcher.md)). The address and the certificate are then part of the game, and players just log in.

A domain name as address is better than a number: the server can move without a new build.

### Later

| To | Do |
|---|---|
| Update | Build, copy, run `setup.sh` again: it makes a backup first. When `Net.PROTOCOL` has changed, publish the players' release at the same time: old games are turned away |
| See whether it runs | `systemctl status frontier`, `journalctl -u frontier -f` |
| Back up now | `sudo /opt/frontier/backup.sh` |
| Put a backup back | `systemctl stop frontier`; delete `server.db`, `server.db-wal` and `server.db-shm`; copy the backup's three files to `/var/lib/frontier`, owned by `frontier`; `systemctl start frontier` |

The backups of a rented server lie on the same machine: copy them somewhere else regularly, or a lost server means lost heroes. They hold names and password hashes, so keep them private.

## Not done yet

- A forgotten password can't be reset: accounts have no e-mail address.
- Not tried with many players or over a slow line.
- The players' names and heroes are personal data: players need a privacy notice before a public launch.
