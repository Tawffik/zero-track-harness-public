# INSTALL-content.md — production & distribution lane

Built 2026-12-06 on the workspace box (Ubuntu 22.04, 1 vCPU, 1.9 GB RAM, no GPU, Python 3.10.12).
Everything below was installed **and then run to produce a real artifact**. Versions are the ones
that are actually on disk, not what the docs say. Nothing here posts anything anywhere.

Rebuild from zero: `bash _shared/rebuild-content.sh` (≈ 4 minutes on this box; ~7 GB of disk).
Everything lands under `/home/sandbox/tooling` (venv, voices, models, kit scripts) so a sandbox
restart only needs the script re-run, not re-discovery.

---

## 1. Tool table

| # | Capability | Tool | Install / signup path | Version | Proof artifact | Free limit | Licence |
|---|---|---|---|---|---|---|---|
| 1 | Trim, crop, scale, concat, encode, mux, loudness-normalise | **ffmpeg** (preinstalled) | already on PATH at `/opt/instinct/media/bin/ffmpeg`; build has `libx264 libx265 libass libfreetype libfribidi libharfbuzz libvpx libopus` | 8.1.3-instinct | every mp4 here | none | LGPL-2.1+ / GPL-2+ build |
| 2 | Long recording → candidate shorts (silence + scene + transcript scoring) | **ffmpeg `silencedetect`/`scdet`** + **PySceneDetect** + `shorts.py` | `pip install scenedetect` | 0.7.4 | `short_ar_01.mp4`, `short_en_01.mp4` | none | BSD-3-Clause |
| 3 | Vertical reframe 16:9→1080x1920: face tracking, saliency, screen mode | **OpenCV** + `autocrop.py` | `pip install "opencv-python-headless<5"` (5.x dropped `CascadeClassifier`) | 4.14.0 | `short_ar_01.mp4` (screen), `face_track.mp4` (face) | none | Apache-2.0 |
| 4 | Speech to text with word timings, EN + AR | **faster-whisper** (CTranslate2) | `pip install faster-whisper`; models auto-download from HF, no token needed | 1.2.1 (ctranslate2 4.9.2) | `demo_t.srt/.json`, all caption files | none (local CPU) | MIT; models MIT |
| 5 | Translation AR↔EN offline | **Argos Translate** | `pip install argostranslate` + `pkg.download/install` for `ar→en`, `en→ar` | 1.11.0 | `short_ar_01_ar.srt` | none | code MIT; weights CC-BY-4.0 (OPUS-derived) |
| 5b | Better-quality MT alternative (tested, kept installed) | **Helsinki-NLP/opus-mt-en-ar** via transformers | `pip install transformers sentencepiece sacremoses` | transformers 5.20.2 | `mt_compare.py` output | none | CC-BY-4.0 |
| 6 | Narration EN + AR, natural, no key | **edge-tts** (Microsoft Edge neural voices) | `pip install edge-tts` — no account, no key | 7.4.2 | `voice_ar_edge.wav` (`ar-EG-SalmaNeural`) | free service, unpublished throttle, needs network | package GPL-3.0; voices are Microsoft's |
| 7 | Narration EN + AR fully offline | **piper-tts** + ONNX voices | `pip install piper-tts`; voices from `huggingface.co/rhasspy/piper-voices` | 1.9.0 | `voice_ar_piper.wav` (`ar_JO-kareem-medium`), `voice_en_piper.wav` (`en_US-ryan-high`) | none | package GPL-3.0; voices per-voice (see VOICES.md) |
| 8 | Styled subtitles, RTL-correct Arabic, burn-in | **libass** inside ffmpeg + `captions.py` | nothing to install | ffmpeg 8.1.3 | `short_ar_01.mp4` | none | — |
| 9 | Thumbnails (1280x720) and vertical covers (1080x1920) from a template | **Pillow** + **arabic-reshaper** + **python-bidi** + Noto/DejaVu fonts | `pip install pillow arabic-reshaper python-bidi` | 12.3.0 / 3.1.0 / 0.6.12 | `thumb_ar.jpg`, `thumb_en.jpg`, `cover_en.jpg` | none | MIT-CMU / MIT / LGPL-2.1; fonts OFL-1.1 / Bitstream Vera |
| 10 | What people actually search: YouTube autocomplete + page-1 view counts | **keywords.py** + **yt-dlp** `ytsearch` | `pip install yt-dlp` (already present) | yt-dlp 2026.10.21 | `kw_en.md`, `kw_ar.md`, `kw_ar_bounty.md` | unofficial endpoints, no key, throttle after a few dozen queries | yt-dlp Unlicense |
| 11 | Public performance numbers without an account | **stats.py** via `yt-dlp --flat-playlist` | as above | 2026.10.21 | channel-level view counts (see §4.4) | none, but see bot-check limit | Unlicense |
| 12 | Owner-only analytics (impressions, CTR, retention, watch time) | **YouTube Data API v3 + YouTube Analytics API** | Google Cloud project → enable APIs → OAuth consent (free, **no card**) → 10 000 units/day | not installed | **not proven — needs the account** | 10 000 quota units/day | Google ToS |
| 13 | Scheduling + cross-posting | **plan.py** (copy + limits + `.ics`) + each platform's own scheduler | nothing to install | — | `publish.md`, `platform_copy.json`, `schedule.ics` | see §4.5 — no free account-free auto-poster exists | — |
| 14 | Probe, montage, OCR screenshots for evidence | **ffprobe**, **ImageMagick**, **tesseract** (preinstalled) | already on PATH | IM 7.1.2-36, tesseract 4.1.1 | montages used to verify every frame here | none | ImageMagick licence / Apache-2.0 |

