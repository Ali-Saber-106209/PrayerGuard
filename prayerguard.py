"""
PrayerGuard - offline prayer times with prayer-time PC breaks (Windows)

Run:   python prayerguard.py
Other: --times (print today's times)  --test (try a break, no shutdown)
       --install / --uninstall (start with Windows)  --minimized (start in taskbar)
Settings are saved in %APPDATA%\\PrayerGuard\\config.json, errors in log.txt
"""
import copy
import ctypes
import datetime as dt
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

try:
    import tkinter as tk
    from tkinter import ttk, messagebox
except Exception:
    try:
        ctypes.windll.user32.MessageBoxW(
            0, "Tkinter is missing. Reinstall Python from python.org (keep 'tcl/tk and IDLE' ticked).",
            "PrayerGuard", 0x10)
    except Exception:
        print("Tkinter is missing.")
    raise SystemExit(1)

APP_NAME = "PrayerGuard"
TASK_NAME = "PrayerGuard"
DATA_DIR = Path(os.environ.get("APPDATA", Path.home())) / "PrayerGuard"
STATE_FILE = DATA_DIR / "state.json"
CONFIG_FILE = DATA_DIR / "config.json"
LOG_FILE = DATA_DIR / "log.txt"

ICON_B64 = (
    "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"
)

FIVE = ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"]
ROWS = ["Fajr", "Sunrise", "Dhuhr", "Asr", "Maghrib", "Isha"]

# method: (fajr angle, isha angle, isha minutes after maghrib or None)
METHODS = {
    "Egyptian General Authority": (19.5, 17.5, None),
    "Muslim World League": (18.0, 17.0, None),
    "Umm al-Qura (Makkah)": (18.5, None, 90),
    "Karachi (Univ. of Islamic Sciences)": (18.0, 18.0, None),
    "ISNA (North America)": (15.0, 15.0, None),
}
ASR_CHOICES = ["Standard", "Hanafi"]

CITIES = {
    "Cairo": (30.0444, 31.2357), "Giza": (30.0131, 31.2089), "Alexandria": (31.2001, 29.9187),
    "Mansoura": (31.0409, 31.3785), "Tanta": (30.7865, 31.0004), "Luxor": (25.6872, 32.6396),
    "Aswan": (24.0889, 32.8998), "Makkah": (21.3891, 39.8579), "Madinah": (24.5247, 39.5692),
    "Riyadh": (24.7136, 46.6753), "Jeddah": (21.4858, 39.1925), "Dubai": (25.2048, 55.2708),
    "Amman": (31.9454, 35.9284), "Istanbul": (41.0082, 28.9784), "London": (51.5072, -0.1276),
    "New York": (40.7128, -74.0060),
}

DEFAULTS = {
    "city": "Cairo", "lat": 30.0444, "lng": 31.2357,
    "method": "Egyptian General Authority", "asr": ASR_CHOICES[0],
    "prayers": {p: True for p in FIVE},
    "warning_min": 5, "lockout_min": 15, "use24h": False,
}

GREEN, GREEN2, GOLD = "#0f3d2e", "#1a5e46", "#f0c45c"
BODY, CARD, HILITE = "#eef3f0", "#ffffff", "#fff2cc"
FONT = "Segoe UI"


# ------------------------------ storage ------------------------------
def log(msg):
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"{dt.datetime.now():%Y-%m-%d %H:%M:%S}  {msg}\n")
    except Exception:
        pass


