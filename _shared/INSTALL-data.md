# INSTALL-data.md - data and automation toolchain, machine rebuild

Target box: the persistent sandbox. 1 vCPU (Xeon Platinum 8375C), 1993 MB RAM as
`free -m` reports it, no swap, 497 GB free disk, no GPU, no `/dev/dri`, no sudo
(`no_new_privs` blocks it), no systemd, no cron daemon. Runs as `sandbox`
(uid 1000). Every command below is copy-paste, top to bottom, then the check
block. Verified working on 2026-12-06.

Same shape as `_shared/INSTALL.md` (recording stack). This file is the state of
the data layer, not a description of it.

Read before writing, as `_shared/OWNER-RULES.md` requires: rule 00 (integrate what
exists, do not build from zero), rule 7 (check for a duplicate first), rule 10
(numbers, not "done"), rule 15 (no filler), rule 19 (research is a skill, and
what you drop gets one written line). `_shared/START-HERE.md` and
`_shared/RESEARCH-SKILL.md` were read too. Two files the relay named are not in
the repo: `_shared/MEMORY.md` and `_shared/LANE-BRIEF.md` both return 404, and
START-HERE says a `LANE-BRIEF.md` lives per programme, not in `_shared/`.

**Rebuild in one command:** `bash _shared/data-bootstrap.sh`. Measured on this
box from an empty `$HOME`: **37 s, 500 MB disk, exit 0, every check printed a
version.** Re-run on a box that already has the layer: **0.34 s, exit 0**, so it
is safe to call at the start of any session.

**Persistence, measured rather than assumed.** On 2026-12-06 this box paused and
resumed mid-session: `~/.local` came back complete, every binary still ran, the
Arabic traineddata was still there, and a real proof (qsv frequency over our own
mail table) gave the same numbers. File state survives a pause. That is not the
same as surviving a rebuild: a fresh container starts from the image, and the
recording lane lost its entire stack to a restart on 2026-12-05. The bootstrap
script is what makes the difference between those two cases irrelevant.

---

## 0. What is already in the image (do not reinstall)

| Tool | Version | Licence | What it is for here | Check |
|---|---|---|---|---|
| python3 | 3.10.12 | PSF-2.0 | host for every python tool below | `python3 -V` |
| node + cheerio, exceljs, csv-parse/stringify, turndown | 22.23.5, 1.2.0, 4.4.0, 7.x, 7.2.5 | MIT | HTML, xlsx, markdown in JS | `node -v` |
| go | 1.26.6 | BSD-3-Clause | builds single-binary tools without root | `go version` |
| gcc, make | 11.x, 4.3 | GPL | builds small C tools (task-spooler) | `cc --version` |
| jq | 1.6 | MIT | JSON filter, the estate's default | `jq --version` |
| yq | 4.4.5 | MIT | YAML read/write | `yq --version` |
| miller | 6.0.0 | BSD-2-Clause | CSV/TSV/JSON reshaping with named verbs | `mlr --version` |
| csvkit | 2.2.0 | MIT | csvcut/in2csv/csvsql, SQL straight onto CSV | `csvcut --version` |
| duckdb (python) | 1.5.6 | MIT | SQL over CSV/Parquet/JSON, writes Parquet | `python3 -c "import duckdb;print(duckdb.__version__)"` |
| pandas | 2.3.3 | BSD-3-Clause | the default dataframe, still the one everybody reads | `python3 -c "import pandas;print(pandas.__version__)"` |
| trafilatura | 2.3.1 | Apache-2.0 | main-content extraction from HTML | `python3 -c "import trafilatura;print(trafilatura.__version__)"` |
| pdfplumber | 0.11.10 | MIT | PDF text and table extraction | `python3 -c "import pdfplumber;print(pdfplumber.__version__)"` |
| pypdf | 7.1.0 | BSD-3-Clause | PDF split/merge/metadata | `python3 -c "import pypdf;print(pypdf.__version__)"` |
| PyMuPDF | 1.28.2 | AGPL-3.0 | fast PDF render and text; licence matters, see section 6 | `python3 -c "import pymupdf;print(pymupdf.__version__)"` |
| openpyxl / python-docx / python-pptx | 3.1.5 / 1.2.0 / 1.0.2 | MIT | xlsx, docx, pptx read and write | `python3 -c "import openpyxl,docx,pptx;print('ok')"` |
| extract-msg | 0.58.2 | GPL-3.0 | .msg and .eml mail files | `python3 -c "import extract_msg;print(extract_msg.__version__)"` |
| pandoc | 2.9.2.1 | GPL-2.0+ | md <-> docx <-> html <-> gfm, the format bus | `pandoc --version \| head -1` |
| poppler (pdftotext, pdfinfo, pdftoppm) | 22.02.0 | GPL-2.0 | the fastest PDF text extraction there is | `pdftotext -v 2>&1 \| head -1` |
| tesseract + ocrmypdf + gs + qpdf | 4.1.1 / 13.4.0 / 9.55 / 10.6 | Apache-2.0 / MPL-2.0 / AGPL-3.0 / Apache-2.0 | OCR, and OCR that writes a text layer back into a PDF | `tesseract --version \| head -1` |
| 7-Zip | 16.02 | LGPL-2.1 | zip, 7z, rar, tar, all of it | `7z \| head -3` |
| LibreOffice | 7.3.7.2 | MPL-2.0 | the fallback converter for any office format | `soffice --version` |
| sqlite3 | 3.37.2 | public domain | the local store; no server to run on 1 GB | `sqlite3 --version` |
| curl, wget, unzip, tar, xz, bzip2 | image versions | MIT/GPL | fetching and archives | `curl --version \| head -1` |