Kit scripts live in `/home/sandbox/tooling/kit/` (`kitlib.py tts.py transcribe.py translate_srt.py
captions.py autocrop.py shorts.py thumbnail.py keywords.py stats.py plan.py`). Each has `--help`
and a docstring with a working example.

---

## 2. The five commands that do the job

```bash
P=/home/sandbox/tooling/venv/bin/python; K=/home/sandbox/tooling/kit

# 1. narration with sentence-accurate captions (AR or EN, edge or piper)
$P $K/tts.py --engine edge  --lang ar --text-file script_ar.txt --out vo_ar.wav --srt vo_ar.srt
$P $K/tts.py --engine piper --lang en --text-file script_en.txt --out vo_en.wav --srt vo_en.srt

# 2. transcribe a recording (any length), word timings included
$P $K/transcribe.py --input long.mp4 --model small --lang auto --out-prefix long_t --words

# 3. long recording -> N vertical shorts, captions burned, optionally translated
$P $K/shorts.py --input long.mp4 --outdir out --n 3 --lang en --translate-to ar --mode screen

# 4. thumbnails and covers from a template
$P $K/thumbnail.py --size 1280x720 --template dark-tech --lang ar \
   --headline "ثغرة SSRF في بوابة دفع" --sub "طلب واحد أعاد مفاتيح السحابة" \
   --badge "CVSS 9.1" --mark "@channel" --photo face.jpg --out thumb_ar.jpg

# 5. keyword research + per-platform copy + a calendar file
$P $K/keywords.py --seed "ssrf bug bounty" --lang en --out kw_en.md
$P $K/plan.py --meta meta.json --outdir out
```

---

## 3. What each artifact proves

