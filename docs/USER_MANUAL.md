# Transcriber-LP User Manual

Current version: `0.10.0`

Versioning starts at `0.1.0` for the first tracked public-ready baseline. The source of truth is `app/version.py`.

## Start the App

Run the app from a development environment with:

```bash
python -m app.main
```

For a packaged build, open `dist/Transcriber-LP.app`.

## Interface Preview

![Transcriber-LP light UI](transcriber-lp-screenshot-light.png)

## Transcribe a File

1. Drag one or more audio/video files anywhere onto the left panel, or click `Add files` to pick several at once. While you drag files over the panel, a highlighted overlay fades in to show the drop target. Every file joins the **Queue** and stays there. Files dropped together are added oldest-to-newest by file date.
2. Choose the output format: `txt`, `srt`, or `vtt`.
3. Select a model from the model list.
4. Leave source language on `Auto-detect`, or choose a known language.
5. Keep the original language, or choose `Translate to English`.
6. Enable `Timestamped output` if you want timecodes in `txt` output and a timestamp CSV sidecar.
7. Select a file in the queue and click `Transcribe selected` to transcribe only that file, or click `Transcribe queue` to process every not-yet-done file in sequence. (The button reads `Transcribe` while nothing is selected.)
8. Choose the output folder when prompted.

When a transcription (or the whole queue) finishes, the completion dialog offers **Open output folder** to jump straight to the folder containing the generated files.

Use `Stop` to cancel a running transcription. Use `Reset` to start a new session: after confirmation it empties the queue, unloads the media preview, clears the transcript editor, and resets the progress bar. Output files already saved on disk are not affected.

## The Queue

Single-file and batch transcription share one **Queue**. Drag and drop (anywhere on the left panel) and the `Add files` picker both add files to it, and files **stay in the queue after transcribing** instead of disappearing.

When several files are dragged in at once, they are added in chronological order by file date (oldest first).

The queue is a table with four columns: **File**, **Duration**, **Date**, and **Status**. Duration is read in the background (via `ffprobe`) and fills in shortly after a file is added. Click any column header to sort the whole queue by that column (click again to reverse the order). You can also reorder the queue manually: drag a row to a new position, use the up/down arrow buttons next to `Remove`, or right-click a row and choose **Sposta su** / **Sposta giù**. Manual reordering replaces any active column sort. Both sorting and reordering are disabled while a transcription is running. The Status column identifies queued, running, completed, failed and cancelled files. Hover over the file name for the source path and any output name.

`Transcribe queue` asks for one output folder, then processes every file that is **not already done** in sequence with the current model, language, translation, and output format settings. Completed files are skipped, so re-running the queue does not redo finished work. The bar tracks the whole queue. The status line shows the current file, its position in the queue, the processing phase and the percentage decoded. The remaining time is an estimate for that file.

Queue controls:

- **Remove** (minus icon) — remove the selected file from the queue.
- **Move up / Move down** (arrow icons) — move the selected file one position up or down; you can also drag rows to reorder.
- **Clear done** removes completed files from the queue.
- **Reset queue** (trash icon, bottom-right; also right-click → **Reset queue**) — empty the queue, after a confirmation prompt.
- **Retrieve output** — select a completed item (or double-click it) to load its source media in the preview player and open the generated transcript in the editor.

Right-click a row for more options:

- **Rename...** — give the item a custom display name in the queue. This is cosmetic only: it does not rename the file on disk and does not change the transcription output's file name.
- **File info** — a details dialog with the name, full path, status, date, duration, size, and (when present) the output file name and any error, plus a built-in preview player (play/pause, ±10s skip, seek, and 1x–2x playback speed) so you can review the source without disturbing the main preview panel.

Hovering a row also shows its full path as a tooltip.

If the transcript or its CSV already exists, both new files receive a matching numeric suffix. This also applies to single-file jobs.

## Timestamp Export

`Timestamped output` adds timecodes to each line when the selected output format is `txt`. `srt` and `vtt` outputs already include timecodes in the main file.

The option also saves a `.csv` sidecar next to the main transcript using the same base filename. Treat it like the transcript itself: it can contain timing information and recognized text from the source media.

## Review and Correct a Transcript

When a media file is selected, the right side of the app loads it in the media preview player. Use `Play`, `Stop`, and the seek slider to review the source audio or video while checking the generated text.

