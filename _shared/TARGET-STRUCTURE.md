# TARGET-STRUCTURE

Written by `scripts/target-structure.py` at 2026-12-10T12:09:10Z. Never hand-edited: the next run rewrites it.

What the repository holds of each target's own structure, part by part, in the order the owner named
them on 7 December: the scope, the endpoints, the JavaScript and its maps, the flows, the services and
the attempts already made. A part that is absent is absent from the record, which is the only thing a
lane can read after a reset.

## `ably` - 3 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/ably/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | yes | `programmes/ably/recon/extracted/detection/cloud_exposure_summary.json`, `programmes/ably/recon/extracted/detection/engine_results.json`, `programmes/ably/recon/extracted/detection/smart_403_summary.json`, `programmes/ably/recon/extracted/detection__cloud_exposure_summary.json` ... |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/ably/**/JS-MAP*.md`, `programmes/ably/**/js/*.js`, `programmes/ably/**/*js*.md`, `programmes/ably/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/ably/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/ably/SYSTEM-MAP.md`, `programmes/ably/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/ably/attempts/*.md`, `programmes/ably/**/attempts/*.md` |

## `aiven` - 4 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/aiven/SCOPE.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | yes | `programmes/aiven/recon/extracted/detection/cloud_exposure_summary.json`, `programmes/aiven/recon/extracted/detection/engine_results.json`, `programmes/aiven/recon/extracted/detection/smart_403_summary.json`, `programmes/aiven/recon/extracted/detection__cloud_exposure_summary.json` ... |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/aiven/**/JS-MAP*.md`, `programmes/aiven/**/js/*.js`, `programmes/aiven/**/*js*.md`, `programmes/aiven/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/aiven/FLOW-PAIRS.md`, `programmes/aiven/FLOWS.md`, `programmes/aiven/console/FLOWS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/aiven/SYSTEM-MAP.md`, `programmes/aiven/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | yes | `programmes/aiven/sessions/2026-12-07-valkey-migration-host.md` |

## `ankr` - 3 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/ankr/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/ankr/**/ENDPOINTS.md`, `programmes/ankr/**/endpoints*.md`, `programmes/ankr/recon/**/*.json`, `programmes/ankr/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/ankr/**/JS-MAP*.md`, `programmes/ankr/**/js/*.js`, `programmes/ankr/**/*js*.md`, `programmes/ankr/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/ankr/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/ankr/SYSTEM-MAP.md`, `programmes/ankr/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | yes | `programmes/ankr/sessions/2026-12-09-web-app-parameter-first-pass.md` |

## `aswatson` - 3 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/aswatson/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/aswatson/**/ENDPOINTS.md`, `programmes/aswatson/**/endpoints*.md`, `programmes/aswatson/recon/**/*.json`, `programmes/aswatson/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | yes | `programmes/aswatson/lanes/01-js-and-api-reverse.md` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/aswatson/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/aswatson/SYSTEM-MAP.md`, `programmes/aswatson/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/aswatson/attempts/*.md`, `programmes/aswatson/**/attempts/*.md` |

## `automattic` - 2 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/automattic/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/automattic/**/ENDPOINTS.md`, `programmes/automattic/**/endpoints*.md`, `programmes/automattic/recon/**/*.json`, `programmes/automattic/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/automattic/**/JS-MAP*.md`, `programmes/automattic/**/js/*.js`, `programmes/automattic/**/*js*.md`, `programmes/automattic/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/automattic/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/automattic/SYSTEM-MAP.md`, `programmes/automattic/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/automattic/attempts/*.md`, `programmes/automattic/**/attempts/*.md` |

## `bitwarden` - 2 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/bitwarden/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/bitwarden/**/ENDPOINTS.md`, `programmes/bitwarden/**/endpoints*.md`, `programmes/bitwarden/recon/**/*.json`, `programmes/bitwarden/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/bitwarden/**/JS-MAP*.md`, `programmes/bitwarden/**/js/*.js`, `programmes/bitwarden/**/*js*.md`, `programmes/bitwarden/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/bitwarden/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/bitwarden/SYSTEM-MAP.md`, `programmes/bitwarden/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/bitwarden/attempts/*.md`, `programmes/bitwarden/**/attempts/*.md` |

