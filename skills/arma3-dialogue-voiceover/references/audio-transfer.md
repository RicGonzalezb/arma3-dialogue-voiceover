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
