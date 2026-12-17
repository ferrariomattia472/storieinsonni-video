# storieinsonni: pipeline dei video

Canale di storie horror brevi (TikTok, Instagram e YouTube: storieinsonni). L'utente scrive in italiano. Tutti i testi, i video e i messaggi devono essere in italiano.
- Trama e stato della serie: `serie/317.md` e `serie/stato.json`.
- Video pubblicati: `video/epNN_*.mp4`. Il link pubblico è https://raw.githubusercontent.com/ferrariomattia472/storieinsonni-video/main/video/<file>

## Account (connettore "Windsor.ai for Social Media")
- YouTube: account `217657`. Piano gratuito: massimo 1 upload al giorno (si azzera a mezzanotte, ora del Pacifico) e file massimo 100 MB. category_id "24", made_for_kids false.
- Instagram: account `17841424538420731`, con `instagram_create_video_post`, share_to_feed true.
- TikTok: NON si può pubblicare via Windsor (rifiuta gli URL non verificati). Lo carica l'utente a mano, quindi mandagli il file con SendUserFile.

## Setup in una sessione nuova (circa 10 minuti)
```bash
mkdir -p /home/claude/storia2 && cp tools/render.py /home/claude/storia2/render.py
pip install --break-system-packages -q torch torchaudio --index-url https://download.pytorch.org/whl/cpu
pip download --no-deps -q -d /tmp/cb chatterbox-tts && pip install --break-system-packages -q --no-deps /tmp/cb/chatterbox_tts-*.whl
pip install --break-system-packages -q librosa==0.11.0 s3tokenizer "transformers==5.2.0" "diffusers==0.29.0" resemble-perth conformer==0.3.2 safetensors spacy-pkuseg pykakasi==2.3.0 pyloudnorm omegaconf soundfile
pip uninstall -y kernels --break-system-packages   # se presente: rompe l'import di transformers
python3 -c "from chatterbox.mtl_tts import ChatterboxMultilingualTTS"   # deve funzionare
```
- Per salvare l'audio usa soundfile, non torchaudio.save (torchcodec non si carica).
- Font: Inter (`/usr/share/fonts/opentype/inter/`).

## Come si crea un episodio (modello: ep 2)
1. **Copione**: dalla trama in `serie/317.md` scrivi 12-16 battute brevi (al massimo circa 60 caratteri ciascuna), divise in circa 12 scene. Il narratore ha la sigla N, Marco ha la sigla R. Durata totale circa 55-59 secondi: sotto i 60 secondi su YouTube diventa uno Short.
2. **Voce**: copia `voce/ep02_lines.py` in una cartella di lavoro insieme a `voce/ref.wav`, sostituisci la lista LINES (scena, chi, testo) e lancialo. Circa 35 secondi per battuta su CPU. Controlla la velocità di lettura stampata (caratteri al secondo): deve stare tra 10 e 17. Se una battuta è fuori da questo intervallo, rigenerala cambiando il seed. Scrivi i numeri in lettere ("tre e diciassette").
3. **Video**: parti da `tools/ep02_render2.py`. Riusa i livelli di render.py (stanza, porta, corridoio, sotto il letto, telefono in mano, schermata di blocco con notifica, chat, ragazzo seduto con il viso illuminato, occhi) e aggiungi i livelli nuovi che servono, disegnati con PIL in stile silhouette scura e blu. Le durate delle scene si ricavano dalla durata delle battute. Effetti sonori: drone di fondo, notifica con vibrazione, colpi bassi sui colpi di scena, battito del cuore. L'ultima scena è la scritta rossa "PARTE N DOMANI" e "Segui @storieinsonni" su una sola riga (font 92).
4. **Controllo**: prima del render completo genera un fermo immagine per ogni scena e guardali tutti. I sottotitoli non devono sovrapporsi ad altri elementi e il testo non deve uscire dai bordi.
5. **Export leggero** (la grana appesantisce il file): `-c:v libx264 -crf 26 -preset veryfast -maxrate 5M -bufsize 10M -movflags +faststart`. Il file deve pesare meno di 25 MB.
6. Salva il file come `video/epNN_317_parteN.mp4`, aggiorna `serie/stato.json` con il titolo, la descrizione e la didascalia del prossimo episodio, poi fai commit e push su main.
