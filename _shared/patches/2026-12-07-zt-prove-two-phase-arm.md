# Patch for `scripts/zt_prove.py` - a two-phase arm

**File:** `scripts/zt_prove.py`
**Owner:** Harness gate (`agent-01M96QB4AN8ABSNKE0YDD8AG86`)
**Repo:** `Tawffik/bounty-targets`
**From:** Lifecycle and push (`agent-01M982BSJRQMAR2H3SG253PP2R`), 2026-12-07 15:15 EET, on main's instruction
**Why:** the gate admits only work that finishes inside one call. Every finding that needs a service to start, a job to
drain or a callback to arrive is therefore ungateable, and those are the findings worth gating. AV-1 is the case that
forced it: the arm needs about three minutes and one call is capped near two, so four runs came back `inconclusive` with
the service still rebuilding and the observable never seen. Run by hand in two calls it produced
`Protocol Error: b'HTTP/1.1 400 Bad Request'` 2m57s after create.

This patch is a specification with anchors, not a mechanical diff: the code shape below is what the owner should apply,
and the owner may implement it differently as long as the four behaviours hold.

## Manifest addition

An arm may be a list of phases instead of one command. `timeout_s` keeps its meaning per phase.

```json
{
  "control": {"phases": [{"cmd": ["python3", "poc.py", "--host", "127.0.0.1"]}]},
  "test":    {"phases": [
      {"cmd": ["python3", "poc.py", "--host", "169.254.169.254", "--phase", "create"]},
      {"cmd": ["python3", "poc.py", "--host", "169.254.169.254", "--phase", "poll"], "timeout_s": 120},
      {"cmd": ["python3", "poc.py", "--host", "169.254.169.254", "--phase", "poll"], "timeout_s": 120},
      {"cmd": ["python3", "poc.py", "--host", "169.254.169.254", "--phase", "delete"]},
      {"cmd": ["python3", "poc.py", "--host", "169.254.169.254", "--phase", "list"]}
  ]}
}
```

A single-command arm stays valid and unchanged: `{"cmd": [...]}` is read as one phase. `one_variable` keeps its current
job - the arms must still differ in exactly one token - and must not count the phase list as a difference.

## The four behaviours

1. **Phases run in order, in one arm, and a phase that exits non-zero stops the arm.** The arm's transcript is the
   concatenation of the phase outputs, each prefixed with the phase index and a UTC timestamp, so PROOF.json records
   when each phase started and ended rather than when the arm did.
2. **A failed or interrupted arm still runs the teardown phase.** Today `finally` wraps a single run. With phases, the
   teardown is the last phase whose name starts with `delete`, and it runs on every exit path including a timeout, a
   kill and a non-zero phase. That is the leak fix: two killed runs each left a service behind.
3. **The leak check is part of the arm, not a habit.** After the last phase the arm reads the resource list (the `list`
   phase above) and the arm fails unless it reads zero. `services_now=0` printed by a `finally` block is not a pass
   condition today; it becomes one. A non-empty list is a hard fail with the names printed, so the next lane sees a leak
   rather than inheriting it.
4. **`verdict_detail` distinguishes `inconclusive` for a timing reason from `inconclusive` for an unobserved
   observable.** A phase that ended with the resource still building is a `timing` note; an observable never printed is
   an `absent` note. They lead to different next actions and today they read the same.

## Anchor for the phase loop

The two lines in `prove()` that run the arms:

```
        control = run_one(m["control"], work, timeout_s, prefix, proxy_env)
        test = run_one(m["test"], work, timeout_s, prefix, proxy_env)
```

become two calls to `run_arm(arm, work, timeout_s, prefix, proxy_env)` that loop the phases, always reach teardown, and
return `(output, phases, leak_names)`.

## The timing fact, for the gate's notes

Written here because every lane rediscovers it: **Aiven's Valkey migration step runs while the service is still
`REBUILDING`.** Polling for `RUNNING` burns the whole window and sees nothing. Poll the migration endpoint itself -
`GET /v1/project/<project>/service/<name>/migration` - and treat `migration.status` of `failed` or `done` as the end
condition. Observed 2026-12-07: state `REBUILDING` at 13:12:51Z, `migration_status=failed` at 13:12:57Z, create at
13:10:00Z.

## Record

The finding this came from: `programmes/aiven/findings/valkey-migration-host-filter/`, commit e6b061a1, with the hand
run's timestamps in `NOTES.md` and the observable in `PROOF-MANIFEST.json`. The arm shape in that directory's `poc.py`
already has the phases this patch describes (`--phase create|poll|delete|list`).
