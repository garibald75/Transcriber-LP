# Desktop design and interaction contract

## Shared components

| Level | Implementation | Contract |
|---|---|---|
| Foundations | `app/ui/design.py` | Theme colors, dimensions, typography and vector icons |
| Atoms | Qt buttons, checkboxes, sliders, text fields and DesignComboBox in `app/ui/controls.py` | Native keyboard behavior, visible focus, accessible names for icon actions |
| Molecules | Queue toolbar, settings rows and playback controls | Stable positions, label buddies and unavailable actions disabled |
| Organisms | QueueTable, DropArea, player, transcript editor and `app/ui/preview.py` | Each selection identifies a single source. Playback and review stay independent of batch progress. |
| Template | Desktop split view | Queue and settings on the left, playback and editor on the right, collapsible log below |
| Page | MainWindow | One primary action for the selected file. Separate batch command and shared Stop. |

## Behavior

- The toolbar adds files, opens the output folder and resets the workspace. Use Cmd+O and Cmd+S on macOS, Ctrl+O and Ctrl+S elsewhere.
- Keep the selected source after sorting or removing other files. Emptying the queue clears playback and disables transcription.
- Display the translated state on each row. Changing the theme preserves selection and refreshes the status colors.
- Reserve a video surface only for video. The editor uses the remaining height. Dropdowns use the current palette from their first opening, including playback speed in the file preview. The log starts closed.
- An asterisk marks unsaved edits. Save, Discard and Cancel protect transitions between documents, workspace reset, restart and close. A failed save keeps the document open.
- A transcription and its optional CSV share a stem. If a target exists, both use the next available suffix.

## Verification

Run the Qt tests in `tests/test_ui_action_states.py` and `tests/test_i18n.py` on macOS. Check both languages and themes at HD and Full HD, with long filenames, audio, video, empty and populated queues. Verify keyboard focus, readable status colors, disabled states and preservation of edits.

## Acceleration

Advanced settings expose **Use GPU (Metal)** on Apple Silicon. Both queue and single-file jobs read the same preference. Reset restores the enabled default. A failed GPU process retries once on CPU with the same audio. Cancellation never starts a retry.

## Transcription progress

The footer reports conversion, model loading and decoding for the active file independently of queue selection. Percentages and estimated time refer to that file. The bar includes completed queue items. A CPU retry restarts only the current file's estimate. Completion requires published output.

## Model transfers

New downloads and updates share **Pause download** in model settings. The command is disabled while idle and after a pause request. Closing the app during a transfer offers to pause first. The main transcription Stop command remains independent. Completion follows checksum verification.

## Engine selection

Settings enables the bundled engine action only when a downloaded engine is active and the workspace is idle. Switching requires confirmation. Automatic startup recovery applies to the current job and is recorded in the log.
