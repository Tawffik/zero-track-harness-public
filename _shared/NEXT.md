# NEXT — إحنا واقفين فين، وإيه الفعل الجاي، ومين عليه الدور

<!-- HANDOVER:START -->
## الـhandover — كلامه هو، مش حالة الشغل بس

Written by the nightly close, read before the rest of this file. His rulings, quoted, each with the message it came from; `scripts/handover-gate.py` refuses this section when it is absent, empty, or carries a quote with no id. Where two quotes disagree (one target, then two for a week), both are here and the later one governs.

> «My colleagues all work without this thing of submitting for approval or whatever. They find a programme, work on it, and submit. You are the one inventing things like this.» — `5a455f3e`, 2026-12-09
> «Why did you open side things? Did I not say today the harness must finish and the knowledge must finish, and beside them we work on the two external programmes, that is all our work today. Why are you not focused on our work only? Did you forget everything I said again?» — `072f7eef`, 2026-12-09
> «I have not even slept yet and you are moving from target to target. We said one target stays all day, even if I sleep, even if I travel, even if the memory resets. One target, we pick the best target by every measure and we walk on it and actually test.» — `5f35596e`, 2026-12-09
> «اختار اتنين علشان نشتغل عليهم اسبوع» — `2da47da5`, 2026-12-09
> «ركز فل هانت علي تاجرت واحد  الهارنس  والنولدج ووزع شغل كل لاينات والايجنات  واربط كل حاجه صح بنودلج والهانت  وكل صح / دول شغل انهارده متكملش في حاجه غير دى خالص / ووزع شغل كل الايجنات متسبش حد كتير من غير شغل / وزع الشغل وصحي الي نايم لاينات أو ايجنات علي دىش» — `0804e15d`, 2026-12-09
> «احا هي دى الخطه الي كل يوم اتكلم فيه والمثيودلجي دا ولا كاني اتكلمت» — `67196b80`, 2026-12-09

<!-- HANDOVER:END -->

**الملف ده يتقرأ بعد `AGENTS.md`، مش قبله.** صف واحد لكل lane شغالة. سؤال واحد لكل صف: إيه اللي خلص، وإيه الفعل الواحد الجاي، ومين عليه الدور. **الـlane اللي بيتحرك هو اللي بيحدّث صفه، في نفس الكوميت اللي حرّكه.** لو الـlane خلص أو اتقفل، صفه يتشال في نفس الكوميت.

**الريجستري هو `_shared/LANE-REGISTRY.md`، والملف ده مش ريجستري.** الجدول اللي تحت بيقول الفعل الجاي لكل lane؛ مين lane ومين task، ومين على كل واحدة، وهل هي live ولا لأ، والعدد الوحيد للـlanes، كله في `_shared/LANE-REGISTRY.md` وبس. الملف ده مابيحملش عدد lanes، و`python3 scripts/registry-counts.py --repo .` بيفشل لو أي ملف تاني قال رقم مختلف عن اللي في الريجستري.

**قواعد القراءة، وهي اللي بتخلّي الجدول ده ينفع:**

- `?` معناها: **مفيش دليل في الريبو على الخلية دي.** مش تخمين، ومش استنتاج من خلية تانية. اللي عنده الدليل يكتبه بدل `?` ويسمّي مصدره.
- **`آخر كوميت (sha)`** = آخر كوميت لمس ملفات الـlane دي في الريبو ده، مختصر. لو شغل الـlane على branch أو في ريبو تاني، الخلية بتقول كده.
- **`آخر تحديث`** = تاريخ أحدث دليل على الـlane (كوميت أو سجل). الـlane اللي مالوش كوميت هنا تاريخه من السجل.
- **التفاصيل مش هنا.** الخلية بتشاور على مصدرها ومابتنسخش: `COMMITMENTS-2026-12-07-08.md` (اللي طلبه واتنفّذ ولا لأ)، `FINISH-LINES.md` (خط النهاية القابل للقياس لكل مشروع مفتوح والعدد الباقي)، `_shared/AGENT-TASKS.md` (AT-01…AT-39)، `_shared/LANE-REGISTRY.md` (مين lane ومين task، ومين على كل واحدة)، `_knowledge/LANES.md` (مين بيكتب إيه)، `programmes/_INDEX.md` (الخطوة الجاية لكل تارجت)، و`programmes/<slug>/STATE.md` (بيغلب الـindex).
- **الملف ده مش نسخة تانية من الحالة.** الـlive state هو `_shared/STATE.md` في جذر الريبو ده. النسخة اللي كان السطر ده بيشاور عليها في `chat-memory/STATE-NOW.md` على `Tawffik/agent-reference` مش مقروءة من هنا (زي ما `_shared/LANE-BRIEF.md:15` بيقول)، والريبو ده هو اللي بيتقرأ. ده جدول الخطوة الجاية لكل lane.

