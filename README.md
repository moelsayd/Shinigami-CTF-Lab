# Shinigami CTF Lab

Offline, dependency-light offensive-security labs for one machine: your own phone
(Termux), your own laptop, your own VM. No cloud, no internet after setup, no
Docker, no virtualisation.

110 labs on five levels. A final exam sits past the last level; it is not part of
this repository.

<!-- LEVELS:START -->
| Level | Rooms | Points | Exam | What it trains |
|---|---|---|---|---|
| Easy | 18 | 4,500 | room18_final_exam | enumeration, default creds, LFI, exposed files |
| Medium | 23 | 13,800 | room36_medium_final | JWT, SSRF, SQLi, upload, chaining |
| Medium-Advanced | 22 | 25,300 | room55_final_exam | logic flaws, NoSQLi, pivoting, blind inference, races |
| Hard | 26 | 52,000 | room80_capstone_final | enterprise ambiguity, desync, deserialisation, kid injection |
| Elite | 21 | 68,250 | e4_elite_exam | no brief: CI/CD, chat leaks, recon, tenant isolation, identity, network, defense ops |
| **total** | **110** | **163,850** | | |
<!-- LEVELS:END -->

## Install

```bash
pkg install -y python git curl netcat-openbsd sqlite
git clone https://github.com/moelsayd/Shinigami-CTF-Lab ~/ctf-labs
cd ~/ctf-labs
./labctl doctor                          # checks python, tools, disk, rooms
./labctl                                 # interactive menu (same as launcher.sh)
```

`launcher.sh` still works; it now just runs the engine.

## Use

```
labctl                       interactive menu
labctl rooms                 every room, solved / locked / open
labctl info  room61          briefing, tasks, live ports
labctl start room61          start the target (ports are picked fresh each time)
labctl status                what is running and on which port
labctl hint  room61          take the next hint (costs points)
labctl submit room61 THM{..} submit the flag
labctl score                 scoreboard
labctl stop                  stop the target
```

Rooms unlock in order. `labctl ungate` opens everything for practice.

## How the flags work

**No flag is shipped in this repository.** Every flag is derived from
`~/.shinigami-labs/install.key`, generated on your machine at first run. Read the
source all you like; the flag you need does not exist until your install creates
it. `progress.json` is signed with the same key, so editing it by hand is
rejected instead of counting as progress.

Rooms run from a private copy: the engine copies a room to
`~/.shinigami-labs/runtime/<room>`, swaps in your flag, picks free ports, and runs
it there. Your repository stays clean and restarts are reproducible.

## What is not in this repository

This is the training build. It ships the labs and the services, not the answers:

- no `solve.py` and no `WRITEUP.md` for any room
- no flags, keys or per-install material
- no final exam, and no solution or writeup for one

The full build, with the intended path for every room, stays with the author. Work
the labs yourself; that is the whole point.

## Safety

Everything binds to 127.0.0.1 and is meant for your own machine and your own
practice only. Do not expose these services on a network. Some rooms deliberately
run vulnerable code; that is the point, and it is why they stay local.

## Docs

- `PURPOSE.md` - what the platform is for, what each level gives a learner, when a level is complete
- `LEVEL-DESIGN.md` - the pattern: 18-21 labs per level, one idea per lab, a comprehensive exam at the end
- `STANDARD.md` - the rules a room has to meet to count as a lab
- `ARCHITECTURE.md` - how the engine, manifests, flags and ports work
- `docs/LADDER.md` - every room in order, generated from the manifests

## License

MIT. See `LICENSE`.