## `capital` - 3 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/capital/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | yes | `programmes/capital/recon/extracted/detection_cloud_exposure_summary.json`, `programmes/capital/recon/extracted/detection_smart_403_summary.json`, `programmes/capital/recon/extracted/dorking_summary.json`, `programmes/capital/recon/extracted/info_disclosure_archive_sensitive_summary.json` ... |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/capital/**/JS-MAP*.md`, `programmes/capital/**/js/*.js`, `programmes/capital/**/*js*.md`, `programmes/capital/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/capital/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/capital/SYSTEM-MAP.md`, `programmes/capital/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/capital/attempts/*.md`, `programmes/capital/**/attempts/*.md` |

## `classdojo` - 0 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | **no** | nothing; tried `programmes/classdojo/SCOPE.md`, `programmes/classdojo/scope.md`, `programmes/classdojo/*/SCOPE.md`, `programmes/classdojo/00-brief/*.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/classdojo/**/ENDPOINTS.md`, `programmes/classdojo/**/endpoints*.md`, `programmes/classdojo/recon/**/*.json`, `programmes/classdojo/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/classdojo/**/JS-MAP*.md`, `programmes/classdojo/**/js/*.js`, `programmes/classdojo/**/*js*.md`, `programmes/classdojo/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | **no** | nothing; tried `programmes/classdojo/**/FLOW*.md`, `programmes/classdojo/**/flows/*.md`, `programmes/classdojo/**/*FLOW-PAIRS*` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/classdojo/SYSTEM-MAP.md`, `programmes/classdojo/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/classdojo/attempts/*.md`, `programmes/classdojo/**/attempts/*.md` |

## `cloudinary` - 5 of 6 parts

**Work file:** `programmes/cloudinary/ATTACK-MAP-2026-12-10.md` - the ranked classes, the test that settles each, its status, its owner, its dupe risk, and the class-to-knowledge wiring.

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/cloudinary/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | yes | `programmes/cloudinary/recon/extracted/cloud/summary.json`, `programmes/cloudinary/recon/extracted/detection/cloud_exposure_summary.json`, `programmes/cloudinary/recon/extracted/detection/engine_results.json`, `programmes/cloudinary/recon/extracted/detection/smart_403_summary.json` ... |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/cloudinary/**/JS-MAP*.md`, `programmes/cloudinary/**/js/*.js`, `programmes/cloudinary/**/*js*.md`, `programmes/cloudinary/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/cloudinary/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | yes | `programmes/cloudinary/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | yes | `programmes/cloudinary/sessions/2026-12-09-first-anonymous-boundary.md` |

## `doctolib` - 3 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/doctolib/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | yes | `programmes/doctolib/recon/extracted/detection/cloud_exposure_summary.json`, `programmes/doctolib/recon/extracted/detection/smart_403_summary.json`, `programmes/doctolib/recon/extracted/detection__cloud_exposure_summary.json`, `programmes/doctolib/recon/extracted/detection__smart_403_summary.json` ... |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/doctolib/**/JS-MAP*.md`, `programmes/doctolib/**/js/*.js`, `programmes/doctolib/**/*js*.md`, `programmes/doctolib/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/doctolib/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/doctolib/SYSTEM-MAP.md`, `programmes/doctolib/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/doctolib/attempts/*.md`, `programmes/doctolib/**/attempts/*.md` |

## `doit` - 2 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/doit/SCOPE.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/doit/**/ENDPOINTS.md`, `programmes/doit/**/endpoints*.md`, `programmes/doit/recon/**/*.json`, `programmes/doit/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/doit/**/JS-MAP*.md`, `programmes/doit/**/js/*.js`, `programmes/doit/**/*js*.md`, `programmes/doit/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | **no** | nothing; tried `programmes/doit/**/FLOW*.md`, `programmes/doit/**/flows/*.md`, `programmes/doit/**/*FLOW-PAIRS*` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/doit/SYSTEM-MAP.md`, `programmes/doit/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | yes | `programmes/doit/sessions/2026-12-09-estate-map.md`, `programmes/doit/sessions/2026-12-09-perfectscale-boundary.md`, `programmes/doit/sessions/2026-12-09-tenant-manager-surface.md` |

