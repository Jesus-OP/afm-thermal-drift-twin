# Video (narrated with ElevenLabs, ≤ 2:20)

Files in `docs/video/`:

| file | what |
|---|---|
| `narration_elevenlabs.txt` | the whole voice-over in one piece, with `<break time="1.0s" />` between slides |
| `segments/01.txt … 09.txt` | the same text split per slide (one audio file per slide) |
| `slides/slide_01.png … 09.png`, `video_slides.pdf` | Full-HD slides for the video (`python scripts/09_video_slides.py`) |
| `../../scripts/10_make_video.py` | builds the MP4 from the slides and the audio (needs ffmpeg) |

**Length.** 300 words. At a typical ElevenLabs pace (about 150 words/min) this is about
2:00 of speech, plus 8 × 1 s pauses and 2 s of lead-in and tail: about **2:10**. A slower
voice (≈ 140 words/min) gives about 2:20. If the result is longer than 2:20, raise the
voice speed slightly (1.05–1.1). The script prints the total and warns above 2:20. Numbers
are written out in words so that the voice reads them correctly.

**Option A, one file per slide (most robust).** Generate `01.mp3 … 09.mp3` from
`segments/01.txt … 09.txt` with the same voice and settings. Put them in one folder and run

    python scripts/10_make_video.py --segments-dir path/to/folder

The script inserts exactly 1 s of silence between slides.

**Option B, one file.** Paste `narration_elevenlabs.txt` into ElevenLabs and save the MP3.
The `<break time="1.0s" />` tags work with the Multilingual v2 / Turbo / Flash models.
Eleven v3 ignores them; use option A with v3. Then run

    python scripts/10_make_video.py --audio narration.mp3

The script changes slide at the 8 longest pauses in the audio.

Output: `docs/video/afm_thermal_drift_twin.mp4` (1920×1080, H.264/AAC). The script prints
when each slide starts and ends.

## Narration and timing (estimated at 150 words/min)

| slide | starts | on screen | voice-over |
|---|---|---|---|
| 1 | 0:00.5 | Title + `fig03` (how drift distorts a scan) | When you heat the sample stage of an atomic force microscope, the image bends. Each part warms at its own pace, so the tip keeps drifting long after the stage reaches temperature. We built a digital twin of that drift. |
| 2 | 0:17.5 | `fig01`: synthetic instrument | A synthetic instrument stands in for the real one: five thermal nodes, a heater that can saturate, four noisy holder sensors, and three-axis drift from expansion, bending, clamp hysteresis and creep. |
| 3 | 0:30.9 | Twin equation + `fig10` (posterior time constants) | The twin is simple: three thermal modes plus linear creep, all in physical units. We calibrate it on one heating programme, with time-stamped particle tracking that turns every particle the tip crosses into a precise drift measurement. |
| 4 | 0:46.7 | `fig08`: held-out validation | On three unseen programmes, including a fast ramp that saturates the heater, it predicts drifts of up to one and a half micrometres within two to six nanometres. |
| 5 | 0:58.9 | `fig12` (D ramp) + `fig17` (live steering) | So we can correct every pixel from live sensor readings. During a fast ramp, classical correction leaves sixteen nanometres of distortion; the twin leaves two. We can even steer the scanner live, locking the image on its region. |
| 6 | 1:15.1 | `fig14`: forecast vs horizon | Because the heating programme is known, the twin also forecasts the drift twenty minutes ahead within about twelve nanometres. Persistence and extrapolation miss by hundreds. |
| 7 | 1:26.1 | `fig15`: agent vs rules | A Claude agent uses that forecast to decide when to scan and when to wait. On held-out episodes it scored two point seven, against two point five for the best rule and three point one five for an oracle. Its transcripts also exposed a bug in our forecast, now fixed and reported. |
| 8 | 1:47.9 | `fig16`: inverse design | The twin can also design the experiment: a brief overshoot in the heating programme settles the drift in seven minutes instead of fifteen. |
| 9 | 1:58.1 | What failed + how to reproduce | We report what failed too, such as overconfident Bayesian bands and a Kalman filter that inherits biased registration. Everything is open and reproducible with one command. |

Estimated total: 2:10.0.
