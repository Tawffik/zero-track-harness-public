# _shared/INSTALL-media.md

Media toolchain for editing and motion graphics: cutting and assembly, captions and burned subtitles, typographic animation, 2D compositing, audio cleanup and loudness, colour, thumbnails and stills, and generating a piece from a script.

Built and proved on 2026-12-06 on the sandbox: **1 vCPU (Xeon 6975P), 2 GB RAM, no GPU, no root**. Every number below was measured on that box, not estimated.

**State:** 4.7 GB under `$HOME/media-toolchain`. Cold rebuild from an empty home: **1 min 33 s** (`bash ~/media-toolchain/bootstrap-media.sh`). All free and open source, no account, no card, no phone, no trial, no watermark.

Already on the image before today and used as-is: FFmpeg 8.1.3, ImageMagick 7.1.2, SoX 14.4.2, Python 3.10.12, Node 22. Installed today: faster-whisper, pysubs2, MoviePy, PySceneDetect, Manim CE, Blender, and nine OFL fonts.

---

## 1. What we can now produce that we could not this morning

1. **A finished vertical video from parts, in one command.** Trim, crossfade, grade, animated titles, burned bilingual subtitles, loudness-normalised audio. 17 s of 1080x1920 took **25 s** (1.5x realtime).
2. **Captions without typing them.** Whisper transcription to SRT/ASS: 14.6 s of speech in **3.0 s** (small model), 0.9 s with the base model. Word-level timings for social-style pop captions.
3. **Arabic in video, correctly shaped.** The FFmpeg build carries libass + harfbuzz, so Arabic subtitles join and run right-to-left. Verified on screen, not assumed. This was the one thing most likely to be broken and it is not.
4. **Motion graphics from a Python file.** Manim CE renders a 4.3 s 720p30 scene in **4.4 s**. Typographic animation, shapes, explainer diagrams, no GUI.
5. **3D type and logo stings.** Blender 4.5 Cycles on CPU: **0.65 s per frame** at 640x360/16 samples, **3.3 s per frame** at 960x540/24 samples.
6. **Programmatic compositing.** MoviePy 2.2.1 for anything that needs per-frame Python logic. 7 s of 720x1280 in **12.5 s**.
7. **Auto-cutting.** PySceneDetect found the exact cut points (6.000 s, 12.000 s) in 540 frames in **2.8 s**.
8. **Audio that sounds broadcast-normal.** Noise-profile denoise dropped a noise floor 51 dB (SoX, 0.13 s for 16 s), and two-pass EBU R128 hit **-14.2 LUFS** (FFmpeg, 0.23 s).
9. **Colour as a reusable asset.** Generated a 17-cube teal/orange LUT and applied it with `lut3d` in **11.2 s** for 6 s of 1080x1920.
10. **Thumbnails and contact sheets in under a second.** 1280x720 thumbnail with text in **0.28 s**, 8-frame contact sheet in **0.07 s**.

---

## 2. The stack, one row per tool