When a single-file transcription completes, the generated `txt`, `srt`, or `vtt` file opens automatically in the transcript editor. During a queue run, finished items do **not** auto-open (so they never interrupt text you're already reviewing or editing) — use **Retrieve output** or double-click the row once you want to see a particular result. Correct the text directly and click `Save changes`; confirm the overwrite dialog to write the edits back to the same file. An asterisk marks unsaved edits. When changing documents or closing the app, choose Save, Discard or Cancel.

Use `Open transcript` to load an existing transcript manually.

## Language Selection

`Auto-detect` asks `whisper-cli` to detect the spoken language automatically. The packaged command passes this explicitly as `-l auto`.

If the recording language is known, choose it directly. For example, Italian audio should use `Italian`, which passes `-l it` and avoids unnecessary language detection errors on long or noisy recordings.

## Advanced Transcription Settings

`Settings → Advanced transcription settings...` opens the decoder-fallback controls whisper-cli itself exposes. Hover the "?" next to any control for what it does; defaults are safe to leave alone.

- **Don't carry text between segments** (on by default) — decodes each segment without using the previous one's transcribed text as context. This is what stops a single bad guess on difficult audio (noise, silence, overlapping speech) from reinforcing itself into a repetition loop that runs for the rest of the file. Turn it off only if you want whisper-cli's own default (fuller cross-segment continuity) and accept the loop risk.
- **Entropy threshold**, **log-probability threshold** — when the decoder's confidence for a segment is worse than these, it retries at a higher temperature instead of keeping a low-confidence guess. Lower entropy / less negative log-probability = stricter (retries more, slower).
- **No-speech threshold** — how confident the decoder must be that a stretch is silence before it skips transcribing it.

### Transcription Loop Detection

After each transcription, the app scans the decoded output for runs of 3 or more consecutive segments with identical text — the signature of the decoder getting stuck repeating itself instead of transcribing real speech. If found:

- it's logged prominently in the **Log** panel with the exact timestamp range;
- for `txt` output, a note listing the flagged range(s) is appended to the saved file (not done for `srt`/`vtt`, to avoid breaking their strict subtitle-cue format — check the log instead);
- the completion dialog switches to a warning icon and adds an **Advanced settings...** button that jumps straight to the settings above.

If this keeps happening on a particular kind of recording, try lowering the entropy/log-probability thresholds for a stricter (slower) retry, and make sure "Don't carry text between segments" stays on.

## Troubleshooting

### Transcript Language Switching Mid-File

**Problem:** When using `Auto-detect`, a transcript that starts in one language (e.g., Italian) suddenly switches to another (e.g., English) partway through.

**Cause:** Whisper.cpp's automatic language detection may misclassify the source language, especially on audio with accents, background noise, or mixed-language content. The model may start with an incorrect language assumption and then "correct" itself when it detects a different pattern.

**Solution:** Use manual language selection instead of `Auto-detect`.

**Steps:**
1. Select your media file
2. In the **Source language** dropdown, choose the correct language (e.g., "Italian")
3. Do NOT use "Auto-detect"
4. Proceed with transcription

Manual language selection forces Whisper.cpp to use the specified language from the first frame, avoiding detection errors.

### Audio Quality and Language Detection

Poor audio quality increases the chance of language misdetection. If you experience language switching even with manual language selection, try:
- Using a longer segment of audio (Whisper benefits from more context)
- Checking the source audio for noise, compression, or encoding issues
- Testing with a shorter segment first to verify settings

### Translate to English

Currently, **translation to English is the only supported translation mode** because Whisper.cpp natively translates to English only. Other translation targets require external tools and are not included in this release.

To keep the original language, choose **"Keep original language"** in the Translation target dropdown.

## Interface Language

The interface is available in Italian and English. Italian is the default on first launch.

To switch, open `Settings > Language` (in Italian: `Impostazioni > Lingua`) and choose `Italiano` or `English`. The choice is saved in user settings. The new language is applied when the app restarts: choose `Restart now` to relaunch immediately, or `Later` to keep working and get the new language the next time you open Transcriber-LP. If a transcription or download is running, the app does not restart and the language changes on the next launch.

This manual uses the English labels. The built-in manual (`Help`) is available in both languages and follows the interface language.

## Appearance

Transcriber-LP starts with the light theme by default.

Use `View > Theme > Light` or `View > Theme > Dark` to switch the interface while the app is running. The selected theme is saved in user settings and restored on the next launch.

Use Add files in the toolbar or drop media onto the left pane. The player expands when the media contains video. Open Log in the bottom bar to view technical details and toggle Auto-scroll.

## Models

The app looks for models in this order:

1. downloaded models in `~/Library/Application Support/Transcriber-LP/models`
2. bundled models in the app/vendor resources

Use `Settings > Model downloads...` to download supported `whisper.cpp` models into the user models directory. The Settings dialog also shows installed or bundled models.

The main panel shows only `Current Model`. If no model is installed, the app prompts you to download the Base model or open Settings to choose another model. The selector also shows `No model installed`; clicking it opens Settings. Downloads are saved outside the app bundle and accepted only after checksum verification.

**Pause download** keeps the partial file. Select the same model again to resume, or repeat the update check for a paused update. If the server ignores the range request, the transfer restarts. The installed model stays in place until the replacement passes verification.

Only models with a checksum are enabled for in-app download. Models without a checksum must be installed manually after their provenance is verified.

**Model updates.** Shortly after launch (and via `Settings > Check for model updates...`), the app checks a checksummed model catalog for a newer published version of any model you have installed. If one is found, it asks for your consent and then re-downloads and verifies the model. Every model download is verified by checksum before it is used. See [ENGINE_UPDATES.md](ENGINE_UPDATES.md) for how the catalog is kept up to date.

## Whisper Engine Updates

The transcription engine (`whisper.cpp`) ships inside the app as an offline fallback, but the app keeps it up to date on its own:

1. Shortly after launch (and any time via `Settings > Check for Whisper engine updates...`), the app checks whether a newer engine has been published.
2. If one is available, it tells you a new engine can be installed and that this requires downloading components, and asks for your consent.
3. If you choose **Update now**, the app **autonomously** downloads the engine, verifies its checksum, and installs it into `~/Library/Application Support/Transcriber-LP/engine`. The next transcription uses the new engine.
4. If you choose **Later**, nothing changes and you keep the engine you already have.

The app checks that the new engine starts before activating it. If the downloaded engine later fails its startup check, the current job uses the bundled engine. Choose **Settings > Use bundled engine** to keep using it for future jobs.

Your models and transcripts are never touched by an engine update, and the bundled engine remains available, so the app still works offline if you never update.

For how engine releases are produced and kept up to date (the CI workflow and its limits), see [ENGINE_UPDATES.md](ENGINE_UPDATES.md).

### macOS security & permissions

Because the app and the downloaded engine are not signed by an identified Apple developer, macOS may block them the first time. Open `Help > macOS security & permissions...` for step-by-step instructions and a button that jumps to **System Settings > Privacy & Security**, where you can click **Open Anyway** to allow the app/engine and, if needed, grant access to files in protected or cloud folders.

## Outputs

Transcription files are saved to the folder selected when transcription starts. The default output area used by the app is:

```text
~/Library/Application Support/Transcriber-LP/outputs
```

Queue outputs, edited transcripts, subtitle files, and timestamp CSV sidecars remain local user files. They are not uploaded by the app and are not part of the packaged application bundle.

## Packaging Requirements

Before building a macOS app bundle, provide these local files:

```text
third_party/macos/ffmpeg
third_party/macos/ffprobe
third_party/macos/whisper-cli
third_party/macos/<whisper-cli @rpath dylibs>
```

Use `otool -L third_party/macos/whisper-cli` to identify the `.dylib` files required by the local `whisper-cli` build. `scripts/build_whisper_cli.sh` copies these libraries for the default macOS build flow.

Model files are not bundled by default. If a release intentionally bundles `ggml-base.bin`, build with `TRANSCRIBER_LP_BUNDLE_MODEL=1` and complete the model provenance and license checks first.

Only distribute third-party binaries and models when their licenses allow it. Complete `docs/DISTRIBUTION_CHECKLIST.md` before publishing a release.

## Open-Source Licenses and Owners

Use `Help > Open-source licenses` inside the app to view the runtime attribution notice.

The app is intended to use only open-source components. The current third-party owners, licenses, and source URLs are documented in:

```text
docs/THIRD_PARTY_NOTICE.md
```

Before distributing a packaged app, verify the exact `ffmpeg`, `ffprobe`, `whisper-cli`, dynamic libraries, and model files you ship. Do not bundle proprietary binaries, codecs, or model weights with unclear redistribution terms.

## Apple Silicon

**Settings → Advanced transcription settings → Use GPU (Metal)** enables hardware acceleration by default on Apple Silicon. If Whisper exits with an error, the app logs the retry and processes the same audio once on CPU. Clear the checkbox to use CPU only.