## `gitlab` - 2 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/gitlab/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/gitlab/**/ENDPOINTS.md`, `programmes/gitlab/**/endpoints*.md`, `programmes/gitlab/recon/**/*.json`, `programmes/gitlab/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/gitlab/**/JS-MAP*.md`, `programmes/gitlab/**/js/*.js`, `programmes/gitlab/**/*js*.md`, `programmes/gitlab/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/gitlab/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/gitlab/SYSTEM-MAP.md`, `programmes/gitlab/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/gitlab/attempts/*.md`, `programmes/gitlab/**/attempts/*.md` |

## `google-vrp` - 2 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/google-vrp/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/google-vrp/**/ENDPOINTS.md`, `programmes/google-vrp/**/endpoints*.md`, `programmes/google-vrp/recon/**/*.json`, `programmes/google-vrp/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/google-vrp/**/JS-MAP*.md`, `programmes/google-vrp/**/js/*.js`, `programmes/google-vrp/**/*js*.md`, `programmes/google-vrp/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/google-vrp/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/google-vrp/SYSTEM-MAP.md`, `programmes/google-vrp/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/google-vrp/attempts/*.md`, `programmes/google-vrp/**/attempts/*.md` |

## `hookdeck` - 2 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/hookdeck/SCOPE.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/hookdeck/**/ENDPOINTS.md`, `programmes/hookdeck/**/endpoints*.md`, `programmes/hookdeck/recon/**/*.json`, `programmes/hookdeck/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/hookdeck/**/JS-MAP*.md`, `programmes/hookdeck/**/js/*.js`, `programmes/hookdeck/**/*js*.md`, `programmes/hookdeck/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/hookdeck/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/hookdeck/SYSTEM-MAP.md`, `programmes/hookdeck/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/hookdeck/attempts/*.md`, `programmes/hookdeck/**/attempts/*.md` |

## `hubstaff` - 3 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/hubstaff/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/hubstaff/**/ENDPOINTS.md`, `programmes/hubstaff/**/endpoints*.md`, `programmes/hubstaff/recon/**/*.json`, `programmes/hubstaff/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/hubstaff/**/JS-MAP*.md`, `programmes/hubstaff/**/js/*.js`, `programmes/hubstaff/**/*js*.md`, `programmes/hubstaff/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/hubstaff/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/hubstaff/SYSTEM-MAP.md`, `programmes/hubstaff/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | yes | `programmes/hubstaff/sessions/2026-12-08-account-host-classes.md`, `programmes/hubstaff/sessions/2026-12-09-anonymous-surface-pass.md`, `programmes/hubstaff/sessions/2026-12-09-job-object-depth.md`, `programmes/hubstaff/sessions/2026-12-09-login-flow-shape.md` ... |

## `iciparisxl` - 3 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/iciparisxl/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/iciparisxl/**/ENDPOINTS.md`, `programmes/iciparisxl/**/endpoints*.md`, `programmes/iciparisxl/recon/**/*.json`, `programmes/iciparisxl/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/iciparisxl/**/JS-MAP*.md`, `programmes/iciparisxl/**/js/*.js`, `programmes/iciparisxl/**/*js*.md`, `programmes/iciparisxl/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/iciparisxl/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/iciparisxl/SYSTEM-MAP.md`, `programmes/iciparisxl/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | yes | `programmes/iciparisxl/sessions/2026-12-10-row-1-precondition-api-host-and-base-site.md` |

## `intigriti` - 2 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/intigriti/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/intigriti/**/ENDPOINTS.md`, `programmes/intigriti/**/endpoints*.md`, `programmes/intigriti/recon/**/*.json`, `programmes/intigriti/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/intigriti/**/JS-MAP*.md`, `programmes/intigriti/**/js/*.js`, `programmes/intigriti/**/*js*.md`, `programmes/intigriti/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/intigriti/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/intigriti/SYSTEM-MAP.md`, `programmes/intigriti/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/intigriti/attempts/*.md`, `programmes/intigriti/**/attempts/*.md` |

