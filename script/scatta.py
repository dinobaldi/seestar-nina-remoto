# Ciclo di pose via Advanced API di NINA. Uso: python scatta.py OGGETTO FILTRO_ID ESPOSIZIONE FINE_HHMM
import sys, time, json, urllib.request, datetime, os
A = "http://localhost:1888/v2/api"
arg = sys.argv[1:] if len(sys.argv) >= 5 else open(r"C:\Users\HP\claude\scatta_args.txt").read().split()
obj, filt, exp, fine = arg[0], int(arg[1]), float(arg[2]), arg[3]
LOG = r"C:\Users\HP\claude\scatta_%s.log" % obj.replace(" ", "")
STOP = r"C:\Users\HP\claude\STOP"
def log(m):
    with open(LOG, "a", encoding="utf-8") as f: f.write(datetime.datetime.now().strftime("%H:%M:%S ") + m + "\n")
def get(p, t=120):
    with urllib.request.urlopen(A + p, timeout=t) as r: return json.loads(r.read())
hh, mm = map(int, fine.split(":"))
now = datetime.datetime.now(); end = now.replace(hour=hh, minute=mm, second=0)
if end <= now: end += datetime.timedelta(days=1)
log(f"inizio {obj} filtro {filt} {exp}s fino alle {end:%H:%M}")
get(f"/equipment/filterwheel/change-filter?filterId={filt}")
json.dump({"oggetto": obj, "filtro": {1: "IR-cut", 2: "LP (dual band)"}.get(filt, str(filt)), "esposizione": exp, "inizio": datetime.datetime.now().astimezone().isoformat(timespec="seconds")}, open(r"C:\Users\HP\claude\corrente.json", "w"))
n = 0; errori = 0
while datetime.datetime.now() < end and not os.path.exists(STOP):
    try:
        r = get(f"/equipment/camera/capture?duration={exp}&gain=80&save=true&imageType=LIGHT&targetName={obj}&waitForResult=true&omitImage=true", t=exp + 120)
        n += 1; errori = 0
        if n % 10 == 0:
            s = get("/equipment/camera/capture/statistics")["Response"]
            log(f"{n} pose - stelle {s.get('Stars')} HFR {s.get('HFR', 0):.2f} mediana {s.get('Median')}")
    except Exception as e:
        errori += 1; log(f"errore {errori}: {e}"); time.sleep(10)
        if errori >= 20: log("troppi errori, fine"); break
log(f"fine: {n} pose")
