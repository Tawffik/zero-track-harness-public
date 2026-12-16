# HOLD (CUMULATIVE) v3.2 - anchor record, 15 December 2026

This file is the check the next implementation of the hold definition should run against. It
records what three independent readers printed on the same masters, with the file versions that
produced the numbers. It is not a fixture: every figure below came from decoding the master.

## The definition, in one paragraph

Decode the master at its native frame rate and native resolution with `-fps_mode passthrough`,
greyscale, and print the decoded frame count beside the master's. Compare every frame to the FIRST
FRAME OF THE CURRENT RUN, never the previous frame. A pixel changed = grey delta of 20 or more, INCLUDING a pixel sitting exactly at 20 (ruled 15 Dec; the earlier `> 20` comparison is retired). A
frame breaks the run when EITHER changed pixels are 0.3 per cent of the frame OR any 8-connected
changed region has a bounding box wider than 20 px or taller than 40 px (cell scaled from the
decoded width). The cursor exclusion applies only to a change confined to one text cell that
reverses within 2 s, measured on the pixels returning to the run's reference. THAT EXCLUSION IS
UNREACHABLE AT ANY RESOLUTION WHERE THE CELL SCALES WITH THE FRAME: at 1080p the area bar is 6,221
px and one text cell is 800 px, so a change confined to one cell can never reach the area bar, and
the region path fires only when a box EXCEEDS the cell, so it cannot trigger that path either. It
is stated for completeness, not because a reader should ever fire it. A reader that reports a
non-zero exclusion count is therefore OUT OF SCOPE rather than stricter, and a reader that treats a
small non-reversing change as a break has added a third breaking condition the definition does not
contain.

A break ends the run at the previous frame and starts the next run at that frame. Hold = frames / fps. All times are
index / fps. Report the longest run with its row id and both indices, the consecutive figure beside
it, and the gap.

## Implementations that agree

| reader | sha256 | notes |
|---|---|---|
| lane C `lane-b/scripts/hold_v3.py` | e8344c26a69d40ab84030d3ee7ec31fef9179a8b81732ca336983ccbeed63580 | scipy.ndimage 8-connected labelling, `--inclusive` switches >= vs > |
| gate lane `hold-v32-55557e68.py` | 00f076d9b2a240581b227c00fea53f3cefaa154c79421cc39ce7c48f4c55f208 | pure-Python component walk, >= 20 |
| mechanism lane `hold-reader-v3-d4e12370.py` | 6d5f0debbade4f8abda894ceb82420e9af68eacdfb1f31e95648af2c98503835 | NO cursor exclusion in the code although its docstring describes one - the docstring is the defect, not the code |

All three agree at `>= 20` on both decks. Figures produced with `> 20` are stale by a few breaks and
must be marked with the comparison they used rather than deleted: on ep4 the same file gives 199
breaks with `> 20` and 202 with `>= 20`, and 3.440 s either way. The earlier 199-versus-202
divergence between readers was that comparison and nothing else.

## Anchors

ep4 - `/downloads/ep4h/build/assembly/ep04-auth-v6.mp4`, md5 `7fbb724bae484632ac9d1beabb44f6b9`,
25 fps, 7,885 frames. Longest run index 7543 to 7628 inclusive (301.720 s to 305.120 s), 86 frames,
**3.440 s**. Row b12-6 (terminal, 301.72-305.16). All three readers agree; the gate lane's reader
reports end-exclusive 7629 for the same run.
Grey sha256 at native 1920x1080: frame 7543 `55b6a7c6f42108a234d01fbb6998f3f7f282bdbfe34014c76551819d9a6292fd`,
frame 7628 `654e6acbade5c3a71567340f812a8c2930e82dedc7b9e87e00f1a6715a8712cc`.

ep5 - `/downloads/lane-b/assembly/ep05-master.mp4`, md5 `9e05e7ae54a299414480a61cfcc5a341`,
30 fps, 4,905 frames. Longest run index 449 to 539 inclusive (14.967 s to 17.967 s), 91 frames,
**3.033 s**. Re-measured at `>= 20`: identical - 903 breaks, same run, same indices. All three readers agree, break at frame 540.
Grey sha256: frame 449 `bb62084fc5679f3fa75801da3762013c96f4352d94817ba47716ff10850ef51d`,
frame 539 `91d086f518ceb66ea2c90c52d22373a7b57a6028256cc73da5e0aa78977827b3`.

ep0 and ep1 are NOT anchored here: neither master exists on the lane C box. Their earlier 3.400 s
and 3.433 s figures were v2 readings taken through a resampling decode and are withdrawn, not
carried forward.