## `lido-lend` - 0 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | **no** | nothing; tried `programmes/lido-lend/SCOPE.md`, `programmes/lido-lend/scope.md`, `programmes/lido-lend/*/SCOPE.md`, `programmes/lido-lend/00-brief/*.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/lido-lend/**/ENDPOINTS.md`, `programmes/lido-lend/**/endpoints*.md`, `programmes/lido-lend/recon/**/*.json`, `programmes/lido-lend/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/lido-lend/**/JS-MAP*.md`, `programmes/lido-lend/**/js/*.js`, `programmes/lido-lend/**/*js*.md`, `programmes/lido-lend/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | **no** | nothing; tried `programmes/lido-lend/**/FLOW*.md`, `programmes/lido-lend/**/flows/*.md`, `programmes/lido-lend/**/*FLOW-PAIRS*` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/lido-lend/SYSTEM-MAP.md`, `programmes/lido-lend/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/lido-lend/attempts/*.md`, `programmes/lido-lend/**/attempts/*.md` |

## `litellm` - 2 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/litellm/SCOPE.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/litellm/**/ENDPOINTS.md`, `programmes/litellm/**/endpoints*.md`, `programmes/litellm/recon/**/*.json`, `programmes/litellm/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/litellm/**/JS-MAP*.md`, `programmes/litellm/**/js/*.js`, `programmes/litellm/**/*js*.md`, `programmes/litellm/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/litellm/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/litellm/SYSTEM-MAP.md`, `programmes/litellm/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/litellm/attempts/*.md`, `programmes/litellm/**/attempts/*.md` |

## `make-com` - 3 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/make-com/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/make-com/**/ENDPOINTS.md`, `programmes/make-com/**/endpoints*.md`, `programmes/make-com/recon/**/*.json`, `programmes/make-com/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/make-com/**/JS-MAP*.md`, `programmes/make-com/**/js/*.js`, `programmes/make-com/**/*js*.md`, `programmes/make-com/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/make-com/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/make-com/SYSTEM-MAP.md`, `programmes/make-com/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | yes | `programmes/make-com/sessions/2026-12-09-two-account-object-read.md`, `programmes/make-com/sessions/2026-12-10-cross-organisation-object-arm.md` |

## `marionnaud` - 2 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/marionnaud/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/marionnaud/**/ENDPOINTS.md`, `programmes/marionnaud/**/endpoints*.md`, `programmes/marionnaud/recon/**/*.json`, `programmes/marionnaud/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/marionnaud/**/JS-MAP*.md`, `programmes/marionnaud/**/js/*.js`, `programmes/marionnaud/**/*js*.md`, `programmes/marionnaud/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/marionnaud/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/marionnaud/SYSTEM-MAP.md`, `programmes/marionnaud/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/marionnaud/attempts/*.md`, `programmes/marionnaud/**/attempts/*.md` |

## `mattermost` - 3 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/mattermost/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/mattermost/**/ENDPOINTS.md`, `programmes/mattermost/**/endpoints*.md`, `programmes/mattermost/recon/**/*.json`, `programmes/mattermost/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/mattermost/**/JS-MAP*.md`, `programmes/mattermost/**/js/*.js`, `programmes/mattermost/**/*js*.md`, `programmes/mattermost/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/mattermost/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/mattermost/SYSTEM-MAP.md`, `programmes/mattermost/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | yes | `programmes/mattermost/attempts/2026-12-09-lab-four-families.md`, `programmes/mattermost/sessions/2026-12-09-object-reads.md`, `programmes/mattermost/sessions/2026-12-09-writes.md`, `programmes/mattermost/sessions/2026-12-10-cache-directives-on-user-scoped-routes.md` |

## `mcp-use` - 2 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/mcp-use/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/mcp-use/**/ENDPOINTS.md`, `programmes/mcp-use/**/endpoints*.md`, `programmes/mcp-use/recon/**/*.json`, `programmes/mcp-use/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/mcp-use/**/JS-MAP*.md`, `programmes/mcp-use/**/js/*.js`, `programmes/mcp-use/**/*js*.md`, `programmes/mcp-use/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/mcp-use/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/mcp-use/SYSTEM-MAP.md`, `programmes/mcp-use/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/mcp-use/attempts/*.md`, `programmes/mcp-use/**/attempts/*.md` |