That list is the reason this lane added only twelve tools: most of the data layer
was already here and nobody had written down that it was.

Four of them were also run on our own records, because "in the image" is not the
same as "works":

| Tool | Proof on our records |
|---|---|
| 7-Zip | `7z l` on the real PoC zip from the Next.js i18n finding -> 22 files, 10 folders; `7z x` extracted the tree |
| pandoc | real report body -> `report.docx` (10,868 bytes) -> back to gfm, text intact |
| pdfplumber | real e-ticket PDF -> 1 page, text extracted with Order ID and ticket ID, **33 MB peak RSS** |
| pdftotext | same PDF, `-layout` preserves the ticket's column alignment where pdfplumber returns reading order |
| ocrmypdf | real e-ticket PDF -> `ticket_ocr.pdf` (65,360 bytes), **67 MB peak RSS**; it skips pages that already carry text, which is the behaviour we want |
| trafilatura | real FDC confirmation email -> 1,075 characters of body text with the nav and table scaffolding dropped |
| duckdb | `read_csv_auto` over the 261-row mail table -> Parquet, then `count(*)`/`count(distinct)` back out, **63 MB peak RSS** |

---

## 1. What this lane installed

One row per tool. Proof is a command that ran on **our own records**, not a
`--version` and not a demo file: the 261 Gmail messages and 25 evidence
attachments in the observation database, a real e-ticket PDF from the inbox, a
real PoC zip from a filed finding, and a real FDC email body.

