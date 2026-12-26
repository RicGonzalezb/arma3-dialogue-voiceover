# Saving generated audio

Prove transfer before scheduling a full cast. Test one short line and verify three distinct results: the service completed the render, its original file landed on disk, and the file decodes as audio. A receipt or playback preview can confirm generation without proving the download succeeded.

## Find the stage that failed

| Symptom | Check | Next action |
| --- | --- | --- |
| Voice catalog output is cut off | Compare the advertised count with the number of distinct IDs in the structured response | Preserve or paginate the structured catalog and examine it in chunks. Use the provider's existing IDs |
| Generation status is unknown | Check the existing receipt in the same workspace | Follow the provider's recovery rules. Recover the existing take instead of generating a duplicate |
| Render finished but no file appeared | Check which process actually downloads it, its working directory, and whether it can write there | Run a harmless filesystem probe and DNS check in that process. Compare with the normal shell |
| Shell DNS works but downloader DNS fails | Test both environments separately after permission changes | Use a downloader or non-terminal input path documented by the provider and permitted by the host. Keep sandbox and firewall rules intact |
| File exists but the game is silent | Check bytes, codec, PBO entries, and the RPT path | Preserve the original, re-export a game-ready copy if needed, and correct the lookup using the RPT |
| The provider blocked an individual line | Check the status on that line | Preserve the caption for that line and continue with the rest of the scene. Follow the provider's rules for the blocked request |

## Worked case: Sound in Codex for Windows

The Sound service completed the render and returned a WAV and its matching continuation file. The local downloader ran in a separate JavaScript host. DNS failed in that host even when the normal command runner could resolve external addresses. Enabling network access for workspace commands and fully restarting the app did not change the downloader host's behavior.

The working route used Sound's own save helper in the network-enabled command runner. That helper accepted the original resource metadata through non-terminal standard input. A short-lived private manifest passed the metadata between the local tools. The command runner launched the helper with redirected input, checked the saved size against the receipt, and removed the manifest. The same route recovered the initial clip and transferred the subsequent renders without regenerating them.

The exact helper, runtime, and supported transfer methods depend on the installed Sound skill. Consult its current delivery and recovery instructions. Where a provider or host denies access, stop and use an authorized export or import path. Keep signed URLs and receipts out of command arguments, terminal input, logs, issue reports, and version control.

## Prepare the game assets

- Keep the untouched WAV and any matching continuation file together outside the PBO tree.
- Verify the original opens and contains audible speech. Check delivery and pronunciation by listening when available, plus peak, silence, duration, and file size where useful.
- Export a game copy as mono OGG Vorbis using your usual converter. Trim unnecessary leading silence and match dialogue levels across speakers. Measure duration from the exported file so timing and playback use the same asset.
- Make sure the PBO contains the OGGs. The packed archive and the in-game RPT are the final checks before diagnosing the codec or voice tool again.

## Transcript gate

**Blocking alert: speech outside the script.** A generated take may contain unrelated words, apparent web addresses, repeated phrases, or reference speech before or during a valid line. A successful download and a passing loudness check do not detect this defect.

Compare the start, middle, and end of every finished voice cue to the intended dialogue. Use an authorized transcription tool to flag additions, omissions, and substitutions. Listen to suspicious regions when possible, since names, accents, and acronyms can produce transcription errors. If the player hears an insertion and it is present in the exported OGG, investigate the render or assembly. The transcription tool transcribes the file and does not add words to playback.

Keep the original for diagnosis. Trim an isolated insertion only if the remaining audio is usable. Follow provider limits when replacing a defective take. If a clean take is unavailable, retain the caption and exclude the rejected audio from the PBO. Recheck the repaired export and record the cue, time range, action, and whether the result was listened to or only transcribed.

### Speaker consistency

Keep a cast sheet that links each character to a stable provider voice and one or more approved reference clips. Record the voice selection used for each take. A matching identifier is necessary for continuity with the original cast, but does not guarantee that the generated performance has the same timbre.

### Multi-mission projects and sessions

Plan the cast across the whole campaign before rendering. Record a stable character identifier, provider and workspace, confirmed voice identifier, reference audio location, missions and scene aliases, and whether the voice was actually approved. Save a per-cue record connecting each export to the character, source voice, generation receipt and final asset. Keep private identifiers and continuation files in the project workspace, not in a public repository.

Separate batches are acceptable when the provider supports a reusable voice identifier and it remains available in the same workspace. Reuse the original voice for that character in every batch, then compare each batch with the approved reference by ear. A single large batch does not itself guarantee consistency and may make corrections harder. If the provider does not offer reusable identities, validate a continuous character recording and split copies at natural boundaries, or obtain an authorized stable reference from the user. Do not silently claim a match based only on the same character name or measured pitch.

When resuming after another person or tool worked on a mission, inspect their cast and per-cue records before extending the campaign. If an existing recording has no traceable voice identifier, preserve it, compare it against the established cast when listening is available, and flag the missing provenance. Do not assume an unknown take uses the prior voice.

Compare retakes and short replies against a longer approved line from the same character. Include isolated interjections in review, since a clean transcript can still be spoken by an audibly different voice. If a short take drifts, try recording it in context with another line for that character, then cut and verify the intended reply. Where you can measure pitch or use a speaker comparison tool, use it to flag differences for listening; matching pitch alone cannot establish identity. If listening is unavailable, report that voice continuity remains unverified.

## Delivery coverage

Before packing, reconcile the full cue inventory against the final assets, including intentionally caption-only lines. Keep a JSON array with one row per cue. Use `voiced` with a mission-relative OGG path, `caption-only` with the actual reason, or `excluded` with the reason the cue is outside the planned playback (for example, an intentionally disabled duplicate).

    [
      {"id":"01","speaker":"Guide","text":"Are you ready?","status":"voiced","audio":"voice/line_01.ogg"},
      {"id":"02","speaker":"Guide","text":"Follow me.","status":"caption-only","reason":"No clean take passed review"}
    ]

    python scripts/audit_delivery.py path/to/mission path/to/cue-manifest.json --require-lips

Use `--require-lips` only where lip sync is part of the release check. Use `--require-complete` to fail if any in-scope cue remains caption-only. Share the cue IDs and reasons before the playtest when an incomplete pass is intentional. A missing-file RPT error points to playback or packaging; a caption-only cue that never calls audio is an asset coverage issue. This manifest check verifies the editable files, so separately validate cue wiring and actual PBO contents.
