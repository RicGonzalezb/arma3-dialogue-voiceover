# Arma 3 Dialogue Voiceover

A reusable Codex skill and standalone dialogue scanner for Arma 3 mission makers. The workflow covers finding dialogue, casting voices, timing clips, attaching audio to existing scenes, and verifying packed missions. It works with standalone mission source and campaign addons. Use your own recordings or any authorized voice workflow.

## Install the skill

Copy the folder `skills/arma3-dialogue-voiceover` to your Codex skills directory (normally `~/.codex/skills`), then reload Codex. Invoke `$arma3-dialogue-voiceover` with the folder containing your editable mission or campaign.

> Inventory the dialogue in this Arma 3 campaign. Start with the first episode. Keep the existing English captions and preserve the trigger logic. Use spatial sound for in-person conversations.

## Scan source without Codex

Requires Python 3.10+ and no packages. The scanner only reads source and writes JSON to standard output.

```sh
python skills/arma3-dialogue-voiceover/scripts/scan_dialogue.py path/to/source > dialogue.json
```

It records source paths, line numbers, command names, and the SQF expressions that identify dialogue. It flags text SQM files it cannot read as text. Review custom dialogue systems and dynamically computed or localized lines manually.

## Example and engine test

[Radio check](examples/radio-check.Altis/README.md) is a fictional example of local and remote lines. Keep real missions, PBOs, source recordings, and generated voices in your own project.

After packing your mission, start it from the beginning. Verify the first lines, speaker position or radio playback, and the final transition. If only captions appear, check the Arma RPT for the exact lookup path.