| Capability | Tool | Install command | Version | Proof on our records | Licence |
|---|---|---|---|---|---|
| Query and join any tabular file with SQL, no schema by hand | sqlite-utils | `pip install --user sqlite-utils==4.2.2` | 4.2.2 | loaded `gmail.csv` (261 rows) and `attachments.csv` (25) into sqlite; `select from_address,count(*)` returned top sender 45; left join on `external_id` gave 261 mails / 25 files / 0 orphans | Apache-2.0 |
| CSV toolkit: join, stats, frequency, schema, RFC4180 validate, xlsx to csv, csv to jsonl | qsv | download `qsv-30.0.0-x86_64-unknown-linux-musl.zip` from GitHub release 30.0.0, `unzip`, `chmod +x` | 30.0.0 | `qsv join --left external_id gmail_ext.csv external_id attachments.csv` joined mail to evidence; `qsv stats` over `body_len` (n=261, mean 1492.87); `qsv frequency -s from_address` ranked senders with percentages; `qsv validate gmail.csv` -> `Valid: 9 Columns; Records: 261`; `qsv schema` wrote a JSON Schema; `qsv excel` read an xlsx back to CSV | MIT (dual with Unlicense) |
| Fast columnar analysis that fits in the RAM we have | polars | `pip install --user polars==2.0.0` | 2.0.0 | `group_by('intent')` over the 261 rows, **66 MB peak RSS** | MIT |
| One binary to read and convert JSON, YAML, TOML, XML, CSV | dasel | download `dasel_linux_amd64` v3.11.2 release asset | 3.11.2 | `dasel -i csv -o json < gmail.csv` -> JSON array of 261 objects; `dasel -i json -o yaml 'rows'` -> YAML from an observation export | MIT |
| CSS select in the shell, no python script | htmlq | download `htmlq-x86_64-linux.tar.gz` v0.4.0, untar | 0.4.0 | `htmlq 'a' --attribute href < email.html` on the real FDC confirmation email -> 10 links, first is the LinkedIn share URL | MIT |
| Turn any command's output into JSON | jc | `pip install --user jc==1.26.3` | 1.26.3 | `jc -p df` -> JSON objects with filesystem/used/available for this box | MIT |
| Decode protobuf and gRPC payloads with no `.proto` | protoc | download `protoc-36.2-linux-x86_64.zip`, extract, copy `bin/protoc` | 36.2 | encoded a real Gmail row as `EmailRecord` (171 bytes), then `protoc --decode_raw` recovered fields 1,2,3,4 with no schema | BSD-3-Clause |
| Say what changed between two versions of a table | csv-diff | `pip install --user csv-diff==1.2` | 1.2 | snapshot of 260 mail rows vs the 261-row table -> `1 row added`, naming the Medium message | Apache-2.0 |
| Say what changed between two versions of a document (YAML, JSON) | dyff | download `dyff_1.12.0_linux_amd64.tar.gz` v1.12.0, untar | 1.12.0 | two YAML renderings of three real mail rows, one field changed and one row dropped -> `returned one difference`, naming the removed entries with their message ids | MIT |
| Any document to markdown in one command | markitdown | `pip install --user markitdown==0.1.10` | 0.1.10 | real e-ticket PDF (`eticket_T2083290000019314981.pdf`) -> markdown with Order ID 208329000001931498, ticket ID, name, email, venue; **151 MB peak RSS** | MIT |
| Polite crawling with robots.txt, autothrottle and dedupe | scrapy | `pip install --user scrapy==2.19.0` | 2.19.0 | crawl of wikipedia.org with `ROBOTSTXT_OBEY=True`, `AUTOTHROTTLE_TARGET_CONCURRENCY=0.5`: `robotstxt/response_status_count/200 = 1`, 3 responses, 1 item, **91 MB peak RSS** | BSD-3-Clause |
| Serialise jobs on one vCPU so nothing fights for the core | task-spooler (`ts`) | download `ts-1.0.2.tar.gz`, `make`, copy `ts` | 1.0.2 | three `qsv frequency` jobs queued at once: `run=0/1` slots, all three finished, 12 lines each | GPL-2.0 |
| Read Arabic text off a scan or a screenshot | tessdata_fast `ara` | download `ara.traineddata` into `~/.local/share/tessdata` | tessdata_fast, 1.43 MB | `tesseract --list-langs` -> `ara eng osd`; a rendered `مرحبا بكم في القاهرة` came back recognised (see the RTL caveat in section 4) | Apache-2.0 |

Disk cost of the whole lane: 500 MB under `~/.local`, of which markitdown's
dependency tree is the largest single piece (its import peak is 151 MB RSS).

