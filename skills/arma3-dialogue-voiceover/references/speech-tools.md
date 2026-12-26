# Speech tools used in the campaign pilot

The pilot used the **Sound** plugin exposed in Codex as `audiogen:generate-audio` for generated speech. For new speech its installed skill directs the agent to select a voice from the VoiceCaster catalog and call Sound's `extend_audio` with the chosen `voice_id` and exact transcript. The individual audio files were saved with the Sound skill's transfer helper. Sound's availability and tool names depend on the host and connected account.

For an assistant using a different interface, such as Claude, first check whether that environment actually exposes the Sound plugin and the same Sound workspace. A local repository or an installed Markdown skill cannot install a plugin, create access credentials, or expose a voice catalog. If the tools are missing, report that limitation and request an authorized audio source or a provider explicitly chosen by the mission maker. Do not claim to have used Sound or silently switch providers.

The pilot also used FFmpeg and FFprobe to encode and check OGG files, whisper.cpp for an independent transcript review, and Rhubarb Lip Sync to create approximate Arma `.lip` timelines. These tools serve different purposes. An automatic transcription does not establish speaker identity or replace listening.

## Casting for a project

Follow the actual mission and the mission maker's casting direction. The Sudetenland campaign used adult male voices for its characters. For that project, verify the selected catalog profiles and listen for a consistent adult male performance, including short retakes. Avoid replacing a recurring character with a different identity between sessions. Different missions may have different casting requirements.

## Provider policies and blocked audio

Before sending text to a speech service, consult that provider's current policies and follow the installed tool instructions. If the mission maker has authorized a general adaptation of the writing, prepare an appropriate adaptation before submission, preserve the narrative intent, and document any changes to spoken text and captions.

If a provider blocks a request, stop for that request. Do not rephrase it, remove words, split it, or switch providers to bypass the block. Preserve the original caption and report the missing voice. The Sound skill's current instructions control its specific recovery and delivery behavior.
