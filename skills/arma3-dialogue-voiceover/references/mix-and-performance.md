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

## Check for slow speech and excess silence

Run the pace audit on the exported OGGs with the cue manifest or delivery report. The report uses `spoken_text` when a cue has an approved adaptation.

    python scripts/audit_pace.py path/to/mission path/to/delivery-report.json

The output includes overall words per minute, estimated words per minute after removing detected quiet intervals, and the intervals in seconds. Defaults flag speech under 130 estimated active words per minute for lines with at least three words, internal pauses of at least 1.2 s, and trailing silence of at least 0.55 s. Adjust these values with `--minimum-wpm`, `--pause-limit`, and `--tail-limit` after comparing with a scene the mission maker approved. The word count is most useful for languages that separate words with spaces. Intentionally slow delivery, pauses and detection errors can all trigger a finding. Review each flagged cue in context. The audit exits nonzero when it finds a cue to review.

- If active speech is already brisk, trim only excess quiet. Preserve the pause's function, keep room for consonants and breaths, and cut or join copies at quiet points. For example, a 2 s hesitation in an urgent line can often be shortened while leaving a clear beat.
- If the articulation itself is slow, try speeding up the working copy by a modest amount using pitch-preserving tempo. Compare with the same speaker's neighboring lines. If pronunciation or acting becomes unnatural, use a new performance when possible.
- Recheck transcription, level and decoded peak on the edited OGG. Regenerate its `.lip` and update the playback duration. Review nearby trigger timings and dependent transitions if the change leaves a gap or causes overlap.

    ffmpeg -n -i cue.ogg -af atempo=1.12 -ac 1 -c:a libvorbis -q:a 5 cue-faster.ogg

## Voice gate

For Sudetenland, the mission maker requested adult male voices for all roles. A female-sounding or childlike take in that campaign is a blocking defect, including short replies and interjections. Other projects may have different casts, so follow their explicit requirements.

- For Sudetenland, cast only adult male voices. When cloning is authorized, use an approved adult male line as the reference.
- Check every finished cue, not just the cast sheet: a synthetic take can drift from its reference. Listen to it; a median pitch above about 180 Hz is a useful flag for review, not proof either way.
- Re-record a rejected take as its own cue with the established voice, then check it against the original dialogue and the character's approved reference. Keep the cue in the [repair queue](audio-transfer.md#delivery-coverage) until the replacement passes or a concrete blocker prevents further work.

## Local speech synthesis fallback

When a local model is explicitly selected and authorized, one option is [Pocket TTS](https://github.com/kyutai-labs/pocket-tts) by Kyutai, which clones a voice from a reference recording. Use only reference audio you are allowed to clone, and check the model's license and credit requirement before publishing. Do not switch models or reword blocked content to bypass a provider's block.

- It takes no acting direction, so delivery depends on the reference and the text.
- Very short reference audio (about 2 s) is likely to give a weaker clone. Prefer a longer, clean sample.
- Foreign names may need phonetic respelling in the synthesis input, for example `Zhishka` for `Žižka`. Keep the original spelling in captions and in the cue sheet.
- Render several takes per cue and rank them by transcribing each with speech recognition. Ranking does not guarantee a clean result: list the cues that still transcribe badly and listen to them.
- Save transcripts after each cue, so an interrupted batch does not lose its review data.

## Direct the actor before adjusting the mix

Assign every cue a delivery note from its function in the scene. Ask who hears it, what just happened, whether the character needs to carry over noise, which word must land, and how the next person responds. Put directions in the speech tool's direction field or bracketed cues, leaving spoken wording intact. Use the same cast unless the role changes.

| Cue function | Direction to try |
| --- | --- |
| Ordinary exchange | Listen, react, and leave space for the other person's reply. Use normal projection |
| Formal briefing | Speak steadily and clearly to the room. Stress the key names and decisions. Keep breaths between points |
| Order | Start decisively. Project to the intended listener and stress the action word. End cleanly and leave room for acknowledgment |
| Sudden warning | Use a short, more projected burst. Stress the warning word. Avoid dragging the line out |
| Radio report | Keep short phrases and distinct call signs. Use a measured cadence under pressure |
| Shout or call across noise | Give the actor a real reason to project. Preserve consonants and breath without clipping |

Review an order, a warning, and a normal line side by side before rendering a full mission. A shouted cue should still sound urgent after leveling; if it sounds like quiet speech played louder, change the performance direction. Keep force and timing distinct from gain.

Render isolated interjections, whispered code words, and unfamiliar names as independently recoverable cues. Put pronunciation guidance in the provider's direction field and preserve the visible caption. When a very short cue is hard to validate, compare it with adjacent speech from the same actor and check the complete words on the isolated export.

## Dry audio for native routing

For native `kbTell`, supply a single clean, dry OGG and let Arma apply the selected channel. Keep call signs and words such as “over” and “out” in the spoken transcript. In the recording directions, ask for clean close-miked speech with a concise delivery. Explicitly exclude radio EQ, static, squelch, beeps, and distortion. Apply channel effects to a separate asset only when the project uses a scripted route that requires it.

Audition the exported OGG outside Arma, including the onset, sign-off, and tail. Baked-in radio effects may survive a correct transcript and loudness check. If the source has a removable click or burst isolated from speech, trim it and recheck the export. For effects embedded in the voice, request a clean retake using the same approved performer under the provider's review rules. Update timing and regenerate any `.lip` sidecar when replacing the audio. If the source sounds dry, compare native playback close to the actual speaking unit and from farther away to locate the effect. When listening is unavailable, record that this check remains pending.
