# Makera · Acoustic piano for Instagram Reels

I’m an amateur pianist sharing videos of my acoustic upright piano on Makera, my Instagram project. I’d love my Reels to sound as full and clear as the best piano performances I hear on Instagram, using the equipment I already own.

Some videos are just piano. Sometimes I talk to the camera or introduce a piece. Occasionally I speak while playing. IMG_007 puts all three situations in one recording so I can compare mixes. The piano comes first.

## What I want to hear

Start at 0:25 and listen through 0:47. On an iPhone, can you follow the melody as the chords grow fuller? On AirPods, do the high notes stay sweet when I play harder? The current automatic mix is too bright. I’d like more body in the left hand, a singing melody and a natural sense of space. The loud passage around 1:07 should feel powerful. The quiet playing around 1:44 should still sound delicate.

When I speak, I want my voice to feel close and natural without overwhelming the piano. Listen for room echo, sudden drops in background sound and words getting lost over chords around 1:21–1:25.

## How I record

- Piano L/R — two Microtech Gefell M 300 condenser microphones placed diagonally above the upright, feeding inputs 1 and 2 of an Arturia AudioFuse Studio.
- Voice — a Sennheiser MKE 2 lavalier plugged into a DJI Mic 2 transmitter. The wireless receiver feeds input 3 of the same AudioFuse.
- The AudioFuse connects directly to my iPhone over USB-C. Mavis records the three isolated channels at 48 kHz alongside a stereo preview.

For the trial, use WAVs 01, 02 and 03 together from time zero. File 03 already compensates for the wireless delay. File 04 is the original lav for sync checks only. File 05 is the overly bright mix for comparison. File 06 is for automation testing.

The three prepared mono WAVs are unprocessed apart from timeline placement and lav sync. Each has 6,120,624 samples at 48 kHz in 32-bit float. File 06 has black picture and the original isolated channels. Ignore the preview mix.

## Listen through IMG_007

| Time | What to hear |
| --- | --- |
| 0–5 s | Three sync claps. The first and third overload the lav. Exclude from gain estimates and suppress in the final print without shortening picture. |
| 5–24.5 s | Speech alone. Close and natural, free of doubled room sound. No sudden change in background at the piano entrance. |
| 25–47 s | Increasing touch. Follow the top line through the chords without sharpening each attack. |
| 47–48 s | Quiet “and louder” over a ringing chord. Preserve both the syllables and the decay. |
| 48–73 s | Strong playing, release, cue and fortissimo near 67 s. Compare perceived impact with the intro at the same playback volume. |
| 74–98 s | Transition to speech over piano. Listen to the words around 81–85 s. Keep accompaniment moving without pumping. |
| 100–124 s | Quiet introduction, then pianissimo. Resist raising the noise floor. Check mono around 109 s. A partial near 470 Hz sometimes weakens in mono. Investigate before changing phase or width. |
| 124–127.513 s | Voice returns over the tail. Preserve the picture end. |

## Listening comparison and follow-up

Level-match the old and new prints for tone, then listen at a fixed device volume for speech versus music. Check the encoded result on a phone and AirPods as well as stereo and mono playback. For the selected engineer in phase two only, explain which moments determine input trims, where you leave performance dynamics alone and how you handle a take without speech or without loud playing. Specify defensible integrated and short-term targets, a true-peak ceiling with encoding headroom, tolerances and what the pipeline does when it misses. The old mix measured about −11.1 LUFS-I and −1.18 dBTP. Choose your own targets.

Use the supplied recordings for this evaluation and project only. Keep them out of public repositories, portfolios and external AI services. AI coding assistants may work on the source code.