## `okx` - 2 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/okx/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/okx/**/ENDPOINTS.md`, `programmes/okx/**/endpoints*.md`, `programmes/okx/recon/**/*.json`, `programmes/okx/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/okx/**/JS-MAP*.md`, `programmes/okx/**/js/*.js`, `programmes/okx/**/*js*.md`, `programmes/okx/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/okx/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/okx/SYSTEM-MAP.md`, `programmes/okx/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/okx/attempts/*.md`, `programmes/okx/**/attempts/*.md` |

## `ovhcloud` - 4 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/ovhcloud/SCOPE.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/ovhcloud/**/ENDPOINTS.md`, `programmes/ovhcloud/**/endpoints*.md`, `programmes/ovhcloud/recon/**/*.json`, `programmes/ovhcloud/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/ovhcloud/**/JS-MAP*.md`, `programmes/ovhcloud/**/js/*.js`, `programmes/ovhcloud/**/*js*.md`, `programmes/ovhcloud/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/ovhcloud/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | yes | `programmes/ovhcloud/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | yes | `programmes/ovhcloud/sessions/2026-12-09-anonymous-value-routes.md`, `programmes/ovhcloud/sessions/2026-12-09-api-namespace-sort.md`, `programmes/ovhcloud/sessions/2026-12-09-redirect-shell-shape.md`, `programmes/ovhcloud/sessions/2026-12-09-soyoustart-api-sort.md` |