def read_json(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def write_json(path, data):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def load_config():
    cfg = copy.deepcopy(DEFAULTS)
    user = read_json(CONFIG_FILE, {})
    for k, v in user.items():
        if k == "prayers" and isinstance(v, dict):
            cfg["prayers"].update(v)
        else:
            cfg[k] = v
    return cfg


def save_config(cfg):
    write_json(CONFIG_FILE, cfg)


def update_state(**kw):
    s = read_json(STATE_FILE, {})
    s.update(kw)
    write_json(STATE_FILE, s)


# --------------------------- prayer maths ----------------------------
sin = lambda d: math.sin(math.radians(d))
cos = lambda d: math.cos(math.radians(d))
tan = lambda d: math.tan(math.radians(d))
acos = lambda x: math.degrees(math.acos(max(-1.0, min(1.0, x))))
atan = lambda x: math.degrees(math.atan(x))
atan2 = lambda y, x: math.degrees(math.atan2(y, x))
asin = lambda x: math.degrees(math.asin(x))


def prayer_times(day, cfg):
    """{name: datetime} in the PC's local time. Fully offline."""
    lat, lng = float(cfg["lat"]), float(cfg["lng"])
    fajr_a, isha_a, isha_min = METHODS.get(cfg["method"], METHODS["Egyptian General Authority"])
    asr_factor = 2 if cfg["asr"] == "Hanafi" else 1

    noon_local = dt.datetime.combine(day, dt.time(12)).astimezone()
    tz = noon_local.utcoffset().total_seconds() / 3600

    jd = day.toordinal() + 1721424.5 - lng / 360
    d = jd - 2451545.0
    g = (357.529 + 0.98560028 * d) % 360
    q = (280.459 + 0.98564736 * d) % 360
    L = (q + 1.915 * sin(g) + 0.020 * sin(2 * g)) % 360
    e = 23.439 - 0.00000036 * d
    ra = (atan2(cos(e) * sin(L), cos(L)) % 360) / 15
    eqt = q / 15 - ra
    if eqt > 12: eqt -= 24
    if eqt < -12: eqt += 24
    decl = asin(sin(e) * sin(L))
    dhuhr = 12 + tz - lng / 15 - eqt

    def ha(alt):
        return acos((-sin(alt) - sin(decl) * sin(lat)) / (cos(decl) * cos(lat))) / 15

    asr_alt = atan(1 / (asr_factor + tan(abs(lat - decl))))
    maghrib = dhuhr + ha(0.833) + 1 / 60
    hours = {
        "Fajr": dhuhr - ha(fajr_a),
        "Sunrise": dhuhr - ha(0.833),
        "Dhuhr": dhuhr + 1 / 60,
        "Asr": dhuhr + ha(-asr_alt),
        "Maghrib": maghrib,
        "Isha": maghrib + isha_min / 60 if isha_min else dhuhr + ha(isha_a),
    }
    midnight = dt.datetime.combine(day, dt.time(0))
    return {k: (midnight + dt.timedelta(hours=v)).replace(second=0, microsecond=0)
            for k, v in hours.items()}


def fmt_time(t, use24):
    return t.strftime("%H:%M") if use24 else t.strftime("%I:%M %p").lstrip("0")


def hms(sec):
    sec = max(0, int(sec))
    return f"{sec // 3600:02d}:{sec % 3600 // 60:02d}:{sec % 60:02d}"


# ------------------------- windows helpers ---------------------------
def run_hidden(args):
    return subprocess.run(args, capture_output=True, text=True,
                          creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def minimize_all():
    try:
        u = ctypes.windll.user32
        VK_LWIN, VK_M, UP = 0x5B, 0x4D, 0x0002
        u.keybd_event(VK_LWIN, 0, 0, 0)
        u.keybd_event(VK_M, 0, 0, 0)
        u.keybd_event(VK_M, 0, UP, 0)
        u.keybd_event(VK_LWIN, 0, UP, 0)
    except Exception as ex:
        log(f"minimize failed: {ex!r}")


def beep():
    try:
        import winsound
        for _ in range(3):
            winsound.Beep(880, 300)
            time.sleep(0.1)
    except Exception:
        pass


def shutdown_pc(dry=False):
    if dry:
        log("[test] would shut down now")
        return
    subprocess.run(["shutdown", "/s", "/f", "/t", "0"], check=False,
                   creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def set_app_id():
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("PrayerGuard.App")
    except Exception:
        pass


def already_running():
    """Single-instance guard (Windows mutex)."""
    try:
        k = ctypes.windll.kernel32
        k.CreateMutexW(None, False, "PrayerGuardSingleInstance")
        return k.GetLastError() == 183
    except Exception:
        return False


def script_cmd(*extra):
    if getattr(sys, "frozen", False):
        return [sys.executable, *extra]
    return [sys.executable, str(Path(__file__).resolve()), *extra]


def task_command():
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}" --minimized'
    pyw = Path(sys.executable).with_name("pythonw.exe")
    exe = pyw if pyw.exists() else Path(sys.executable)
    return f'"{exe}" "{Path(__file__).resolve()}" --minimized'


def autostart_enabled():
    try:
        return run_hidden(["schtasks", "/query", "/tn", TASK_NAME]).returncode == 0
    except Exception:
        return False


def set_autostart(on):
    try:
        if on:
            r = run_hidden(["schtasks", "/create", "/tn", TASK_NAME, "/sc", "onlogon", "/f",
                            "/tr", task_command()])
        else:
            r = run_hidden(["schtasks", "/delete", "/tn", TASK_NAME, "/f"])
        return r.returncode == 0
    except Exception as ex:
        log(f"autostart failed: {ex!r}")
        return False


# ------------------------- countdown popup ---------------------------
def center(win, w, h):
    x = (win.winfo_screenwidth() - w) // 2
    y = (win.winfo_screenheight() - h) // 2
    win.geometry(f"{w}x{h}+{x}+{y}")


def show_countdown(title, body_fn, seconds, delay_ms=0):
    """Blocking, always-on-top countdown window (runs in its own process)."""
    root = tk.Tk()
    root.withdraw()
    root.title(APP_NAME)
    root.configure(bg=GREEN)
    root.attributes("-topmost", True)
    root.protocol("WM_DELETE_WINDOW", lambda: None)
    center(root, 580, 320)
    try:
        img = tk.PhotoImage(data=ICON_B64)
        root.iconphoto(True, img)
        small = img.subsample(2, 2)
        lbl = tk.Label(root, image=small, bg=GREEN)
        lbl.image = small
        lbl.pack(pady=(22, 0))
    except Exception as ex:
        log(f"icon failed: {ex!r}")
    tk.Label(root, text=title, font=(FONT, 26, "bold"), fg="white", bg=GREEN).pack(pady=(8, 4))
    msg = tk.Label(root, text="", font=(FONT, 14), fg="#d7f5e6", bg=GREEN)
    msg.pack(pady=8)
    end = time.time() + seconds

    def tick():
        left = int(math.ceil(end - time.time()))
        if left <= 0:
            root.destroy()
            return
        msg.config(text=body_fn(left))
        root.attributes("-topmost", True)
        root.after(250, tick)

    def reveal():
        root.deiconify()
        root.lift()
        tick()

    root.after(delay_ms, reveal)
    root.mainloop()


def run_break(name, dry=False):
    cfg = load_config()
    minimize_all()
    beep()
    warn = 10 if dry else int(cfg["warning_min"]) * 60
    show_countdown(f"It's {name} time",
                   lambda s: f"PC will shut down in {s // 60:02d}:{s % 60:02d}\nSave your work.",
                   warn, delay_ms=800)
    if not dry:
        update_state(lockout_until=time.time() + int(cfg["lockout_min"]) * 60)
    shutdown_pc(dry)


def lockout_if_needed():
    until = read_json(STATE_FILE, {}).get("lockout_until", 0)
    if time.time() < until:
        back = dt.datetime.fromtimestamp(until).strftime("%H:%M")
        show_countdown("Prayer break",
                       lambda s: f"This PC is off until {back}.\nShutting down in {s}s", 10)
        shutdown_pc()
        return True
    return False


# ------------------------------- main UI -----------------------------
class App:
    def __init__(self, root, minimized=False):
        self.root = root
        self.cfg = load_config()
        self.break_proc = None
        self.fired = set(read_json(STATE_FILE, {}).get("fired", []))
        self.times, self.times_date = {}, None
        self.rows = {}

        root.title(APP_NAME)
        root.configure(bg=BODY)
        center(root, 560, 700)
        root.minsize(520, 640)
        self.logo = None
        try:
            self.logo = tk.PhotoImage(data=ICON_B64)
            root.iconphoto(True, self.logo)
        except Exception as ex:
            log(f"icon failed: {ex!r}")

        self.style()
        self.build_header()
        self.build_footer()
        nb = ttk.Notebook(root)
        nb.pack(fill="both", expand=True, padx=14, pady=(10, 4))
        self.tab_today = tk.Frame(nb, bg=BODY)
        self.tab_set = tk.Frame(nb, bg=BODY)
        nb.add(self.tab_today, text="Today")
        nb.add(self.tab_set, text="Settings")
        self.build_today()
        self.build_settings()

        root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.refresh_times()
        self.tick()
        if minimized:
            root.iconify()

    # --- styling
    def style(self):
        st = ttk.Style()
        st.theme_use("clam")
        st.configure("TNotebook", background=BODY, borderwidth=0)
        st.configure("TNotebook.Tab", padding=(22, 9), font=(FONT, 10, "bold"),
                     background="#dbe6e0", foreground="#41554c")
        st.map("TNotebook.Tab", background=[("selected", CARD)], foreground=[("selected", GREEN)])
        st.configure("Accent.TButton", background=GREEN, foreground="white",
                     font=(FONT, 10, "bold"), padding=(16, 9), borderwidth=0)
        st.map("Accent.TButton", background=[("active", GREEN2)])
        st.configure("Plain.TButton", background="#dbe6e0", foreground=GREEN,
                     font=(FONT, 10, "bold"), padding=(14, 8), borderwidth=0)
        st.map("Plain.TButton", background=[("active", "#c9d9d0")])
        st.configure("TCombobox", padding=5)
        st.configure("TSpinbox", padding=5)

    # --- header
    def build_header(self):
        h = tk.Frame(self.root, bg=GREEN)
        h.pack(fill="x")
        if self.logo:
            small = self.logo.subsample(2, 2)
            l = tk.Label(h, image=small, bg=GREEN)
            l.image = small
            l.pack(side="left", padx=(18, 12), pady=14)
        box = tk.Frame(h, bg=GREEN)
        box.pack(side="left", pady=14)
        tk.Label(box, text="PrayerGuard", font=(FONT, 20, "bold"), fg="white", bg=GREEN).pack(anchor="w")
        self.sub = tk.Label(box, text="", font=(FONT, 10), fg="#b8dcc9", bg=GREEN)
        self.sub.pack(anchor="w")

    # --- today tab
    def build_today(self):
        t = self.tab_today
        card = tk.Frame(t, bg=GREEN2)
        card.pack(fill="x", padx=12, pady=(14, 10))
        tk.Label(card, text="NEXT PRAYER", font=(FONT, 9, "bold"), fg="#b8dcc9", bg=GREEN2).pack(pady=(14, 0))
        self.next_name = tk.Label(card, text="", font=(FONT, 24, "bold"), fg="white", bg=GREEN2)
        self.next_name.pack()
        self.next_at = tk.Label(card, text="", font=(FONT, 11), fg="#d7f5e6", bg=GREEN2)
        self.next_at.pack()
        self.countdown = tk.Label(card, text="--:--:--", font=("Consolas", 30, "bold"), fg=GOLD, bg=GREEN2)
        self.countdown.pack(pady=(2, 14))

        def col(parent, width, bg=CARD):
            f = tk.Frame(parent, bg=bg, width=width, height=36)
            f.pack_propagate(False)
            f.pack(side="left")
            return f

        table = tk.Frame(t, bg=CARD)
        table.pack(fill="x", padx=12)
        head = tk.Frame(table, bg=CARD)
        head.pack(fill="x", padx=14, pady=(10, 0))
        for text, w in (("PRAYER", "1.3i"), ("TIME", "1.2i"), ("PRAYER BREAK", None)):
            if w:
                c = col(head, w)
                tk.Label(c, text=text, font=(FONT, 8, "bold"), fg="#6b7d74", bg=CARD, anchor="w").pack(fill="both", expand=True)
            else:
                tk.Label(head, text=text, font=(FONT, 8, "bold"), fg="#6b7d74", bg=CARD, anchor="w").pack(side="left")
        self.prayer_vars = {}
        for name in ROWS:
            row = tk.Frame(table, bg=CARD)
            row.pack(fill="x", padx=8, pady=1)
            c1, c2 = col(row, "1.3i"), col(row, "1.2i")
            n = tk.Label(c1, text=name, font=(FONT, 13, "bold"), fg=GREEN, bg=CARD, anchor="w")
            n.pack(fill="both", expand=True, padx=(6, 0))
            tm = tk.Label(c2, text="", font=(FONT, 13), fg="#222", bg=CARD, anchor="w")
            tm.pack(fill="both", expand=True)
            widgets = [row, c1, c2, n, tm]
            if name in FIVE:
                var = tk.BooleanVar(value=bool(self.cfg["prayers"].get(name, True)))
                self.prayer_vars[name] = var
                cb = tk.Checkbutton(row, text="On", variable=var, bg=CARD,
                                    activebackground=CARD, font=(FONT, 10), fg="#41554c",
                                    selectcolor="white", command=self.toggle_prayer)
                cb.pack(side="left", padx=(0, 0))
                widgets.append(cb)
            else:
                lb = tk.Label(row, text="(no break)", font=(FONT, 10), fg="#9aa9a1", bg=CARD)
                lb.pack(side="left", padx=(4, 0))
                widgets.append(lb)
            self.rows[name] = (widgets, tm)
        tk.Frame(table, bg=CARD, height=8).pack()

        tk.Label(t, text="Closing this window keeps PrayerGuard running in the taskbar.",
                 font=(FONT, 9), fg="#6b7d74", bg=BODY).pack(pady=(10, 0))

    # --- settings tab
    def build_settings(self):
        s = self.tab_set
        box = tk.Frame(s, bg=CARD)
        box.pack(fill="x", padx=12, pady=14)
        box.columnconfigure(1, weight=1)

        def lab(r, text):
            tk.Label(box, text=text, font=(FONT, 10), fg="#41554c", bg=CARD, anchor="w").grid(
                row=r, column=0, sticky="w", padx=(16, 10), pady=7)

        self.v_city = tk.StringVar(value=self.cfg["city"])
        self.v_lat = tk.StringVar(value=str(self.cfg["lat"]))
        self.v_lng = tk.StringVar(value=str(self.cfg["lng"]))
        self.v_method = tk.StringVar(value=self.cfg["method"])
        self.v_asr = tk.StringVar(value=self.cfg["asr"])
        self.v_warn = tk.StringVar(value=str(self.cfg["warning_min"]))
        self.v_lock = tk.StringVar(value=str(self.cfg["lockout_min"]))
        self.v_24 = tk.BooleanVar(value=bool(self.cfg["use24h"]))
        self.v_auto = tk.BooleanVar(value=autostart_enabled())

        lab(0, "City")
        c = ttk.Combobox(box, textvariable=self.v_city, values=list(CITIES) + ["Custom"], state="readonly")
        c.grid(row=0, column=1, sticky="ew", padx=(0, 16), pady=7)
        c.bind("<<ComboboxSelected>>", self.pick_city)
        lab(1, "Latitude")
        e1 = ttk.Entry(box, textvariable=self.v_lat)
        e1.grid(row=1, column=1, sticky="ew", padx=(0, 16), pady=7)
        lab(2, "Longitude")
        e2 = ttk.Entry(box, textvariable=self.v_lng)
        e2.grid(row=2, column=1, sticky="ew", padx=(0, 16), pady=7)
        for e in (e1, e2):
            e.bind("<KeyRelease>", lambda ev: self.v_city.set("Custom"))
        lab(3, "Calculation method")
        ttk.Combobox(box, textvariable=self.v_method, values=list(METHODS), state="readonly").grid(
            row=3, column=1, sticky="ew", padx=(0, 16), pady=7)
        lab(4, "Asr method")
        ttk.Combobox(box, textvariable=self.v_asr, values=ASR_CHOICES, state="readonly").grid(
            row=4, column=1, sticky="ew", padx=(0, 16), pady=7)
        lab(5, "Warning before shutdown (min)")
        ttk.Spinbox(box, from_=1, to=30, textvariable=self.v_warn, width=8).grid(
            row=5, column=1, sticky="w", pady=7)
        lab(6, "PC off-limits after shutdown (min)")
        ttk.Spinbox(box, from_=0, to=120, textvariable=self.v_lock, width=8).grid(
            row=6, column=1, sticky="w", pady=7)

        for r, (txt, var) in enumerate([("Use 24-hour time", self.v_24),
                                        ("Start PrayerGuard when I sign in to Windows", self.v_auto)], start=7):
            tk.Checkbutton(box, text=txt, variable=var, bg=CARD, activebackground=CARD,
                           font=(FONT, 10), fg="#41554c", selectcolor="white").grid(
                row=r, column=0, columnspan=2, sticky="w", padx=12, pady=4)

        tk.Label(box, text="Asr: Standard = Shafi, Maliki, Hanbali. Prayer times use this PC's time zone, so make sure it is set correctly in Windows.",
                 font=(FONT, 9), fg="#6b7d74", bg=CARD, wraplength=470, justify="left").grid(
            row=9, column=0, columnspan=2, sticky="w", padx=16, pady=(8, 4))

        bar = tk.Frame(box, bg=CARD)
        bar.grid(row=10, column=0, columnspan=2, sticky="ew", padx=16, pady=(8, 16))
        ttk.Button(bar, text="Save settings", style="Accent.TButton", command=self.save_settings).pack(side="left")
        self.status = tk.Label(bar, text="", font=(FONT, 10), fg=GREEN2, bg=CARD)
        self.status.pack(side="left", padx=12)

    def build_footer(self):
        f = tk.Frame(self.root, bg=BODY)
        f.pack(side="bottom", fill="x", padx=14, pady=(2, 12))
        ttk.Button(f, text="Try a break now (no shutdown)", style="Plain.TButton",
                   command=lambda: self.start_break("Test", dry=True)).pack(side="left")
        ttk.Button(f, text="Quit", style="Plain.TButton", command=self.quit_app).pack(side="right")

    # --- actions
    def pick_city(self, _=None):
        c = self.v_city.get()
        if c in CITIES:
            self.v_lat.set(str(CITIES[c][0]))
            self.v_lng.set(str(CITIES[c][1]))

    def toggle_prayer(self):
        self.cfg["prayers"] = {p: v.get() for p, v in self.prayer_vars.items()}
        save_config(self.cfg)

    def save_settings(self):
        try:
            lat, lng = float(self.v_lat.get()), float(self.v_lng.get())
            warn, lock = int(self.v_warn.get()), int(self.v_lock.get())
            assert -90 <= lat <= 90 and -180 <= lng <= 180 and 1 <= warn <= 30 and 0 <= lock <= 120
        except Exception:
            self.status.config(text="Please check the numbers.", fg="#b3261e")
            return
        self.cfg.update(city=self.v_city.get(), lat=lat, lng=lng, method=self.v_method.get(),
                        asr=self.v_asr.get(), warning_min=warn, lockout_min=lock, use24h=self.v_24.get())
        save_config(self.cfg)
        msg = "Saved."
        if self.v_auto.get() != autostart_enabled():
            if not set_autostart(self.v_auto.get()):
                msg = "Saved, but could not change Windows startup."
                self.v_auto.set(autostart_enabled())
        self.status.config(text=msg, fg=GREEN2)
        self.refresh_times()

    def refresh_times(self):
        now = dt.datetime.now()
        self.times = prayer_times(now.date(), self.cfg)
        self.times_date = now.date()
        u24 = self.cfg["use24h"]
        for name in ROWS:
            self.rows[name][1].config(text=fmt_time(self.times[name], u24))
        self.sub.config(text=f"{self.cfg['city']}  |  {now:%A, %d %B %Y}")

    def next_prayer(self, now):
        for name in FIVE:
            if self.times[name] > now:
                return name, self.times[name]
        tomorrow = prayer_times(now.date() + dt.timedelta(days=1), self.cfg)
        return "Fajr", tomorrow["Fajr"]

    def start_break(self, name, dry=False):
        if self.break_proc and self.break_proc.poll() is None:
            return
        args = ["--break", name] + (["--dry"] if dry else [])
        try:
            self.break_proc = subprocess.Popen(script_cmd(*args),
                                               creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except Exception as ex:
            log(f"could not start break: {ex!r}")

    def tick(self):
        try:
            now = dt.datetime.now()
            if self.times_date != now.date():
                self.refresh_times()
            name, t = self.next_prayer(now)
            self.next_name.config(text=name)
            self.next_at.config(text=f"at {fmt_time(t, self.cfg['use24h'])}")
            self.countdown.config(text=hms((t - now).total_seconds()))
            for n, (widgets, _) in self.rows.items():
                bg = HILITE if n == name else CARD
                for w in widgets:
                    w.config(bg=bg)
                    if isinstance(w, tk.Checkbutton):
                        w.config(activebackground=bg)

            for p in FIVE:
                if not self.cfg["prayers"].get(p):
                    continue
                pt, key = self.times[p], f"{now.date()}:{p}"
                if pt <= now < pt + dt.timedelta(minutes=3) and key not in self.fired:
                    self.fired.add(key)
                    update_state(fired=sorted(self.fired)[-10:])
                    self.start_break(p)
        except Exception:
            import traceback
            log(traceback.format_exc())
        self.root.after(1000, self.tick)

    def on_close(self):
        self.root.iconify()

    def quit_app(self):
        if messagebox.askyesno(APP_NAME, "Quit PrayerGuard?\nPrayer breaks will not happen while it is closed."):
            self.root.destroy()


# ------------------------------- entry -------------------------------
def main():
    set_app_id()
    a = sys.argv[1:]
    if "--times" in a:
        cfg = load_config()
        for k, v in prayer_times(dt.date.today(), cfg).items():
            print(f"{k:8s} {fmt_time(v, cfg['use24h'])}")
        return
    if "--install" in a:
        print("Installed. Starts at your next login." if set_autostart(True) else "Install failed.")
        return
    if "--uninstall" in a:
        set_autostart(False)
        try:
            STATE_FILE.unlink()
        except Exception:
            pass
        return
    if "--test" in a:
        run_break("Test", dry=True)
        return
    if "--break" in a:
        run_break(a[a.index("--break") + 1], dry="--dry" in a)
        return

    if already_running():
        return
    if lockout_if_needed():
        return
    root = tk.Tk()
    App(root, minimized="--minimized" in a)
    root.mainloop()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        log(traceback.format_exc())
        raise