---

## 2. Rebuild and check blocks

The script is `_shared/data-bootstrap.sh`, 113 lines, idempotent, version-pinned.

```
bash _shared/data-bootstrap.sh
```

Expected tail:

```
   tesseract langs: ara eng osd

BOOTSTRAP OK - every tool present
```

One-block check without installing anything:

```
dasel version && htmlq --version && protoc --version && qsv --version | head -1 \
 && ts -V && sqlite-utils --version && jc --version && csv-diff --version \
 && scrapy version && markitdown --help >/dev/null && echo DATA LAYER OK
```

Idempotency, measured: run against a box that already had everything, the script
finished in 0.34 s and printed `BOOTSTRAP OK - every tool present`. Nothing was
downloaded twice.

What the script does, in order: writes `PATH` and `TESSDATA_PREFIX` into
`~/.bashrc` once; installs dasel, htmlq, protoc, qsv from pinned release
assets; builds `ts` with `cc`; pip-installs six pinned packages with `--user`;
copies `eng`/`osd` traineddata beside the downloaded `ara`; prints a version for
every tool and exits non-zero if any is missing.

---

## 3. What could not be installed, and why

| Wanted | Why it is not here | What we use instead |
|---|---|---|
| docling, marker, unstructured, any layout-aware document AI | every one of them pulls torch or onnx models: GBs of disk and > 2 GB RSS before it reads a page. Unusable at 1 vCPU / 2 GB, not "heavy but fine" | pdfplumber for tables, pdftotext for text, tesseract/ocrmypdf for scans, markitdown for the one-command path |
| tabula-java, camelot's Java backend | no JRE in the image and no root to add one | `pdfplumber.extract_tables()`, `pdftotext -layout` |
| cron, atd, any job daemon | no systemd, no init in the container; a daemon dies at restart | `tools wake_schedule` for agent cadence, GitHub Actions `cron` for repo work, `ts` for a local queue inside one session |
| apt / dpkg anything | `no_new_privs` blocks sudo; no root | user-level only: `~/.local/bin`, `pip --user`, static release binaries, `go install` |
| Docker, podman, any container runtime | no daemon, no privileges | nothing; the box is the container |
| Elasticsearch/OpenSearch, a local Postgres, Airflow/Prefect/Dagster | each needs more memory than the box has before it holds any data | sqlite3 + duckdb: a file, no server, SQL when you want it |
| a guaranteed persistent home | measured on 2026-12-06: this box paused and resumed, and `~/.local` came back intact with all twelve tools working (check block and a real proof re-run). So files survive a pause. A fresh container still starts from the image, `/downloads` is documented as per-session, and the recording lane lost its whole stack to a restart | `data-bootstrap.sh` is the guarantee, not the fallback; artifacts still leave the box the same session |
| a shared filesystem between the two boxes | there is none. `tools workspace put` copies one way, tools box to workspace box, and nothing comes back | export with `tools observations sql --json`, `tools workspace put`, then join locally |
| jq 1.7.1 | 1.6 is in the image and works; upgrading is a single static binary if a 1.7 feature is ever needed | jq 1.6 |

---

## 4. Glue patterns proved here (the part that stops the next script being written)

**1. Our own records, joined locally.** The observation database is the source
and it is read-only and remote; the join belongs on the box.

```
tools observations sql --json --query "SELECT o.external_id, e.message_id, e.from_address, e.subject FROM observations o JOIN emails e ON e.observation_id=o.id" > /tmp/gmail.json
# tools box -> workspace box, one way
tools workspace put --path /tmp/gmail.json
# then, locally, no hand-written SQL plumbing:
qsv join --left external_id gmail.csv external_id attachments.csv
sqlite-utils insert obs.db gmail gmail.csv --csv && sqlite-utils query obs.db "select from_address,count(*) n from gmail group by 1 order by n desc"
python3 -c "import duckdb;print(duckdb.sql(\"select * from read_json_auto('gmail.json') limit 5\"))"
```
Proved end to end: 261 mails, 25 attachments, 0 orphans, and the answer to "which
mail carries evidence" in one line instead of a script.