## السلسلة: من المعرفة للفلوس، وإيه اللي مقطوع فيها

الجواب على سؤاله في أربع بلوكات وثلاث وصلات. كل بلوك بيقول بيدّي إيه لللي بعده ومابيدّيهوش إيه، وكل وصلة بتسمّي الملف
أو السكربت اللي بيشيلها فعلاً. الحالة اللي مكتوبة هي اللي اتقاست (2026-12-09 01:10، على `6b9eeee9`)، وكل رقم جنبه المسار
اللي بيوريه. القسم ده اتعدّل مرة واحدة بعد ما نزل: الربط نزل في `3619d1ac` بعد نزوله بأربع دقايق، فالجملة اللي كانت بتقول إن
الخمس ملفات مابتذكرش كلاس بقت غلط، واتصلحت هنا ومعاها الـsha اللي غيّرها.

**المعرفة** — `_knowledge/`
بتدّي لللي بعدها: 9 ملفات كلاس و`INDEX.md` (صف لكل كلاس: أول تيست، وصفوف الستاك اللي بتوصله، والمسجّل المدفوع)، و62 صف `C`
في `_knowledge/classes/PRIMITIVES.md`، و`_knowledge/METHOD.md` بسبع مراحل والبوابة بينهم.
مابتديهوش: الربط نزل، بس في اتجاه واحد. من `3619d1ac` الخمس ملفات `_knowledge/targets/*/PIPELINE.md` بتسمّي ملفات الكلاس
اللي خطوتها الجاية محتاجاها، و`AGENTS.md` و`_knowledge/CONTRACT.md` خدوا بند 5a للـ`INDEX.md`، و`scripts/knowledge-wiring.py`
بقى بيفحص الربط ده (10 failures → 0) و`harness.yml` بيشغّله. اللي لسه ناقص: مفيش حاجة بترجّع نتيجة الـattempt لصف الكلاس
لوحدها، فالخلايا بتتملي بإيد،
و`_knowledge/classes/MAP-*.md` فيه ملف واحد بس (`MAP-superdrug.md`).

**الهارنس** — `scripts/zt_bind.py`، `scripts/zt_dupe.py`، `scripts/zt_prove.py`، `scripts/zt_validate.py`،
`scripts/gate-loop.py`
بتدّي لللي بعده: بوابة إثبات من 30 gate، وسجل تشغيل `_shared/HARNESS-STATE.json` (9 من 9 لينكات اتعملت على `ea6409c1`،
ولينك `fetch` ماتشغّلش).
مابتديهوش: مابيديش اتجاه. كل benchmark في `_shared/AGENT-TASKS.md` هو `landed(glob=...)`، يعني عدّ ملفات، فمفيش صف lane
بيقرا نتيجة هارنس ويتبني عليها خطوته الجاية. الهارنس بيمنع، ومابيوّديش.

**الأجنتس** — `_shared/AGENT-TASKS.md`، `_knowledge/LANES.md`، والملف ده
بتدّي لللي بعده: مين بيكتب إيه، والـbar بتاع كل lane، والخطوة الجاية الواحدة في الجدول اللي تحت.
مابتديهوش: 23 صف و4 alarms، وAT-13 (ميثودولوجي البج باونتي وملفات التارجت) `unmanned`، يعني `_knowledge/targets/**/PIPELINE.md`
مالهاش صاحب.

**البج باونتي** — `programmes/**`
بياخد من التلاتة: المرحلة والبرميتيف من المعرفة، وبوابة الإثبات من الهارنس، والـlane والـbar من الأجنتس.
بيطلّع: 17 attempt file، و`submissions/_QUEUE.md` (الكنديديتس وكل واحد واقف على إيه)، و`submissions/OUTCOMES.md`
(سجل الـoutcome لكل صف، وعمود `commit` هو اللي بيقول اتنفّذ ولا لأ).