## `perlego` - 4 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/perlego/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/perlego/**/ENDPOINTS.md`, `programmes/perlego/**/endpoints*.md`, `programmes/perlego/recon/**/*.json`, `programmes/perlego/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/perlego/**/JS-MAP*.md`, `programmes/perlego/**/js/*.js`, `programmes/perlego/**/*js*.md`, `programmes/perlego/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/perlego/FLOW-PAIRS.md`, `programmes/perlego/FLOWS.md` |
| `services` | the system map: which service talks to which | yes | `programmes/perlego/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | yes | `programmes/perlego/sessions/2026-12-09-book-id-space-and-reader-route.md`, `programmes/perlego/sessions/2026-12-09-html-sitemaps.md`, `programmes/perlego/sessions/2026-12-09-keyterm-passages.md`, `programmes/perlego/sessions/2026-12-09-locale-consistency.md` ... |

## `reddit` - 0 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | **no** | nothing; tried `programmes/reddit/SCOPE.md`, `programmes/reddit/scope.md`, `programmes/reddit/*/SCOPE.md`, `programmes/reddit/00-brief/*.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/reddit/**/ENDPOINTS.md`, `programmes/reddit/**/endpoints*.md`, `programmes/reddit/recon/**/*.json`, `programmes/reddit/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/reddit/**/JS-MAP*.md`, `programmes/reddit/**/js/*.js`, `programmes/reddit/**/*js*.md`, `programmes/reddit/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | **no** | nothing; tried `programmes/reddit/**/FLOW*.md`, `programmes/reddit/**/flows/*.md`, `programmes/reddit/**/*FLOW-PAIRS*` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/reddit/SYSTEM-MAP.md`, `programmes/reddit/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/reddit/attempts/*.md`, `programmes/reddit/**/attempts/*.md` |

## `rowi` - 3 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/rowi/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | yes | `programmes/rowi/recon/extracted/detection_smart_403_summary.json`, `programmes/rowi/recon/extracted/dorking_summary.json`, `programmes/rowi/recon/extracted/info_disclosure_archive_sensitive_summary.json`, `programmes/rowi/recon/extracted/meta_funnel_gate.json` ... |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/rowi/**/JS-MAP*.md`, `programmes/rowi/**/js/*.js`, `programmes/rowi/**/*js*.md`, `programmes/rowi/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/rowi/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/rowi/SYSTEM-MAP.md`, `programmes/rowi/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/rowi/attempts/*.md`, `programmes/rowi/**/attempts/*.md` |

## `shopify` - 4 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/shopify/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/shopify/**/ENDPOINTS.md`, `programmes/shopify/**/endpoints*.md`, `programmes/shopify/recon/**/*.json`, `programmes/shopify/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/shopify/**/JS-MAP*.md`, `programmes/shopify/**/js/*.js`, `programmes/shopify/**/*js*.md`, `programmes/shopify/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/shopify/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | yes | `programmes/shopify/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | yes | `programmes/shopify/attempts/2026-12-08-admin-authz-and-sidekick.md`, `programmes/shopify/sessions/2026-12-10-cross-tenant-tenant-axis.md`, `programmes/shopify/sessions/2026-12-10-customer-boundary-and-id-shape.md`, `programmes/shopify/sessions/2026-12-10-preflight-and-shopifysvc-sweep.md` ... |

## `soundcloud` - 0 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | **no** | nothing; tried `programmes/soundcloud/SCOPE.md`, `programmes/soundcloud/scope.md`, `programmes/soundcloud/*/SCOPE.md`, `programmes/soundcloud/00-brief/*.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/soundcloud/**/ENDPOINTS.md`, `programmes/soundcloud/**/endpoints*.md`, `programmes/soundcloud/recon/**/*.json`, `programmes/soundcloud/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/soundcloud/**/JS-MAP*.md`, `programmes/soundcloud/**/js/*.js`, `programmes/soundcloud/**/*js*.md`, `programmes/soundcloud/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | **no** | nothing; tried `programmes/soundcloud/**/FLOW*.md`, `programmes/soundcloud/**/flows/*.md`, `programmes/soundcloud/**/*FLOW-PAIRS*` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/soundcloud/SYSTEM-MAP.md`, `programmes/soundcloud/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/soundcloud/attempts/*.md`, `programmes/soundcloud/**/attempts/*.md` |

## `ssv` - 2 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/ssv/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/ssv/**/ENDPOINTS.md`, `programmes/ssv/**/endpoints*.md`, `programmes/ssv/recon/**/*.json`, `programmes/ssv/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/ssv/**/JS-MAP*.md`, `programmes/ssv/**/js/*.js`, `programmes/ssv/**/*js*.md`, `programmes/ssv/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/ssv/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/ssv/SYSTEM-MAP.md`, `programmes/ssv/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/ssv/attempts/*.md`, `programmes/ssv/**/attempts/*.md` |

## `superdrug` - 6 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/superdrug/00-brief/AI-AND-CONDUCT.md`, `programmes/superdrug/00-brief/OUT-OF-SCOPE.md`, `programmes/superdrug/00-brief/PROGRAMME.md`, `programmes/superdrug/00-brief/TEST-ACCOUNTS.md` ... |
| `endpoints` | the endpoints the target exposes, as the estate holds them | yes | `programmes/superdrug/07-dossier/endpoints/README.md`, `programmes/superdrug/07-dossier/endpoints/carts.md`, `programmes/superdrug/07-dossier/endpoints/catalog-and-stock.md`, `programmes/superdrug/07-dossier/endpoints/loyalty.md` ... |
| `js` | the JavaScript and the source maps the front end ships | yes | `programmes/superdrug/01-recon/js-endpoints-2026-12-06.md`, `programmes/superdrug/05-lanes/cart-checkout-js-analysis.md`, `programmes/superdrug/05-lanes/js-corpus-analysis.md`, `programmes/superdrug/05-lanes/js-corpus-record.md` ... |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/superdrug/07-dossier/flows/README.md`, `programmes/superdrug/07-dossier/flows/booking-front.md`, `programmes/superdrug/07-dossier/flows/checkout.md`, `programmes/superdrug/07-dossier/flows/otp-login.md` ... |
| `services` | the system map: which service talks to which | yes | `programmes/superdrug/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | yes | `programmes/superdrug/sessions/2026-12-07-anonymous-get-sweep.md`, `programmes/superdrug/sessions/2026-12-07-base-site-tenant-crossing.md`, `programmes/superdrug/sessions/2026-12-07-cart-stores-email-userid.md`, `programmes/superdrug/sessions/2026-12-07-chain7-cart-cross-principal.md` ... |

## `swisscom` - 4 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/swisscom/SCOPE.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/swisscom/**/ENDPOINTS.md`, `programmes/swisscom/**/endpoints*.md`, `programmes/swisscom/recon/**/*.json`, `programmes/swisscom/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/swisscom/**/JS-MAP*.md`, `programmes/swisscom/**/js/*.js`, `programmes/swisscom/**/*js*.md`, `programmes/swisscom/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/swisscom/FLOW-PAIRS.md`, `programmes/swisscom/FLOWS.md` |
| `services` | the system map: which service talks to which | yes | `programmes/swisscom/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | yes | `programmes/swisscom/sessions/2026-12-10-SW-M-AS-07.md`, `programmes/swisscom/sessions/2026-12-10-SW-M-AZ-05.md`, `programmes/swisscom/sessions/2026-12-10-SW-M-UD-02.md`, `programmes/swisscom/sessions/2026-12-10-SW-M-UD-05.md` ... |

