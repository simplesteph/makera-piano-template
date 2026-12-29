# Makera Piano · Pro Tools automation

I’m an amateur pianist sharing videos of my acoustic upright piano on Makera, my Instagram project. I’d love my Reels to sound as full and clear as the best piano performances I hear on Instagram, using the equipment I already own.

Some videos are just piano. Sometimes I talk to the camera or introduce a piece. Occasionally I speak while playing. IMG_007 puts all three situations in one recording so I can compare mixes. The piano comes first.

[Recording setup and listening guide](LISTENING.md) · Start with the solo piano at 0:25–0:47.

## First milestone · paid listening comparison

Three engineers will each receive $150 USD for an independent mix and master of IMG_007. All three are paid for their completed trial. No unpaid audition is requested. Wait for a funded Upwork milestone before starting.

Return one stereo 48 kHz, 24-bit PCM WAV aligned to picture zero through 127.513 s (6,120,624 frames). Keep the timeline intact and suppress the opening sync claps. Use 01, 02 and 03 together. Name the DAW and plug-ins so we can confirm compatibility. Keep your session, settings, process and code private during this stage. No automated render or video is needed for the trial.

Use included Pro Tools plug-ins or tools available free to the client on Apple Silicon Mac. No paid extras, expiring trials or custom Python audio processing. Choose a sound you can reproduce in the automation phase. Submit privately through Upwork.

We will compare the three prints at matched playback loudness for tone, then at their delivered levels for impact. We listen for melody clarity without glare, warmth, natural dynamics, intelligible speech over chords, smooth room tone and mono translation. One engineer will be selected for the separate automation phase. Only that phase requires disclosure and implementation of a repeatable workflow.

## Second phase · selected engineer only

**The commissioned deliverable is a fully working, automated pipeline.** After one-time setup on an Apple Silicon Mac, one command must turn a new Mavis ISO recording into a finished stereo WAV, a picture-preserving MOV and a quality report. The public starter implements media handling and synchronization. The engineer owns the sound, the session, the control code and the tested integration through delivery.

## Run the starter

Use Python 3.12 with ffmpeg and ffprobe on PATH. The test MOV in the applicant kit uses black picture and the original isolated audio. Keep media outside Git. Give every run a fresh directory.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python pipeline.py prepare "/path/to/007 06 Mavis test - black picture.mov" runs/check
```

Compare runs/check/sync.json with [example-sync.json](example-sync.json). The generated left.wav, right.wav and lav.wav correspond to listening files 01–03. Those files already include sync. Never shift them again. To test timing directly use 01, 02 and **04** instead of 03. The over-bright print 05 is for listening only. The test movie replaces the image and retains the three original ISO signals on their picture timeline. Ignore the preview mix.

## How to measure delay

1. [media.py](media.py) checks for one picture stream, a stereo preview and three mono PCM tracks at 48 kHz in piano L, piano R, lav order. Preserve stream timestamps relative to picture. In 007 the shared audio start is 2,744 samples after picture. This is separate from the wireless delay.
2. [sync.py](sync.py) looks for isolated sharp peaks in 2 ms blocks against quieter preceding and following windows. Require a unique right-channel peak within 4 ms of the left. Compare their midpoint to a unique lav peak within ±180 ms, rejecting ambiguous matches. This measures the effective arrival difference including acoustic paths.
3. For 007, the claps at 2.119, 3.245 and 4.202 seconds give lav lags of 1,603, 1,650 and 1,626 samples. Their median is 1,626 samples or 33.875 ms. Advance only the lav by that amount and zero-fill the end. Preserve the piano pair. Recompute on every take, including wired lavs. A negative lag delays the lav.
4. Require at least two matches within a 2.5 ms total spread for a constant correction. Otherwise fit drift only with at least four matches spanning at least 60% of the take, spaced over 200 ms apart, slope magnitude under 0.001 and residuals under 1 ms. The opening claps alone cannot establish drift. Unverified matches stop preparation with a report. A sharp note can resemble a clap. Check evidence before suppressing sync sounds.

## Complete the render path

Target command after implementation, with a working profile supplied by the engineer

```sh
python pipeline.py render "new-take.mov" runs/new-take --profile profile.json
```

[engineer.py](engineer.py) deliberately raises until implemented. [profile.example.json](profile.example.json) leaves the acoustic decisions open. Keep the three responsibilities below even if you revise the interface.

1. **Calibrate.** Identify speech, solo piano, overlap and transitions per take. Record the windows chosen and rejected, reference levels, confidence, stereo linkage, bounded gain moves, timing and fallbacks in plan.json. Handle missing sections. Distinguish changed preamp gain from a genuinely soft performance. Exclude claps, silence, bleed and decays from gain estimation. Do not copy listening timestamps into the algorithm.
2. **Render.** Deliver an editable reference session and a reusable clean template. Prefer Pro Tools with included AAX plug-ins. Describe your automation route, e.g. PTSL and session routing, and verify offline recall. Use only approved free alternatives if needed. No new purchases, subscriptions or custom Python EQ, dynamics or mastering. Scripts can analyze, synchronize, orchestrate and drive DAW automation. Work in a new session copy, guard against existing open sessions, close only what the job opened and release the app it launched after success. No manual import, rides, bounce dialogs or export on a normal run.
3. **Verify.** Render stereo 48 kHz PCM24 from picture zero to picture end. Enforce duration, channel layout, finite levels, true peak, target loudness and mono checks. Report chosen targets, actual LUFS-I, short-term loudness by section, dBTP, flags and actions. Fail visibly on missing plug-ins, invalid inputs or an unsafe bounce. The supplied export helper copies video, checks timing, orientation, colour and encoded picture payload, and verifies that the output has one unchanged stereo print.

## Automation acceptance

Read [the listening brief](LISTENING.md). Demonstrate 007, a repeat run and a second compatible take with different gain or timing. Supply automated tests, installation instructions, dependency versions, the session/template, code and a sample report. The automated output is the mix we evaluate. A beautiful hand mix alone cannot pass. All source recordings and production sessions stay out of public Git. Use the hiring platform for proposals. Development moves to private GitHub access after selection.
