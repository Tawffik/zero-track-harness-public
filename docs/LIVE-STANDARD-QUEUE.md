# The standard's open queue

**What this is.** Items that are proven by measurement but are not yet in `docs/LIVE-STANDARD.md`, because the
instrument that implements them is not the published one. An entry here names the defect, the rule, the measurement
that proves it, and the adoption condition. **When the build that implements the rule ships, the entry becomes a version
row in the standard and this entry closes.** The standard is cut on a schedule; the queue is what feeds it.

**Why a rule waits here rather than going straight in.** A standard that describes behaviour the published build does
not have is the same false claim in a more authoritative place: a lane reading it would believe a check was applied
that was never run. The measurement goes in the queue, where it is dated and attributable, and the rule goes into the
standard on the same day the instrument carries it.

---

## Q1. NARRATION SYNC anchors on a clip's first sample, not on the row's speech

**Status** OPEN, opened 16 December 2026, by Series lane E.

**Defect.** live-gate/1.2.28 compares the position of a row's **clip first sample** with the row's **mark**
(`row_clip_anchor` in `gate.py`, and the clip branch of `sync.align` in `sync.py`). `timeline.py` builds each row's
audio from the clip's trimmed speech and records `lead_trim = i/SR`, so on any deck built that way the clip's head sits
`lead_trim` **before** the mark by construction and every row reads `-lead_trim`. On ep03 slice 1 that is nine of ten
rows read as voiced 193 to 300 ms before their mark against a 40 ms tolerance, and NARRATION SYNC FAILED on a deck whose
narration is in sync. The same error moves the `+-0.5 s` waveform search window by `2 x lead_trim`, so the four rows
whose `2 x lead_trim` exceeds 0.5 s fell outside it and were reported as NO CLIP ANCHOR rather than as figures: one
defect, two symptoms, and the second one hides the first.

**Rule.** The expected value is the row's **mark**. The measured value is the clip's head position in the master **plus
the clip's own first sustained sound inside the clip**, which is measured on the clip alone and is therefore independent
of the master the head position is measured in. A clip's first sample is not its speech, and a declared `lead_trim` is
not an input to the expected value.

**Measurement that proves it.** ep03 slice 1, master sha256 `0369d09201493219...`, 126.800 s. With the anchor corrected,
all nine voiced rows sit within **12.3 ms** of their marks against the 40 ms tolerance, at waveform correlation
0.9991 to 0.9999: ep3-b2 +2.0, b2-b +4.7, b2-c +12.3, b3 -0.3, b3-b +4.7, b4 +4.0, b4-b +1.0, b5 +7.3, b5-b -1.3 ms.
Independently, the master's own PCM crosses the gate's floor (0.02, sustained 0.03 s) at mark +0, +7, +3, +0 and +7 ms
on the five rows that had failed. **Two instruments, agreeing within 2 ms.** The sidecar's own `speech` field was 0.0 on
all 31 rows when this was found, a placeholder printed on every sheet as "clip onset 0 ms"; it is now measured, 0.15 to
0.40 s, and agrees with the declared `lead_trim` to within 7 ms.

**No sheet exists from the corrected build**, and the entry says so rather than implying one: the sandbox that produced
these numbers caps a command at 120 s and kills detached processes, and the gate's hold pass alone runs 122.9 s on one
core, so a full run could not be completed. The figures above come from the patched build's own `clip_match` on the same
master plus the master's PCM. Evidence: `series/episodes/ep03/README.md`, `row-starts-ep03.json`,
`row-starts-ep03.peaks.json`.

**Adoption condition.** The gate lane takes the patch into **1.2.29**. The patched build is local:
`gate-1.2.28-anchorfix2-1adc3fbe.pyz`, sha256
`1adc3fbe073e91e4088fec1dec1cdb7bb662a44ab28c7535067781199bc19242`; the change is two hunks, `row_clip_anchor` in
`gate.py` and the clip branch of `sync.align` in `sync.py`. **When 1.2.29 ships, this becomes a version row in
`docs/LIVE-STANDARD.md` and this entry closes.**

**What the row must say, so it is not lost in the move.** The number that failed was produced by the instrument, not by
the deck, and it was quoted as a finding for several hours. The check that would have caught it is the one this queue
exists for: a check's expected value and its measured value must both name the thing they are about, and "the clip's
first sample" is not the row's speech.
