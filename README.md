# Arma 3 Dialogue Voiceover

A platform-independent workflow, reusable agent skill, and standalone dialogue scanner for Arma 3 mission makers. It covers finding dialogue, casting voices, timing clips, attaching audio to existing scenes, and verifying packed missions. It works with editable standalone missions and campaign addons. Use your own recordings or any authorized voice workflow.

| Resource | What it covers |
| --- | --- |
| [Reusable workflow and agent skill](skills/arma3-dialogue-voiceover/SKILL.md) | Inventory, casting, integration, and verification workflow |
| [Saving generated audio](skills/arma3-dialogue-voiceover/references/audio-transfer.md) | Diagnose transfer failures and recover completed takes and expired links |
| [Speech tools and policy](docs/speech-tools.md) | Sound tools used in the pilot, voice continuity, and safe handling of unavailable or blocked requests |
| [Playback and PBO checks](skills/arma3-dialogue-voiceover/references/playback.md) | Relative paths, local and radio playback, timing, and silent-dialogue diagnosis |
| [Mix and performance](skills/arma3-dialogue-voiceover/references/mix-and-performance.md) | Reference-based loudness audit, in-game listening, and acting direction for orders and warnings |
| [Field notes from a real campaign](docs/campaign-field-notes.md) | What failed in practice and what fixed it |
| [Fictional radio check](examples/radio-check.Altis/README.md) | A local line followed by a remote reply |

## Use the workflow

The methodology is independent of any AI assistant, speech provider, or agent runtime. Follow the [workflow](skills/arma3-dialogue-voiceover/SKILL.md) manually, or give it to an AI assistant with access to your editable mission or campaign and the supporting files. Agents need suitable file access, script execution, and authorized audio tools or recordings to complete the relevant stages. Verify these capabilities before starting; access to the instructions alone does not grant them.

For agents supporting installable skills, register the `skills/arma3-dialogue-voiceover` folder according to the host's instructions. For example, in Codex, copy it to the skills directory (normally `~/.codex/skills`), reload Codex, and invoke `$arma3-dialogue-voiceover`. This is an optional integration, not a requirement.

Example task for any capable assistant:

> Inventory the dialogue in this Arma 3 campaign. Start with the first episode. Keep the existing English captions and preserve the trigger logic. Use spatial sound for in-person conversations.

## Run the standalone scanner

Requires Python 3.10+ and no packages. The scanner only reads source and writes JSON to standard output.

```sh
python skills/arma3-dialogue-voiceover/scripts/scan_dialogue.py path/to/source > dialogue.json
```

It records source paths, line numbers, command names, and the SQF expressions that identify dialogue. It extracts inline speaker labels and text from `BIS_fnc_showSubtitle` in SQF scripts and text SQM expressions. It also inventories literal captions and audio references in native `.bikb` sentence definitions. It flags SQM files it cannot read as text. Review custom dialogue systems and dynamically computed or localized lines manually.

## Before recording the whole mission

Take one line all the way from generation through playback in a fresh Arma launch. Confirm the original audio is on disk, the final OGG decodes, the PBO contains it, and the correct character can be heard. This catches the two failures that held up the first campaign rollout: a finished render that the local helper could not download, and a packed OGG that Arma looked for at the wrong path.

After packing your mission, start it from the beginning. Verify the first lines, speaker position or radio playback, and the final transition. If only captions appear, check the Arma RPT for the exact lookup path.

## Contributing

Report failures with the Arma version, packer, mission or addon layout, relevant playback command, and a short sanitized RPT excerpt. For scanner gaps, include the smallest SQM or SQF snippet that reproduces the issue. Keep signed download links, account identifiers, proprietary mission files, and recordings out of issues and pull requests.

Run `python -m unittest discover -s tests` before changing the scanner. The scanner and fictional examples are distributed under the [MIT License](LICENSE). Bohemia Interactive's game and third-party assets retain their own terms.
