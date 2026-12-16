# The room - one log, five views

**The law, five lines.** Rooms are views of one append-only log, never five files of their own. Nothing is copied from
one room to another: a room is a filter over `log.jsonl`. Every entry carries its evidence in `refs`, and an entry
without a commit, a message id or a url is not written. An entry that says nothing new is not written. The only way one
room asks another for something is the `needs` field, written as `room:actor`.

`log.jsonl` is the record. `rooms/*.md` are the charters: what belongs in a room, what never does, who reads it, and
what "done" means there. `_shared/room/bin/room.py` is the only writer, run from the repository root as
`python3 _shared/room/bin/room.py`.

```
python3 _shared/room/bin/room.py add --room bounty --actor landing --did "..." --found "..." --needs bounty:api --refs "commit:abc1234"
python3 _shared/room/bin/room.py read --room bounty -n 20
python3 _shared/room/bin/room.py needs
python3 _shared/room/bin/room.py add --answer N-001 --actor projects --did "committed the manifest from the run behind results/metrics.json" --refs "commit:abc1234"
```

A need is never edited closed. `needs` prints the open ones with an id, and answering one appends a line that names it.
A need may only name one of the five rooms and an actor in `actors.txt` or the agent roster; anything else is refused
rather than written.

`_shared/ROOM.md`, written earlier on 2026-12-11, is superseded by this log. It stays where it is because entries point
at it; do not add to it.