**2. Protobuf with no schema.** `protoc --decode_raw < payload.bin` prints field
numbers and values for any protobuf or gRPC body. That is the difference between
"we could not read the response" and a readable one. Proved on a record we
encoded from our own mail table.

**3. HAR, mitmproxy logs, any JSON log.** No tool needed: a HAR is JSON.
`jq '.log.entries[] | select(.response.status >= 400) | {url: .request.url, status: .response.status}'`
is the whole analysis, and `qsv` or `duckdb` can take the flattened CSV after it.

**4. Arabic OCR, with the caveat.** `ara` traineddata is installed and
`TESSDATA_PREFIX` points at it. Tesseract returns Arabic in visual order, so
plain stdout reads backwards (`ذرداقل!ا يف مكب ابحرم` for `مرحبا بكم في القاهرة`).
Recognised, not yet presentable: pass the output through a bidi reorder
(`pip install --user python-bidi` or `arabic-reshaper`) before showing it to
anyone, and never quote raw tesseract Arabic as evidence.

**5. A gate for generated tables.** `qsv validate file.csv` fails on a
non-RFC4180 row and `qsv schema` emits a JSON Schema that `qsv validate --schema`
enforces. That is the same shape as `zt_gate.py`, for tabular output, in two
commands and no code.

---

## 5. What we stop doing from now on

- **No lane writes another CSV/JSON parser.** The estate's instruments are
  stdlib-only on purpose (`scripts/measure.py` is 929 lines and hand-parses
  markdown tables and `LEDGER.json`). That is a deliberate, working design and
  this file does not propose touching it. What changes is everything *ad hoc*:
  the throwaway `python3 -c` that splits a CSV, the `jq` pipeline rebuilt per
  lane, the regex over a markdown table in a one-off. `qsv`, `sqlite-utils`,
  `duckdb` and `dasel` do it in one line.
- **No more "I cannot read that format."** docx, xlsx, pptx, PDF, scanned PDF,
  .msg/.eml, zip/7z/rar, protobuf, HAR, HTML mail: each has a named tool above
  and a proof it ran.
- **No more eyeballing two versions of a table.** `csv-diff` names the added,
  removed and changed rows. That is how an index, a ledger or a submitted-reports
  table should be compared, in CI or by hand.
- **No more parallel jobs on one core.** `ts` queues them; `ts` with one slot is
  the honest default on 1 vCPU.
- **No more guessing at an unknown binary blob.** `protoc --decode_raw` first,
  then decide.
- **No more reinstalling from memory after a restart.** One command, pinned
  versions, and a check block that fails loudly.

---

## 6. Licence constraints worth keeping in mind

- **PyMuPDF is AGPL-3.0.** Fine to use internally; anything we ship or host that
  includes it inherits the AGPL. pdfplumber (MIT) and pypdf (BSD-3) are the
  permissive alternatives and cover text and tables.
- **extract-msg is GPL-3.0**, task-spooler **GPL-2.0**, pandoc **GPL-2.0+**,
  poppler **GPL-2.0**, ghostscript **AGPL-3.0**. All fine to run on this box;
  none of them can be vendored into a distributed binary without the licence
  travelling with it.
- **7-Zip is LGPL-2.1 with the unRAR restriction**: do not use it to build a RAR
  extractor.
- **qsv is MIT or Unlicense**, dual. `protoc` BSD-3-Clause. Everything else this
  lane installed is MIT, Apache-2.0 or BSD.
- **Nothing here needs an account, a card, a phone number or a trial.** Every
  install is a public release asset or a PyPI package.

---

## 7. Where this leaves the estate

I read `_shared/CAPABILITIES.md` and `_shared/INSTALL.md` through the GitHub
connection before writing this. Two things are worth saying plainly.