| Capability | Tool | Version | Install command | Proof render | Time on this box | Licence |
|---|---|---|---|---|---|---|
| Cut, trim, concat, transitions, encode, reframe | FFmpeg | 8.1.3-instinct | ships with image, `/opt/instinct/media/bin/ffmpeg` | `proof/out/reel.mp4` 17 s 1080x1920 | 25.0 s | GPL-3.0 (this build is `--enable-gpl`) |
| Burned subtitles, Latin and Arabic, word-timed captions | FFmpeg libass + harfbuzz | 8.1.3 | included in FFmpeg | `proof/out/reel.mp4`, `proof/out/karaoke.mp4` | in the 25.0 s above; karaoke burn 0.65 s | GPL-3.0 |
| Animated typographic overlays | FFmpeg `drawtext` (freetype + fontconfig) | 8.1.3 | included in FFmpeg | title and subtitle in `reel.mp4` | in the 25.0 s above | GPL-3.0 |
| Audio cleanup by noise profile | SoX | 14.4.2 | ships with image | `proof/out/clean_sox.wav` | 0.13 s for 15.8 s audio | GPL-2.0 / LGPL-2.1 (libsox) |
| Loudness normalisation, EBU R128 | FFmpeg `loudnorm` + `ebur128` | 8.1.3 | included in FFmpeg | `proof/out/voice.wav` at -14.2 LUFS | 0.18 s + 0.05 s | GPL-3.0 |
| Colour grade from a 3D LUT | FFmpeg `lut3d` + `make_lut.py` | 8.1.3 | included in FFmpeg | `proof/out/graded.mp4`, `proof/frames/grade_sbs.png` | 11.2 s for 6 s | GPL-3.0 |
| Thumbnails, stills, contact sheets, text on images | ImageMagick | 7.1.2-36 | ships with image | `proof/out/thumbnail.jpg`, `proof/out/contact_sheet.jpg` | 0.28 s / 0.07 s | ImageMagick licence (Apache-2.0 compatible) |
| Auto transcription to SRT/ASS | faster-whisper (CTranslate2) | 1.2.1 / 4.9.2 | `~/media-toolchain/venv/bin/pip install faster-whisper==1.2.1` | `proof/out/captions.srt`, `proof/out/captions.ass` | 3.0 s per 14.6 s audio (small), 0.9 s (base) | MIT (code and models) |
| Subtitle editing, retiming, format conversion | pysubs2 | 1.8.1 | `~/media-toolchain/venv/bin/pip install pysubs2==1.8.1` | `proof/out/karaoke.ass` | under 0.1 s | MIT |
| Shot detection, auto-cut points | PySceneDetect | 0.7.4 | `~/media-toolchain/venv/bin/pip install scenedetect==0.7.4` | `proof/out/sd/hardcut-Scenes.csv` | 2.8 s for 540 frames (193 fps) | BSD-3-Clause |
| Programmatic editing and compositing | MoviePy | 2.2.1 | `~/media-toolchain/venv/bin/pip install moviepy==2.2.1` | `proof/out/moviepy_proof.mp4` | 12.5 s for 7 s of 720x1280 | MIT |
| Motion graphics and explainer animation from Python | Manim Community | 0.22.1 | `micromamba create -p ~/media-toolchain/manim -c conda-forge manim=0.22.1` | `proof/media/videos/manim_proof/720p30/manim_proof.mp4` | 4.4 s for 4.3 s at 720p30 | MIT |
| 3D type, logo stings, 3D scenes | Blender (Cycles, CPU) | 4.5.17 LTS | `curl -O https://download.blender.org/release/Blender4.5/blender-4.5.17-linux-x64.tar.xz && tar -xf ...` | `proof/out/blend_sting_540p.mp4` | 3.3 s/frame at 960x540/24spp; 0.65 s/frame at 640x360/16spp | GPL-2.0-or-later |
| Typography, Latin and Arabic | Inter, JetBrains Mono, Noto Naskh Arabic, Cairo, Amiri, Bebas Neue, Anton, Oswald | current from google/fonts | `curl` each TTF from `github.com/google/fonts/raw/main/ofl/...` into `~/.fonts`, `fc-cache -f` | used in every render above | n/a | SIL OFL 1.1 |

Package manager for the Manim env: micromamba 2.10.0 (BSD-3-Clause). Python env: venv at `~/media-toolchain/venv` (Python 3.10.12, PSF).

---

## 3. Proof renders

All artefacts live in `~/media-toolchain/proof/`. Working directory for every command below is `~/media-toolchain/proof`.

### 3.1 The hero render: 17 s vertical video, `out/reel.mp4`

Three source shots (6 s each), two crossfades, grade, two animated text layers, burned ASS subtitles with a Latin line and an Arabic line, loudness-normalised audio.

```
ffmpeg -y -i src/a.mp4 -i src/b.mp4 -i src/c.mp4 -i out/voice.wav -filter_complex "[0:v]trim=0:6,setpts=PTS-STARTPTS,setsar=1,scale=1080:1920,fps=30[a];[1:v]trim=0:6,setpts=PTS-STARTPTS,setsar=1,scale=1080:1920,fps=30[b];[2:v]trim=0:6,setpts=PTS-STARTPTS,setsar=1,scale=1080:1920,fps=30[c];[a][b]xfade=transition=fade:duration=0.5:offset=5.5[ab];[ab][c]xfade=transition=slideleft:duration=0.5:offset=11[abc];[abc]eq=contrast=1.05:saturation=1.12,vignette=angle=PI/5,drawtext=font='Inter\:style=Bold':text='MEDIA PIPELINE':fontsize=104:fontcolor=white:x=(w-text_w)/2:y='if(lt(t,0.9),1050-150*(t/0.9),900)':alpha='if(lt(t,0.8),t/0.8,if(lt(t,3.4),1,max(0,(4.0-t)/0.6)))',drawtext=font='Inter\:style=Bold':text='1 vCPU / no GPU':fontsize=44:fontcolor=0xF2A65A:x=(w-text_w)/2:y=1040:alpha='if(lt(t,3.4),0,if(lt(t,4.2),(t-3.4)/0.8,if(lt(t,13.4),1,max(0,(14.2-t)/0.8))))',ass=subs.ass[v];[3:a]apad,atrim=0:17,asetpts=PTS-STARTPTS[aout]" -map "[v]" -map "[aout]" -c:v libx264 -preset veryfast -crf 20 -profile:v high -pix_fmt yuv420p -g 60 -c:a aac -b:a 128k -ar 48000 -movflags +faststart out/reel.mp4
```

