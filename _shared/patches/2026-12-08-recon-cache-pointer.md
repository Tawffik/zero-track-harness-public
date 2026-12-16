# Patch: the cache question reaches recon, 2026-12-08

One line, in the playbook a recon lane actually reads. You asked for it after the forwarded-host row, and it is the same
defect one stage earlier: the cache question is now in `METHOD.md` S5 and in `knowledge/CACHE-DESYNC.md`, and a lane that
builds the host list never meets either until it is already sweeping.

Read at HEAD on 2026-12-08, 19:12 EET. Not applied by the lane that wrote it.

```
file:      playbooks/recon.md
anchor:    And the count: hosts found
           by each technique separately, so the next lane can tell which one earned its hour.
replace:   the same sentence with one clause added, as below.
why:       field 13 is what a recon lane writes down per host, and the edge's own cache headers are visible at recon with no
           request the lane would not already send. The line names the stage that measures it (S5) and the file that holds
           the shapes (CACHE-DESYNC.md), so recon records the question and does not try to answer it: a canary sent from
           recon would be a request against a target before the sweep, which is not this playbook's job.
```

The replacement sentence:

> And the count: hosts found by each technique separately, so the next lane can tell which one earned its hour. And, for
> every host whose response carries the edge's own cache headers (`age`, `x-cache`, `cf-cache-status`, `x-served-by`), one
> line on the cache question: does the origin build an absolute URL, a `Location` or a cookie domain from a header the edge
> does not key on. It is not a finding at recon and it is not measured here; it is the input to the cache-key field in
> `_knowledge/METHOD.md` S5, and the shapes and the close are in `_knowledge/classes/knowledge/CACHE-DESYNC.md`.

It rides in the same commit as the forwarded-host set if that has not landed; on its own it changes nothing else in the
file.