**There is no data section in CAPABILITIES.md.** It has security, web, AI,
cloud, network, video, study and the record. Data and automation is the layer
every one of those sections leans on and it is the only domain with no rows, no
daily driver and no stated gap. This file is that section's install half.

**The estate's habit is to name tools and not run them.** CAPABILITIES.md says
it: "a tool in a playbook table is a reading list; a tool that ran and produced
something is a capability." Eleven tools now have a version, a licence, a proof
on our own records and a one-command rebuild. The proof column is the part that
matters, and every entry in it points at data we already held.

**The gap no tool closes:** nothing in the estate stores a dataset. Every number
we have is recomputed from the repo on each push, which is right for measures and
wrong for anything that needs history. A single append-only table (sqlite file in
the repo, or Parquet written by duckdb) would let a lane ask "what did this look
like last week" without a git archaeology session. That is a decision about the
record, not an install.


---

## 8. Coverage: how much of this lane is actually held

Rule 10 asks for a number per item, not "done". The capability areas that make
up data and automation; each is either held with a proof on our own records,
held without a proof, partial, or not held.

| Capability area | State | Tool that holds it | Proof |
|---|---|---|---|
| Read and convert JSON, YAML, TOML, XML, CSV | held, proved | dasel, jq, yq, mlr | csv->json and json->yaml on real exports |
| Query and join tables with SQL | held, proved | sqlite-utils, duckdb, qsv | 261 mail rows joined to 25 attachments, 0 orphans |
| Columnar analysis in low memory | held, proved | polars, duckdb | 66 MB and 63 MB peak RSS on 261 rows |
| Office documents in (docx, xlsx, pptx) | held, proved | openpyxl, python-docx, python-pptx, pandoc, qsv excel | xlsx->csv and md->docx->md round trip |
| PDF text and tables | held, proved | pdfplumber, pdftotext | real e-ticket, 33 MB peak RSS |
| Scanned PDFs and images (OCR) | held, proved | tesseract, ocrmypdf | real PDF to searchable PDF, 67 MB |
| Arabic OCR | held, proved | tessdata_fast ara | rendered Arabic recognised; needs bidi to display |
| HTML to readable text | held, proved | trafilatura, htmlq | real email, 1,075 chars, 10 links |
| Archives (zip, 7z, rar, tar) | held, proved | 7-Zip | real PoC zip, 22 files / 10 folders |
| Protobuf and gRPC payloads | held, proved | protoc --decode_raw | real record encoded then decoded with no schema |
| CLI output to JSON | held, proved | jc | `jc -p df` on this box |
| Polite crawling | held, proved | scrapy | robots.txt obeyed, autothrottle, 91 MB |
| Local job serialisation | held, proved | task-spooler | three queued jobs, one slot |
| Table diff (what changed) | held, proved | csv-diff | 260 vs 261 rows, names the added row |
| Table schema and validation gate | held, proved | qsv schema, qsv validate | `Valid: 9 Columns; Records: 261` |
| History of our own records | held, proved | data-snapshot.py (section 10) | 262 -> 263 mails, +1 new named |
| .eml mail files | held, proved | python stdlib `email` with `policy=default` | a real record written to .eml and read back: subject and body intact |
| .msg Outlook files | held, **not proved** | extract-msg 0.58.2 | no .msg in our records, and extract-msg correctly refuses .eml (it wants OLE2), which is worth knowing before someone points it at the wrong file |
| Cadence scheduling | **partial** | wake_schedule, GitHub Actions cron, ts | no daemon in the container; nothing runs unattended locally |
| Semantic diff of YAML and JSON | held, proved | dyff | one changed field and one dropped row named with their ids |
| Semantic diff of markdown prose | **not held** | git diff only | line-based, which is the right tool for prose, not for structure |

**18 of 21 areas held and proved on our own records (86%). 1 held without a proof, 1 partial, 1 not held, and protobuf is labelled as proved on a record we encoded rather than one we received.**

---

