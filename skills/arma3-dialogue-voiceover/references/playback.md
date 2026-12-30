# Playback and PBO checks

For mission-owned sound, merge classes into the mission's existing `CfgSounds` in `description.ext`. Use a unique class for each clip or shared clip. Start with a path relative to the mission root, such as `voice\cue_001.ogg`. In the tested campaign addon, including the full campaign directory in this field made Arma prepend the mission root a second time.

```cpp
class CfgSounds
{
    sounds[] = {};
    class MyMission_Cue001
    {
        name = "";
        sound[] = {"voice\cue_001.ogg", 1, 1, 30};
        titles[] = {};
    };
};
```

```sqf
guide sideChat "Can you hear me?";
if (hasInterface) then {
    guide say3D ["MyMission_Cue001", 30, 1];
};
```

Use `say3D` for a local conversation and a suitable listener or radio channel for remote dialogue. `playSound` can play the same class non-positionally on a listener, but does not add radio filtering. For multiplayer, place playback and captions on intended clients exactly once and review JIP behavior. Preserve an existing radio or conversation system if it already handles this routing.

## Near voice and distant radio

For routing at the start of each line, define the cue and its OGG in a mission-relative `.bikb`, register the topic with `kbAddTopic`, and issue `speaker kbTell [listener, topic, sentence, false]` from the existing trigger. Validate two consecutive native cues. Start the first near the speaker and move away before the second begins. A second cue running through a different playback system cannot validate native routing. Check assigned radios and use another conversation participant as the receiver when the player is the speaker.

When the project explicitly needs a switch during the same line, give each cue two CfgSounds classes. Export a dry positional clip and a filtered radio copy of the same performance. Keep the two files aligned so a switch can resume at the elapsed offset. The optional [play_adaptive.sqf](../assets/play_adaptive.sqf) template uses local playback within 8 m, switches to radio beyond 12 m, and retains the current route between those points.

The template uses the engine's sound-object handles to stop the previous route and resumes at the elapsed offset on the other. This is a timed handoff, not a crossfade or an engine radio protocol. Both routes use the speech mixer. Give the radio copy its character in the asset, for example with a modest 300 Hz–3.4 kHz band-pass, and recheck its level after filtering.