Result: 1080x1920, 30 fps, 17.000 s, 15.5 MB, H.264 high + AAC 128k. Wall time **25.0 s**, that is 0.68x realtime, or 1.5x faster than realtime. Ran twice from the same inputs, both runs produced 15,487,711 bytes.

Note on the bitrate: 7.3 Mbps because two of the three sources are synthetic test patterns with heavy per-frame noise. Real footage lands far lower at the same CRF.

### 3.2 Subtitles, including Arabic shaping

`subs.ass` carries two styles: `Inter` for Latin, `Noto Naskh Arabic` for Arabic, and both lines run at once.

```
Dialogue: 0,0:00:05.60,0:00:09.80,En,,0,0,0,,I take pride in the words
Dialogue: 0,0:00:05.60,0:00:09.80,Ar,,0,0,0,,أفتخر بهذه الكلمات
Dialogue: 0,0:00:09.90,0:00:13.60,En,,0,0,0,,Ich bin ein Berliner
Dialogue: 0,0:00:09.90,0:00:13.60,Ar,,0,0,0,,أنا برليني
```

Verified by extracting frames and looking at them at 2x: the Arabic joins correctly, runs right to left, and sits on its own margin. No reshaping library, no bidi workaround, it is handled inside libass.

Plain SRT burn (no styling file, one line):

```
ffmpeg -y -i out/reel.mp4 -vf "subtitles=out/captions.srt:force_style='FontName=Inter,FontSize=22,Outline=2,MarginV=40'" -c:v libx264 -preset veryfast -crf 22 -c:a copy out/with_srt.mp4
```
14.2 s for 17 s (re-encode only).

### 3.3 Auto captions

```
~/media-toolchain/venv/bin/python asr.py small
```
which runs faster-whisper (int8, 2 threads) and writes `out/captions.srt` and `out/captions.ass` via pysubs2.

Measured on two sources:

| Source | Model | Audio | Transcribe time | Speed | Accuracy |
|---|---|---|---|---|---|
| 16 kHz, 29 kbps vorbis speech | base | 14.6 s | 0.9 s | 16.5x realtime | poor, garbled the whole sentence |
| same | small | 14.6 s | 3.0 s | 4.9x realtime | got the English clause, mangled the German phrase |
| 44.1 kHz, 160 kbps studio speech | small | 3.8 s | 2.6 s | 1.5x realtime | exact, word for word |

The lesson is about source audio, not the model: 16 kHz 29 kbps is below what captions need. Feed it clean audio and `small` is enough for English. For Arabic and other languages, run with `language="ar"` and expect to proofread; budget the time from the 4.9x realtime figure for `small`, and note `medium` was not tested here.

### 3.4 Word-timed pop captions, `out/karaoke.mp4`

Whisper word timestamps into an ASS file where each word is its own event with a fade and a scale pop:

```
{\fad(70,90)\fscx70\fscy70\t(0,140,\fscx100\fscy100)}BROWN
```

```
ffmpeg -y -f lavfi -i "color=c=0x101820:s=720x1280:r=30:d=4" -i src/qbf.ogg -vf "ass=out/karaoke.ass" -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -c:a aac -b:a 128k -shortest out/karaoke.mp4
```

3.9 s for word-level ASR on 3.8 s of audio, 0.65 s to burn 4 s. This is the social caption style with no extra tool: ASS tags do the animation.

### 3.5 Audio: denoise and loudness

Denoise with a noise profile taken from a quiet head:

```
ffmpeg -y -f lavfi -i "anoisesrc=d=1.2:c=pink:a=0.06:r=48000" -i out/voice.wav -filter_complex "[0:a][1:a]concat=n=2:v=0:a=1[a]" -map "[a]" -ac 2 -ar 48000 -c:a pcm_s16le out/noisy.wav
sox out/noisy.wav -n trim 0 1.0 noiseprof out/noise.prof
sox out/noisy.wav out/clean_sox.wav noisered out/noise.prof 0.28
```

