"""Italian translations of the English source strings used with ``_()``.

Keys must match the English text in the code exactly (including punctuation
and ``{placeholder}`` names); tests/test_i18n.py checks this and also fails
on entries no longer used anywhere in the code.
"""

from __future__ import annotations

IT_TRANSLATIONS: dict[str, str] = {
    "Whisper engine startup check failed.": "Verifica di avvio del motore Whisper non riuscita.",
    "Incompatible Whisper engine.": "Motore Whisper non compatibile.",
    "Downloaded engine unavailable. Using the bundled engine.": "Motore scaricato non disponibile. In uso il motore incluso.",
    "Use bundled engine...": "Usa il motore incluso...",
    "Use the bundled engine for future transcriptions?": "Usare il motore incluso per le prossime trascrizioni?",
    "Bundled engine selected": "Motore incluso selezionato",
    "Invalid download range.": "Intervallo di download non valido.",
    "Download incomplete.": "Download incompleto.",
    "Pause download": "Sospendi download",
    "Download paused": "Download sospeso",
    "Pausing download...": "Sospensione download...",
    "Pause download and close?": "Sospendere il download e chiudere?",
    "Converting audio": "Conversione audio",
    "Loading model": "Caricamento modello",
    "Loading model on CPU": "Caricamento modello su CPU",
    "About {time} left": "Circa {time} rimanenti",
    "Metal attempt failed. Retrying on CPU.": "Tentativo con Metal non riuscito. Nuovo tentativo su CPU.",
    "Use GPU (Metal)": "Usa GPU (Metal)",
    # --- Menus --------------------------------------------------------------
    "View": "Vista",
    "Theme": "Tema",
    "Light": "Chiaro",
    "Dark": "Scuro",
    "Settings": "Impostazioni",
    "Model downloads...": "Download modelli...",
    "Check for Whisper engine updates...": "Verifica aggiornamenti del motore Whisper...",
    "Check for model updates...": "Verifica aggiornamenti dei modelli...",
    "Advanced transcription settings...": "Impostazioni avanzate di trascrizione...",
    "Language": "Lingua",
    "Help": "Aiuto",
    "Show manual": "Mostra manuale",
    "macOS security & permissions...": "Sicurezza e permessi di macOS...",
    "Open-source licenses": "Licenze open source",
    "About Transcriber-LP {version}": "Informazioni su Transcriber-LP {version}",
    # --- Queue panel ----------------------------------------------------------
    "Add files": "Aggiungi file",
    "Clear done": "Togli completati",
    "Add one or more media files to the queue: pick them, or drag and drop them anywhere on this panel.": (
        "Aggiungi uno o più file multimediali alla coda: selezionali, oppure trascinali in un punto "
        "qualsiasi di questo pannello."
    ),
    "Drop your files here": "Rilascia qui i file",
    "Queue": "Coda",
    "File": "File",
    "Duration": "Durata",
    "Date": "Data",
    "Status": "Stato",
    "Remove": "Rimuovi",
    "Remove the selected item from the queue.": "Rimuovi dalla coda l'elemento selezionato.",
    "Move the selected file up in the queue. You can also drag rows to reorder.": (
        "Sposta in su nella coda il file selezionato. Puoi anche trascinare le righe per riordinarle."
    ),
    "Move the selected file down in the queue. You can also drag rows to reorder.": (
        "Sposta in giù nella coda il file selezionato. Puoi anche trascinare le righe per riordinarle."
    ),
    "Remove completed files from the queue.": (
        "Togli dalla coda i file completati."
    ),
    "Reset queue — remove every file from the queue (asks for confirmation).": (
        "Svuota coda — rimuove tutti i file dalla coda (chiede conferma)."
    ),
    "Transcribe queue": "Trascrivi coda",
    "Transcribe every not-yet-done file in the queue sequentially.": (
        "Trascrive in sequenza tutti i file della coda non ancora completati."
    ),
    "Retrieve output": "Apri testo",
    "Open the selected completed output in the transcript editor.": (
        "Apri nell'editor della trascrizione l'output completato selezionato."
    ),
    "Queued": "In coda",
    "Transcribing": "In trascrizione",
    "Done": "Completato",
    "Failed": "Non riuscito",
    "Cancelled": "Annullato",
    "downloaded": "scaricato",
    "bundled": "incluso",
    # --- Queue context menu, file info, rename --------------------------------
    "Move up": "Sposta su",
    "Move down": "Sposta giù",
    "Rename...": "Rinomina...",
    "File info": "Informazioni file",
    "Reset queue": "Svuota coda",
    "Name: {name}": "Nome: {name}",
    "Original file name: {name}": "Nome file originale: {name}",
    "Path: {path}": "Percorso: {path}",
    "Status: {status}": "Stato: {status}",
    "Date: {date}": "Data: {date}",
    "Duration: {duration}": "Durata: {duration}",
    "Size: {size}": "Dimensione: {size}",
    "Size: file not found": "Dimensione: file non trovato",
    "Output: {name}": "Output: {name}",
    "Error: {error}": "Errore: {error}",
    "File info — {name}": "Informazioni file — {name}",
    "Rename file": "Rinomina file",
    "Name shown in the queue:": "Nome visualizzato nella coda:",
    # --- File info preview player ---------------------------------------------
    "Rewind 10 seconds.": "Riavvolgi di 10 secondi.",
    "Fast-forward 10 seconds.": "Avanti veloce di 10 secondi.",
    "Jump to a specific point in the media.": "Vai a un punto specifico del file multimediale.",
    "Playback speed.": "Velocità di riproduzione.",
    "File not found: preview unavailable.": "File non trovato: anteprima non disponibile.",
    "Close": "Chiudi",
    "Play": "Riproduci",
    "Pause": "Pausa",
    # --- Settings panel -------------------------------------------------------
    "Output format": "Formato di output",
    "Choose the output subtitle/text format for the transcription.": (
        "Scegli il formato di output (sottotitoli o testo) della trascrizione."
    ),
    "Timestamped output": "Output con timestamp",
    "For TXT, add timecodes to each transcript line. SRT and VTT already include timecodes. "
    "Also saves a CSV sidecar.": (
        "Per il TXT aggiunge i timecode a ogni riga della trascrizione. SRT e VTT includono già i "
        "timecode. Salva anche un file CSV di accompagnamento."
    ),
    "Current Model": "Modello attuale",
    "Current transcription model. If none is installed, click to open model downloads.": (
        "Modello di trascrizione in uso. Se non ne è installato nessuno, fai clic per aprire il "
        "download dei modelli."
    ),
    "Source language": "Lingua sorgente",
    "Auto-detect": "Rilevamento automatico",
    "Italian": "Italiano",
    "English": "Inglese",
    "Spanish": "Spagnolo",
    "Portuguese": "Portoghese",
    "French": "Francese",
    "German": "Tedesco",
    "Force the source language for transcription, or use auto-detection.": (
        "Imposta la lingua sorgente della trascrizione, oppure usa il rilevamento automatico."
    ),
    "Translation target": "Lingua di destinazione",
    "Keep original language": "Mantieni lingua originale",
    "Translate to English": "Traduci in inglese",
    "Choose whether to keep the original language or translate the transcript into English.": (
        "Scegli se mantenere la lingua originale o tradurre la trascrizione in inglese."
    ),
    # --- Main action buttons --------------------------------------------------
    "Transcribe": "Trascrivi",
    "Transcribe selected": "Trascrivi selezionato",
    "Start the transcription process for the selected file.": (
        "Avvia la trascrizione del file selezionato."
    ),
    "Transcribe only the file selected in the queue.": (
        "Trascrivi solo il file selezionato nella coda."
    ),
    "Stop": "Interrompi",
    "Cancel the currently running transcription.": "Annulla la trascrizione in corso.",
    "Open outputs": "Apri cartella output",
    "Open the folder where transcription outputs are saved.": (
        "Apri la cartella in cui vengono salvati gli output delle trascrizioni."
    ),
    "Reset": "Azzera",
    "Start a new session: clear the queue, media preview, transcript editor and progress. "
    "Output files already saved on disk are not affected.": (
        "Inizia una nuova sessione: svuota coda, anteprima, editor della trascrizione e avanzamento. "
        "I file di output già salvati su disco non vengono toccati."
    ),
    "Shows the current progress of downloads or transcription.": (
        "Mostra l'avanzamento attuale dei download o della trascrizione."
    ),
    "Ready": "Pronto",
    "Current status of the application.": "Stato attuale dell'applicazione.",
    # --- Media preview, transcript editor, log ---------------------------------
    "Media Preview": "Anteprima media",
    "Play or pause the selected source media.": "Riproduci o metti in pausa il file sorgente selezionato.",
    "Stop media playback.": "Interrompi la riproduzione.",
    "Seek through the selected source media.": "Scorri il file sorgente selezionato.",
    "Transcript Editor": "Editor trascrizione",
    "No transcript loaded": "Nessuna trascrizione caricata",
    "Open transcript": "Apri trascrizione",
    "Open an existing transcript file for quick corrections.": (
        "Apri un file di trascrizione esistente per correggerlo rapidamente."
    ),
    "Save changes": "Salva modifiche",
    "Save the corrected transcript back to the loaded file.": (
        "Salva la trascrizione corretta nel file caricato."
    ),
    "Edit the generated txt, srt, or vtt transcript.": "Modifica la trascrizione txt, srt o vtt generata.",
    "Log": "Log",
    "Auto-scroll": "Scorrimento automatico",
    "Keep the log pinned to the newest line.": "Mantieni il log sull'ultima riga.",
    "Detailed log output from transcription and downloads.": (
        "Log dettagliato di trascrizioni e download."
    ),
    # --- File dialogs ---------------------------------------------------------
    "Pick media files": "Scegli i file multimediali",
    "Media files": "File multimediali",
    "All files": "Tutti i file",
    "Transcript files": "File di trascrizione",
    "Select batch output folder": "Scegli la cartella di output della coda",
    "Select output folder": "Scegli la cartella di output",
    # --- Queue log messages ---------------------------------------------------
    "Added {count} file(s) to the queue.": "{count} file aggiunti alla coda.",
    "File(s) already in the queue.": "File già presenti nella coda.",
    "Renamed in queue: {old} → {new}": "Rinominato nella coda: {old} → {new}",
    "Moved in queue: {name} → position {position}": "Spostato nella coda: {name} → posizione {position}",
    "Removed from queue: {path}": "Rimosso dalla coda: {path}",
    "Cleared {count} completed item(s) from the queue.": (
        "{count} elementi completati rimossi dalla coda."
    ),
    "Queue reset cancelled.": "Svuotamento della coda annullato.",
    "Queue reset.": "Coda svuotata.",
    "Workspace reset cancelled.": "Azzeramento annullato.",
    "Workspace reset for a new session.": "Area di lavoro azzerata per una nuova sessione.",
    # --- Reset confirmations --------------------------------------------------
    "Reset queue?": "Svuotare la coda?",
    "Remove every file from the transcription queue.": "Rimuovi tutti i file dalla coda di trascrizione.",
    "Output files already saved on disk are not affected.\n\nContinue?": (
        "I file di output già salvati su disco non vengono toccati.\n\nContinuare?"
    ),
    "Reset workspace?": "Azzerare l'area di lavoro?",
    "Reset clears the queue, the media preview and the transcript editor.": (
        "L'azzeramento svuota la coda, l'anteprima e l'editor della trascrizione."
    ),
    # --- Queue transcription --------------------------------------------------
    "Nothing to do": "Niente da fare",
    "Every file in the queue is already transcribed.": "Tutti i file della coda sono già stati trascritti.",
    "Missing files": "Nessun file",
    "Add or drop files into the queue first.": "Prima aggiungi o trascina dei file nella coda.",
    "Model error": "Errore del modello",
    "Transcribing queue: {done}/{total} done": "Trascrizione della coda: {done}/{total} completati",
    "Starting queue transcription: {count} file(s)": "Avvio della trascrizione della coda: {count} file",
    "Transcribing {current}/{total}: {name}": "Trascrizione {current}/{total}: {name}",
    "Queue item failed: {path} :: {error}": "Elemento della coda non riuscito: {path} :: {error}",
    "Queue complete: {done} done, {failed} failed": (
        "Coda completata: {done} completati, {failed} non riusciti"
    ),
    "Completed: {done}\nFailed: {failed}": "Completati: {done}\nNon riusciti: {failed}",
    "Timestamped output was on: each completed file also has a .csv sidecar next to it.": (
        "L'output con timestamp era attivo: accanto a ogni file completato c'è anche un file .csv."
    ),
    "+{count} more": "+{count} altri",
    "Affected: {names}.": "File interessati: {names}.",
    "Queue completed": "Coda completata",
    "Queue transcription complete.": "Trascrizione della coda completata.",
    "Batch transcription cancelled.": "Trascrizione della coda annullata.",
    "Batch cancelled": "Coda annullata",
    "No output": "Nessun output",
    "The selected batch item has no completed output yet.": (
        "L'elemento selezionato non ha ancora un output completato."
    ),
    "Missing output": "Output mancante",
    "Output file not found:\n{path}": "File di output non trovato:\n{path}",
    "Retrieved batch output: {path}": "Output della coda recuperato: {path}",
    # --- Advanced settings dialog ---------------------------------------------
    "Advanced transcription settings": "Impostazioni avanzate di trascrizione",
    "These control how the Whisper decoder falls back on difficult audio "
    "(noise, silence, overlapping speech). Hover a \"?\" for details. The "
    "defaults are safe to leave alone.": (
        "Queste opzioni regolano come il decoder di Whisper si comporta con l'audio difficile "
        "(rumore, silenzio, voci sovrapposte). Passa il puntatore su un \"?\" per i dettagli. "
        "I valori predefiniti vanno bene così come sono."
    ),
    "Don't carry text between segments (recommended)": (
        "Non riportare il testo tra i segmenti (consigliato)"
    ),
    "When on, each segment is decoded without using the previous segment's "
    "transcribed text as context. This is what stops a single bad guess "
    "(from noise, silence, or overlapping speech) from being fed back in "
    "and reinforcing itself into a repetition loop that can run for the "
    "rest of the file. Turning it off restores whisper-cli's own default "
    "(full context), which can read more naturally across segment "
    "boundaries on clean audio, at the cost of this loop risk on "
    "difficult audio.": (
        "Se attiva, ogni segmento viene decodificato senza usare come contesto il testo trascritto "
        "nel segmento precedente. È ciò che impedisce a un singolo errore (dovuto a rumore, silenzio "
        "o voci sovrapposte) di essere riutilizzato e di rafforzarsi in un ciclo di ripetizioni che "
        "può durare fino alla fine del file. Disattivandola si torna al comportamento predefinito di "
        "whisper-cli (contesto completo), che con audio pulito può risultare più scorrevole tra un "
        "segmento e l'altro, ma con audio difficile comporta questo rischio di ciclo."
    ),
    "Entropy threshold": "Soglia di entropia",
    "whisper-cli -et, default {default}. If the decoder's output for a "
    "segment is this uncertain (high entropy) or worse, it retries that "
    "segment at a higher temperature instead of keeping a low-confidence "
    "guess. Lower = stricter (retries more often, slower); higher = more "
    "lenient (keeps more low-confidence guesses).": (
        "whisper-cli -et, predefinito {default}. Se l'output del decoder per un segmento è incerto "
        "almeno quanto questo valore (entropia alta), il segmento viene ritentato a una temperatura "
        "più alta invece di tenere un'ipotesi poco affidabile. Più basso = più rigoroso (ritenta più "
        "spesso, più lento); più alto = più permissivo (tiene più ipotesi poco affidabili)."
    ),
    "Log-probability threshold": "Soglia di log-probabilità",
    "whisper-cli -lpt, default {default}. Segments the decoder is this "
    "unconfident about (or worse) trigger the same higher-temperature "
    "retry as the entropy threshold above. Closer to 0 = stricter, more "
    "negative = more lenient.": (
        "whisper-cli -lpt, predefinito {default}. I segmenti su cui il decoder è incerto almeno "
        "quanto questo valore attivano lo stesso nuovo tentativo a temperatura più alta della soglia "
        "di entropia qui sopra. Più vicino a 0 = più rigoroso, più negativo = più permissivo."
    ),
    "No-speech threshold": "Soglia di assenza di parlato",
    "whisper-cli -nth, default {default}. How confident the decoder must "
    "be that a stretch is silence/non-speech before it skips "
    "transcribing it. Lower = skips more aggressively (risk of dropping "
    "quiet speech); higher = transcribes more borderline audio (risk of "
    "hallucinated text on real silence).": (
        "whisper-cli -nth, predefinito {default}. Quanto il decoder deve essere sicuro che un tratto "
        "sia silenzio o non parlato prima di saltarne la trascrizione. Più basso = salta in modo più "
        "aggressivo (rischio di perdere il parlato a basso volume); più alto = trascrive più audio "
        "dubbio (rischio di testo inventato sul silenzio vero)."
    ),
    "Reset to defaults": "Ripristina predefiniti",
    # --- Model downloads dialog -----------------------------------------------
    "Model downloads": "Download modelli",
    "Installed and bundled models available for transcription.": (
        "Modelli installati e inclusi disponibili per la trascrizione."
    ),
    "Download the small base model for faster transcription.": (
        "Scarica il modello base, piccolo, per trascrizioni più veloci."
    ),
    "Download the small multilingual model.": "Scarica il modello multilingue small.",
    "Download the medium multilingual model.": "Scarica il modello multilingue medium.",
    "Download the large turbo quantized model.": "Scarica il modello large turbo quantizzato.",
    "Shows the current model download progress.": "Mostra l'avanzamento del download del modello.",
    "Current model download status.": "Stato attuale del download del modello.",
    "No model installed": "Nessun modello installato",
    "model": "modello",
    "Preparing download: {model}": "Preparazione del download: {model}",
    "Downloading {model}: {done} downloaded at {speed}/s": "Download di {model}: {done} scaricati a {speed}/s",
    "Downloading {model}: {done} / {total} at {speed}/s": "Download di {model}: {done} / {total} a {speed}/s",
    "Download complete: {name}": "Download completato: {name}",
    "Download failed: {error}": "Download non riuscito: {error}",
    "Download error": "Errore di download",
    # --- Missing model prompt -------------------------------------------------
    "Model required": "Modello necessario",
    "No transcription model is installed.": "Non è installato nessun modello di trascrizione.",
    "Download {model} ({size}) now, or choose a different model in Settings.": (
        "Scarica ora {model} ({size}), oppure scegli un altro modello nelle Impostazioni."
    ),
    "Download {model}": "Scarica {model}",
    "Choose model...": "Scegli modello...",
    # --- Single transcription -------------------------------------------------
    "Missing file": "Nessun file",
    "Pick a file first.": "Prima scegli un file.",
    "Preparing transcription...": "Preparazione della trascrizione...",
    "Starting transcription...": "Avvio della trascrizione...",
    "Transcription complete": "Trascrizione completata",
    "Done: {path}": "Completato: {path}",
    "Completed": "Completato",
    "Transcription complete.": "Trascrizione completata.",
    "Stopped": "Interrotto",
    "ERROR: {message}": "ERRORE: {message}",
    "Error": "Errore",
    "Stop requested by user...": "Interruzione richiesta dall'utente...",
    "Stop failed: {error}": "Interruzione non riuscita: {error}",
    "Transcription cancelled.": "Trascrizione annullata.",
    # --- Completion dialog and loop warnings -----------------------------------
    "Output saved to:\n{path}": "Output salvato in:\n{path}",
    "Timestamp sidecar (CSV) also saved:\n{path}": "Salvato anche il file dei timestamp (CSV):\n{path}",
    "⚠ Possible transcription loop detected in {count} spot": (
        "⚠ Possibile ciclo di trascrizione rilevato in {count} punto"
    ),
    "⚠ Possible transcription loops detected in {count} spots": (
        "⚠ Possibili cicli di trascrizione rilevati in {count} punti"
    ),
    "the decoder may have "
    "repeated itself instead of transcribing real speech there. Double-check those ranges against "
    "the source audio. If this keeps happening on this kind of recording, try Settings → Advanced "
    "transcription settings: lower the entropy/log-probability thresholds for a stricter retry, and "
    "make sure \"Don't carry text between segments\" stays on.": (
        "il decoder potrebbe essersi ripetuto invece di trascrivere il parlato reale. Ricontrolla "
        "quegli intervalli confrontandoli con l'audio sorgente. Se succede spesso con questo tipo di "
        "registrazione, prova Impostazioni → Impostazioni avanzate di trascrizione: abbassa le soglie "
        "di entropia/log-probabilità per nuovi tentativi più rigorosi e assicurati che \"Non "
        "riportare il testo tra i segmenti\" resti attiva."
    ),
    "Open output folder": "Apri cartella di output",
    "Advanced settings...": "Impostazioni avanzate...",
    "MEDIA ERROR: {message}": "ERRORE MEDIA: {message}",
    # --- Transcript editor ----------------------------------------------------
    "Transcript error": "Errore della trascrizione",
    "Could not open transcript:\n{error}": "Impossibile aprire la trascrizione:\n{error}",
    "Transcript loaded: {path}": "Trascrizione caricata: {path}",
    "Missing transcript": "Nessuna trascrizione",
    "Open a transcript before saving.": "Apri una trascrizione prima di salvare.",
    "Stop transcription and close?": "Interrompere la trascrizione e chiudere?",
    "Transcription": "Trascrizione",
    "Updates": "Aggiornamenti",
    "Model catalog unavailable.": "Catalogo dei modelli non disponibile.",
    "No compatible engine release available.": "Nessuna versione compatibile del motore disponibile.",
    "Could not check for engine updates.": "Verifica degli aggiornamenti del motore non riuscita.",
    "Could not check for model updates.": "Verifica degli aggiornamenti dei modelli non riuscita.",
    "Unsaved changes": "Modifiche non salvate",
    "Save changes to the current transcript?": "Salvare le modifiche alla trascrizione corrente?",
    "Overwrite transcript?": "Sovrascrivere la trascrizione?",
    "Save changes will overwrite the existing transcript file.": (
        "Salva modifiche sovrascriverà il file di trascrizione esistente."
    ),
    "Do you want to continue?": "Vuoi continuare?",
    "Overwrite": "Sovrascrivi",
    "Transcript save cancelled.": "Salvataggio della trascrizione annullato.",
    "Save error": "Errore di salvataggio",
    "Could not save transcript:\n{error}": "Impossibile salvare la trascrizione:\n{error}",
    "Transcript saved: {path}": "Trascrizione salvata: {path}",
    "Saved transcript: {name}": "Trascrizione salvata: {name}",
    # --- Engine updates -------------------------------------------------------
    "Please wait": "Attendi",
    "Another operation is in progress. Try again when it finishes.": (
        "È in corso un'altra operazione. Riprova quando è terminata."
    ),
    "Checking for Whisper engine updates...": "Verifica degli aggiornamenti del motore Whisper...",
    "Whisper engine is up to date ({version}).": "Il motore Whisper è aggiornato ({version}).",
    "Whisper engine": "Motore Whisper",
    "You already have the latest engine ({version}).": "Hai già il motore più recente ({version}).",
    "Whisper engine update available: {version}": "Aggiornamento del motore Whisper disponibile: {version}",
    "Engine update available, but skipped because the app is busy.": (
        "Aggiornamento del motore disponibile, ma saltato perché l'app è occupata."
    ),
    "Whisper engine update": "Aggiornamento del motore Whisper",
    "A new Whisper engine ({version}) is available.": "È disponibile un nuovo motore Whisper ({version}).",
    "Updating will download the required components and replace the engine "
    "used for transcription. Your models and transcripts are not affected.\n\n"
    "Update now?": (
        "L'aggiornamento scaricherà i componenti necessari e sostituirà il motore usato per la "
        "trascrizione. Modelli e trascrizioni non vengono toccati.\n\nAggiornare ora?"
    ),
    "Update now": "Aggiorna ora",
    "Later": "Più tardi",
    "Engine update postponed by user.": "Aggiornamento del motore rimandato dall'utente.",
    "Downloading Whisper engine {version}...": "Download del motore Whisper {version}...",
    "Downloading Whisper engine: {done} / {total}": "Download del motore Whisper: {done} / {total}",
    "Whisper engine updated to {version}": "Motore Whisper aggiornato a {version}",
    "Whisper engine updated to {version}.": "Motore Whisper aggiornato a {version}.",
    "Engine updated": "Motore aggiornato",
    "It will be used for the next transcription.": "Verrà usato dalla prossima trascrizione.",
    "Engine update failed": "Aggiornamento del motore non riuscito",
    "ENGINE UPDATE ERROR: {message}": "ERRORE AGGIORNAMENTO MOTORE: {message}",
    "Engine update check skipped: {error}": "Verifica aggiornamenti del motore saltata: {error}",
    # --- Model updates --------------------------------------------------------
    "Checking for model updates...": "Verifica degli aggiornamenti dei modelli...",
    "Models are up to date.": "I modelli sono aggiornati.",
    "Models": "Modelli",
    "Your installed models are up to date.": "I modelli installati sono aggiornati.",
    "Model update available: {names}": "Aggiornamento dei modelli disponibile: {names}",
    "Model update available, but skipped because the app is busy.": (
        "Aggiornamento dei modelli disponibile, ma saltato perché l'app è occupata."
    ),
    "Model update": "Aggiornamento modelli",
    "An updated version is available for: {names}.": "È disponibile una versione aggiornata di: {names}.",
    "Updating re-downloads the model file(s) and verifies them by checksum. "
    "This can be a large download.\n\nUpdate now?": (
        "L'aggiornamento scarica di nuovo i file dei modelli e li verifica con il checksum. "
        "Il download può essere di grandi dimensioni.\n\nAggiornare ora?"
    ),
    "Model update postponed by user.": "Aggiornamento dei modelli rimandato dall'utente.",
    "Updating model(s)...": "Aggiornamento dei modelli...",
    "Updating model: {done} / {total}": "Aggiornamento del modello: {done} / {total}",
    "Model(s) updated": "Modelli aggiornati",
    "Model(s) updated: {names}": "Modelli aggiornati: {names}",
    "Models updated": "Modelli aggiornati",
    "The selected model(s) were updated.": "I modelli selezionati sono stati aggiornati.",
    "Model update failed": "Aggiornamento dei modelli non riuscito",
    "MODEL UPDATE ERROR: {message}": "ERRORE AGGIORNAMENTO MODELLI: {message}",
    "Model update check skipped: {error}": "Verifica aggiornamenti dei modelli saltata: {error}",
    # --- Help menu dialogs ----------------------------------------------------
    "macOS security & permissions": "Sicurezza e permessi di macOS",
    "Allowing Transcriber-LP and its Whisper engine on macOS": (
        "Consentire Transcriber-LP e il suo motore Whisper su macOS"
    ),
    "Usually you don't need to change anything — the app and the "
    "downloaded engine run without prompts. These steps are only for the "
    "rare cases below.\n\n"
    "If macOS blocks the app or the downloaded Whisper engine "
    '("cannot be opened because the developer cannot be verified"), '
    "allow it once:\n\n"
    "1. Open the Apple menu  > System Settings.\n"
    "2. Go to Privacy & Security.\n"
    "3. Scroll down to the Security section.\n"
    "4. Next to the message about Transcriber-LP (or \"whisper-cli\") being "
    "blocked, click \"Open Anyway\".\n"
    "5. Confirm with \"Open\" and your password or Touch ID if asked.\n\n"
    "To read or write files in protected locations (Desktop, Documents, "
    "Downloads, iCloud or kDrive):\n"
    "1. System Settings > Privacy & Security > Files and Folders "
    "(or Full Disk Access).\n"
    "2. Enable access for Transcriber-LP.\n\n"
    "Use the button below to jump straight to Privacy & Security.": (
        "Di solito non serve cambiare nulla: l'app e il motore scaricato funzionano senza "
        "richieste. Questi passaggi servono solo nei rari casi seguenti.\n\n"
        "Se macOS blocca l'app o il motore Whisper scaricato "
        "(\"impossibile aprire perché lo sviluppatore non può essere verificato\"), "
        "consentilo una volta:\n\n"
        "1. Apri il menu Apple  > Impostazioni di Sistema.\n"
        "2. Vai a Privacy e sicurezza.\n"
        "3. Scorri fino alla sezione Sicurezza.\n"
        "4. Accanto al messaggio che indica che Transcriber-LP (o \"whisper-cli\") è stato "
        "bloccato, fai clic su \"Apri comunque\".\n"
        "5. Conferma con \"Apri\" e con la password o Touch ID, se richiesto.\n\n"
        "Per leggere o scrivere file in posizioni protette (Scrivania, Documenti, "
        "Download, iCloud o kDrive):\n"
        "1. Impostazioni di Sistema > Privacy e sicurezza > File e cartelle "
        "(o Accesso completo al disco).\n"
        "2. Abilita l'accesso per Transcriber-LP.\n\n"
        "Usa il pulsante qui sotto per andare direttamente a Privacy e sicurezza."
    ),
    "Open Privacy & Security": "Apri Privacy e sicurezza",
    "User Manual": "Manuale utente",
    "About Transcriber-LP": "Informazioni su Transcriber-LP",
    "Offline desktop transcription and review app for macOS.\n"
    "Versioning follows semantic versioning from the first tracked public-ready baseline.": (
        "App desktop offline per trascrivere e rivedere file audio e video su macOS.\n"
        "Il versionamento segue il semantic versioning a partire dalla prima versione pubblica "
        "tracciata."
    ),
    # --- Language change ------------------------------------------------------
    "The new language will be applied when Transcriber-LP restarts.": (
        "La nuova lingua verrà applicata al riavvio di Transcriber-LP."
    ),
    "Restart now": "Riavvia ora",
    "An operation is in progress, so the app will not restart now. "
    "The new language will be used the next time you open Transcriber-LP.": (
        "È in corso un'operazione, quindi l'app non verrà riavviata ora. La nuova lingua verrà "
        "usata alla prossima apertura di Transcriber-LP."
    ),
    "Transcriber-LP could not restart automatically. Quit and reopen the app to use the new language.": (
        "Transcriber-LP non è riuscito a riavviarsi automaticamente. Esci e riapri l'app per usare "
        "la nuova lingua."
    ),
    # --- Errors raised by app.core and shown in dialogs ------------------------
    "Model not found: {model}": "Modello non trovato: {model}",
    "Unsupported model: {model}": "Modello non supportato: {model}",
    "Model download is not enabled without a checksum: {filename}": (
        "Il download del modello non è consentito senza checksum: {filename}"
    ),
    "Checksum mismatch for {filename}": "Checksum non corrispondente per {filename}",
    "Engine checksum mismatch: expected {expected}, got {actual}": (
        "Checksum del motore non corrispondente: atteso {expected}, ottenuto {actual}"
    ),
    "Unsafe path in engine archive: {name}": "Percorso non sicuro nell'archivio del motore: {name}",
    "{name} not found in engine archive": "{name} non trovato nell'archivio del motore",
    "Missing bundled binary: {path}": "Eseguibile incluso mancante: {path}",
    "Input file": "File di input",
    "Model file": "File del modello",
    "{label} not found: {path}": "{label} non trovato: {path}",
    "Expected output not found: {path}": "Output atteso non trovato: {path}",
    "{label} failed with exit code {code}": "{label} non riuscito con codice di uscita {code}",
    # --- Transcriber log lines and loop warnings ------------------------------
    "Timestamped text saved: {path}": "Testo con timestamp salvato: {path}",
    "Timestamp sidecar saved: {path}": "File dei timestamp salvato: {path}",
    "Stopping {label} process...": "Arresto del processo {label}...",
    "Graceful stop failed: {error}": "Arresto normale non riuscito: {error}",
    "Force killing {label} process...": "Chiusura forzata del processo {label}...",
    "Force kill failed: {error}": "Chiusura forzata non riuscita: {error}",
    'segment repeated {count}x from {start} to {end}: "{sample}"': (
        'segmento ripetuto {count} volte da {start} a {end}: "{sample}"'
    ),
    "⚠ Transcriber-LP: possible transcription loop(s) detected. The decoder may\n"
    "have repeated itself instead of transcribing real speech in these ranges --\n"
    "please double-check them against the source audio:": (
        "⚠ Transcriber-LP: possibili cicli di trascrizione rilevati. Il decoder potrebbe\n"
        "essersi ripetuto invece di trascrivere il parlato reale in questi intervalli --\n"
        "ricontrollali confrontandoli con l'audio sorgente:"
    ),
}
