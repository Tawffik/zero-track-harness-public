# Corrected queue path-check tables (head: `main`)

The `checked_path` column is the exact path read from each queue row's `out`, under `programmes/`. A file exists means the exact output path is a file at `main`. The one exception is called out as a directory, not treated as a file.

## Cloudinary

| id | out | state | claimed_by | since | register | path_exists_at_head | checked_path |
|---|---|---|---|---|---|---|---|
| Q-cloudinary-01 | programmes/cloudinary/RECON.md | done | cld mediaflows | 2026-12-12T10:32+02:00 |  | yes | programmes/cloudinary/RECON.md |
| Q-cloudinary-02 | programmes/cloudinary/PATHS.md | done | cld mediaflows | 2026-12-12T10:32+02:00 |  | yes | programmes/cloudinary/PATHS.md |
| Q-cloudinary-03 | programmes/cloudinary/FUZZING.md | done |  |  | programmes/cloudinary/FUZZING.md | yes | programmes/cloudinary/FUZZING.md |
| Q-cloudinary-04 | programmes/cloudinary/ATTEMPTS.md | done |  |  | programmes/cloudinary/ATTEMPTS.md | yes | programmes/cloudinary/ATTEMPTS.md |
| Q-cloudinary-05 | programmes/cloudinary/JS-READ.md | done |  |  | programmes/cloudinary/JS-READ.md | yes | programmes/cloudinary/JS-READ.md |
| Q-cloudinary-06 | programmes/cloudinary/TARGET-MODEL.md | done | cld signature | 2026-12-12T10:32+02:00 |  | yes | programmes/cloudinary/TARGET-MODEL.md |
| Q-cloudinary-07 | programmes/cloudinary/SERVICES.md | done |  |  | programmes/cloudinary/SERVICES.md | yes | programmes/cloudinary/SERVICES.md |
| Q-cloudinary-08 | programmes/cloudinary/TRUST-BOUNDARIES.md | done | the one that started as "cloud settings" | 2026-12-12T10:37+02:00 |  | yes | programmes/cloudinary/TRUST-BOUNDARIES.md |
| Q-cloudinary-09 | programmes/cloudinary/CHAINS.md | done | the CHAINS lane | 2026-12-12T10:37+02:00 |  | yes | programmes/cloudinary/CHAINS.md |
| Q-cloudinary-10 | programmes/cloudinary/ATTACK-CHAINS.md | done |  |  |  | yes | programmes/cloudinary/ATTACK-CHAINS.md |
| Q-cloudinary-11 | programmes/cloudinary/LIFECYCLE.md | done |  |  |  | yes | programmes/cloudinary/LIFECYCLE.md |

Result: 11/11 exact output paths are files at `main`; all states correct to `done` under the instructed file-exists rule. The old narrative below the table is contradicted by the corrected table and should be removed or replaced with a generated “all checked” note.

## Aiven

| id | out | state | claimed_by | since | register | path_exists_at_head | checked_path |
|---|---|---|---|---|---|---|---|
| Q-aiven-01 | programmes/aiven/RECON.md | open |  |  | no live lane covers this step | no | programmes/aiven/RECON.md |
| Q-aiven-02 | programmes/aiven/PATHS.md | done |  |  |  | yes | programmes/aiven/PATHS.md |
| Q-aiven-03 | programmes/aiven/FUZZING.md | done |  |  | no live lane covers this step | yes | programmes/aiven/FUZZING.md |
| Q-aiven-04 | programmes/aiven/ATTEMPTS.md | done |  |  | no live lane covers this step | yes | programmes/aiven/ATTEMPTS.md |
| Q-aiven-05 | programmes/aiven/JS-READ.md | done |  |  | no live lane covers this step | yes | programmes/aiven/JS-READ.md |
| Q-aiven-06 | programmes/aiven/TARGET-MODEL.md | done |  |  |  | yes | programmes/aiven/TARGET-MODEL.md |
| Q-aiven-07 | programmes/aiven/SERVICES.md | done |  |  | no live lane covers this step | yes | programmes/aiven/SERVICES.md |
| Q-aiven-08 | programmes/aiven/TRUST-BOUNDARIES.md | done |  |  | no live lane covers this step | yes | programmes/aiven/TRUST-BOUNDARIES.md |
| Q-aiven-09 | programmes/aiven/CHAINS.md | done |  |  |  | yes | programmes/aiven/CHAINS.md |
| Q-aiven-10 | programmes/aiven/ATTACK-CHAINS.md | done |  |  |  | yes | programmes/aiven/ATTACK-CHAINS.md |
| Q-aiven-11 | programmes/aiven/LIFECYCLE.md | done |  |  |  | yes | programmes/aiven/LIFECYCLE.md |
| Q-aiven-12 | programmes/aiven/findings/klaw-cross-tenant/ | open |  |  |  | directory, not a file | programmes/aiven/findings/klaw-cross-tenant/ |

Result: one missing output file (Q-aiven-01); its previous claimant `aiven surface` is stale and cleared in the corrected table. Q-aiven-02 through Q-aiven-11 have files and are `done`. Q-aiven-12's `out` names a directory, not a file, so it remains `open`; the report inside the directory does not make the exact output path a file. The old narrative is superseded by this table.