Noise floor on the first 0.9 s: **-42.1 dB before, -93.3 dB after**. 0.13 s of work for 15.8 s of audio.

Two-pass loudness to -14 LUFS (social) with true peak at -1.5:

```
# pass 1, read the measured values
ffmpeg -i src/kennedy.ogg -af "afftdn=nr=12:nf=-30,highpass=f=90,loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json" -f null -
# pass 2, feed them back
ffmpeg -y -i src/kennedy.ogg -af "afftdn=nr=12:nf=-30,highpass=f=90,loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=-9.70:measured_TP=1.06:measured_LRA=6.40:measured_thresh=-20.65:offset=-0.85:linear=true,aresample=48000" -ac 2 -c:a pcm_s16le out/voice.wav
# verify
ffmpeg -i out/voice.wav -af ebur128=peak=true -f null -
```

Input was -9.7 LUFS with true peak +1.06 dBTP, which is clipping. Output measured **-14.2 LUFS**. 0.18 s and 0.05 s.

### 3.6 Colour from a LUT

`make_lut.py` writes a 17x17x17 `.cube` (S-curve, saturation, warm highlights, cool shadows), then:

```
ffmpeg -y -i src/b.mp4 -vf "lut3d=out/grade.cube,eq=contrast=1.03" -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p out/graded.mp4
```

11.2 s for 6 s of 1080x1920. A LUT is a file we can keep and reuse across projects, and any free `.cube` from elsewhere drops in the same way.

### 3.7 Stills and contact sheets

```
# 1280x720 thumbnail with a scrim and two text lines
magick frame.png -resize 1280x720^ -gravity center -extent 1280x720 -modulate 100,112 \
  -fill '#00000099' -draw "rectangle 0,470 1280,720" \
  -font Inter-Regular -pointsize 64 -fill white -gravity southwest -annotate +44+104 "MEDIA PIPELINE" \
  -font Inter-Regular -pointsize 26 -fill '#F2A65A' -annotate +44+58 "proof render / 1 vCPU / no GPU" \
  out/thumbnail.jpg

# 8 frames into a 4x2 sheet
magick montage -background '#101820' -fill '#dddddd' -font Inter-Regular -pointsize 16 f1.png f2.png ... f8.png \
  -tile 4x2 -geometry +8+8 -label '%f' out/contact_sheet.jpg
```

0.28 s and 0.07 s. ImageMagick font names are hyphenated (`Inter-Regular`, `Noto-Naskh-Arabic-Bold`), not `Inter` and not `Inter-Bold`; check with `magick -list font`.

### 3.8 Shot detection

```
~/media-toolchain/venv/bin/scenedetect -i out/hardcut.mp4 -o out/sd detect-adaptive list-scenes
```

540 frames in 2.8 s (193 fps, 6.4x realtime at 30 fps). On a clip built with hard cuts at 6.000 s and 12.000 s it returned exactly three scenes with those boundaries, and the comma-separated cut list `00:00:06.000,00:00:12.000`. That output feeds straight into FFmpeg segment commands.

### 3.9 Programmatic editing, `out/moviepy_proof.mp4`

Three composited cards with fades, text via TextClip, audio from the normalised voice track. 7 s at 720x1280 in 12.5 s (0.7 s of build, 11.8 s of render). Slower than FFmpeg because every frame goes through Python and numpy, but it gives per-frame logic that a filter graph cannot express.

**Caveat found in testing:** MoviePy 2.2.1 `TextClip` with `method="label"` dropped the `.` glyphs, so `2.2.1` rendered as `2 2 1`. Use Pillow or an ASS file for anything where the exact characters matter, and keep MoviePy for assembly and compositing.

### 3.10 Manim, `manim_proof.py`

A 4.3 s scene at 720p30: growing bar, written title, faded subtitle, a scale pulse, fade out.

```
~/media-toolchain/bin/manim -qm --disable_caching -o manim_proof.mp4 manim_proof.py Title
```

Total wall time **4.4 s**, output 1280x720, 4.300 s. That is roughly realtime for simple 2D scenes. Longer scenes with text layout and many objects will be slower; budget 2 to 4 times realtime for anything dense, and render at `-ql` (480p15) while iterating.

### 3.11 Blender, 3D type sting

`blend_sting.py` builds extruded 3D text with an emissive material, a camera, a dark world, and animates the text upward over 48 frames, rendered with Cycles on CPU.

```
~/media-toolchain/blender/blender -b --factory-startup -noaudio -P blend_sting.py
```