## `temu` - 2 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/temu/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/temu/**/ENDPOINTS.md`, `programmes/temu/**/endpoints*.md`, `programmes/temu/recon/**/*.json`, `programmes/temu/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/temu/**/JS-MAP*.md`, `programmes/temu/**/js/*.js`, `programmes/temu/**/*js*.md`, `programmes/temu/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/temu/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/temu/SYSTEM-MAP.md`, `programmes/temu/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/temu/attempts/*.md`, `programmes/temu/**/attempts/*.md` |

## `temu-2fa` - 0 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | **no** | nothing; tried `programmes/temu-2fa/SCOPE.md`, `programmes/temu-2fa/scope.md`, `programmes/temu-2fa/*/SCOPE.md`, `programmes/temu-2fa/00-brief/*.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/temu-2fa/**/ENDPOINTS.md`, `programmes/temu-2fa/**/endpoints*.md`, `programmes/temu-2fa/recon/**/*.json`, `programmes/temu-2fa/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/temu-2fa/**/JS-MAP*.md`, `programmes/temu-2fa/**/js/*.js`, `programmes/temu-2fa/**/*js*.md`, `programmes/temu-2fa/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | **no** | nothing; tried `programmes/temu-2fa/**/FLOW*.md`, `programmes/temu-2fa/**/flows/*.md`, `programmes/temu-2fa/**/*FLOW-PAIRS*` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/temu-2fa/SYSTEM-MAP.md`, `programmes/temu-2fa/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/temu-2fa/attempts/*.md`, `programmes/temu-2fa/**/attempts/*.md` |

## `theperfumeshop` - 2 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/theperfumeshop/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/theperfumeshop/**/ENDPOINTS.md`, `programmes/theperfumeshop/**/endpoints*.md`, `programmes/theperfumeshop/recon/**/*.json`, `programmes/theperfumeshop/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/theperfumeshop/**/JS-MAP*.md`, `programmes/theperfumeshop/**/js/*.js`, `programmes/theperfumeshop/**/*js*.md`, `programmes/theperfumeshop/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/theperfumeshop/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/theperfumeshop/SYSTEM-MAP.md`, `programmes/theperfumeshop/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/theperfumeshop/attempts/*.md`, `programmes/theperfumeshop/**/attempts/*.md` |

## `tiktok` - 2 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/tiktok/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/tiktok/**/ENDPOINTS.md`, `programmes/tiktok/**/endpoints*.md`, `programmes/tiktok/recon/**/*.json`, `programmes/tiktok/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/tiktok/**/JS-MAP*.md`, `programmes/tiktok/**/js/*.js`, `programmes/tiktok/**/*js*.md`, `programmes/tiktok/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/tiktok/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/tiktok/SYSTEM-MAP.md`, `programmes/tiktok/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/tiktok/attempts/*.md`, `programmes/tiktok/**/attempts/*.md` |

