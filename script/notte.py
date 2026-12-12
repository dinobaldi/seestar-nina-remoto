# Programma di una notte su un solo oggetto: centra con plate solving + autofocus (ogni ora),
# pose LIGHT fino all'ora di fine, poi 30 dark alla temperatura della notte, stop del Livestack e parcheggio.
# Esempio reale (12/12/2026): IC 434, Testa di Cavallo, filtro LP del Seestar, pose da 10 s.
import time, json, urllib.request, datetime, os
A = "http://localhost:1888/v2/api"
LOG = r"C:\Users\HP\claude\notte_IC434.log"; STOP = r"C:\Users\HP\claude\STOP"
RA, DEC = 85.36, -2.16          # tra Testa di Cavallo e Fiamma (J2000, gradi)
FINE = (3, 30); EXP = 10
def log(m):
    with open(LOG, "a", encoding="utf-8") as f: f.write(datetime.datetime.now().strftime("%H:%M:%S ") + m + "\n")
def get(p, t=120):
    with urllib.request.urlopen(A + p, timeout=t) as r: return json.loads(r.read())
def safe(p, t=120):
    try: return get(p, t)
    except Exception as e: log(f"errore {p}: {e}"); return {}
def centra_e_fuoco():
    r = safe(f"/equipment/mount/slew?ra={RA}&dec={DEC}&waitForResult=true&center=true", 900)
    log(f"centratura: {r.get('Response')}")
    safe("/equipment/filterwheel/change-filter?filterId=2")
    r = safe("/equipment/focuser/auto-focus"); log(f"autofocus: {r.get('Response')}")
    time.sleep(240)
    log(f"fuoco: {safe('/equipment/focuser/info').get('Response', {}).get('Position')}")
now = datetime.datetime.now(); end = now.replace(hour=FINE[0], minute=FINE[1], second=0)
if end <= now: end += datetime.timedelta(days=1)
log(f"inizio IC434 fino alle {end:%H:%M}")
json.dump({"oggetto": "IC434", "filtro": "LP (dual band)", "esposizione": EXP, "inizio": datetime.datetime.now().astimezone().isoformat(timespec="seconds")}, open(r"C:\Users\HP\claude\corrente.json", "w"))
if os.path.exists(STOP): os.remove(STOP)
centra_e_fuoco(); ultimo = time.time(); n = 0; err = 0
while datetime.datetime.now() < end and not os.path.exists(STOP):
    if time.time() - ultimo > 3600:
        centra_e_fuoco(); ultimo = time.time()
    try:
        get(f"/equipment/camera/capture?duration={EXP}&gain=80&save=true&imageType=LIGHT&targetName=IC434&waitForResult=true&omitImage=true", EXP + 120)
        n += 1; err = 0
        if n % 30 == 0:
            s = safe("/equipment/camera/capture/statistics").get("Response", {})
            log(f"{n} pose - stelle {s.get('Stars')} HFR {s.get('HFR', 0):.2f} mediana {s.get('Median')}")
    except Exception as e:
        err += 1; log(f"errore posa {err}: {e}"); time.sleep(15)
        if err >= 30: log("troppi errori"); break
log(f"fine luci: {n} pose")
# dark alla temperatura della notte
safe("/equipment/filterwheel/change-filter?filterId=0"); time.sleep(5)
for i in range(30):
    safe(f"/equipment/camera/capture?duration={EXP}&gain=80&save=true&imageType=DARK&targetName=DARK&waitForResult=true&omitImage=true", EXP + 120)
log(f"dark fatti, temperatura {safe('/equipment/camera/info').get('Response', {}).get('Temperature')}")
safe("/livestack/stop")
r = safe("/equipment/mount/park?waitForResult=true", 300); log(f"parcheggio: {r.get('Response')}")
