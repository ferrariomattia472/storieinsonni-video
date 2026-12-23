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

## Formato comico 3D (modello: "Il Wi-Fi non va")
Video stupidi a escalation assurda, in seconda persona ("tu"), stile 3D low-poly colorato. Il finale torna alla prima frase, così il video si riguarda in loop. Le parolacce restano, per scelta dell'utente. Durata circa 60-65 secondi: oltre il minuto conta per la monetizzazione di TikTok. Le storie sono originali: si prende il formato, non si copiano i video degli altri.
- **Setup in più** (oltre a quello della voce): `pip install --break-system-packages bpy` (Blender come modulo Python) e `apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libgles2 mesa-vulkan-drivers libvulkan1` (OpenGL software per EEVEE). Per controllare la voce: `pip install --break-system-packages faster-whisper`.
- **Rete**: serve l'ambiente cloud "storieinsonni-video", che permette Hugging Face (huggingface.co, cas-server/cas-bridge.xethub.hf.co, us.aws.cdn.hf.co) e download.pytorch.org. Se download.pytorch.org è bloccato, `pip install torch torchaudio` da PyPI va bene lo stesso. Se chatterbox dà "'NoneType' object is not callable" sul watermarker: `pip install --break-system-packages "setuptools<81"`.
- **Copione**: `tools/comico/script.json` (ordine delle battute con l'id della scena; le scene aggiunte dopo hanno id 28-32, inserite in mezzo). timeline_el.py accorcia le pause tra le battute a 0,4 secondi.
- **Strumenti**: `tools/comico/` (lib3d.py con personaggi, espressioni, stanze e oggetti; wifi_shots.py con una funzione per battuta; timeline.py; compose.py per sottotitoli, onomatopee, musica ed effetti sintetizzati; font LuckiestGuy). La voce sta in `voce/comico/` e `check.py` trascrive ogni battuta con whisper: rigenera quelle con parole sbagliate o pause lunghe.
- **Flusso**: lavora in `/home/claude/wifi` (copia lì `tools/comico/*`, con wifi_shots.py rinominato in shots.py, e i font in `fonts/`) → voce → `python3 timeline.py` → fermi immagine con `python3 shots.py <riga> still 48` (guardali tutti) → `./render_all.sh` (render EEVEE a 720x1280 e 24 fps, circa 4 secondi per fotogramma con 2 processi, cioè circa 1 ora e mezza per un minuto) → `python3 compose.py out.mp4` (porta il video a 1080x1920 e aggiunge audio e testi).
- **Voce (scelta dall'utente)**: ElevenLabs, voce premade "Liam" (`TX3LPaxmHKxFdv7VOQHJ`), modello eleven_multilingual_v2, stability 0.3, style 0.6, speed 1.12. La chiave è salvata nell'ambiente: nelle richieste usa l'header `xi-api-key: proxy-injected`, il proxy mette quella vera. Genera tutto il copione in una richiesta sola con `/with-timestamps` (`voce/comico/el_voice.py`), poi `tools/comico/timeline_el.py` taglia le scene sui tempi esatti delle parole. compose.py adatta i fotogrammi già renderizzati ai nuovi tempi e aggancia i momenti chiave (calci, urlo) alla parola giusta (ANCH). Piano gratuito: 10.000 caratteri al mese, solo voci premade, niente uso commerciale. Le voci italiane madrelingua e la monetizzazione richiedono un piano a pagamento (Starter).

### Regole di ritmo e audio (22/12/2026)
- Apertura: primo piano e azione già in corso dal fotogramma 1, un taglio circa ogni secondo (modelli: `batteria_hook.py`, `vicino_hook.py`; montaggio con `mont.py`, che parte dal video già pubblicato in `video/` prima della sostituzione, vedi storia git).
- NON accelerare il video finito: l'utente ha detto che la voce diventa troppo veloce. Anche la voce originale (speed 1.12-1.15, 18-20 lettere/s) è troppo veloce per lui: obiettivo 14-15 lettere/s, pausa di circa 0,3 s prima della battuta, esclamazioni con intonazione vera. Per i nuovi episodi genera la voce già più lenta (speed circa 0.9) e scrivi copioni più corti; `ritmo.py` corregge una voce già fatta.
- Voce sempre davanti: il montaggio livella le parole e abbassa musica ed effetti parola per parola (build_audio nei due compose).
- 23/12/2026: per Batteria e Vicino l'utente ha scelto e confermato le versioni v3 (68 s e 73 s, voce al ritmo originale) al posto delle v4 rallentate. Pubblicare quelle in `video/`, non sostituirle.