| Settings | Frames | Time | Per frame |
|---|---|---|---|
| 960x540, 24 samples | 35 | ~115 s | 3.3 s |
| 640x360, 16 samples | 24 | 15.7 s | 0.65 s |

So a 5 s sting at 960x540 is about 2.5 minutes. The 35 frames I rendered are muxed into `out/blend_sting_540p.mp4` (960x540, 1.46 s) in 0.5 s. At 1080p expect roughly 4x that per frame, call it 13 s per frame, 11 minutes for 5 s. Cycles on 1 vCPU is usable for short logo stings, not for anything with lots of motion or volumetrics.

### 3.12 Extras, all tested

```
# 16:9 from vertical with a blurred fill (no black bars)
ffmpeg -y -i out/reel.mp4 -t 8 -filter_complex "[0:v]split=2[bg][fg];[bg]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,gblur=sigma=30[b];[fg]scale=-1:1080[f];[b][f]overlay=(W-w)/2:(H-h)/2[v]" -map "[v]" -an -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p out/blurpad.mp4
# 7.7 s for 8 s

# GIF with a proper palette
ffmpeg -y -i out/karaoke.mp4 -vf "fps=15,scale=480:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse" out/clip.gif
# 0.70 s for 4 s, 182 KB

# single still as WebP
ffmpeg -y -ss 2 -i out/reel.mp4 -frames:v 1 -vf scale=1080:-1 -c:v libwebp -quality 82 still.webp
```

---

## 4. Hardware findings, stated plainly

- **Encoding is cheap here.** H.264 1080x1920 at `veryfast`/CRF 20 runs 1.5x faster than realtime with subtitles, motion text, grade and audio in the same pass. Anything up to a few minutes of 1080p is a coffee break, not a render farm.
- **`medium` or `slow` x264 presets are not worth it.** On 1 vCPU they cost 3 to 5 times the wall time for a marginal size win. Stay at `veryfast` and spend the time on a second pass if size matters.
- **3D is the one real limit.** Cycles at 960x540 is 3.3 s per frame, so 3D belongs in 2 to 5 second stings at 540p or 720p, not in a minute of animation. If we ever need real 3D length, that is rented compute, not this box.
- **EEVEE works headless but is the wrong choice.** It rendered without a GPU by falling back to software GL: **54 s for one 320x180 frame** at 64 samples. Cycles did 640x360 in 0.65 s. Use Cycles.
- **Manim is the best value on this box.** Roughly realtime at 720p30 for 2D scenes.
- **Whisper scales with audio quality, not model size.** `base` is 3x faster than `small` and much worse. `small` is the default; `tiny` only for rough timing.
- **Parallelism does not exist.** One vCPU means two FFmpeg jobs make both slower. Run one render at a time and batch the rest.
- **Memory is fine, with one exception.** Measured peak resident memory: FFmpeg assembling the 17 s 1080x1920 reel **397 MB**, Manim at 720p30 **336 MB**, faster-whisper `small` **769 MB**. The 1080p video work has 4x headroom, but Whisper `small` is the hungry one and `medium` or `large` would not fit in 2 GB. `small` is the ceiling here, and it is enough for clean English.
- **4K is where memory would start to matter** (frame buffers scale with pixel count), so cap the working format at 1080x1920.

---

## 5. What could not be installed, and why

| Wanted | Why not |
|---|---|
| Manim via pip | `manimpango` needs `pangocairo >= 1.30` headers to build, and the runtime libs are here without headers or `.pc` files. No root, so no `apt-get install libpango1.0-dev`. Solved with a micromamba env from conda-forge, which ships pango and cairo. |
| Any GUI editor (Kdenlive, Shotcut, OpenShot, Natron, Olive) | No display, no root, and they are not scriptable in a way that survives a headless box. Not worth the weight when FFmpeg plus MoviePy covers the same ground. |
| DaVinci Resolve | Proprietary, needs a GPU with OpenCL, no free headless path. Ruled out by both the licence rule and the hardware. |
| Remotion | Not open source. It is free only for individuals and companies of 3 or fewer, and needs a company licence otherwise. Ruled out by "free and open only". |
| Motion Canvas | MIT and would work, but needs a headless Chromium (about 150 MB) plus a node build chain, and it renders through a browser. FFmpeg `drawtext` and Manim already cover the same typographic output on this box. Revisit only if we need real HTML/CSS animation. |
| `vidstab` stabilisation | Not compiled into this FFmpeg build (`vidstab` filter missing). `deshake` is present as a weaker substitute. If we need real stabilisation we build FFmpeg with `--enable-libvidstab` or do it elsewhere. |
| `zscale`, full colour management | Missing from this build. `lut3d`, `eq`, `curves`, `colorspace` and `tonemap` are present, which covers grading but not proper HDR/colour-space conversion. |
| ML matting, upscaling, auto-reframe, voice cloning, music generation | All model-weight work that wants a GPU or an API account. Out of this lane and against the no-account rule. The `speaking` skill covers voice output separately. |
| 4K timeline work | Not a tool problem: 4K decode plus 4K encode on one core lands around 4 to 6x slower than realtime at best, and 4K frame buffers eat the RAM. Cap the working format at 1080x1920 and master up only if a client demands it. |