## `vercel` - 2 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/vercel/SCOPE.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/vercel/**/ENDPOINTS.md`, `programmes/vercel/**/endpoints*.md`, `programmes/vercel/recon/**/*.json`, `programmes/vercel/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/vercel/**/JS-MAP*.md`, `programmes/vercel/**/js/*.js`, `programmes/vercel/**/*js*.md`, `programmes/vercel/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/vercel/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/vercel/SYSTEM-MAP.md`, `programmes/vercel/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/vercel/attempts/*.md`, `programmes/vercel/**/attempts/*.md` |

## `vinted` - 2 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/vinted/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/vinted/**/ENDPOINTS.md`, `programmes/vinted/**/endpoints*.md`, `programmes/vinted/recon/**/*.json`, `programmes/vinted/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/vinted/**/JS-MAP*.md`, `programmes/vinted/**/js/*.js`, `programmes/vinted/**/*js*.md`, `programmes/vinted/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/vinted/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/vinted/SYSTEM-MAP.md`, `programmes/vinted/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/vinted/attempts/*.md`, `programmes/vinted/**/attempts/*.md` |

## `volkis` - 2 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/volkis/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/volkis/**/ENDPOINTS.md`, `programmes/volkis/**/endpoints*.md`, `programmes/volkis/recon/**/*.json`, `programmes/volkis/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/volkis/**/JS-MAP*.md`, `programmes/volkis/**/js/*.js`, `programmes/volkis/**/*js*.md`, `programmes/volkis/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/volkis/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/volkis/SYSTEM-MAP.md`, `programmes/volkis/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/volkis/attempts/*.md`, `programmes/volkis/**/attempts/*.md` |

## `wordpress-plugins` - 3 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | yes | `programmes/wordpress-plugins/scope.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | yes | `programmes/wordpress-plugins/endpoints/cookieadmin/ENDPOINTS.md`, `programmes/wordpress-plugins/endpoints/disable-gutenberg/ENDPOINTS.md`, `programmes/wordpress-plugins/endpoints/post-types-order/ENDPOINTS.md`, `programmes/wordpress-plugins/endpoints/redis-cache/ENDPOINTS.md` ... |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/wordpress-plugins/**/JS-MAP*.md`, `programmes/wordpress-plugins/**/js/*.js`, `programmes/wordpress-plugins/**/*js*.md`, `programmes/wordpress-plugins/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | yes | `programmes/wordpress-plugins/FLOW-PAIRS.md` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/wordpress-plugins/SYSTEM-MAP.md`, `programmes/wordpress-plugins/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/wordpress-plugins/attempts/*.md`, `programmes/wordpress-plugins/**/attempts/*.md` |

## `zoho` - 0 of 6 parts

| part | what it is for | in the repo | what matched |
| --- | --- | --- | --- |
| `scope` | what the programme pays for and what is out of it | **no** | nothing; tried `programmes/zoho/SCOPE.md`, `programmes/zoho/scope.md`, `programmes/zoho/*/SCOPE.md`, `programmes/zoho/00-brief/*.md` |
| `endpoints` | the endpoints the target exposes, as the estate holds them | **no** | nothing; tried `programmes/zoho/**/ENDPOINTS.md`, `programmes/zoho/**/endpoints*.md`, `programmes/zoho/recon/**/*.json`, `programmes/zoho/**/endpoints/*.md` |
| `js` | the JavaScript and the source maps the front end ships | **no** | nothing; tried `programmes/zoho/**/JS-MAP*.md`, `programmes/zoho/**/js/*.js`, `programmes/zoho/**/*js*.md`, `programmes/zoho/**/jsmap*` |
| `flows` | the flows: who calls whom, and what is handed over | **no** | nothing; tried `programmes/zoho/**/FLOW*.md`, `programmes/zoho/**/flows/*.md`, `programmes/zoho/**/*FLOW-PAIRS*` |
| `services` | the system map: which service talks to which | **no** | nothing; tried `programmes/zoho/SYSTEM-MAP.md`, `programmes/zoho/**/SYSTEM-MAP.md` |
| `attempts` | what has already been tried, with a verdict per attempt | **no** | nothing; tried `programmes/zoho/attempts/*.md`, `programmes/zoho/**/attempts/*.md` |

