"""Built-in user manual (Help > Show manual), one full text per UI language.

Kept as two whole blocks instead of sentence-by-sentence translations so each
version reads naturally and refers to the button labels of its own language.
"""

from __future__ import annotations

from app.i18n import current_language

MANUAL_EN = """Transcriber-LP Manual:

1) Add one or more audio/video files with 'Add or Drop files here' or by dragging them onto the window: every file goes into the Queue. Files dropped together are added from oldest to newest by date.
2) Choose the output format: txt, srt or vtt.
3) Check Current Model. If no model is installed, the app offers to download one or opens Settings.
4) Optionally set the source language, or leave Auto-detect for automatic detection.
5) Choose whether to keep the original language or translate into English.
6) Turn on Timestamped output if you want timecodes in the TXT and a CSV with the timestamps.
7) Click Transcribe selected to transcribe only the file selected in the queue; use Stop to cancel the running transcription.
8) Use Reset to clear the queue, preview, editor and progress and start a new session: outputs already saved on disk are not touched.

Queue:
- The queue is a table with the columns File, Duration, Date and Status: click a header to sort the queue (click again to reverse). Sorting is disabled during a transcription.
- Reorder the queue manually by dragging rows, with the up/down arrow buttons next to Remove, or from the context menu (Move up / Move down). Manual reordering replaces the column sort and is disabled during a transcription.
- Files stay in the queue: ▶ running, ✓ done, ✗ failed. They do not disappear after transcription.
- Use Transcribe queue to transcribe, one after another, every file not yet done into the same output folder.
- The bar shows the progress (X/Y) and which files are done.
- The icons at the bottom right: ✓ removes the completed files, the trash can empties the whole queue (Reset queue).
- Retrieve output (or a double click) reopens a completed output in the editor.

Review:
- When a transcription ends (single or queue), the confirmation window offers Open output folder to go straight to the folder with the generated files.
- The selected source file is loaded into the preview player.
- When the transcription ends, the generated file opens in the Transcript Editor.
- Correct the text and use Save changes to save it to the same file after confirming.
- Use Open transcript to open an existing transcript.

Appearance and language:
- Use View > Theme to switch between the light and the dark theme.
- The theme choice is remembered at the next launch.
- Use Settings > Language to choose Italiano or English: the new language is applied when the app restarts.

Notes:
- Transcripts are saved in ~/Library/Application Support/Transcriber-LP/outputs.
- Downloaded models are stored in ~/Library/Application Support/Transcriber-LP/models.
- If no model is installed, the app offers a verified download and Current Model opens Settings.
- Make sure the ffmpeg and whisper-cli binaries are in third_party/macos when you build the bundle.
- Use only open-source components and keep the attributions in docs/THIRD_PARTY_NOTICE.md.
"""

MANUAL_IT = """Manuale di Transcriber-LP:

1) Aggiungi uno o più file audio/video con 'Aggiungi o trascina qui i file' o trascinandoli nella finestra: ogni file entra nella Coda. I file trascinati insieme vengono aggiunti dal più vecchio al più nuovo per data.
2) Scegli il formato di output: txt, srt o vtt.
3) Controlla Modello attuale. Se non c'è un modello, l'app propone il download o apre le Impostazioni.
4) Facoltativamente imposta la lingua sorgente, oppure lascia Rilevamento automatico.
5) Scegli se mantenere la lingua originale o tradurre in inglese.
6) Attiva Output con timestamp se vuoi i timecode nel TXT e un CSV con i timestamp.
7) Fai clic su Trascrivi selezionato per trascrivere solo il file selezionato nella coda; usa Interrompi per annullare la trascrizione in corso.
8) Usa Azzera per svuotare coda, anteprima, editor e avanzamento e iniziare una nuova sessione: gli output già salvati su disco non vengono toccati.

Coda:
- La coda è una tabella con le colonne File, Durata, Data e Stato: fai clic su un'intestazione per ordinare la coda (di nuovo per invertire). L'ordinamento è disattivato durante una trascrizione.
- Riordina manualmente la coda trascinando le righe, con i pulsanti freccia su/giù accanto a Rimuovi, o dal menu contestuale (Sposta su / Sposta giù). Il riordino manuale sostituisce l'ordinamento per colonna ed è disattivato durante una trascrizione.
- I file restano nella coda: ▶ in corso, ✓ completato, ✗ non riuscito. Non spariscono dopo la trascrizione.
- Usa Trascrivi coda per trascrivere in sequenza, nella stessa cartella di output, tutti i file non ancora completati.
- La barra mostra l'avanzamento (X/Y) e quali file sono stati completati.
- Le icone in basso a destra: ✓ rimuove i file completati, il cestino svuota tutta la coda (Svuota coda).
- Recupera output (o un doppio clic) riapre un output completato nell'editor.

Revisione:
- A fine trascrizione (singola o della coda) la finestra di conferma offre Apri cartella di output per aprire direttamente la cartella dei file generati.
- Il file sorgente selezionato viene caricato nel player di anteprima.
- Quando la trascrizione finisce, il file generato si apre nell'Editor trascrizione.
- Correggi il testo e usa Salva modifiche per salvarlo sullo stesso file dopo la conferma.
- Usa Apri trascrizione per aprire una trascrizione esistente.

Aspetto e lingua:
- Usa Vista > Tema per passare dal tema chiaro al tema scuro.
- La scelta del tema viene ricordata al prossimo avvio.
- Usa Impostazioni > Lingua per scegliere Italiano o English: la nuova lingua si applica al riavvio dell'app.

Note:
- Le trascrizioni vengono salvate in ~/Library/Application Support/Transcriber-LP/outputs.
- I modelli scaricati vengono memorizzati in ~/Library/Application Support/Transcriber-LP/models.
- Se non è presente nessun modello, l'app propone un download verificato e Modello attuale apre le Impostazioni.
- Assicurati di avere i binari ffmpeg e whisper-cli in third_party/macos quando crei il bundle.
- Usa solo componenti open source e conserva le attribuzioni in docs/THIRD_PARTY_NOTICE.md.
"""

MANUAL_TEXT = {
    "en": MANUAL_EN,
    "it": MANUAL_IT,
}


def manual_text(language: str | None = None) -> str:
    return MANUAL_TEXT.get(language or current_language(), MANUAL_IT)