**الوصلات التلاتة، واحدة واحدة:**

- **المعرفة ← الهارنس.** اللي بيشيلها: `scripts/zt_bind.py` (بوابة `bind`) و`scripts/evidence_header.py`. كل attempt file
  وكل evidence file لازم يسمّي `map_row:` أو `map_missing:` و`primitive:`، والبرميتيف ده صف `C` في
  `_knowledge/classes/PRIMITIVES.md`. حالتها النهاردة: أخضر — 32 attempt، 32 bound، 0 refused، map debt 13. اللي مابتنقلوش:
  ملفات الكلاس نفسها. اللي بيتطلب هو البرميتيف، ومفيش حاجة بتطلب من attempt إنه يسمّي كلاس؛ الربط اللي نزل في `3619d1ac`
  بيربط الكلاس بالـ`PIPELINE` وبيتفحص بـ`scripts/knowledge-wiring.py`، مش بالـattempt.
- **الهارنس ← الأجنتس.** اللي بيشيلها: `scripts/push.py` بينادي `scripts/gate-loop.py` قبل أي push، ومفيش flag بيعدّيها.
  حالتها: أحمر — 42 gate، وبترفض كل push دلوقتي، وآخرها push بتاعي الليلة. بتنقل رفض مش اتجاه: مفيش صف lane الـbenchmark
  بتاعه بيقرا نتيجة هارنس.
- **الأجنتس ← البج باونتي.** اللي بيشيلها: `_knowledge/LANES.md` (مين بيكتب إيه)، و`_shared/AGENT-TASKS.md` (الـbar)،
  و`programmes/_INDEX.md` (الخطوة الجاية لكل تارجت)، وملفات الـattempts نفسها. حالتها: شغالة، بس AT-13 من غير صاحب، والصفوف
  اللي عليها الدور بتتأخر من غير ما حد ياخد باله.

**الوصلة اللي مش موجودة، وهي اللي بيسأل عنها:** مفيش وصلة راجعة من البج باونتي للمعرفة، والسبب مش إن الداتا غايبة، السبب
إن اللي بيكتبها مش موجود. خلايا `Tested against` في ملفات الكلاس (`_knowledge/classes/knowledge/<CLASS>.md`، و`INDEX.md` بيلخّصها) بتتملي بإيد: 16 قياس على ثلاث
كلاسات (IDOR-ADMIN 5، BUSINESS-LOGIC 6، MASS-ASSIGNMENT 5) نازلين الليلة، وده عدد main الساعة 01:08 مش قياسي أنا. اللي مش
موجود هو المسار اللي بيكتب النتيجة لوحده: مفيش سكربت بيقرا `primitive:` من الـattempt ويكتب النتيجة في صف الكلاس اللي جت
منه، فكل خلية جاية محتاجة حد يفتكرها. الوصلة دي من غير صاحب، مش الداتا ناقصة. اللي لازم يبقى موجود علشان تبقى حقيقية: سكربت
واحد بيقرا `programmes/*/attempts/*.md` ويرجّع النتيجة لصف الكلاس في نفس الكوميت اللي دفع الـattempt، وجدول crosswalk بين
أسماء الستاك اللي في `INDEX.md` (hybris-occ، hybris-platform، wordpress، mattermost، meddbase) وأسماء التارجتس اللي في
`_knowledge/targets/` (wordpress-plugins، mattermost، okx، aiven، superdrug) — الجدول ده مش موجود في الريبو، وبمن غيره مفيش
سكربت يقدر يوصّل الاتنين حتى لو اتكتب.


**The sha column was refreshed against the tree on 2026-12-10, one `git log -1` per row over the paths the row names; a row whose paths no longer resolve keeps its old value and says so.** Where this table and `PLAN.md` section 2 or `DAY-PLAN-2026-12-10.md` disagree about what is live today, this table wins: it is a reading of the tree, and those two are plans.

