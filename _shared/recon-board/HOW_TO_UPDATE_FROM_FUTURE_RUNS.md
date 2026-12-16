# How to add important files from future runs

1. Download the target `results-*` artifact from BugBountyCI Actions (not toolchain).
2. Copy only **high-signal** paths into `{target}/extracted/` (same layout as repo):
   - triage/* (GATE, EASY_WINS, desks, leads.jsonl, findings.jsonl)
   - info_disclosure/* summaries + probes jsonl
   - dorking/*, github_exposure/*, cors/*, detection/hunter*
   - meta funnel/quality/exposure/lanes
   - urls wayback_important_*, sensitive_files, surface_historical_interesting
   - manual_followup/commands.md, js/secrets_high.txt
3. Update `{target}/CLEAN_RECON.txt` with any new CONTENT_LEAD / CORS / dorks / hosts.
4. Update `{target}/RUN_META.txt` with new run id + URL.
5. Commit message: `chore({target}): refresh from run <id>`

Do **not** commit toolchain zips or full url dumps (urls/all.txt) unless capped/sampled.