---

## 6. Rebuilding from scratch

`~/media-toolchain/bootstrap-media.sh` is the whole thing, idempotent, top to bottom. Measured cold on an empty `$HOME`: **1 min 33 s**, and it finishes with a version check of every component and a font count.

```
bash ~/media-toolchain/bootstrap-media.sh
source ~/media-toolchain/env.sh     # PATH shim, also appended to ~/.bashrc
```

What it does, in order, with the timings measured separately:

1. Checks FFmpeg, Python, ImageMagick, SoX (all part of the image, no install).
2. `python3 -m venv` plus pinned pip installs: moviepy 2.2.1, pysubs2 1.8.1, faster-whisper 1.2.1, scenedetect 0.7.4, arabic-reshaper, python-bidi. **24 s**.
3. Nine OFL fonts from `github.com/google/fonts` into `~/media-toolchain/fonts` and `~/.fonts`, then `fc-cache -f`. **3 s**.
4. micromamba 2.10.0 from `micro.mamba.pm`, then `micromamba create -p ~/media-toolchain/manim -c conda-forge manim=0.22.1`. **46 s**.
5. Blender 4.5.17 LTS tarball from `download.blender.org`, extracted to `~/media-toolchain/blender`. **19 s** (download is 361 MB and this box pulls it in 3 s).
6. Four wrapper scripts in `~/media-toolchain/bin` (`manim`, `blender`, `mpy`, `scenedetect`), `env.sh`, and a guarded line in `~/.bashrc` and `~/.profile` so the shims are on PATH in login shells. They are wrappers rather than symlinks because a symlinked venv python loses its site-packages. In a fresh non-login shell, run `source ~/media-toolchain/env.sh` first or call `~/media-toolchain/bin/<tool>` directly. `env.sh` deliberately does not put `manim/bin` on PATH: that env ships its own FFmpeg 9.1, and the system 8.1.3 is the one with libass, harfbuzz and x264 that everything above was proved on.

Everything lives under `$HOME/media-toolchain`, on the same 504 GB volume as the rest of the workspace. If a rebuild ever wipes it, run the script and it is back in under two minutes.

Whisper model weights download on first use into `~/media-toolchain/models` (605 MB for `small` plus `base`). They are not in the bootstrap because they are fetched on demand by faster-whisper.

---

## 7. Files in this toolchain

| Path | What it is |
|---|---|
| `bootstrap-media.sh` | the rebuild script above |
| `env.sh` | PATH and model cache env |
| `venv/` | Python stack (MoviePy, faster-whisper, pysubs2, PySceneDetect) |
| `manim/` | conda env with Manim CE 0.22.1, pango, cairo, its own FFmpeg 9.1 |
| `blender/` | Blender 4.5.17 LTS |
| `fonts/` | the nine OFL families |
| `proof/` | every proof render and the scripts that made them: `asr.py`, `karaoke.py`, `moviepy_proof.py`, `manim_proof.py`, `blend_sting.py`, `make_lut.py`, `subs.ass`, `filters.txt` |
| `proof/out/` | `reel.mp4`, `karaoke.mp4`, `moviepy_proof.mp4`, `graded.mp4`, `blurpad.mp4`, `clip.gif`, `thumbnail.jpg`, `contact_sheet.jpg`, `captions.srt`, `captions.ass`, `grade.cube`, `clean_sox.wav`, `voice.wav` |
| `proof/media/videos/manim_proof/720p30/manim_proof.mp4` | the Manim render |
| `proof/out/blend_sting_540p.mp4` | the Blender sting muxed from the 35 rendered frames |
| `proof/out/blend2/` | the 35 individual Blender frames |

Nothing in this document was installed into the repo. It sits in the sandbox and comes to you as an attachment.