## What the cross-check found, in order of how much it matters

1. A resampling decode invents frames. Without `-fps_mode passthrough`, ffmpeg produced 4,912
   frames from ep5's 4,905-frame master; the seven duplicates shifted run boundaries by two frames.
   Every reader must print decoded frames beside the master's.
2. Resolution is not a free parameter. The same file reads 3.440 s at native and 3.440 s at 960x540
   on ep4, but 3.033 s at native and 3.300 s at 960x540 on ep5 - a 0.267 s shift, larger than most
   of the margins being argued over. A figure measured at 960x540 is not evidence within a fifth of
   a frame of the ceiling.
3. The threshold comparison is unpinned. The definition says "grey delta 20" and does not say
   whether a pixel exactly at 20 counts. On ep4 the whole 199-versus-202 break difference between
   two readers is this: `> 20` gives 199 breaks, `>= 20` gives 202, and the anchor is 3.440 s either
   way. Pin it, or two readers will keep disagreeing by a few breaks on every deck.
4. THE ANCHORS COVER TWO DECKS, NOT SIX. ep0, ep1, ep7 and ep8 are absent from this box, so
   nothing here validates an implementation against them, and "the anchors agree" must never be
   read as "the set is measured". ep0's and ep1's earlier 3.400 s and 3.433 s were v2 readings
   through a resampling decode and are withdrawn; ep7 and ep8's 3.433 s were measured at 960x540,
   where ep5 alone shifts by 0.267 s, and are unmeasured until decoded at native.
5. The cursor exclusion is unreachable as written, at any resolution where the cell scales with the
   frame: the area bar at 1080p is 6,221 px and one text cell is 800 px, so a change confined to one
   cell can never reach the area bar, and the region path fires only when a box EXCEEDS the cell.
   It fired 0 times on both anchored decks. Any implementation reporting hundreds of exclusions is
   excluding something the rule does not describe, and every such exclusion makes a hold shorter.

## If your reader disagrees with these numbers

Do not trust the anchor and do not adjust your reader to match it. Reproduce the chain in this
order and report the FIRST step that diverged:

1. DECODE COUNT. Does your decoded frame count equal the master's (ep4 7,885; ep5 4,905)? A
   mismatch is a resampling decode, and every number after it is worthless.
2. FRAME COUNT AND RATE. Does ffprobe agree with the declared count, and is the rate 25 fps on ep4
   and 30 fps on ep5? A rate disagreement moves every time in the file.
3. BOUNDARY HASHES. Do your greyscale sha256 values for the four frames above match? If they do
   not, you are not looking at the same pixels and no rule change will fix it - check `-pix_fmt
   gray`, the absence of a scale filter, and the colour conversion.
4. THE RUN. Only now compare the longest run, its start index, its frame count and its breaks.

A disagreement that starts at step 1 is a decoder problem, one that starts at step 3 is a pixel
problem, and one that starts at step 4 is a rule problem. They have different fixes and conflating
them is how a definition gets rewritten to accommodate a bug.

## Agreement on ONE deck is not validation

Run both anchored decks, or you have tested the clock against itself. The two defects this record
caught in a fourth reader produce the SAME answer on ep5 and completely different answers on ep4:

- it held `FPS = 30` as a constant instead of probing the stream, so on ep4 (25 fps) every time was
  1.2x short - 3.440 s reported as 2.833 s, a FAIL turned into a comfortable PASS - while on ep5
  (30 fps) it was exactly right;
- it computed duration as (frames - 1) / fps, one frame short on every deck, which shows as 3.000 s
  where 91/30 is 3.033 s.

Its run boundaries were identical to the anchors on both decks: same start index, same end index,
same frame count. Only the clock was wrong. A reader that agrees on a 30 fps deck alone would have
passed both defects.

## Readers that failed the anchors, and the step they failed at

| reader | sha256 | first step that diverged |
|---|---|---|
| `hold_v32-11125d51.py` | 540db7aba1f18618dfb3c9015cd1bb2723ee6d61f29828c1c50b8e241886c54d | step 2: `FPS = 30` hardcoded, so ep4's 25 fps times were 1.2x short; plus a one-frame-short duration formula on both decks. Its run indices and frame counts matched exactly on both. |
| `hold-reader-v3-d4e12370.py` | 6d5f0debbade4f8abda894ceb82420e9af68eacdfb1f31e95648af2c98503835 | none on the two anchored decks; its docstring describes a cursor exclusion the code does not contain. |
