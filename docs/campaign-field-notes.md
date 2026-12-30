# Field notes from a campaign addon

The workflow originated in an existing single-player campaign packaged as an Arma 3 addon. A scan of its 20 mission sources found 754 dialogue cues. The pilot episode had 30 trigger occurrences across six speaker variables. That scale made an inventory useful, but source inspection still mattered: the same command handled both casual conversation and the formal briefing, and some triggers also changed game state.

## What the pilot exposed

1. **A truncated catalog is a display issue until proven otherwise.** The voice catalog came back in structured data. Checking its count and reading the result in chunks recovered the usable catalog and avoided guessing IDs.
2. **A completed render and a saved WAV are separate.** Two valid receipts existed while the local downloader could not resolve public DNS. The normal shell already had network access. The successful transfer used the provider's approved save helper with non-terminal input in the network-enabled process, verified both original files, and kept transfer metadata private. See [Saving generated audio](../skills/arma3-dialogue-voiceover/references/audio-transfer.md).
3. **Existing timers are text timings.** Several original gaps were too short for the produced recordings. The patch kept the original trigger conditions and non-dialogue actions where possible. It pushed late cues only as far as needed, prevented the briefing from starting over the opening exchange, and moved the fade and end trigger beyond the last clip.
4. **Each apparent duplicate needs a scene check.** Two triggers had the same speaker, text, condition, and delay and fired together. One copy was disabled after inspection. A separate line stayed as an on-screen caption because the provider blocked its render. The remaining 28 cues received voice clips.
5. **Packed files can still resolve to the wrong path.** The first Arma test showed the opening captions with no voices. The PBO contained the OGG files. The RPT showed the mission directory twice in the attempted path, exposing a configuration error. Changing the mission's CfgSounds entries to paths relative to that mission and repacking restored playback in the user's test.
6. **The native channel needs a fair test.** A long native line followed by a scripted line could not validate the native handoff. The successful retest used consecutive `kbTell` cues and let Arma choose at the start of each line. No distance polling was needed for that design.
7. **Correct captions can hide the wrong speaker.** Two entities shared the same displayed name. The opening cue pointed to the copy 125 m away. Binding it to the actor beside the player restored direct speech in the user's test.
8. **Level and text need separate gates.** The player approved a reference voice and later asked for more level. The mix was raised against the measured reference and checked again after decoding for loudness and peaks. A different test exposed unrelated speech at the start of some generated clips. Transcript review confirmed it in the exports. Clean sections were preserved where possible and unusable clips fell back to captions. See the [transcript gate](../skills/arma3-dialogue-voiceover/references/audio-transfer.md#transcript-gate).

## Recovering takes in a later episode

In a later episode, the local JavaScript transfer host failed at startup and the download links had gone stale. Looking up the original receipts in Sound history supplied fresh links. Passing the metadata privately to Sound's local save helper recovered all 25 original WAVs and their matching continuation files. The lost cue mapping was rebuilt from the transcriptions. Review found one nearly silent original and one with extra words at the start. A retake with the same voice handled the silence, and trimming plus a fresh transcript check fixed the other. See [Recover a completed batch](../skills/arma3-dialogue-voiceover/references/audio-transfer.md#recover-a-completed-batch).

## Completing cues with approved excerpts

In two later episodes, 16 cues remained caption-only after generation was blocked. The authors recovered all 16 by editing recordings already available for the same characters. Some cues needed several clean excerpts or a shorter spoken line. The subtitles retained the full original dialogue, including location details omitted from some edits. The delivery reports recorded the actual spoken wording beside the caption.

The edits used the current trigger and speaker bindings. The final checks covered the new native playback calls, OGG and lip-sync pairs, dialogue coverage and playback levels. These were checks on the editable mission files. An in-game pass is still needed to judge joins, speaker continuity and channel changes. See [Recover a cue from existing recordings](../skills/arma3-dialogue-voiceover/references/audio-transfer.md#recover-a-cue-from-existing-recordings).

## Pilot checklist for another mission

- Inventory the first scene and identify its speakers, branch conditions, repeatability, and any game-state changes attached to the cue.
- Generate or import one clip. Confirm that it downloads, decodes, and fits the intended role.
- Attach it next to the original caption and verify its exact location inside the packed PBO.
- Start from the beginning. Check one nearby line, one remote line if applicable, and the transition after the final spoken line.
- Scale up after the first playback test. Check each additional scene for overlaps, duplicate triggers, and side effects independently.

The original campaign is an implementation example. Its mission names, variable names, timers, assets, and provider identifiers are intentionally absent from the reusable files.
