---
name: arma3-dialogue-voiceover
description: Inventory, voice, and synchronize dialogue in Arma 3 missions and campaigns. Use for Eden triggers, SQF conversations, localized lines, and voice playback in standalone missions or campaign addons.
---

# Arma 3 dialogue voiceover

Work from the editable mission or addon source. Identify the mission roots and the actual game entry point before changing anything. Each campaign episode may have its own mission configuration. If only a PBO is available, locate the authorized source or extract a working copy with the user's existing tools.

1. Inventory spoken lines. Run `python scripts/scan_dialogue.py <source-root>` from this skill folder, or call the script by its full path. It locates likely cues in text SQM and SQF. Inspect results, scripts, localized string tables, and custom functions manually. Resolve speakers by unit and scene rather than assuming shared Eden variable names identify one person across missions.
2. Build a cue sheet with source location, speaker, exact text, scene, audio asset, and start condition. Note delays, branches, repeatability, and side effects. Keep each existing language unless the user requests adaptation. Identify apparent duplicates by checking condition, timing, and side effects together.
3. Use the user's authorized voice source or available speech tool. Keep one approved voice per role and record pronunciation across scenes. Before rendering in bulk, prove that one clip can be saved locally and played in Arma. Use [audio-transfer.md](references/audio-transfer.md) if a provider reports completion but the local file is missing. Measure exported clips after trimming. Use mono OGG Vorbis for positional speech. Keep speech masters and working files outside the packed source.
4. Wire one clip to the same execution point as its caption. Preserve existing actions, guards, locality, and branching. Reuse existing playback systems where possible. For new playback and PBO path conventions, read [playback.md](references/playback.md).
5. Fit lines to their actual sequence. Prefer one timeline per linear scene if it can take ownership cleanly. Otherwise retime only dialogue triggers and scene transitions that depend on them. For independent scenes, check whether they can overlap in play. Let the final clip finish before scene fade or completion. Keep captions for any lines awaiting audio.
6. Validate assets, paths, dialogue conditions, and the intended PBO contents. Test from a new mission start using the user's packing workflow. Check spatial and radio playback, alternate branches, and the final fade as applicable. Read the latest Arma RPT if captions appear without audio. Clearly distinguish static validation from a test in Arma.
