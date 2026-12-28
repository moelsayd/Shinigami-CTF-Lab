# Architecture

## The engine

`labctl` is one Python 3 file, standard library only. It is the only thing that
starts, stops, scores or unlocks anything. `launcher.sh` is a two-line wrapper.

State lives outside the repository, under `~/.shinigami-labs` (override with
`LABS_HOME`):

```
install.key    32 random bytes, 0600, created on first use
progress.json  points, hints used, attempts, completion times
state.json     the room that is running now, its ports and pids
runtime/<id>/  a throwaway copy of the room, with this install's flag inside
logs/<id>.<svc>.log
```

## Room manifests

Every room has a `room.json`. Nothing about a room is hardcoded in the engine.

```json
{
  "id": "e2_double_spend",
  "title": "Double Spend",
  "level": "Elite",
  "order": 77,
  "points": 1000,
  "type": "native",
  "scenario": "one paragraph the learner reads first",
  "skills": ["race condition", "TOCTOU"],
  "ports": {"web": 0},
  "services": [{"name": "web", "cmd": ["python3", "services/wallet.py"], "port": "web"}],
  "health": [{"port": "web", "path": "/health"}],
  "hints": ["...", "...", "..."],
  "hint_penalty": 10,
  "writeup": "WRITEUP.md"
}
```

- `type: native` - the engine runs `services` itself (new labs).
- `type: legacy` - the engine runs the room's own `start.sh` / `stop.sh`
  (the 75 original rooms), after rewriting their fixed ports.
- `ports: {"web": 0}` means "pick a free port". A number means "this is the port
  the room was written for"; the engine still moves it and rewrites every
  reference in the copy, which is how the old fixed-port rooms stop colliding.

## Flags

`flag_for(room)` = `THM{` + HMAC-SHA256(install.key, "flag:" + room id) + `}`,
truncated to the same length as the flag the room shipped with.

Same length matters: it lets the engine replace the shipped flag byte-for-byte
inside SQLite databases, ZIP archives and APKs, not only in text files. That is
why 11 database-backed rooms and 5 archive-backed rooms still work while shipping
no answer.

At start the engine:

1. copies the room to `runtime/<id>`
2. rewrites archives member-by-member, then replaces the old flag bytes everywhere
3. fills `@@FLAG@@`, `@@ROOM@@`, `@@PORT_<NAME>@@` tokens
4. moves the room's old fixed ports to the allocated ones
5. runs `setup.sh` if the room has one (used to build artifacts git cannot carry)
6. starts the services (or the room's `start.sh`) with `LAB_FLAG`, `LAB_PORT_*`
   and `LAB_ROOM_DIR` in the environment
7. waits for the declared health checks before reporting success

## Progress, hints, gating

Progress is JSON, not a colon file: points, hints used, attempts, timestamp.
Each hint costs `hint_penalty` percent of the room's value, floored at 20%.
A room unlocks when every earlier room in its level is solved; a level unlocks
when the previous level's last room is solved.

## Adding a room

1. make `labs/<id>/`
2. add `services/` that read `LAB_FLAG` and `LAB_PORT_WEB` from the environment
3. write `room.json` (native, ports `{"web": 0}`, a `/health` endpoint)
4. write `WRITEUP.md` and a `solve.py` that proves it is solvable
5. `labctl doctor` and `python3 tests/test_elite.py`
