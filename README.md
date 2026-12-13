# Seestar S50 in controllo remoto con N.I.N.A. – e lo stack in diretta sul web

*[English summary below](#english-summary)*

Come comandare uno **ZWO Seestar S50** da **N.I.N.A.** su un vecchio portatile Windows, lasciarlo lavorare
tutta la notte da solo su un unico oggetto e pubblicare **lo stack in tempo reale** su una pagina web
(GitHub Pages), che compare solo quando il telescopio sta davvero accumulando fotoni.

È la procedura messa a punto e provata il 12/12/2026 per il progetto
[Nottola](https://dinobaldi.github.io/nottola/). Il risultato si vede su
[Nottola all-sky](https://dinobaldi.github.io/nottola-allsky/): quando il telescopio è al lavoro, in cima
alla pagina compare la sezione *Telescopio al lavoro, in diretta*.

**La guida completa, con le trappole e il confronto con l'app su IC 434 e M 31, in 5 lingue:
[Controllare il Seestar S50 con N.I.N.A.](https://dinobaldi.github.io/nottola/seestar-nina/)**

![La sezione in diretta sulla pagina all-sky](immagini/sezione_live.jpg)

## Perché

L'app del Seestar è comoda, ma per fare astrofotografia sul serio servono **tante pose sullo stesso oggetto**:
sotto un cielo cittadino (Bortle 7) un'ora non basta quasi mai. Con N.I.N.A. il Seestar diventa un telescopio
"normale": puntamento con plate solving, autofocus ogni ora, pose RAW salvate in FITS, dark e flat veri,
programma notturno che va avanti da solo, e tutto è comandabile da un altro computer.

## Come è fatto

```
 Seestar S50  ── Wi-Fi di casa (modalità stazione) ──  portatile Windows con N.I.N.A. 3.2
 (server ASCOM Alpaca                                   ├─ plugin Advanced API  → REST su :1888
  integrato, porta 32323)                               ├─ plugin Livestack     → stack in diretta
                                                        ├─ ASTAP + catalogo D05 → plate solving
                                                        └─ script Python (attività pianificate)
                                                             ├─ notte.py         → programma della notte
                                                             └─ pubblica_live.py → ogni 5 min su GitHub Pages
 altro computer (anche un Mac) ── SSH + REST ──┘                         │
                                                         pagina web: compare solo se lo stato è "attivo"
```

## 1. Il Seestar

1. **Modalità stazione**: nell'app, *Impostazioni → Modalità stazione* → la rete Wi-Fi di casa.
   Seestar e PC devono stare sulla stessa rete (con l'hotspot del Seestar il PC perde internet).
2. **Seestar Alpaca**: *Funzioni avanzate → Funzioni di assistenza → Seestar Alpaca*. È **spento di default**
   e può spegnersi a ogni riavvio. Il server parte dopo 1–2 minuti.
   Verifica: `http://<ip-seestar>:32323/management/v1/configureddevices` deve elencare telescopio, camera,
   focheggiatore, ruota filtri (Dark / IR / LP) e switch.
3. **Modalità di montatura**: altazimutale sul treppiede in bolla, oppure equatoriale su un cuneo.
   Il Seestar dichiara ad Alpaca la modalità impostata nell'app: se è "equatoriale" ma sta in piano,
   i puntamenti sbagliano di circa la latitudine (da noi 45°).
4. Allineamento iniziale dall'app, braccio aperto, poi **uscire dall'app**: app e N.I.N.A. non devono
   comandarlo insieme (quando N.I.N.A. collega la camera interrompe live view e stacking dell'app).

## 2. N.I.N.A. sul PC

- **N.I.N.A. 3.2** (<https://nighttime-imaging.eu/>). Non serve la piattaforma ASCOM: i dispositivi Alpaca
  compaiono da soli in *Equipaggiamento* come "Seestar S50_xxxx … @ ip #0".
- **Plugin** (scheda *Plugins → Available*): **Advanced API** (comandi REST, porta 1888) e **Livestack**.
- **ASTAP** con il catalogo **D05** (adatto al campo di 0,7° × 1,3° del Seestar) come solutore principale e cieco.

Impostazioni del profilo che contano davvero:

| Impostazione | Valore | Perché |
|---|---|---|
| Camera → Bit depth | **16** | il Seestar manda immagini già scalate a 16 bit; con 12 il Flat Wizard non trova mai l'esposizione |
| Camera → pixel / Bayer | 2,9 µm, RGGB | |
| Camera → gain | 80 | quello che usa il Seestar |
| Telescopio → focale | 250 mm | |
| Telescopio → sincronizzazione posizione | nessuna | N.I.N.A. può scrivere 0/0 nel Seestar |
| Telescopio → sincronizzazione ora | spenta | l'ora arriva al Seestar senza fuso |
| Messa a fuoco → autofocus | passo 50, 4 passi per lato, posa 4 s | a 18 °C: da HFR 4,1 a 1,5 px |
| Plate solving → soglia di centratura | 1–2′ | con 1′ N.I.N.A. a volte dice "fallito" anche se è centrato |

## 3. Comandarlo da un altro computer

- **OpenSSH Server** di Windows con chiave pubblica (nessuna password).
- Gli script girano come **attività pianificate** di Windows nella sessione dell'utente, così continuano anche
  se il computer da cui si comanda si spegne. La shell SSH di Windows è `cmd`: meglio scrivere i comandi in file
  `.ps1`. Nelle attività serve il **percorso completo** di `py.exe`, e gli argomenti con spazi o apici non passano
  (per questo `scatta.py` legge gli argomenti da `scatta_args.txt`).
- `act.ps1` / `shot.ps1`: clic, tasti e screenshot della sessione grafica, per le poche cose che l'API non fa.
- Con l'Advanced API quasi tutto è una chiamata HTTP, per esempio:

```
GET /v2/api/equipment/mount/connect?to=<id>
GET /v2/api/equipment/mount/slew?ra=85.36&dec=-2.16&center=true&waitForResult=true
GET /v2/api/equipment/focuser/auto-focus
GET /v2/api/equipment/camera/capture?duration=10&gain=80&save=true&imageType=LIGHT&targetName=IC434&waitForResult=true&omitImage=true
GET /v2/api/livestack/start
GET /v2/api/livestack/image/IC434/RGB?stream=true&scale=0.75
```

## 4. La notte

[`script/notte.py`](script/notte.py): un oggetto solo per tutta la notte.
Centra con plate solving, autofocus, pose da 10 s (in altazimutale il campo ruota: pose corte, lo stack riallinea);
ogni ora ricentra e rifà il fuoco; all'ora di fine fa **30 dark alla temperatura della notte** con il filtro Dark,
ferma il Livestack e **parcheggia** (il braccio si chiude). Un file `STOP` nella cartella ferma tutto.

Prima notte (12/12/2026): primo puntamento fuori di ~1°, dopo due correzioni a ~1′; ogni posa da 10 s
richiede ~18 s tra esposizione e scaricamento via Wi-Fi.

![N.I.N.A. con il Livestack di M 31](immagini/nina_imaging.png)

## 5. Lo stack in diretta sul web

[`script/pubblica_live.py`](script/pubblica_live.py), ogni 5 minuti:

1. se il Livestack è attivo legge lo stack, i dati dell'ultima posa (HFR, stelle, fondo cielo, temperatura del
   sensore), la posizione del telescopio e il file `corrente.json` (oggetto, filtro, esposizione, ora di inizio);
2. scrive `stato.json` + `stack.jpg`, e tiene in `osservazioni/<oggetto>/` l'ultimo stack di ogni oggetto
   (che resta pubblicato anche a telescopio spento);
3. pubblica su un repo GitHub con **una deploy key che può scrivere solo lì** (Git portatile *MinGit*),
   sostituendo ogni volta il commit: niente storico, repo sempre leggero.

La pagina ([`web/live.html`](web/live.html) è un esempio autonomo) legge `stato.json` ogni minuto e mostra la
sezione **solo se lo stato è "attivo" e più recente di 20 minuti**: se il PC si spegne o il telescopio si ferma,
la sezione sparisce da sola. Testi in 5 lingue (italiano, inglese, spagnolo, francese, tedesco), descrizione
dell'oggetto, da quanto tempo si accumulano fotoni e i dati tecnici: telescopio, ottica, sensore, scala e campo,
filtro, pose, gain, temperatura, puntamento, FWHM stimata, stelle, fondo cielo, software.
I dati dello strumento stanno in [`script/telescopio.json`](script/telescopio.json): se cambia telescopio, si cambia lì.

## 6. Flat, flat dark, bias e dark

- **Flat**: telescopio allo zenit sotto un neon, **3 fogli di carta** appoggiati sull'apertura come diffusore,
  Flat Wizard al 50% dell'istogramma. Con un foglio solo l'esposizione scende sotto 0,2 s e il neon (100 Hz)
  rischia di lasciare bande. Risultato: IR 0,87 s, LP 4,12 s; bande residue 0,1%; il Seestar ha pochissima vignettatura.
- **Flat dark e bias**: con il **filtro Dark** del Seestar, che chiude la luce davvero (fondo ~470–480 ADU anche
  sotto il neon). Cambiare filtro da N.I.N.A. e a serie finita: durante una serie N.I.N.A. rimette il suo filtro.
- **Dark**: il sensore **non è raffreddato**, quindi vanno fatti di notte, fuori, alla temperatura delle pose
  (`notte.py` li fa alla fine). Mai al sole.

## Intoppi trovati (e risolti)

- La ricerca Alpaca a volte non trova il telescopio al primo colpo: ripetere *rescan*.
- Bit depth a 12 → Flat Wizard impazzito ("too bright" anche a metà scala).
- Il filtro cambiato direttamente via Alpaca viene rimesso da N.I.N.A. prima della posa successiva.
- Modalità equatoriale dichiarata con il Seestar in piano → errore di ~45° nei puntamenti.
- La statistica `camera/capture/statistics` dell'API non corrisponde all'immagine salvata: per i dati
  dell'ultima posa usare `image-history`.
- Dopo l'autofocus e la centratura N.I.N.A. torna al filtro del profilo: la prima notte due ore di IC 434 con il
  filtro IR invece dell'LP. `notte.py` ora rimette l'LP dopo ogni autofocus e rilegge il filtro montato.
- I FITS di N.I.N.A. dicono `RGGB` con `XBAYROFF = 1` e righe dall'alto: di fatto è GRBG. Il Livestack ignora lo
  spostamento (nebulose verdi); per Siril conviene riscrivere l'intestazione.
- Il Livestack tiene lo stack in memoria per nome dell'oggetto: per ripartire da zero serve un nome nuovo.
- In altazimutale le pose da 20 s allungano le stelle (HFR 2,7 invece di 1,6): meglio 10 s.
- La batteria non si legge via Alpaca: alle 4:23 il Seestar si è spento senza dark né parcheggio. Conviene fare i dark
  presto; se la camera si scollega lo script si ferma invece di contare pose a vuoto.
- Soglia di centratura 1′ troppo stretta ("slew failed" con l'oggetto centrato): meglio 1–2′.

## File

| Cartella | Contenuto |
|---|---|
| `script/` | `notte.py`, `scatta.py`, `pubblica_live.py`, `telescopio.json`, script PowerShell per le attività pianificate, `act.ps1` / `shot.ps1` |
| `web/` | `live.html` (sezione in diretta, esempio autonomo), `oggetti-esempio.json` (testi degli oggetti in 5 lingue) |
| `immagini/` | schermate e prime immagini |

Licenza MIT. Software usato: [N.I.N.A.](https://nighttime-imaging.eu/) con i plugin Advanced API
(Christian Palm) e Livestack (Stefan Berg), [ASTAP](https://www.hnsky.org/astap.htm).

---

## English summary

How to drive a **ZWO Seestar S50** from **N.I.N.A. 3.2** on an old Windows laptop through the Seestar's built-in
**ASCOM Alpaca** server (station mode, *Seestar Alpaca* enabled in the app), run a whole night on one target
(plate-solved centering with ASTAP D05, hourly autofocus, 10 s subs, darks at night temperature, park), control it
remotely over SSH and the **Advanced API** plugin, and publish the **Livestack** result to GitHub Pages every
5 minutes with a repo-scoped deploy key. The web section (5 languages) only appears while the telescope is actually
collecting photons. Key profile settings: bit depth **16**, gain 80, 2.9 µm, 250 mm, no location/time sync.
Flats: 3 sheets of paper under a fluorescent tube (0.87 s IR, 4.12 s LP); flat darks and bias with the Seestar's
Dark filter. See the Italian sections above for details and the pitfalls list.

**Full guide, pitfalls and a comparison with the app on IC 434 and M 31, in 5 languages:
[Controlling the Seestar S50 with N.I.N.A.](https://dinobaldi.github.io/nottola/seestar-nina/#en)**