For a stock-style conversation, first inspect any existing [CfgSentences and kbTell integration](https://community.bistudio.com/wiki/kbTell). [BIS_fnc_kbTell](https://community.bohemia.net/wiki/BIS_fnc_kbTell) exposes direct, forced-radio, and configurable conversation routing. Channel selection alone does not establish a continuous crossfade halfway through a line. [SoundSets](https://community.bistudio.com/wiki/Arma_3_Sound%3A_cfgSoundSets) can mix multiple layers by distance where the source supports them. Prove the intended behavior with a long test line before replacing a working scene. Avoid fading the entire speech or radio mixer to simulate one cue's crossfade, since that also affects unrelated sounds on that mixer.

In Arma, test both directions while a long line is playing. Check for a skipped or repeated syllable, level jump, and duplicated captions. Also test the initial route from the position the player normally stands. For multiplayer, run one copy per intended listening client and test reconnect behavior separately.

## Speaker binding

An Eden display name is a label, not the speaking object's identity. Two units can share a visible name while one is standing beside the player and the other is across the map. A caption may still look right when the wrong unit was passed to the command. Verify both the speaker and the receiver against the scene, including the alternate receiver when team switch makes the player the speaking unit.

For each reused name, check the SQM unit variable and entity ID, spawn position, side, group, playable status, and any waypoints, vehicle assignments, or scripted repositioning before the cue. Compare candidates with the actual trigger location. A distant radio operator can be intentional. A nearby civilian might have no variable because the old text-only implementation used a proxy. Give the actual actor a unique mission variable when needed and preserve the proxy for any other callers.

When audio stays on radio while the player is near the visible actor, log the cue ID, the speaker variable or identifier, and the distance from the real listener when that cue starts. Compare that number with the scene before adjusting mixer levels or forcing a channel. Fix the object reference and rerun the cue. One start log is enough for this check.

When packing a campaign addon, confirm the episode's `description.ext` and each final OGG appear at the expected paths inside the PBO. A missing-file message in the RPT identifies the path Arma actually attempted. If it contains the mission path twice, correct the sound entry and repack. If the entry is absent, check packer inclusion rules for OGG and the selected source directory. Restart the mission so previously fired triggers run again.

## Timing and validation

For a linear scene that needs to keep its original delays, schedule each new start at the later of the original delay or the preceding line's new start plus its exported duration and a natural pause. Treat conditional branches and simultaneous channels independently. Move dependent music or end cues only if they need to follow the updated dialogue. Compare final cue offsets and retain a small scheduling margin for the engine.

For example, a line at 10 s that runs for 6.2 s with a 0.4 s pause means its reply can start at 16.6 s or later. If the original reply was scheduled at 15 s, move it to 16.6 s. If the original was at 18 s, keep it there.

Optional FFmpeg commands for a first clip:

```sh
ffmpeg -n -i input.wav -ac 1 -ar 44100 -c:a libvorbis -q:a 5 cue_001.ogg
ffprobe -v error -show_entries stream=codec_name,channels:format=duration -of json cue_001.ogg
```

Check the unpacked tree and the actual PBO, since a file can be present in one and absent in the other. On Windows, the Arma RPT is normally in `%LOCALAPPDATA%\Arma 3` unless the launch setup uses another profile or log location. Correlate the latest game session's loaded addon and mission with the cue that failed.

## Lines inside actions

When repairing an already edited mission, find the live cue by its existing playback ID, or match its caption, speaker and trigger condition together. Source line numbers can shift after a previous edit. Preserve embedded actions, then rescan the edited cue and its neighboring triggers to check timing and caption coverage.

Dialogue can live in a hold action's or other interaction's expression, such as a `value = "..."` entry in SQM, not only in a trigger's `onActivation`. Inventory both ends: the line at action start and the line at completion. When the same expression changes game state, for example `setDamage`, follow what that change fires. A completion line can still be playing when a trigger chain started by its own state change begins. Compare the clip duration with the first delay of that chain and push the whole chain if needed, keeping its internal spacing. Check separately what happens when a player runs two actions back to back.

## Captions and lip sync

Native `kbTell` captions and Eden `sideChat` can present names differently. To preserve the original colored side chat, keep the actor's `sideChat` and issue one native playback call at the same cue. Set the sentence's `text = "";` in the `.bikb` to suppress the extra built-in caption. Keep the full caption in SQM or in the original localization source, and verify in game that only one line is displayed.

For a cue displayed with `BIS_fnc_showSubtitle`, keep the original subtitle call and trigger the audio at that same point. The first argument is a display label. Resolve the actual actor or radio source before routing the voice. Preserve the original subtitle handle if the scene stores or waits for it. Review localized and dynamically generated arguments in their original scene. [Bohemia: BIS_fnc_showSubtitle](https://community.bohemia.net/wiki/BIS_fnc_showSubtitle)

Pair the final audio with a same-directory, same-base-name `.lip` file, for example `voice/line_261.ogg` and `voice/line_261.lip`. Use the exact audio the game plays after trimming, leveling, and any speech repair. Regenerate the sidecar when its source changes. Bohemia's [WaveToLip](https://community.bistudio.com/wiki/WaveToLip) takes mono 16-bit audio. If the official utility cannot run, [make_lips.py](../scripts/make_lips.py) accepts local FFmpeg and Rhubarb executables and converts Rhubarb mouth cues to Arma's viseme indices:

    python scripts/make_lips.py path/to/voice path/to/lip-staging --rhubarb path/to/rhubarb

The Rhubarb mapping is approximate. Inspect the sidecars before copying them beside the matching audio. Verify that the PBO includes the pairs, that every timeline starts in neutral and ends at the audio duration, and that the character's face animates when speaking locally. Check the modded headgear and any scripted animations in the actual scene. A present sidecar does not prove that every camera view or animation shows mouth movement. [Bohemia: .lip format](https://community.bistudio.com/wiki/Lip_File_Format)

- [Bohemia: CfgSounds](https://community.bistudio.com/wiki/Arma_3:_Sound:_CfgSounds)
- [Bohemia: say3D](https://community.bistudio.com/wiki/say3D)
- [Bohemia: playSound](https://community.bistudio.com/wiki/playSound)
