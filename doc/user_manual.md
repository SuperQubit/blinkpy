# Blinkpy Scripts User Manual

Questo documento spiega come configurare l'ambiente, ottenere le credenziali e utilizzare gli script per scaricare i video dalle telecamere Blink.

## 1. Configurazione Iniziale

### Prerequisiti
Assicurarsi di aver creato l'ambiente virtuale e installato le dipendenze:

```bash
# Entra nella directory del progetto
cd blinkpy

# Crea e attiva l'ambiente virtuale (se non fatto)
python3 -m venv venv
source venv/bin/activate  # Su Linux/Mac
# venv\Scripts\activate  # Su Windows

# Installa le dipendenze
pip install -r requirements.txt
```

---

## 2. Ottenere le Credenziali (`login.py`)

Prima di poter scaricare qualsiasi cosa, è necessario autenticarsi. Questo script esegue il login e salva le credenziali in locale.

### Utilizzo
Esegui lo script:
```bash
python login.py
```

### Procedura
1. Inserisci **email** e **password** quando richiesto (se non presenti nello script).
2. Se richiesto, inserisci il **codice di verifica (2FA)** inviato via email/SMS.
3. Se l'accesso ha successo, vedrai:
   - "Login successful"
   - La lista delle telecamere attive.
   - Un messaggio che conferma il salvataggio delle credenziali in `blink_creds.json`.

> **Nota:** Il file `blink_creds.json` permette di eseguire gli altri script senza dover fare il login ogni volta.

---

## 3. Mappare le Telecamere (`get_camera_names.py`)

Dato che le telecamere possono essere rinominate o rimosse, questo script analizza la cronologia dei video (ultimi 60 giorni) per trovare *tutti* i nomi delle telecamere, sia attive che storiche.

### Utilizzo
```bash
python get_camera_names.py
```

#### Output
Lo script genera un file `found_cameras.py` contenente quattro liste:
1. `current_cameras`: Telecamere attualmente attive nell'account.
2. `historical_cameras`: Telecamere trovate nei metadati video storici (incluse quelle vecchie o rinominate).
3. `historical_only_cameras`: Telecamere trovate *solo* nella cronologia e non più attive (utili per audit).
4. `total_cameras`: Una lista unificata (senza duplicati) di tutte le telecamere.

Queste liste possono essere importate in altri script:
```python
import found_cameras as fc
# Uso: fc.total_cameras, fc.current_cameras
```

---

## 4. Scaricare i Video (`save.py`)

Questo script scarica i video salvati nel cloud.

### Configurazione
Modifica `save.py` per usare la lista di telecamere desiderata. È consigliato usare le liste generate automaticamente:

```python
import found_cameras as fc

# ... nel codice ...
await download_videos(blink, camera=fc.current_cameras)
# oppure
await download_videos(blink, camera=fc.total_cameras)
```

Puoi personalizzare la data di inizio download modificando il parametro `since`:
```python
since="2025/12/01 00:00:00"
```

### Utilizzo
```bash
python save.py
```

Video scaricati in: `./video/` (o percorso specificato nello script).