| Artifact | What it proves | Facts |
|---|---|---|
| `short_ar_01.mp4` | 16:9 recording → 1080x1920 vertical, English speech → Arabic burned captions, screen-mode layout (nothing cropped away) | 22.3 s, 1080x1920, h264+aac, produced in 25 s wall on 1 vCPU |
| `short_en_01.mp4` | same pipeline, English captions, different source window | 22.9 s, 1080x1920 |
| `face_track.mp4` | face-tracking crop follows a moving speaker | 10 s source, face found in **40/40** sampled frames, 404x720 crop window simplified to a 2-point path, out 1080x1920 |
| `voice_ar_edge.wav` | Arabic-Egyptian narration that does not sound like a robot | 23.9 s, `ar-EG-SalmaNeural`, −14 LUFS |
| `voice_ar_piper.wav` | same line, fully offline, no network at all | 24.0 s, `ar_JO-kareem-medium`, 7 s CPU to synthesise |
| `voice_en_piper.wav` | offline English narration | 4.5 s, `en_US-ryan-high` |
| `thumb_ar.jpg` | Arabic headline + Latin acronym (SSRF) on one line, correct RTL, correct glyph fallback | 1280x720 |
| `thumb_en.jpg`, `cover_en.jpg` | same template, English, landscape and vertical | 1280x720 / 1080x1920 |
| `kw_en.md`, `kw_ar.md`, `kw_ar_bounty.md` | real search demand + competition for both audiences | autocomplete + page-1 view counts |
| `publish.md`, `platform_copy.json`, `schedule.ics` | per-platform copy with limits checked, importable schedule | YouTube/TikTok/IG/X |
| `demo_16x9.mp4` | the synthetic 84 s "tutorial recording" used as source (so the pipeline is reproducible) | 1280x720, 12 fps |

---

## 4. Findings that change how we work (measured, not assumed)

### 4.1 Arabic in video: what actually breaks, and what fixed it
- **libass + fribidi + harfbuzz** (this ffmpeg build) renders Arabic correctly with **no** pre-shaping:
  letters join, order is right-to-left, punctuation lands on the correct side. Verified frame-by-frame.
- **Font size is not language-neutral.** At equal point size Noto Sans Arabic looks ~25 % smaller than
  DejaVu. `captions.py` multiplies the Arabic size by 1.28 — without that, Arabic captions look like
  fine print next to English ones.
- **Character budget is not language-neutral either.** At 1080 wide, 21 Latin chars per line fit where
  only 19 Arabic chars do. Both are set per language in the `shorts` preset.
- **Pillow has no font fallback.** A headline mixing Arabic and "SSRF" drew tofu boxes until the
  renderer was switched to DejaVu Sans for mixed-script lines (it carries both scripts). Pure-Arabic
  lines still use Noto Kufi/Sans for looks. This is the single most common way Arabic thumbnails
  silently break.
- **ASS style lines are positional.** One extra field silently shifted `ScaleX` to 0 and made every
  caption invisible with ffmpeg exiting 0. If captions "don't appear" but the burn succeeded, check
  the style line field count first.

### 4.1b OpenCV 5.x removed the Haar cascades
`opencv-python-headless` 5.1.0 installs fine and then fails at `cv2.CascadeClassifier` — the legacy
objdetect API is gone. Pinned to `<5` (4.14.0). Anything written against the 4.x API will break
silently on a fresh install without the pin.

### 4.2 Translation quality (honest numbers)
Same five sentences, both engines, EN→AR:

| Sentence | Argos 1.11 | opus-mt-en-ar |
|---|---|---|
| "…a bug that paid more than a year of recon." | "وجدت **حشرة** دفعت أكثر من سنة من الإستطلاع" | same error ("حشرة") |
| "One request. Full cloud access." | "طلب واحد وصول سحابة كاملة" | "طلب واحد، دخول كامل للسحابة" |
| "The fix took them four days. An allow list, not a block list." | "الإصلاح أخذهم أربعة أيام قائمة مسموح بها وليس قائمة" | "المُحدّد أخذ منهم أربعة أيام، قائمة مُسمّح بها، وليس قائمة قطع." |

Both translate "bug" as **حشرة** (insect) and "recon" as **استطلاع** (survey). Conclusion:
**MT is a draft generator, not a publisher.** For Arabic output either write the Arabic script natively,
or translate and then edit — `translate_srt.py --glossary ثغرة SSRF ...` pins terms so the security
vocabulary survives. This is the one place in the lane where a human pass is still mandatory.

