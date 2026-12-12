# Pubblica su un repo GitHub (Pages) lo stack del plugin Livestack di N.I.N.A. e i dati della sessione.
# Da lanciare ogni 5 minuti con un'attività pianificata di Windows (vedi crea_attivita_live.ps1).
# CONFIGURAZIONE: cartella di lavoro C, repo REPO, chiave KEY (deploy key con scrittura solo su quel repo), Git portatile GIT.
import json, urllib.request, datetime, os, subprocess, glob, shutil
REPO = "git@github.com:TUO-UTENTE/TUO-REPO-LIVESTACK.git"
A = "http://localhost:1888/v2/api"; C = r"C:\Users\HP\claude"; W = C + r"\livepub"
GIT = C + r"\git\cmd\git.exe"; KEY = r"C:\Users\HP\.ssh\livestack_deploy"
LOG = C + r"\pubblica_live.log"
def log(m):
    with open(LOG, "a", encoding="utf-8") as f: f.write(datetime.datetime.now().strftime("%d/%m %H:%M:%S ") + m + "\n")
def get(p, t=60):
    try:
        with urllib.request.urlopen(A + p, timeout=t) as r: return json.loads(r.read()).get("Response")
    except Exception: return None
def git(*a):
    env = dict(os.environ, GIT_SSH_COMMAND=f'ssh -i "{KEY}" -o BatchMode=yes -o StrictHostKeyChecking=accept-new')
    return subprocess.run([GIT, *a], cwd=W, env=env, capture_output=True, text=True, timeout=300)
os.makedirs(W, exist_ok=True)
if not os.path.exists(W + r"\.git"):
    git("init", "-q", "-b", "main"); git("remote", "add", "origin", REPO)
    git("config", "user.name", "nina-livestack"); git("config", "user.email", "nina-livestack@users.noreply.github.com")
for f in ("oggetti.json", "telescopio.json", "index.html"):
    shutil.copy(C + "\\live\\" + f, W + "\\" + f)
open(W + r"\.nojekyll", "w").close()
ora = datetime.datetime.now().astimezone()
stato = {"aggiornato": ora.isoformat(timespec="seconds"), "attivo": False}
corr = json.load(open(C + r"\corrente.json", encoding="utf-8")) if os.path.exists(C + r"\corrente.json") else {}
if get("/livestack/status") == "Running" and corr.get("oggetto"):
    ogg = corr["oggetto"]; info = get(f"/livestack/image/{ogg}/RGB/info") or {}
    try:
        with urllib.request.urlopen(A + f"/livestack/image/{ogg}/RGB?stream=true&scale=0.75&quality=85", timeout=90) as r:
            img = r.read()
        if img[:2] == b"\xff\xd8":
            open(W + r"\stack.jpg", "wb").write(img); stato["attivo"] = True
    except Exception as e: log(f"immagine non disponibile: {e}")
    m = get("/equipment/mount/info") or {}; c = get("/equipment/camera/info") or {}
    n = get("/image-history?count=true") or 0
    h = (get(f"/image-history?index={n-1}") or [{}])[0] if n else {}
    s = {"HFR": h.get("HFR"), "Stars": h.get("Stars"), "Median": h.get("Median")}; fo = get("/equipment/focuser/info") or {}
    if h.get("Temperature") is not None: c["Temperature"] = h["Temperature"]
    co = m.get("Coordinates", {})
    inizio = datetime.datetime.fromisoformat(corr["inizio"])
    luci = [p for p in glob.glob(os.path.expanduser(r"~\Documents\N.I.N.A") + r"\**\LIGHT\*.fits", recursive=True)
            if datetime.datetime.fromtimestamp(os.path.getmtime(p)).astimezone() >= inizio]
    stato.update({"oggetto": ogg, "filtro": corr.get("filtro"), "esposizione": corr.get("esposizione"),
        "gain": c.get("Gain"), "inizio": corr["inizio"], "pose": info.get("GreenStackCount") or 0, "scattate": len(luci),
        "temp_sensore": c.get("Temperature"), "hfr": s.get("HFR"), "stelle": s.get("Stars"), "fondo": s.get("Median"),
        "alt": m.get("Altitude"), "az": m.get("Azimuth"), "ra": co.get("RAString"), "dec": co.get("DecString"),
        "fuoco": fo.get("Position")})
if stato["attivo"]:
    # archivio "osservazioni": l'ultimo stack di ogni oggetto resta pubblicato anche a telescopio spento
    O = W + "\\osservazioni\\" + stato["oggetto"]; os.makedirs(O, exist_ok=True)
    shutil.copy(W + r"\stack.jpg", O + r"\stack.jpg")
    notte = (datetime.datetime.fromisoformat(stato["inizio"]) - datetime.timedelta(hours=12)).strftime("%Y-%m-%d")
    oss = dict(stato, notte=notte, telescopio=json.load(open(C + r"\live\telescopio.json", encoding="utf-8")))
    json.dump(oss, open(O + r"\dati.json", "w", encoding="utf-8"), ensure_ascii=False)
    ind = {}
    for d in glob.glob(W + r"\osservazioni\*\dati.json"):
        x = json.load(open(d, encoding="utf-8"))
        ind[x["oggetto"]] = {k: x.get(k) for k in ("notte", "pose", "esposizione", "aggiornato")}
    json.dump(ind, open(W + r"\osservazioni\indice.json", "w", encoding="utf-8"), ensure_ascii=False)
prima = json.load(open(W + r"\stato.json")) if os.path.exists(W + r"\stato.json") else {}
if not stato["attivo"] and not prima.get("attivo"):
    raise SystemExit   # fermo e già pubblicato come fermo: niente da fare
json.dump(stato, open(W + r"\stato.json", "w", encoding="utf-8"), ensure_ascii=False)
if not stato["attivo"] and os.path.exists(W + r"\stack.jpg"): os.remove(W + r"\stack.jpg")
git("checkout", "-q", "--orphan", "nuovo"); git("add", "-A")
git("commit", "-qm", f"live {ora:%Y-%m-%d %H:%M}")
git("branch", "-q", "-D", "main"); git("branch", "-q", "-m", "main")
r = git("push", "-qf", "origin", "main")
log(("pubblicato " + ("ATTIVO " + str(stato.get("pose")) + " pose" if stato["attivo"] else "fermo")) if r.returncode == 0 else "push fallito: " + r.stderr[-300:])
git("reflog", "expire", "--expire=now", "--all"); git("gc", "-q", "--prune=now")