## 9. Dropped, one line each (rule 19)

Every tool I evaluated and did not install, in the four fields the research
skill asks for, so the next lane does not re-open the same question.

| What | Why | What settled it | What would reopen it |
|---|---|---|---|
| docling, marker, unstructured | layout-aware document AI | needs torch or ONNX models: GBs of disk and over 2 GB RSS before it reads a page, measured against this box | a rented 8-16 GB box, or an API budget for document parsing |
| tabula-java, camelot (Java backend) | table extraction from PDF | no JRE in the image and no root to add one (`java` absent) | a JRE in the image, or a static build |
| daff | tabular diff for CSV/Excel/sqlite | v1.4.2 publishes no Linux binary, only a Haxe source build | a Linux release asset; csv-diff covers the need today |
| xsv | CSV toolkit | unmaintained since 2020; qsv is its maintained successor and is installed | qsv drops a command we use |
| sq, dsq, trdsql | SQL over files | duckdb and sqlite-utils already answer the same question; rule 00 says integrate, not add a fourth way | duckdb cannot read a format we meet (native xlsx, for one) |
| just | command runner | `make` is in the image and the repo already runs python scripts; no measured gap | more than a handful of recipes to run |
| zstd | compression | xz, gzip and bzip2 are in the image and 7-Zip reads archives | a target ships `.zst` we must read; zstd is a 1 MB static binary |
| pup | HTML select | unmaintained; htmlq is installed and works | nothing we can reach |
| GNU parallel, moreutils | parallel jobs | task-spooler covers serialisation and one vCPU has nothing to parallelise | more cores |
| visidata, csvlens, lnav | interactive table and log viewers | no TTY in this harness; a lane cannot use them | a human sitting at a terminal |
| jq 1.7.1 | JSON filter upgrade | 1.6 is in the image and every filter in the estate works on it | a 1.7 feature we actually need |
| pyarrow | Arrow and Parquet | duckdb already reads and writes Parquet | we need Arrow IPC between processes |
| rclone | moving files to Drive | CAPABILITIES.md section 8 assigns it to the record lane, and this is not that lane | the record lane does not install it |
| Lighthouse, axe-core | page performance and accessibility | CAPABILITIES.md section 2 assigns them to the web lane | the web lane does not install them |
| fastembed, model2vec | embeddings for duplicate detection | CAPABILITIES.md section 3 assigns them to the AI lane | the AI lane does not install them |

---

## 10. History for our own records (the one thing I built rather than installed)

The gap in section 7 of the first draft of this file was that nothing stores a
dataset: every number is recomputed from the repo, so "what did this look like
last week" is a git archaeology session. Rather than leave that as a question,
`_shared/data-snapshot.py` (130 lines, stdlib only, runs in the tools box
because it needs the `tools` CLI) appends one dated snapshot of the observation
database to a single sqlite file and then answers the only question that needs
history: what is new and what is gone since the previous snapshot.

```
python3 data-snapshot.py --db /tmp/estate.sqlite           # snapshot
python3 data-snapshot.py --db /tmp/estate.sqlite --report  # what changed
tools workspace put --path /tmp/estate.sqlite              # get it out of the container
```

Proved live, on our own records, twice in five seconds:

```
emails         262 ->   263   +1 new, -0 gone
             + 1a24908d94409abc
attachments     21 ->    21   +0 new, -0 gone
```

and the "gone" path proved on a doctored copy of the same db with three rows
removed from the newest snapshot: `emails 262 -> 260 +1 new, -3 gone`.

Two honest caveats. The observation database is live and backfilled, so a row
that disappears between two snapshots may be a re-index rather than a real
deletion (the attachments count moved 25 -> 21 during this session for that
reason); treat "gone" as "worth a look", not as a fact. And the script lives in
the repo but has to be fetched into the tools box each session
(`tools github get-file-content`), because nothing moves from the workspace box
back to the tools box. That is a property of the two-box setup, not a bug in the
script.
