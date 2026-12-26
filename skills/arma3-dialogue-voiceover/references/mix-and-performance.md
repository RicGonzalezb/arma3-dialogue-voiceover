# Dialogue mix and performance

## Set a level before rendering the batch

1. Pick a clip the mission maker approves in Arma. Record its decoded integrated loudness in LUFS and its playback route. Compare against the original accepted asset, since the same line may have been re-exported since the listening test.
2. Start at the reference level for speech, with an optional 1–2 dB lift if requested. A good audit starts with a ±2 LU tolerance and a decoded true-peak ceiling of −1 dBTP. Read these as relative production targets, not a substitute for listening. If there is no accepted reference, first mix and test a short scene before establishing one.
3. Audit the final OGGs after filtering and conversion. Measure both versions of an adaptive cue. Check that their durations and audible starts match. A short interjection can have an unstable integrated reading, so compare it with adjacent cues by ear. Retain intentional dynamic differences only after checking intelligibility.
4. Test from the scripted player position with the normal audio settings, music, vehicles, and ambience. Check the quietest voice, the loudest delivery, and the loudest background cue. If the source file measures well but is hard to hear, check attenuation, interior filters, mixer routing, and score masking before boosting the file. Where the score masks speech, temporarily lower it and restore its previous scripted gain afterward.

From the skill folder, with FFmpeg installed:

    python scripts/audit_voice.py path/to/voice --reference path/to/approved.ogg --gain 1.5

The command writes JSON and exits nonzero if it finds a level, peak, silence, or decode problem. Use `--reference-lufs -19.5` when only the accepted clip's measurement is available. Check recordings by ear in Arma before calling the mix finished.

If the mission maker requests twice the audio amplitude, add approximately 6 dB to the previous target. For a mix calibrated at −18 LUFS, the next target is about −12 LUFS. Double amplitude does not mean double perceived loudness. Apply compression or limiting as needed, then measure the decoded exports again so a gain change cannot introduce clipping unnoticed.

For a project with a loudness floor, use `--minimum-lufs` and keep the value with the project settings. Give a quiet take an exception only when the cue sheet explicitly calls for a whisper or subdued delivery. `--allow-quiet` accepts one relative filename per use. Apply it to both exports of the cue if applicable. Do not infer whispers from a low source level or from punctuation. Quiet exceptions still have to pass the peak, silence, and decode checks.

## Direct the actor before adjusting the mix

Assign every cue a delivery note from its function in the scene. Ask who hears it, what just happened, whether the character needs to carry over noise, which word must land, and how the next person responds. Put directions in the speech tool's direction field or bracketed cues, leaving spoken wording intact. Use the same cast unless the role changes. Record radio performances dry and add the channel sound afterward.

| Cue function | Direction to try |
| --- | --- |
| Ordinary exchange | Listen, react, and leave space for the other person's reply. Use normal projection |
| Formal briefing | Speak steadily and clearly to the room. Stress the key names and decisions. Keep breaths between points |
| Order | Start decisively. Project to the intended listener and stress the action word. End cleanly and leave room for acknowledgment |
| Sudden warning | Use a short, more projected burst. Stress the warning word. Avoid dragging the line out |
| Radio report | Keep short phrases and distinct call signs. Use a measured cadence under pressure |
| Shout or call across noise | Give the actor a real reason to project. Preserve consonants and breath without clipping |

Review an order, a warning, and a normal line side by side before rendering a full mission. A shouted cue should still sound urgent after leveling; if it sounds like quiet speech played louder, change the performance direction. Keep force and timing distinct from gain.