### 4.3 Arabic search intent is not what the English keyword implies
`keywords.py --seed "ثغرة"` (the obvious word for "vulnerability") returns **game cheats**:
"ثغرة هاي داي", "ثغرة الحصول على رونالدينيو", median page-1 views 244 649 on the bare word.
"باگ باونتي" returns **zero suggestions** — nobody searches it. The Egyptian/Arab audience for security
content does not use the vocabulary we would translate from English; the seed has to be found
empirically, per topic, before scripting. English side behaves normally ("what is ssrf vulnerability":
median 59 728 views on page 1, 2 results over 100k).

### 4.4 YouTube public numbers: what works and what is blocked
- `ytsearch` metadata (views of top results) works — that is what keyword research uses.
- **Per-video page scraping is blocked from this IP**: "Sign in to confirm you're not a bot". So
  `stats.py` cannot read an individual video's likes/comments without cookies.
- `--flat-playlist` on a **channel** URL does work and returns per-video view counts
  (verified on `@NahamSec/videos`). That is the account-free analytics path.
- For owner metrics (impressions, CTR, retention, watch time) the honest route is the YouTube
  Analytics API: Google Cloud project + OAuth, free 10 000 units/day, no card. Not installed because
  it needs the channel account — one 10-minute setup once the channel exists.

### 4.5 Scheduling and cross-posting: the honest answer
There is **no free, card-free, account-free auto-poster.** Buffer's free plan (3 channels, 10 queued
posts) and Metricool's free tier both need an account; anything that "just posts" needs OAuth on each
platform. What this lane provides instead, and what is genuinely reliable:
1. `plan.py` produces the exact copy per platform with the limits checked (YouTube title 100 /
   description 5000 / tags 500 chars; TikTok 2200; IG 2200 + 30 hashtags; X 280 per tweet).
2. `schedule.ics` holds the slots — import into Google Calendar (or the user's calendar) and it becomes
   the publishing reminder that already exists.
3. Native schedulers (YouTube Studio, TikTok, Instagram, X) are free, unlimited and do the actual
   posting at the chosen time.

### 4.6 Compute reality on this box (1 vCPU, 1.9 GB)
- faster-whisper **base int8 ≈ 8x realtime** (84 s audio in 10 s); **small** ≈ 1.2x; **medium** ≈ 0.4x.
  Use base to find clip boundaries, small for captions that ship.
- One 22 s vertical clip with burned captions: **25 s wall**. A 10-minute recording → 3 shorts ≈ 3 min.
- piper synthesises 24 s of speech in **7 s CPU**; edge-tts is faster but needs network.

---

## 5. What we could not do, and why

| Gap | Why | What would close it |
|---|---|---|
| Speaker diarization (who spoke when) | `pyannote` needs a Hugging Face token (account) | HF account + token, or manual labelling |
| Better Arabic MT than Argos/opus-mt | a 7B+ model does not fit in 1.9 GB RAM and would run at ~1 tok/s | a paid API, or a bigger box |
| whisper medium/large captions | CPU-only: medium is 0.4x realtime | GPU |
| Auto-posting to YouTube/TikTok/IG/X | needs OAuth on each platform | channel accounts + OAuth apps |
| Owner analytics (CTR, retention) | needs YouTube Analytics API OAuth | one-time Google Cloud setup |
| Music/voice separation (background music under speech) | demucs needs torch audio models, heavy for 1.9 GB | bigger box |
| Person/object tracking better than Haar faces | no YOLO/MediaPipe weights installed | `ultralytics` (AGPL) or MediaPipe |
| Arabic text-to-speech that is *fully* free and unlimited *and* natural | piper is unlimited but flatter; edge is natural but a free service | accept the trade-off per video |

---

## 6. Rebuild

`_shared/rebuild-content.sh` re-creates the whole thing from a clean box. It is idempotent and prints
each version at the end. Total download ≈ 7 GB (most of it is `torch`, which arrives only because
Argos Translate depends on `stanza`; if disk matters, skip Argos and use opus-mt instead).