| lane | آخر كوميت (sha) | اللي خلص | الخطوة الجاية (فعل واحد محدد) | الواقف (مين اللي عليه الدور) | آخر تحديث |
| --- | --- | --- | --- | --- | --- |
| الهارنس والأجنتس والأتمتة — `_shared/HARNESS-STATE.md`، `_shared/AGENT-TASKS.md`، `.github/workflows/` | `28436187` | تشغيل `20261209T065033Z` على `cec54c38`: PASS 11 من 11، ولينك `fetch` اتعمل تحت سكوب cloudinary (10 requests، 0 جديد مقابل 163 و54 مسجلين). `harness-run` و`harness-run-selftest` و`harness-scope` كلهم في `scripts/gate-loop.py` | الأربع لينكات اللي مابتكتبش أرتيفاكت (`queue`, `hunt`, `report`, `dupe`) — كل واحدة تكتب سطر حكمها في ملف يتعمله hash؛ والقائمة كلها في `_shared/LANE-GAP-harness.md` قسم the close-out | الهارنس | 2026-12-09 |
| ميثودولوجي البج باونتي — `_knowledge/METHOD.md`، `_knowledge/targets/**` (AT-13) | `e5269920` | `METHOD.md` و`PIPELINE.md` للمتارجت موجودين. الصف AT-13 من غير owner من 2026-12-08 لأن الأجنت اللي كان عليه اتمسح | إدخال ربط الكلاسات في `METHOD.md` بإيد lifecycle lane عند أنكور `**How.** _knowledge/from-finding-to-paid/` وتشغيل أربع أوامر تحقق بعده — AT-13 | `agent-01M80KM63GD47E9MXKG17X0HB3` (main) — AT-13: "which holds the METHOD insert" | 2026-12-08 |
| قاعدة المعرفة، ملفات الكلاسات — `_knowledge/classes/knowledge/**` (AT-06) | `28436187` | 11 ملف كلاس + `INDEX.md` + `MEASURE.md`. النزول `6063ef11`: 62 صف، 54 منهم بأنكور دليل حقيقي (COMMITMENTS #13) | أول attempt file تحت `_knowledge/classes/knowledge/` يورّي صف من التسعة بدل "nothing yet" — `MEASURE.md` | `agent-01M9B5ANBCGF9ZZ6DEKFQGBY9N` (AT-06) | 2026-12-08 |
| مراجعة الكلاسات — ليه الفايندنجز بتتسجّل by-design أو duplicate | `?` | مفيش: السجل بيقول "No lane, no update, no file" (COMMITMENTS #33) | خمس سطور منطوقة تجاوب السؤال ده — COMMITMENTS #33 | `?` | `?` |
| مسار الكتابة والـpush — `scripts/push.py`، `scripts/gate-loop.py`، `.githooks/` | `f39ee25d` | `scripts/push.py` بيشغّل `gate-loop.py --pre-push` قبل أي push ومفيش flag بيعدّيها (`_knowledge/LANES.md` §The push lane). الـlanes نفسها ماعندهاش توكن فبتبعت patches | توكن GitHub جديد يغطّي كل حاجة، على الأجنتس — COMMITMENTS #12 و#50 | هو — "needs him" (COMMITMENTS #50) | 2026-12-08 |
| البرامج الخارجية — `programmes/_INDEX.md`، `programmes/hubstaff`، `programmes/perlego` | `5f0c50a6` | `_INDEX.md` وفيه صفوف hubstaff وperlego (COMMITMENTS #31)، و`scope.md` مكتوب للتلاتة — اتقرا لايف 2026-12-09 06:31 | الفعل الجاي مش scope تاني: `programmes/hubstaff/STATE.md` القسم 1، البند 2 | `?` | `?` |
| البلوج والبورتفليو — ريبو `Tawffik.github.io` / `Tawffik/blog` | `?` (مالهاش ملفات في الريبو ده) | 74 URL في الـsitemap كلهم 200، 7 بوستات بمصادر markdown، `/knowledge/` 55 صفحة (COMMITMENTS #53) | الـ3 عيوب بتوع البورتفليو: الباتش على branch `prep/blog-portfolio-2026-12-08` ومتدفعش (COMMITMENTS #54) | هو — إخفاء `/blog/` قراره (COMMITMENTS #54) | 2026-12-08 |
| Shopify — `programmes/shopify/**` (AT-65) | `9c4e013b` | `STATE.md` مكتوب من جديد: dev store وهويتين جوّه، `SYSTEM-MAP.md` (S1-S10)، `KNOWLEDGE.md` (P1-P8)، `ANOMALIES.md` (A1-A3)، attempt 2026-12-08 verdict `dead`. صفر كنديديتس | `G1` جلسة الأونر: مسار براوزر `accounts.shopify.com` مايتحداش فيه، وبعدها عمليات `Customers` و`Orders` كأونر وتتكرر من `+guest` — `programmes/shopify/STATE.md` §6 | `agent-01M9B47AH5SSRF6QNYZEGBN3PH` (AT-21) — والسجل #41 بيقول الـlane اتوقف 2026-12-08 17:45، فالاثنين متعارضين | 2026-12-08 |
| الاستيراد وخريطة المصادر — `_ingest/**` | `ac99b554` | 1,030 صف Notion، 8 schemas، 195 ريبو starred، 138 Intigriti و50 YesWeHack بنسختين (COMMITMENTS #68). `MATRIX.md` اتبنى 2026-12-08T22:58 | فك `scope:hackerone` و`scope:bugcrowd` — الـcontents API بيرجع body فاضي (أكبر من 1MB)، ومحتاجين git clone بتوكن أو raw fetch — `_ingest/INDEX.md` | `?` — الـlane مش في `_knowledge/LANES.md` | 2026-12-08 |
| الديون — العشرين بند اللي طلبها (`_shared/OWNER-CORRECTIONS.md` الجزء الثالث) | `04d684f7` | 20 بند بكلامه وتاريخه وحالته، 16 منهم السجل مش بيوريهم متنفذين. وCOMMITMENTS #69 بيقول أربع أسئلة معلّقة عنده من غير ما يسمّيهم | `?` — السجل مابيسّميش فعل واحد للّين ده | `?` | 2026-12-06 |
| دروس الكورس — `_shared/LEARNING-SERIES.md` | `1dcae3c3` | Ep13 اتسلّم كامل: فيديو 2:03، لاب متبني ومتحقق منه من الـzip، thumbnail، باكدج نشر. Ep14 عدّى audio probe. الخطة 14 حلقة، 9 buildable (COMMITMENTS #56/#57) | رفع Ep13 — مستني سماعه وموافقته (COMMITMENTS #56: "Nothing uploaded — his listening QA and his go") | هو | 2026-12-08 |
| إعادة إنتاج MM-2 — `programmes/mattermost/reports/finding-2-private-run-read/` | `5134c175` | البروف اتبنى واتعاد حي 20:10 (COMMITMENTS #39) ونزل على main في `db424da1`: ست ملفات، والصف في `submissions/_QUEUE.md` حالته `queued` — proof recorded and proven | تعيين lane لـmattermost علشان صف MM-2 يبقى active: مفيش lane في `_knowledge/LANES.md` شايلة mattermost، والـone-target lock هو Superdrug لشهر ديسمبر — `submissions/_QUEUE.md` صف MM-2 | هو — "the row becomes active when the owner assigns a lane" (نفس الصف) | 2026-12-08 |
| مشروع الداتا ساينس — `Tawffik/ds-lifecycle-2026` | `?` | الريبو اتعمل private بـdescription (COMMITMENTS #64) والـspec اتبعت docx 20:13 (COMMITMENTS #63) | بناء المشروع جوه الريبو — لسه فاضي (COMMITMENTS #65) | `?` | 2026-12-08 |
| Lifecycle وملف الدورة — `programmes/superdrug/LIFECYCLE.md` | `7e2d9e58` | `LIFECYCLE.md` على main (131,643 بايت) بصفوف C42-C52 عند `6a0f795` (COMMITMENTS #22). سجل الـlanes `_knowledge/LANES.md` فيه 23 صف | الـpaid-order fixture: أوردر واحد + voucher + gift card (COMMITMENTS #37) | هو — محتاج وسيلة دفع بتاعته (COMMITMENTS #37) | 2026-12-08 |
| خريطة النظام — `programmes/superdrug/SYSTEM-MAP.md` | `5b283058` | `SYSTEM-MAP.md` (166,060 بايت)، أول كوميت `592a6238`، pass 6 نزل 2026-12-08 22:25 (COMMITMENTS #23) | fixture الـgift card والأوردر (`programmes/JOINT-PLAN.md` B3/B4) اللي كلاسات C33/C34 وC25-C28 واقفة عليه — SYSTEM-MAP §10.6 | هو — "money is not ours to spend" (§10.6) | 2026-12-08 |
