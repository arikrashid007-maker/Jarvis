"""
╔══════════════════════════════════════════════════════════════════╗
║              J A R V I S  6.0  —  Iron Man Edition              ║
║                   Personal AI Desktop Assistant                   ║
╠══════════════════════════════════════════════════════════════════╣
║  SETUP: Edit the USER CONFIGURATION section below, then run      ║
║         SETUP_AND_INSTALL.bat  (no CMD knowledge needed)         ║
╚══════════════════════════════════════════════════════════════════╝
"""

# ══════════════════════════════════════════════════════════════════
#  USER CONFIGURATION  ← Edit these lines only
# ══════════════════════════════════════════════════════════════════
import os

ANTHROPIC_API_KEY  = os.getenv("ANTHROPIC_API_KEY",  "YOUR_ANTHROPIC_API_KEY_HERE")
OPENAI_API_KEY     = os.getenv("OPENAI_API_KEY",     "YOUR_OPENAI_API_KEY_HERE")
WEATHER_API_KEY    = os.getenv("WEATHER_API_KEY",    "bea0d0bb8cb85bc96927b64f3e67a7ed")
GROQ_API_KEY       = os.getenv("GROQ_API_KEY",       "")
CITY               = "Kurigram"           # Your city name
YOUR_NAME          = "Boss"            # JARVIS calls you this
JARVIS_PASSWORD    = "1123581321"       # Change this!
VOICE_LANGUAGE     = "en-US"          # "en-US" English | "bn-BD" Bangla
WAKE_WORD          = "jarvis"          # Say this to activate voice

# ══════════════════════════════════════════════════════════════════
#  IMPORTS — standard library
# ══════════════════════════════════════════════════════════════════
import sys, time, re, json, threading, queue, subprocess
import webbrowser, urllib.parse, shutil, glob, winreg
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

# ══════════════════════════════════════════════════════════════════
#  OPTIONAL IMPORTS  (gracefully handled if missing)
# ══════════════════════════════════════════════════════════════════
try:
    import pyttsx3; TTS_OK = True
except ImportError:
    TTS_OK = False

try:
    import speech_recognition as sr; SR_OK = True
except ImportError:
    SR_OK = False

try:
    import psutil; PSUTIL_OK = True
except ImportError:
    PSUTIL_OK = False

try:
    import requests; REQ_OK = True
except ImportError:
    REQ_OK = False

try:
    from PIL import Image, ImageTk, ImageDraw; PIL_OK = True
except ImportError:
    PIL_OK = False

try:
    import pyautogui; GUI_OK = True
except ImportError:
    GUI_OK = False

try:
    import keyboard; KB_OK = True
except ImportError:
    KB_OK = False

try:
    import pystray; TRAY_OK = True
except ImportError:
    TRAY_OK = False

try:
    import anthropic as _anthropic; CLAUDE_OK = True
except ImportError:
    CLAUDE_OK = False

try:
    import openai as _openai; OPENAI_OK = True
except ImportError:
    OPENAI_OK = False

try:
    from groq import Groq as _Groq; GROQ_OK = True
except ImportError:
    GROQ_OK = False

try:
    from bs4 import BeautifulSoup; BS4_OK = True
except ImportError:
    BS4_OK = False

try:
    import screen_brightness_control as sbc; SBC_OK = True
except ImportError:
    SBC_OK = False

try:
    from ctypes import cast, POINTER
    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    PYCAW_OK = True
except Exception:
    PYCAW_OK = False

try:
    import cv2, mediapipe as mp, numpy as np; CAM_OK = True
except ImportError:
    CAM_OK = False

# ══════════════════════════════════════════════════════════════════
#  COLOUR PALETTE & FONTS
# ══════════════════════════════════════════════════════════════════
C = {
    "bg":       "#070712",
    "sidebar":  "#0c0c1e",
    "panel":    "#0f0f24",
    "card":     "#141430",
    "border":   "#1e1e4a",
    "accent":   "#00d4ff",
    "accent2":  "#7b5ea7",
    "green":    "#00e676",
    "yellow":   "#ffd740",
    "red":      "#ff4444",
    "orange":   "#ff9100",
    "text":     "#e8f4f8",
    "subtext":  "#6a8ca8",
    "console":  "#030308",
    "holo":     "#00d4ff",
}

F = {
    "title":   ("Consolas", 22, "bold"),
    "heading": ("Consolas", 12, "bold"),
    "body":    ("Segoe UI", 11),
    "small":   ("Segoe UI", 9),
    "mono":    ("Consolas", 10),
    "mono_sm": ("Consolas", 9),
}

# ══════════════════════════════════════════════════════════════════
#  APP REGISTRY — quick-launch map (add your own apps here)
# ══════════════════════════════════════════════════════════════════
APP_SHORTCUTS = {
    "chrome": "chrome", "browser": "chrome", "google chrome": "chrome",
    "firefox": "firefox", "edge": "msedge", "opera": "opera",
    "notepad": "notepad", "notepad++": r"C:\Program Files\Notepad++\notepad++.exe",
    "calculator": "calc", "paint": "mspaint", "paint 3d": "mspaint3dviewer",
    "explorer": "explorer", "file explorer": "explorer", "files": "explorer",
    "task manager": "taskmgr", "cmd": "cmd", "command prompt": "cmd",
    "powershell": "powershell", "terminal": "wt",
    "word": "winword", "excel": "excel", "powerpoint": "powerpnt", "outlook": "outlook",
    "spotify": "spotify", "discord": "discord", "telegram": "telegram",
    "vscode": "code", "visual studio code": "code", "code": "code",
    "settings": "ms-settings:", "control panel": "control",
    "snipping tool": "snippingtool", "camera": "microsoft.windows.camera:",
    "calendar": "outlookcal:", "maps": "bingmaps:",
    "steam": r"C:\Program Files (x86)\Steam\steam.exe",
    "vlc": r"C:\Program Files\VideoLAN\VLC\vlc.exe",
    "zoom": r"C:\Users\\" + os.getenv("USERNAME","") + r"\AppData\Roaming\Zoom\bin\Zoom.exe",
    "whatsapp": r"C:\Users\\" + os.getenv("USERNAME","") + r"\AppData\Local\WhatsApp\WhatsApp.exe",
}

WHATSAPP_CONTACTS = {
    "diya": "+8801749477557",
    "dia": "+8801749477557",
    "dia":   "+8801749477557",
    "daya":   "+8801749477557",
    "tripto":   "+8801845201074",
    "tipto":   "+8801845201074",
    "tipt":   "+8801845201074",
    "trip":   "+8801845201074",
    "tript":   "+8801845201074",
    "gym":   "+8801937137566",
    "jim":   "+8801937137566",
    "zim":   "+8801937137566",
    "bornali":   "+8801303698292",
    "barnali":   "+8801303698292",
    "Arik":   "+8801522104840",
    "Orik":   "+8801522104840",
    "barna":   "+8801303698292",
    "dad":   "8801700000004",
    "dad":   "8801700000004",
}


# ══════════════════════════════════════════════════════════════════
#  HELPERS
# ══════════════════════════════════════════════════════════════════
def _get_chrome_path():
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expanduser(r"~\AppData\Local\Google\Chrome\Application\chrome.exe"),
    ]
    for p in candidates:
        if os.path.exists(p): return p
    return ""

def open_url(url: str):
    chrome = _get_chrome_path()
    if chrome:
        subprocess.Popen([chrome, url])
    else:
        webbrowser.open(url)

def _get_all_drives():
    """Return list of available drive letters on Windows."""
    drives = []
    for letter in "CDEFGHIJKLMNOPQRSTUVWXYZ":
        path = f"{letter}:\\"
        if os.path.exists(path):
            drives.append(path)
    return drives

# ══════════════════════════════════════════════════════════════════
#  PASSWORD SCREEN
# ══════════════════════════════════════════════════════════════════
class PasswordScreen:
    def __init__(self):
        self.success  = False
        self.attempts = 0
        self.root = tk.Tk()
        self.root.title("J.A.R.V.I.S — Authentication")
        self.root.geometry("500x360")
        self.root.configure(bg=C["bg"])
        self.root.resizable(False, False)
        self.root.eval("tk::PlaceWindow . center")
        self.root.protocol("WM_DELETE_WINDOW", self._cancel)
        self._build()

    def _build(self):
        # Holographic header
        tk.Label(self.root, text="◈", font=("Consolas", 48, "bold"),
                 fg=C["accent"], bg=C["bg"]).pack(pady=(30, 0))
        tk.Label(self.root, text="J.A.R.V.I.S  6.0",
                 font=("Consolas", 20, "bold"),
                 fg=C["accent"], bg=C["bg"]).pack()
        tk.Label(self.root,
                 text=f"Just A Rather Very Intelligent System  —  {YOUR_NAME}",
                 font=F["small"], fg=C["subtext"], bg=C["bg"]).pack(pady=(2, 20))

        frame = tk.Frame(self.root, bg=C["bg"])
        frame.pack()
        self.pwd_var = tk.StringVar()
        self.entry = tk.Entry(frame, textvariable=self.pwd_var,
                              show="●", font=("Consolas", 14),
                              bg=C["card"], fg=C["accent"],
                              insertbackground=C["accent"],
                              relief="flat", width=26,
                              highlightbackground=C["border"],
                              highlightthickness=1)
        self.entry.pack(ipady=10)
        self.entry.bind("<Return>", lambda _: self._check())
        self.entry.focus_set()

        self.msg = tk.StringVar(value="")
        tk.Label(self.root, textvariable=self.msg,
                 font=F["small"], fg=C["red"], bg=C["bg"]).pack(pady=6)

        btn_row = tk.Frame(self.root, bg=C["bg"])
        btn_row.pack()
        tk.Button(btn_row, text="AUTHENTICATE", command=self._check,
                  bg=C["accent"], fg=C["bg"], font=("Consolas", 10, "bold"),
                  relief="flat", padx=20, pady=8).pack(side=tk.LEFT, padx=8)
        tk.Button(btn_row, text="CANCEL", command=self._cancel,
                  bg=C["border"], fg=C["text"], font=("Consolas", 10),
                  relief="flat", padx=16, pady=8).pack(side=tk.LEFT, padx=8)

        chk = tk.BooleanVar(value=False)
        tk.Checkbutton(self.root, text="Show password",
                       variable=chk, bg=C["bg"], fg=C["subtext"],
                       selectcolor=C["border"], activebackground=C["bg"],
                       font=F["small"],
                       command=lambda: self.entry.config(
                           show="" if chk.get() else "●"
                       )).pack(pady=(10, 0))

    def _check(self):
        if self.pwd_var.get() == JARVIS_PASSWORD:
            self.success = True
            self.root.destroy()
        else:
            self.attempts += 1
            left = 5 - self.attempts
            if left <= 0:
                messagebox.showerror("ACCESS DENIED", "Too many attempts.")
                self.root.destroy()
            else:
                self.msg.set(f"Wrong password — {left} attempts remaining")
                self.pwd_var.set("")
                self.entry.focus_set()

    def _cancel(self):
        self.root.destroy()

    def run(self) -> bool:
        self.root.mainloop()
        return self.success


# ══════════════════════════════════════════════════════════════════
#  UI COMPONENTS
# ══════════════════════════════════════════════════════════════════
class PulseDot(tk.Canvas):
    def __init__(self, parent, color=C["green"], size=10, bg=C["sidebar"], **kw):
        super().__init__(parent, width=size, height=size,
                         bg=bg, highlightthickness=0, **kw)
        self._color = color; self._a = 1.0; self._d = -1
        self._dot = self.create_oval(1, 1, size-1, size-1, fill=color, outline="")
        self._tick()

    def _tick(self):
        self._a = max(0.15, min(1.0, self._a + self._d * 0.04))
        if self._a in (0.15, 1.0): self._d *= -1
        try:
            r, g, b = self.winfo_rgb(self._color)
            hex_col = "#{:02x}{:02x}{:02x}".format(
                int(r/256*self._a), int(g/256*self._a), int(b/256*self._a))
            self.itemconfig(self._dot, fill=hex_col)
            self.after(50, self._tick)
        except Exception:
            pass

    def set_color(self, color):
        self._color = color


class StatCard(tk.Frame):
    def __init__(self, parent, icon, label, value="—", color=C["accent"], **kw):
        super().__init__(parent, bg=C["card"],
                         highlightbackground=C["border"], highlightthickness=1, **kw)
        tk.Label(self, text=icon, font=("Segoe UI Emoji", 16),
                 bg=C["card"], fg=color).pack(pady=(6, 0))
        tk.Label(self, text=label, font=F["small"],
                 bg=C["card"], fg=C["subtext"]).pack()
        self._val = tk.StringVar(value=value)
        tk.Label(self, textvariable=self._val, font=("Consolas", 10, "bold"),
                 bg=C["card"], fg=color).pack(pady=(0, 6))

    def set(self, v): self._val.set(v)


# ══════════════════════════════════════════════════════════════════
#  MAIN APPLICATION
# ══════════════════════════════════════════════════════════════════
class Jarvis:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("J.A.R.V.I.S  6.0  — Iron Man Edition")
        self.root.geometry("1440x880")
        self.root.configure(bg=C["bg"])
        self.root.minsize(1100, 720)

        # State
        self.voice_active   = False
        self.camera_active  = False
        self.cap            = None
        self.ai_history     = []
        self.mq             = queue.Queue()
        self._tray_icon     = None
        self._vol_obj       = None
        self._stop_event    = threading.Event()
        self._last_summon_time = 0.0
        self._wake_triggered   = False

        # ── Maximize performance on Ryzen 9 / RTX hardware ──────
        try:
            import ctypes, psutil as _ps
            # Set Python process to HIGH priority (more CPU slices)
            p = _ps.Process()
            p.nice(_ps.HIGH_PRIORITY_CLASS)
            self._log("Process priority → HIGH ✓")
        except Exception:
            pass
        try:
            # Enable all CPU cores for OpenCV
            import cv2 as _cv
            _cv.setUseOptimized(True)
            _cv.setNumThreads(0)   # 0 = use all available cores
            # Enable CUDA if RTX is available
            if _cv.cuda.getCudaEnabledDeviceCount() > 0:
                self._log("OpenCV CUDA (RTX) enabled ✓")
            else:
                self._log(f"OpenCV optimized ({_cv.getNumThreads()} threads) ✓")
        except Exception:
            pass

        # Vars
        self.ai_backend  = tk.StringVar(value="groq")
        self.mode_var    = tk.StringVar(value="chat")
        self.lang_var    = tk.StringVar(value=VOICE_LANGUAGE)
        self.wake_active = tk.BooleanVar(value=False)

        # ── Speech engine — persistent pre-warmed PowerShell pipe ─
        # Eliminates the ~700ms PowerShell startup cost on every speak.
        self._speech_q       = queue.Queue()
        self._is_speaking    = False
        self._last_spoke_time = 0.0
        self._tts_pipe       = None   # persistent PS process
        self._tts_lock       = threading.Lock()
        threading.Thread(target=self._init_tts_pipe,
                         daemon=True, name="TTS-init").start()

        # ── Volume COM object (cached for speed) ────────────────
        if PYCAW_OK:
            try:
                devices = AudioUtilities.GetSpeakers()
                iface = devices.Activate(
                    IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                self._vol_obj = cast(iface, POINTER(IAudioEndpointVolume))
            except Exception:
                self._vol_obj = None

        # ── Speech recognizer ───────────────────────────────────
        if SR_OK:
            self.recognizer = sr.Recognizer()
            self.mic = sr.Microphone()
            threading.Thread(target=self._calibrate_mic,
                             daemon=True).start()
        else:
            self.recognizer = self.mic = None

        # ── MediaPipe (optional) ────────────────────────────────
        if CAM_OK:
            self.mp_hands = mp.solutions.hands
            self.mp_pose  = mp.solutions.pose
            self.mp_draw  = mp.solutions.drawing_utils

        self._build_ui()
        self._load_saved_config()   # ← Load saved API keys on startup
        self._process_mq()
        self._refresh_stats()
        self._greet()

        if TRAY_OK:
            threading.Thread(target=self._start_tray, daemon=True).start()

        # ── Background wake-word listener (works even when minimized) ──
        if SR_OK:
            threading.Thread(target=self._bg_wake_listener,
                             daemon=True, name="WakeListener").start()

        self.root.protocol("WM_DELETE_WINDOW", self._hide_to_tray)

    # ════════════════════════════════════════════════════════════
    #  SPEECH ENGINE — Persistent pre-warmed PowerShell pipe
    #  No startup cost after first init. ~10ms latency vs ~700ms cold.
    # ════════════════════════════════════════════════════════════
    def _speech_worker(self):
        pass   # legacy stub

    def _init_tts_pipe(self):
        """Start one persistent PowerShell process with SAPI pre-loaded.
        Subsequent speaks just pipe text — no process launch overhead."""
        try:
            self._tts_pipe = subprocess.Popen(
                ['powershell', '-NoExit', '-NonInteractive',
                 '-WindowStyle', 'Hidden', '-Command', '-'],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            init = (
                'Add-Type -AssemblyName System.Speech; '
                '$global:sp = New-Object System.Speech.Synthesis.SpeechSynthesizer; '
                '$global:sp.Rate = 2; $global:sp.Volume = 100; '
                'echo "TTS_READY"\n'
            )
            self._tts_pipe.stdin.write(init.encode('utf-8'))
            self._tts_pipe.stdin.flush()
            # Block until SAPI is ready
            for _ in range(30):           # max ~3s wait
                line = self._tts_pipe.stdout.readline().decode().strip()
                if line == "TTS_READY":
                    self._log("TTS pre-warmed and ready ✓")
                    return
        except Exception as e:
            self._tts_pipe = None
            self._log(f"TTS pipe init failed (fallback active): {e}")

    def _stop_speaking(self):
        """Stop speech instantly — kill pipe + restart it in background."""
        if self._tts_pipe:
            try:
                # Tell SAPI to cancel all queued speech
                self._tts_pipe.stdin.write(
                    b'$global:sp.SpeakAsyncCancelAll()\n')
                self._tts_pipe.stdin.flush()
            except Exception:
                pass
        self._is_speaking    = False
        self._last_spoke_time = time.time()

    def _speak(self, text: str):
        """Queue text for speech. Non-blocking — speech runs in background thread."""
        if not text or not text.strip():
            return
        # Sanitise for PowerShell string embedding
        clean = re.sub(r'["\'\`\n\r\\]', ' ', text).strip()[:450]
        if not clean:
            return

        def _run():
            with self._tts_lock:   # serialise — no overlapping speech
                self._is_speaking = True
                try:
                    pipe = self._tts_pipe
                    if pipe and pipe.poll() is None:
                        # ── Fast path: pipe to pre-warmed SAPI ──────────
                        cmd = (
                            f'$global:sp.SpeakAsync("{clean}"); '
                            '$global:sp.WaitUntilDone(-1); '
                            'echo "SPOKE"\n'
                        )
                        pipe.stdin.write(cmd.encode('utf-8'))
                        pipe.stdin.flush()
                        # Wait for "SPOKE" signal (blocks until done)
                        for _ in range(600):   # max 60s
                            try:
                                line = pipe.stdout.readline().decode().strip()
                            except Exception:
                                break
                            if line == "SPOKE" or line == "":
                                break
                    else:
                        # ── Fallback: cold launch ────────────────────────
                        ps = (
                            'Add-Type -AssemblyName System.Speech; '
                            '$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; '
                            f'$s.Rate = 2; $s.Volume = 100; $s.Speak("{clean}");'
                        )
                        subprocess.run(
                            ['powershell', '-WindowStyle', 'Hidden',
                             '-NonInteractive', '-Command', ps],
                            creationflags=subprocess.CREATE_NO_WINDOW,
                            timeout=60)
                        # Restart pipe for next time
                        threading.Thread(target=self._init_tts_pipe,
                                         daemon=True).start()
                except Exception as e:
                    self._log(f"TTS error: {e}")
                finally:
                    self._is_speaking    = False
                    self._last_spoke_time = time.time()

        threading.Thread(target=_run, daemon=True, name="TTS").start()

    # ════════════════════════════════════════════════════════════
    #  UI BUILD
    # ════════════════════════════════════════════════════════════
    def _build_ui(self):
        self._apply_theme()

        # ── Top bar ─────────────────────────────────────────────
        topbar = tk.Frame(self.root, bg=C["sidebar"], height=62)
        topbar.pack(fill=tk.X, side=tk.TOP)
        topbar.pack_propagate(False)
        tk.Frame(topbar, bg=C["accent"], width=3).pack(side=tk.LEFT, fill=tk.Y)

        tk.Label(topbar, text="◈  J.A.R.V.I.S", font=("Consolas", 20, "bold"),
                 fg=C["accent"], bg=C["sidebar"]).pack(side=tk.LEFT, padx=14)
        tk.Label(topbar, text="6.0  IRON MAN EDITION",
                 font=("Consolas", 11), fg=C["accent2"], bg=C["sidebar"]).pack(side=tk.LEFT)
        tk.Label(topbar, text=f"  ·  Online Assistant for {YOUR_NAME}",
                 font=F["body"], fg=C["subtext"], bg=C["sidebar"]).pack(side=tk.LEFT)

        tk.Button(topbar, text="🔒 LOCK", command=self._lock,
                  bg=C["border"], fg=C["text"], font=("Consolas", 9),
                  relief="flat", padx=10, pady=4).pack(side=tk.RIGHT, padx=8)
        tk.Button(topbar, text="⛔ STOP", command=self._stop_operation,
                  bg=C["red"], fg="#ffffff", font=("Consolas", 9, "bold"),
                  relief="flat", padx=10, pady=4).pack(side=tk.RIGHT, padx=4)
        tk.Button(topbar, text="⚙ SETTINGS", command=self._show_settings,
                  bg=C["border"], fg=C["accent"], font=("Consolas", 9),
                  relief="flat", padx=10, pady=4).pack(side=tk.RIGHT, padx=4)
        tk.Button(topbar, text="? HELP", command=self._show_help,
                  bg=C["border"], fg=C["yellow"], font=("Consolas", 9),
                  relief="flat", padx=10, pady=4).pack(side=tk.RIGHT, padx=4)

        self.status_lbl = tk.Label(topbar, text="● ONLINE",
                                   font=("Consolas", 10, "bold"),
                                   fg=C["green"], bg=C["sidebar"])
        self.status_lbl.pack(side=tk.RIGHT, padx=18)

        self.time_lbl = tk.Label(topbar, text="", font=("Consolas", 10),
                                 fg=C["yellow"], bg=C["sidebar"])
        self.time_lbl.pack(side=tk.RIGHT, padx=10)

        # ── Body ────────────────────────────────────────────────
        body = tk.Frame(self.root, bg=C["bg"])
        body.pack(fill=tk.BOTH, expand=True)
        self._build_sidebar(body)
        self._build_chat(body)
        self._build_right_panel(body)

    def _apply_theme(self):
        s = ttk.Style()
        s.theme_use("clam")
        s.configure("TFrame",      background=C["bg"])
        s.configure("TLabelframe", background=C["panel"],
                    bordercolor=C["border"], relief="flat")
        s.configure("TLabelframe.Label", background=C["panel"],
                    foreground=C["accent"], font=F["heading"])
        s.configure("TButton", background=C["border"], foreground=C["text"],
                    font=F["body"], padding=6, relief="flat", borderwidth=0)
        s.map("TButton",
              background=[("active", C["accent2"])],
              foreground=[("active", "#ffffff")])
        s.configure("TScrollbar", background=C["border"],
                    troughcolor=C["panel"], arrowcolor=C["subtext"])

    # ── SIDEBAR ─────────────────────────────────────────────────
    def _build_sidebar(self, parent):
        sb = tk.Frame(parent, bg=C["sidebar"], width=240)
        sb.pack(side=tk.LEFT, fill=tk.Y)
        sb.pack_propagate(False)
        tk.Frame(sb, bg=C["border"], height=1).pack(fill=tk.X)

        # Stats
        tk.Label(sb, text="◈ SYSTEM STATUS", font=("Consolas", 10, "bold"),
                 fg=C["accent"], bg=C["sidebar"]).pack(pady=(14, 6))

        cards = tk.Frame(sb, bg=C["sidebar"])
        cards.pack(fill=tk.X, padx=10)

        self.card_battery = StatCard(cards, "⚡", "BATTERY", color=C["green"])
        self.card_battery.pack(fill=tk.X, pady=3)
        self.card_time = StatCard(cards, "◷", "TIME", color=C["yellow"])
        self.card_time.pack(fill=tk.X, pady=3)
        self.card_weather = StatCard(cards, "◈", "WEATHER", color=C["accent"])
        self.card_weather.pack(fill=tk.X, pady=3)
        self.card_cpu = StatCard(cards, "▣", "CPU", color=C["orange"])
        self.card_cpu.pack(fill=tk.X, pady=3)
        self.card_ram = StatCard(cards, "▦", "RAM", color=C["accent2"])
        self.card_ram.pack(fill=tk.X, pady=3)

        tk.Frame(sb, bg=C["border"], height=1).pack(fill=tk.X, padx=8, pady=12)

        # Quick controls
        tk.Label(sb, text="◈ QUICK CONTROLS", font=("Consolas", 10, "bold"),
                 fg=C["accent"], bg=C["sidebar"]).pack(pady=(0, 6))

        quick = [
            ("📸  Screenshot",       self._screenshot),
            ("🔊  Volume Up",        self._vol_up_cmd),
            ("🔉  Volume Down",      self._vol_down_cmd),
            ("🔆  Brightness Up",    self._brightness_up),
            ("🔅  Brightness Down",  self._brightness_down),
            ("🗁   Open File",        self._open_file_dialog),
        ]
        for lbl, cmd in quick:
            tk.Button(sb, text=lbl, command=cmd,
                      bg=C["card"], fg=C["text"], font=F["small"],
                      relief="flat", anchor="w", padx=12, pady=4,
                      activebackground=C["border"]).pack(fill=tk.X, padx=8, pady=1)

        tk.Frame(sb, bg=C["border"], height=1).pack(fill=tk.X, padx=8, pady=10)

        # Voice controls
        tk.Label(sb, text="◈ VOICE ENGINE", font=("Consolas", 10, "bold"),
                 fg=C["accent"], bg=C["sidebar"]).pack(pady=(0, 6))

        row = tk.Frame(sb, bg=C["sidebar"])
        row.pack(fill=tk.X, padx=10, pady=3)
        self.voice_dot = PulseDot(row, color=C["red"], bg=C["sidebar"])
        self.voice_dot.pack(side=tk.LEFT, padx=(0, 8))
        self.voice_btn = tk.Button(row, text="VOICE  OFF",
                                   command=self._toggle_voice,
                                   bg=C["card"], fg=C["text"],
                                   font=("Consolas", 9, "bold"),
                                   relief="flat", padx=8, pady=4,
                                   activebackground=C["border"])
        self.voice_btn.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Wake word toggle
        ww_row = tk.Frame(sb, bg=C["sidebar"])
        ww_row.pack(fill=tk.X, padx=10, pady=3)
        tk.Checkbutton(ww_row, text=f'Wake word "{WAKE_WORD}"',
                       variable=self.wake_active, bg=C["sidebar"],
                       fg=C["subtext"], selectcolor=C["border"],
                       activebackground=C["sidebar"], font=F["small"],
                       activeforeground=C["text"]).pack(anchor="w")

        tk.Label(sb, text="Language:", font=F["small"],
                 fg=C["subtext"], bg=C["sidebar"]).pack(anchor="w", padx=12, pady=(8, 2))
        for lbl, code in [("🇺🇸 English (en-US)", "en-US"),
                           ("🇧🇩 Bangla  (bn-BD)", "bn-BD"),
                           ("🇮🇳 Hindi   (hi-IN)",  "hi-IN")]:
            tk.Radiobutton(sb, text=lbl, variable=self.lang_var, value=code,
                           bg=C["sidebar"], fg=C["text"], selectcolor=C["border"],
                           activebackground=C["sidebar"], font=F["small"],
                           activeforeground=C["text"]).pack(anchor="w", padx=16)

        # Power buttons
        tk.Frame(sb, bg=C["border"], height=1).pack(fill=tk.X, padx=8, pady=10)
        tk.Label(sb, text="◈ POWER", font=("Consolas", 10, "bold"),
                 fg=C["red"], bg=C["sidebar"]).pack(pady=(0, 6))
        prow = tk.Frame(sb, bg=C["sidebar"])
        prow.pack(fill=tk.X, padx=10)
        for lbl, act in [("⏻ Shutdown", "shutdown"), ("↻ Restart", "restart"),
                         ("💤 Sleep", "sleep")]:
            tk.Button(prow, text=lbl,
                      command=lambda a=act: threading.Thread(
                          target=self._power, args=(a,), daemon=True).start(),
                      bg=C["card"], fg=C["red"],
                      font=("Consolas", 9), relief="flat",
                      padx=6, pady=4).pack(side=tk.LEFT, expand=True, fill=tk.X)

    # ── CHAT PANEL ──────────────────────────────────────────────
    def _build_chat(self, parent):
        center = tk.Frame(parent, bg=C["bg"])
        center.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=6)

        tk.Label(center, text="◈  INTERFACE  ·  JARVIS 6.0",
                 font=("Consolas", 11, "bold"),
                 fg=C["accent"], bg=C["bg"]).pack(anchor="w", padx=4, pady=(8, 4))

        # Chat display
        chat_wrap = tk.Frame(center, bg=C["panel"],
                             highlightbackground=C["border"],
                             highlightthickness=1)
        chat_wrap.pack(fill=tk.BOTH, expand=True, padx=4, pady=(0, 4))

        self.chat = tk.Text(chat_wrap, bg=C["panel"], fg=C["text"],
                            font=F["body"], wrap=tk.WORD,
                            relief="flat", padx=14, pady=10,
                            state=tk.DISABLED, cursor="arrow")
        self.chat.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb = ttk.Scrollbar(chat_wrap, command=self.chat.yview)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.chat.config(yscrollcommand=sb.set)

        # Tags
        self.chat.tag_config("user_hdr",  foreground=C["accent"],  font=("Consolas",10,"bold"))
        self.chat.tag_config("user_txt",  foreground=C["text"],     font=F["body"], lmargin1=14, lmargin2=14)
        self.chat.tag_config("j_hdr",     foreground=C["green"],    font=("Consolas",10,"bold"))
        self.chat.tag_config("j_txt",     foreground=C["text"],     font=F["body"],  lmargin1=14, lmargin2=14)
        self.chat.tag_config("system",    foreground=C["subtext"],  font=F["small"], justify="center")
        self.chat.tag_config("code",      foreground="#80cbc4",     font=F["mono"],
                             background="#0a0a18", lmargin1=14, lmargin2=14)
        self.chat.tag_config("error",     foreground=C["red"],      font=F["body"])

        # AI backend row
        inp = tk.Frame(center, bg=C["card"],
                       highlightbackground=C["border"], highlightthickness=1)
        inp.pack(fill=tk.X, padx=4, pady=(0, 4))

        top_row = tk.Frame(inp, bg=C["card"])
        top_row.pack(fill=tk.X, padx=10, pady=(6, 0))
        tk.Label(top_row, text="AI Engine:", font=("Consolas",9),
                 fg=C["subtext"], bg=C["card"]).pack(side=tk.LEFT)
        for lbl, val in [("◈ Claude", "claude"), ("◈ ChatGPT", "chatgpt"),
                         ("◈ Groq 🆓", "groq"),  ("◈ No AI", "none")]:
            tk.Radiobutton(top_row, text=lbl, variable=self.ai_backend, value=val,
                           bg=C["card"], fg=C["text"], selectcolor=C["border"],
                           activebackground=C["card"], font=("Consolas", 9),
                           command=self._on_backend_change,
                           activeforeground=C["text"]).pack(side=tk.LEFT, padx=8)
        self.ai_status = tk.Label(top_row, text="", font=F["small"],
                                  fg=C["yellow"], bg=C["card"])
        self.ai_status.pack(side=tk.LEFT, padx=8)

        mode_row = tk.Frame(inp, bg=C["card"])
        mode_row.pack(fill=tk.X, padx=10, pady=(4, 0))
        tk.Label(mode_row, text="Mode:", font=("Consolas",9),
                 fg=C["subtext"], bg=C["card"]).pack(side=tk.LEFT)
        for lbl, val in [("💬 Chat","chat"),("💻 Code","code"),
                         ("📚 Study","study"),("🔍 Search","search")]:
            tk.Radiobutton(mode_row, text=lbl, variable=self.mode_var, value=val,
                           bg=C["card"], fg=C["text"], selectcolor=C["border"],
                           activebackground=C["card"], font=F["small"],
                           activeforeground=C["text"]).pack(side=tk.LEFT, padx=6)

        entry_row = tk.Frame(inp, bg=C["card"])
        entry_row.pack(fill=tk.X, padx=10, pady=8)
        self.entry = tk.Text(entry_row, height=3, bg=C["console"], fg=C["text"],
                             insertbackground=C["accent"], font=F["body"],
                             relief="flat", padx=8, pady=6, wrap=tk.WORD)
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        self.entry.bind("<Return>", self._on_enter)
        self.entry.bind("<Shift-Return>", lambda e: None)

        btn_col = tk.Frame(entry_row, bg=C["card"])
        btn_col.pack(side=tk.RIGHT)
        tk.Button(btn_col, text="SEND ↩", command=self._send_message,
                  bg=C["accent"], fg=C["bg"], font=("Consolas",9,"bold"),
                  relief="flat", padx=10, pady=6).pack(pady=2, fill=tk.X)
        tk.Button(btn_col, text="CLEAR 🗑", command=self._clear_chat,
                  bg=C["border"], fg=C["text"], font=("Consolas",9),
                  relief="flat", padx=10, pady=4).pack(pady=2, fill=tk.X)

        tk.Label(inp, text=(
            '  ◈ "play shape of you"  ◈ "brightness 70"  ◈ "volume 50"  '
            '◈ "open spotify"  ◈ "find file report.pdf"  ◈ "shutdown"  '
            '◈ "time"  ◈ "battery"  ◈ "close tab"  ◈ "summarize ..."'),
            font=F["small"], fg=C["subtext"], bg=C["card"],
            wraplength=750, justify="left").pack(pady=(0, 6), anchor="w", padx=10)

    # ── RIGHT PANEL ─────────────────────────────────────────────
    def _build_right_panel(self, parent):
        right = tk.Frame(parent, bg=C["bg"], width=440)
        right.pack(side=tk.RIGHT, fill=tk.Y)
        right.pack_propagate(False)
        tk.Frame(right, bg=C["border"], width=1).pack(side=tk.LEFT, fill=tk.Y)

        inner = tk.Frame(right, bg=C["bg"])
        inner.pack(fill=tk.BOTH, expand=True, padx=6)

        # Camera
        if CAM_OK:
            cam_frame = tk.Frame(inner, bg=C["panel"],
                                 highlightbackground=C["border"], highlightthickness=1)
            cam_frame.pack(fill=tk.X, pady=(8, 4))

            # Header row
            hdr = tk.Frame(cam_frame, bg=C["panel"])
            hdr.pack(fill=tk.X, padx=8, pady=(6, 0))
            tk.Label(hdr, text="◈  MOTION CAPTURE",
                     font=("Consolas", 10, "bold"), fg=C["accent"],
                     bg=C["panel"]).pack(side=tk.LEFT)

            # Camera image — larger so you can actually see your hand
            self.cam_lbl = tk.Label(cam_frame, text="[Camera Off]",
                                    bg="#000010", fg=C["subtext"],
                                    font=F["small"])
            self.cam_lbl.pack(padx=6, pady=(4, 2))

            # Active gesture display
            self.gesture_var = tk.StringVar(value="Gesture: —")
            tk.Label(cam_frame, textvariable=self.gesture_var,
                     font=("Consolas", 10, "bold"), fg=C["green"],
                     bg=C["panel"]).pack(pady=(0, 4))

            # Gesture cheat-sheet legend
            legend_frame = tk.Frame(cam_frame, bg=C["card"])
            legend_frame.pack(fill=tk.X, padx=6, pady=(0, 4))
            GESTURES = [
                ("☝ One Finger",    "Play / Pause"),
                ("✌ V-Sign",        "Next track"),
                ("🤟 3 Fingers",    "Prev track"),
                ("🖐 Open Palm",    "Close window"),
                ("🤙 Pinky Only",   "Volume up"),
                ("💍 Ring Only",    "Volume down"),
                ("🤘 Rock Sign",    "Mute / Unmute"),
            ]
            for i, (gesture, action) in enumerate(GESTURES):
                row_f = tk.Frame(legend_frame, bg=C["card"])
                row_f.pack(fill=tk.X, padx=6, pady=1)
                tk.Label(row_f, text=gesture, font=("Segoe UI Emoji", 9),
                         fg=C["text"], bg=C["card"], width=14,
                         anchor="w").pack(side=tk.LEFT)
                tk.Label(row_f, text=f"→  {action}", font=F["small"],
                         fg=C["subtext"], bg=C["card"],
                         anchor="w").pack(side=tk.LEFT)

            self.cam_btn = tk.Button(cam_frame, text="▶ START CAMERA",
                                     command=self._toggle_camera,
                                     bg=C["accent"], fg=C["bg"],
                                     font=("Consolas", 9, "bold"), relief="flat")
            self.cam_btn.pack(padx=8, pady=(4, 8), fill=tk.X)

        # App launcher
        launch = tk.Frame(inner, bg=C["panel"],
                          highlightbackground=C["border"], highlightthickness=1)
        launch.pack(fill=tk.X, pady=4)
        tk.Label(launch, text="◈  APP LAUNCHER",
                 font=("Consolas",10,"bold"), fg=C["accent"],
                 bg=C["panel"]).pack(anchor="w", padx=8, pady=(6,0))
        row = tk.Frame(launch, bg=C["panel"])
        row.pack(fill=tk.X, padx=8, pady=(4,8))
        self.app_entry = tk.Entry(row, bg=C["console"], fg=C["text"],
                                  insertbackground=C["text"],
                                  font=F["body"], relief="flat")
        self.app_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0,6))
        self.app_entry.bind("<Return>", lambda _: self._launch_app_entry())
        tk.Button(row, text="LAUNCH", command=self._launch_app_entry,
                  bg=C["accent"], fg=C["bg"],
                  font=("Consolas",9,"bold"), relief="flat",
                  padx=8, pady=4).pack()

        # Console
        log_frame = tk.Frame(inner, bg=C["panel"],
                             highlightbackground=C["border"], highlightthickness=1)
        log_frame.pack(fill=tk.BOTH, expand=True, pady=4)
        tk.Label(log_frame, text="◈  SYSTEM LOG",
                 font=("Consolas",10,"bold"), fg=C["accent"],
                 bg=C["panel"]).pack(anchor="w", padx=8, pady=(6,0))
        self.console = tk.Text(log_frame, bg=C["console"],
                               fg=C["green"], font=F["mono_sm"],
                               relief="flat", state=tk.DISABLED,
                               padx=6, pady=4)
        self.console.pack(fill=tk.BOTH, expand=True, padx=6, pady=(0,6))

    # ════════════════════════════════════════════════════════════
    #  COMMAND ROUTER
    # ════════════════════════════════════════════════════════════
    def _route(self, text: str, speak=False):
        """Route command — no AI for basic operations."""
        t = text.lower().strip()

        # ── Weather — MUST come before date check ────────────────
        # "what's today's weather" contains "today" which used to
        # trigger the date handler first. Weather is checked first now.
        if re.search(r'\b(weather|temperature|forecast|আবহাওয়া|তাপমাত্রা)\b', t):
            threading.Thread(target=self._cmd_weather, args=(speak,), daemon=True).start(); return

        # ── Time / Date ──────────────────────────────────────────
        if re.search(r'\b(time|what time|current time|কয়টা|সময়)\b', t):
            self._cmd_time(speak); return
        # "today" only triggers date if "weather" is NOT in the phrase
        if re.search(r'\b(date|what day|আজকের)\b', t) or \
           (re.search(r'\btoday\b', t) and 'weather' not in t):
            self._cmd_date(speak); return

        # ── Battery ──────────────────────────────────────────────
        if re.search(r'\b(battery|charge|charging|ব্যাটারি|চার্জ)\b', t):
            self._cmd_battery(speak); return

        # ── CPU / RAM ────────────────────────────────────────────
        if re.search(r'\b(cpu|processor|ram|memory|রাম)\b', t):
            self._cmd_system_stats(speak); return

        # ── Brightness ───────────────────────────────────────────
        m = re.search(r'brightness\s+(up|down|increase|decrease|(\d+))', t)
        if not m:
            m = re.search(r'(?:set\s+)?brightness\s+(?:to\s+|at\s+)?(\d+)', t)
            if m:
                self._set_brightness(int(m.group(1)), speak=speak); return
        if m:
            if m.group(1) in ("up", "increase"):
                self._brightness_up(speak=speak)
            elif m.group(1) in ("down", "decrease"):
                self._brightness_down(speak=speak)
            elif m.group(2):
                self._set_brightness(int(m.group(2)), speak=speak)
            return
        if re.search(r'\b(brighter|increase brightness)\b', t):
            self._brightness_up(speak=speak); return
        if re.search(r'\b(dimmer|decrease brightness|dim screen)\b', t):
            self._brightness_down(speak=speak); return

        # ── Volume ───────────────────────────────────────────────
        # First catch exact numbers: "set volume to 70", "volume at 50"
        mv = re.search(r'(?:set\s+)?volume\s+(?:to\s+|at\s+)?(\d+)', t)
        if mv:
            self._set_volume(int(mv.group(1)), speak=speak); return
        m = re.search(r'volume\s+(up|down|increase|decrease|mute|unmute)', t)
        if m:
            if m.group(1) in ("up", "increase"):
                self._vol_up_cmd(speak=speak)
            elif m.group(1) in ("down", "decrease"):
                self._vol_down_cmd(speak=speak)
            elif m.group(1) == "mute":
                self._mute(speak=speak)
            elif m.group(1) == "unmute":
                self._unmute(speak=speak)
            return
        if re.search(r'\b(louder|turn up|volume up)\b', t):
            self._vol_up_cmd(speak=speak); return
        if re.search(r'\b(quieter|turn down|volume down)\b', t):
            self._vol_down_cmd(speak=speak); return
        if re.search(r'\b(mute|silence)\b', t):
            self._mute(speak=speak); return
        if re.search(r'\b(unmute|unsilence)\b', t):
            self._unmute(speak=speak); return

        # ── Switch AI backend by voice ───────────────────────────
        if re.search(r'\b(switch to|use|change to|activate)\s+(groq|llama)\b', t):
            self.root.after(0, lambda: self.ai_backend.set("groq"))
            self.root.after(0, self._on_backend_change)
            self._reply("Switched to Groq. Free AI activated, sir.", speak); return
        if re.search(r'\b(switch to|use|change to|activate)\s+(claude|anthropic)\b', t):
            self.root.after(0, lambda: self.ai_backend.set("claude"))
            self.root.after(0, self._on_backend_change)
            self._reply("Switched to Claude.", speak); return
        if re.search(r'\b(switch to|use|change to|activate)\s+(chatgpt|openai|gpt)\b', t):
            self.root.after(0, lambda: self.ai_backend.set("chatgpt"))
            self.root.after(0, self._on_backend_change)
            self._reply("Switched to ChatGPT.", speak); return
        if re.search(r'\b(turn off|disable|no)\s+ai\b', t):
            self.root.after(0, lambda: self.ai_backend.set("none"))
            self.root.after(0, self._on_backend_change)
            self._reply("AI disabled. Running on web search only.", speak); return
        if re.search(r'\bwhich ai\b|\bwhat ai\b|\bcurrent (ai|engine|backend)\b', t):
            b = self.ai_backend.get()
            name = {"claude":"Claude","chatgpt":"ChatGPT","groq":"Groq","none":"no AI, web search only"}.get(b, b)
            self._reply(f"Currently using {name}, sir.", speak); return

        # ── Minimize / hide to tray ───────────────────────────────
        if re.search(r'\b(minimize|minimise|hide yourself|go to background|go to tray)\b', t):
            self._reply(f"Minimizing. Say '{WAKE_WORD}' to bring me back.", speak)
            self.root.after(800, self._minimize_jarvis)
            return

        # ── Lock yourself ────────────────────────────────────────
        if re.search(r'\block\s+(yourself|jarvis|up|me out)\b', t):
            self.root.after(0, self._lock); return

        # ── Close tab ────────────────────────────────────────────
        if re.search(r'\b(close tab|close chrome tab|close browser tab)\b', t):
            self._close_tab(speak=speak); return

        # ── Close application ────────────────────────────────────
        m = re.search(r'\b(close|kill|terminate|quit|exit)\s+(?:the\s+)?(?:app(?:lication)?\s+)?(.+)', t)
        if m and not re.search(r'\b(tab|window|file|folder)\b', m.group(2)):
            self._cmd_close_app(m.group(2).strip(), speak=speak); return

        # ── Screenshot ───────────────────────────────────────────
        if re.search(r'\b(screenshot|screen shot|capture screen)\b', t):
            self._screenshot(speak=speak); return

        # ── YouTube ──────────────────────────────────────────────
        m = re.search(r'\b(?:play|watch)\s+(.+?)(?:\s+(?:on\s+)?youtube)?\s*$', t)
        if m:
            query = m.group(1).strip()
            if query and len(query) > 1 and not re.search(r'\b(with|the|a|an)\s*$', query):
                threading.Thread(target=self._cmd_youtube,
                                 args=(query, speak), daemon=True).start(); return

        # ── Google ────────────────────────────────────────────────
        m = re.search(r'\b(google|open google for|search on google)\s+(.+)', t)
        if m:
            self._cmd_google_open(m.group(2).strip(), speak); return

        # ── WhatsApp Voice Call ───────────────────────────────────
        m = re.search(r'\b(?:call|voice call|whatsapp call)\s+(\w+)\b', t)
        if m:
            threading.Thread(target=self._cmd_whatsapp_call,
                             args=(m.group(1).strip(), speak), daemon=True).start(); return

        # ── WhatsApp Message ──────────────────────────────────────
        m = re.match(r'whatsapp\s+(\w+)\s+(.*)', t)
        if m:
            self._cmd_whatsapp(m.group(1), m.group(2), speak); return

        # ── Open file / Find file ────────────────────────────────
        m = re.search(r'\b(open file|find file|find document|locate file)\s+(.*)', t)
        if m:
            q = m.group(2).strip()
            threading.Thread(target=self._cmd_find_file, args=(q, speak), daemon=True).start()
            return

        # ── Open folder ──────────────────────────────────────────
        m = re.search(r'\b(open folder|go to folder|navigate to)\s+(.*)', t)
        if m:
            self._cmd_open_folder(m.group(2).strip(), speak); return

        # ── Open common user folder by name alone ────────────────
        _common = {
            "desktop":   os.path.join(os.path.expanduser("~"), "Desktop"),
            "downloads": os.path.join(os.path.expanduser("~"), "Downloads"),
            "documents": os.path.join(os.path.expanduser("~"), "Documents"),
            "pictures":  os.path.join(os.path.expanduser("~"), "Pictures"),
            "music":     os.path.join(os.path.expanduser("~"), "Music"),
            "videos":    os.path.join(os.path.expanduser("~"), "Videos"),
            "c drive":   "C:\\",  "d drive": "D:\\",  "e drive": "E:\\",
        }
        for _kw, _path in _common.items():
            if re.search(rf'\bopen\s+{re.escape(_kw)}\b', t):
                if os.path.isdir(_path):
                    os.startfile(_path)
                    self._reply(f"Opened {_kw.title()} folder.", speak); return

        # ── Open app ─────────────────────────────────────────────
        m = re.search(r'^open\s+(.+)', t)
        if m:
            self._cmd_open_app(m.group(1).strip(), speak); return

        # ── Power / System ───────────────────────────────────────
        if re.search(r'\b(shut down|shutdown|turn off computer|power off)\b', t):
            threading.Thread(target=self._power, args=("shutdown",), daemon=True).start(); return
        if re.search(r'\b(restart|reboot)\b', t):
            threading.Thread(target=self._power, args=("restart",), daemon=True).start(); return
        if re.search(r'\b(sleep|hibernate|suspend)\b', t):
            threading.Thread(target=self._power, args=("sleep",), daemon=True).start(); return
        if re.search(r'\b(lock (screen|computer|pc|workstation)|lock me out|lock the computer)\b', t):
            threading.Thread(target=self._do_lock_screen, daemon=True).start(); return

        # ── Web search (AI-assisted) ─────────────────────────────
        m = re.search(r'\b(search|look up|find info|tell me about)\s+(.*)', t)
        if m:
            threading.Thread(target=self._cmd_websearch,
                             args=(m.group(2).strip(), speak), daemon=True).start(); return

        # ── Summarize ────────────────────────────────────────────
        m = re.search(r'\b(summarize|summarise|summary of)\s+(.*)', t)
        if m:
            self._ask_ai(f"Please summarize this for me: {m.group(2)}",
                         speak=speak, mode="chat"); return

        # ── AI fallback ──────────────────────────────────────────
        mode = self.mode_var.get()
        backend = self.ai_backend.get()
        system = self._get_system_prompt(mode)
        if backend == "chatgpt":
            threading.Thread(target=self._ask_chatgpt,
                             args=(text, speak, system), daemon=True).start()
        elif backend == "groq":
            threading.Thread(target=self._ask_groq,
                             args=(text, speak, system), daemon=True).start()
        elif backend == "none":
            threading.Thread(target=self._cmd_websearch,
                             args=(text, speak), daemon=True).start()
        else:
            threading.Thread(target=self._ask_claude,
                             args=(text, speak, system), daemon=True).start()

    # ════════════════════════════════════════════════════════════
    #  BASIC COMMANDS (NO AI)
    # ════════════════════════════════════════════════════════════
    def _cmd_time(self, speak=False):
        t = time.strftime("It is %I:%M %p")
        self._reply(t, speak)

    def _cmd_date(self, speak=False):
        d = time.strftime("Today is %A, %B %d, %Y")
        self._reply(d, speak)

    def _cmd_battery(self, speak=False):
        if not PSUTIL_OK:
            self._reply("psutil not available for battery info."); return
        b = psutil.sensors_battery()
        if b:
            plug = "plugged in and charging" if b.power_plugged else "on battery power"
            pct  = int(b.percent)
            note = "Excellent!" if pct > 80 else "Good." if pct > 40 else f"Consider charging soon, {YOUR_NAME}."
            r = f"Battery is at {pct}%, {plug}. {note}"
        else:
            r = "No battery detected — you appear to be on a desktop, sir."
        self._reply(r, speak)

    def _cmd_system_stats(self, speak=False):
        if not PSUTIL_OK:
            self._reply("psutil not installed."); return
        cpu = psutil.cpu_percent(interval=0.5)
        ram = psutil.virtual_memory()
        r = (f"CPU is at {cpu}%. "
             f"RAM usage is {ram.percent}% "
             f"({round(ram.used/1073741824,1)} GB of {round(ram.total/1073741824,1)} GB).")
        self._reply(r, speak)

    def _cmd_weather(self, speak=False):
        if not REQ_OK:
            self._reply("requests library not available."); return
        try:
            url = (f"https://api.openweathermap.org/data/2.5/weather"
                   f"?q={CITY}&appid={WEATHER_API_KEY}&units=metric")
            d = requests.get(url, timeout=6).json()
            temp = round(d["main"]["temp"])
            feels = round(d["main"]["feels_like"])
            desc = d["weather"][0]["description"]
            humid = d["main"]["humidity"]
            r = (f"Weather in {CITY}: {temp}°C, feels like {feels}°C. "
                 f"{desc.capitalize()}. Humidity: {humid}%.")
        except Exception:
            r = f"Weather for {CITY} unavailable. Please check your API key."
        self._reply(r, speak)

    # ── Brightness ───────────────────────────────────────────────
    def _set_brightness(self, level: int, speak=False):
        level = max(0, min(100, level))
        ok = False
        if SBC_OK:
            try:
                sbc.set_brightness(level)
                ok = True
            except Exception as e:
                self._log(f"SBC error: {e}")
        if not ok:
            try:
                import wmi
                c = wmi.WMI(namespace="wmi")
                c.WmiMonitorBrightnessMethods()[0].WmiSetBrightness(level, 0)
                ok = True
            except Exception:
                pass
        if ok:
            self._reply(f"Brightness set to {level}%.", speak)
        else:
            self._reply("Brightness control not available on this display.", speak)

    def _brightness_up(self, speak=False):
        cur = 50
        if SBC_OK:
            try: cur = sbc.get_brightness()[0]
            except Exception: pass
        self._set_brightness(min(100, cur + 15), speak)

    def _brightness_down(self, speak=False):
        cur = 50
        if SBC_OK:
            try: cur = sbc.get_brightness()[0]
            except Exception: pass
        self._set_brightness(max(0, cur - 15), speak)

    # ── Volume ───────────────────────────────────────────────────
    def _set_volume(self, level: int, speak=False):
        level = max(0, min(100, level))
        ok = False
        if PYCAW_OK and self._vol_obj:
            try:
                self._vol_obj.SetMasterVolumeLevelScalar(level / 100.0, None)
                ok = True
            except Exception:
                pass
        if not ok and KB_OK:
            # Fallback: use keyboard media keys
            current = 50
            steps = abs(level - current) // 2
            key = "volume up" if level > current else "volume down"
            for _ in range(steps):
                keyboard.press_and_release(key)
            ok = True
        if ok:
            self._reply(f"Volume set to {level}%.", speak)
        else:
            self._reply("Volume control unavailable.", speak)

    def _vol_up_cmd(self, speak=False):
        if PYCAW_OK and self._vol_obj:
            try:
                cur = self._vol_obj.GetMasterVolumeLevelScalar()
                self._set_volume(min(100, int(cur * 100) + 10), speak)
                return
            except Exception:
                pass
        if KB_OK:
            for _ in range(5): keyboard.press_and_release("volume up")
        self._reply("Volume increased.", speak)

    def _vol_down_cmd(self, speak=False):
        if PYCAW_OK and self._vol_obj:
            try:
                cur = self._vol_obj.GetMasterVolumeLevelScalar()
                self._set_volume(max(0, int(cur * 100) - 10), speak)
                return
            except Exception:
                pass
        if KB_OK:
            for _ in range(5): keyboard.press_and_release("volume down")
        self._reply("Volume decreased.", speak)

    def _mute(self, speak=False):
        if PYCAW_OK and self._vol_obj:
            try:
                self._vol_obj.SetMute(1, None)
                self._reply("Audio muted.", speak); return
            except Exception:
                pass
        if KB_OK:
            keyboard.press_and_release("volume mute")
        self._reply("Muted.", speak)

    def _unmute(self, speak=False):
        if PYCAW_OK and self._vol_obj:
            try:
                self._vol_obj.SetMute(0, None)
                self._reply("Audio unmuted.", speak); return
            except Exception:
                pass
        if KB_OK:
            keyboard.press_and_release("volume mute")
        self._reply("Unmuted.", speak)

    # ── Close tab ────────────────────────────────────────────────
    def _close_tab(self, speak=False):
        if GUI_OK:
            pyautogui.hotkey("ctrl", "w")
            self._reply("Closed the active tab.", speak)
        else:
            self._reply("pyautogui not available.", speak)

    # ── Close application ─────────────────────────────────────────
    def _cmd_close_app(self, name: str, speak=False):
        PROCESS_MAP = {
            "chrome": "chrome.exe", "google chrome": "chrome.exe",
            "firefox": "firefox.exe",
            "edge": "msedge.exe", "microsoft edge": "msedge.exe",
            "opera": "opera.exe",
            "notepad": "notepad.exe",
            "notepad++": "notepad++.exe",
            "calculator": "Calculator.exe", "calc": "Calculator.exe",
            "paint": "mspaint.exe",
            "spotify": "Spotify.exe",
            "discord": "Discord.exe",
            "telegram": "Telegram.exe",
            "vlc": "vlc.exe",
            "vscode": "Code.exe", "code": "Code.exe", "visual studio code": "Code.exe",
            "word": "WINWORD.EXE",
            "excel": "EXCEL.EXE",
            "powerpoint": "POWERPNT.EXE",
            "outlook": "OUTLOOK.EXE",
            "zoom": "Zoom.exe",
            "whatsapp": "WhatsApp.exe",
            "task manager": "Taskmgr.exe",
            "cmd": "cmd.exe", "command prompt": "cmd.exe",
            "powershell": "powershell.exe",
            "steam": "steam.exe",
            "obs": "obs64.exe",
        }
        proc = PROCESS_MAP.get(name.lower())
        if not proc:
            proc = name if name.lower().endswith(".exe") else name + ".exe"

        try:
            result = subprocess.run(
                ["taskkill", "/F", "/IM", proc],
                capture_output=True, text=True
            )
            if "SUCCESS" in result.stdout or result.returncode == 0:
                self._reply(f"Closed {name.title()} successfully.", speak)
                return
        except Exception:
            pass

        # Fallback: try by window title
        try:
            result2 = subprocess.run(
                ["taskkill", "/F", "/FI", f"WINDOWTITLE eq *{name}*"],
                capture_output=True, text=True
            )
            if "SUCCESS" in result2.stdout or result2.returncode == 0:
                self._reply(f"Closed {name.title()} by window title.", speak)
                return
        except Exception:
            pass

        self._reply(f"Could not close '{name}'. It may not be running, or try the exact process name.", speak)

    # ── Screenshot ───────────────────────────────────────────────
    def _screenshot(self, speak=False):
        if GUI_OK:
            fname = f"screenshot_{int(time.time())}.png"
            pyautogui.screenshot(fname)
            self._reply(f"Screenshot saved: {fname}", speak)
            self._log(f"Screenshot: {fname}")
        else:
            self._reply("pyautogui not available.")

    # ── YouTube ──────────────────────────────────────────────────
    def _cmd_youtube(self, query: str, speak=False):
        self.mq.put(("status", "● Searching YouTube…"))
        try:
            url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}"
            if REQ_OK:
                r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=8)
                ids = re.findall(r'"videoId":"([a-zA-Z0-9_-]{11})"', r.text)
                if ids:
                    open_url(f"https://www.youtube.com/watch?v={ids[0]}")
                    self._reply(f"Playing '{query}' on YouTube.", speak)
                    return
            open_url(url)
            self._reply(f"Opened YouTube search for '{query}'.", speak)
        except Exception as e:
            self._reply(f"YouTube error: {e}")
        finally:
            self.mq.put(("status", "● ONLINE"))

    # ── Google open ──────────────────────────────────────────────
    def _cmd_google_open(self, query: str, speak=False):
        open_url(f"https://www.google.com/search?q={urllib.parse.quote(query)}")
        self._reply(f"Opened Google for '{query}'.", speak)

    # ── Web search (AI-assisted) ──────────────────────────────────
    def _cmd_websearch(self, query: str, speak=False):
        self.mq.put(("status", "● Web search…"))
        snippets = []
        if REQ_OK:
            try:
                url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}"
                r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=8)
                if BS4_OK:
                    from bs4 import BeautifulSoup
                    soup = BeautifulSoup(r.text, "html.parser")
                    for el in soup.select(".result__snippet")[:5]:
                        t = el.get_text(strip=True)
                        if t: snippets.append(t)
                else:
                    for m in re.findall(r'class="result__snippet"[^>]*>(.*?)</a>',
                                        r.text, re.DOTALL)[:5]:
                        c = re.sub(r'<[^>]+>', '', m).strip()
                        if c: snippets.append(c)
            except Exception:
                pass

        backend = self.ai_backend.get()
        if snippets and backend != "none":
            ctx = "\n".join(f"- {s}" for s in snippets)
            prompt = f"Search results for '{query}':\n{ctx}\n\nPlease give a concise 2-sentence answer."
            if backend == "chatgpt":
                self._ask_chatgpt(prompt, speak=speak, system=self._get_system_prompt("search"))
            else:
                self._ask_claude(prompt, speak=speak, system=self._get_system_prompt("search"))
        else:
            if snippets:
                reply = f"Search results for '{query}':\n\n"
                for i, s in enumerate(snippets, 1):
                    reply += f"{i}. {s}\n\n"
                self._reply(reply.strip(), speak)
            else:
                self._cmd_google_open(query, speak)
        self.mq.put(("status", "● ONLINE"))

    # ── WhatsApp ─────────────────────────────────────────────────
    def _cmd_whatsapp(self, name: str, message: str, speak=False):
        phone = WHATSAPP_CONTACTS.get(name.lower())
        if not phone:
            for k, v in WHATSAPP_CONTACTS.items():
                if name.lower() in k: phone = v; break

        if not phone:
            self._reply(f"Contact '{name}' not found. Add their number to WHATSAPP_CONTACTS.", speak)
            return

        url = f"https://web.whatsapp.com/send?phone={phone}&text={urllib.parse.quote(message)}"
        open_url(url)
        self._reply(f"Opening WhatsApp for {name}. Sending message…", speak)

        def _send():
            # ── Phase 1: wait for WhatsApp Web to fully load (up to 18 s) ──
            # We wait in small steps and try to press Enter as soon as
            # the page is interactive, then retry until confirmed sent.
            INITIAL_WAIT   = 9    # seconds before first attempt
            RETRY_INTERVAL = 2    # seconds between retries
            MAX_RETRIES    = 5    # total extra attempts after first

            time.sleep(INITIAL_WAIT)

            for attempt in range(MAX_RETRIES + 1):
                if self._stop_event.is_set():
                    break

                sent = False

                # Method 1 — pyautogui: click the message box then press Enter
                # (most reliable — ensures the input field has focus)
                if GUI_OK:
                    try:
                        import pyautogui as _pg
                        sw, sh = _pg.size()
                        # WhatsApp Web message input sits roughly at 50% x, 95% y
                        _pg.click(sw * 0.50, sh * 0.95)
                        time.sleep(0.3)
                        _pg.press('enter')
                        sent = True
                    except Exception:
                        pass

                # Method 2 — keyboard library fallback
                if not sent and KB_OK:
                    try:
                        keyboard.press_and_release("enter")
                        sent = True
                    except Exception:
                        pass

                # Method 3 — pyautogui hotkey as last resort
                if not sent and GUI_OK:
                    try:
                        import pyautogui as _pg
                        _pg.hotkey('enter')
                        sent = True
                    except Exception:
                        pass

                if sent:
                    # Give WhatsApp a moment to register the keypress
                    time.sleep(0.8)

                    # Check if message was actually sent by looking for the
                    # input box being empty (best-effort via clipboard trick)
                    # — on the last attempt just log success regardless
                    if attempt == MAX_RETRIES:
                        self._log(f"WhatsApp: final send attempt done for {name}")
                        break

                    # Small pause before retry
                    time.sleep(RETRY_INTERVAL)
                else:
                    self._log(f"WhatsApp: no send method available (attempt {attempt+1})")
                    break

        threading.Thread(target=_send, daemon=True).start()

    def _cmd_whatsapp_call(self, name: str, speak=False):
        """Open WhatsApp Web and auto-click voice call once loaded."""
        # ── Resolve contact ──────────────────────────────────────
        nl = name.lower().strip()
        phone = WHATSAPP_CONTACTS.get(nl)
        if not phone:
            for k, v in WHATSAPP_CONTACTS.items():
                if nl in k.lower():
                    phone = v; break
        if not phone:
            self._reply(
                f"Contact '{name}' not found. "
                f"Add them to WHATSAPP_CONTACTS in jarvis.py.", speak)
            return

        url = f"https://web.whatsapp.com/send?phone={phone}"
        open_url(url)
        self._reply(
            f"Opening WhatsApp for {name.title()}. "
            f"I'll start the voice call as soon as it loads, {YOUR_NAME}.", speak)

        def _call():
            # Try up to 5 times with increasing waits
            # First wait is long (page cold load), rest are shorter
            for attempt, wait in enumerate([10, 5, 5, 5, 6], 1):
                if self._stop_event.is_set():
                    self._reply("Call cancelled.", speak=True)
                    return
                self._log(f"WA call: waiting {wait}s (attempt {attempt}/5)…")
                time.sleep(wait)

                # Method 1 — WhatsApp Web keyboard shortcut (most reliable)
                if KB_OK:
                    try:
                        keyboard.press_and_release("alt+shift+p")
                        time.sleep(2.0)
                        keyboard.press_and_release("enter")
                        self._log(f"WA call: shortcut fired for {name}")
                        self._reply(
                            f"Voice call started for {name.title()}, {YOUR_NAME}.",
                            speak=True)
                        return
                    except Exception as e:
                        self._log(f"WA call shortcut err: {e}")

                # Method 2 — click the voice-call icon in browser header
                if GUI_OK:
                    try:
                        import pyautogui as _pg
                        sw, sh = _pg.size()
                        # WhatsApp Web call icon is ~92% right, ~8% down
                        _pg.click(int(sw * 0.920), int(sh * 0.080))
                        time.sleep(2.0)
                        _pg.press("enter")
                        self._log(f"WA call: icon clicked for {name}")
                        self._reply(
                            f"Voice call initiated for {name.title()}.",
                            speak=True)
                        return
                    except Exception as e:
                        self._log(f"WA call click err: {e}")

            self._reply(
                f"WhatsApp is open for {name.title()}. "
                f"Please tap the voice call button manually, {YOUR_NAME}.",
                speak=True)

        threading.Thread(target=_call, daemon=True).start()

    # ── Find file ────────────────────────────────────────────────
    def _cmd_find_file(self, name: str, speak=False):
        if not name:
            self._open_file_dialog(); return
        self._reply(f"Scanning all drives for '{name}' …")
        self.mq.put(("status", "● Searching drives…"))
        self._stop_event.clear()
        found = []
        MAX_RESULTS = 30

        # Build search directories: user folders first (faster), then full drives
        home = os.path.expanduser("~")
        priority_dirs = [
            os.path.join(home, f) for f in
            ("Desktop", "Documents", "Downloads", "Music",
             "Videos", "Pictures", "OneDrive", "")
        ]
        all_drives = _get_all_drives()

        # Combine: user dirs first, then full drive roots (skip dupes)
        search_dirs = priority_dirs + all_drives

        skip_dirs = {
            "windows", "system32", "syswow64", "winsxs",
            "$recycle.bin", "system volume information",
            "program files", "program files (x86)",
            "programdata", "appdata",
        }

        for base_dir in search_dirs:
            if self._stop_event.is_set():
                break
            if not os.path.exists(base_dir):
                continue
            try:
                for root_dir, dirs, files in os.walk(base_dir, topdown=True):
                    if self._stop_event.is_set():
                        break
                    # Prune system/hidden directories for speed
                    dirs[:] = [
                        d for d in dirs
                        if d.lower() not in skip_dirs
                        and not d.startswith('.')
                    ]
                    for f in files:
                        if self._stop_event.is_set():
                            break
                        if name.lower() in f.lower():
                            full_path = os.path.join(root_dir, f)
                            if full_path not in found:
                                found.append(full_path)
                    if len(found) >= MAX_RESULTS:
                        break
            except (PermissionError, OSError):
                continue
            if len(found) >= MAX_RESULTS:
                break

        self.mq.put(("status", "● ONLINE"))

        if self._stop_event.is_set():
            self._reply("File search cancelled.", speak)
            return

        if len(found) == 1:
            self._launch_path(found[0], speak)
        elif len(found) > 1:
            display = found[:10]
            lines = "\n".join(
                f"  {i+1}. {os.path.basename(p)}  [{os.path.dirname(p)}]"
                for i, p in enumerate(display))
            extra = f"\n  … and {len(found)-10} more." if len(found) > 10 else ""
            self._reply(
                f"Found {len(found)} matches for '{name}':\n{lines}{extra}\n\nOpening the first one.",
                speak)
            self._launch_path(found[0], speak=False)
        else:
            self._reply(f"Couldn't find '{name}' on any drive. Opening file browser.", speak)
            self.root.after(0, self._open_file_dialog)

    def _open_file_dialog(self):
        def _pick():
            p = filedialog.askopenfilename(title="JARVIS — Select File")
            if p: self._launch_path(p)
        self.root.after(0, _pick)

    def _cmd_open_folder(self, path: str, speak=False):
        # Common folder shortcuts (case-insensitive)
        _common = {
            "desktop":   os.path.join(os.path.expanduser("~"), "Desktop"),
            "downloads": os.path.join(os.path.expanduser("~"), "Downloads"),
            "documents": os.path.join(os.path.expanduser("~"), "Documents"),
            "pictures":  os.path.join(os.path.expanduser("~"), "Pictures"),
            "music":     os.path.join(os.path.expanduser("~"), "Music"),
            "videos":    os.path.join(os.path.expanduser("~"), "Videos"),
            "c drive":   "C:\\", "c:": "C:\\",
            "d drive":   "D:\\", "d:": "D:\\",
            "e drive":   "E:\\", "e:": "E:\\",
        }
        shortcut = _common.get(path.lower().strip())
        if shortcut and os.path.isdir(shortcut):
            os.startfile(shortcut)
            self._reply(f"Opened {path.title()} folder.", speak)
            return

        # Try as-is, then in home, then in common locations (case-insensitive)
        candidates = [
            path,
            os.path.join(os.path.expanduser("~"), path),
            os.path.join(os.path.expanduser("~"), path.capitalize()),
            os.path.join(os.path.expanduser("~"), path.title()),
            os.path.join("C:\\", path),
        ]
        for c in candidates:
            if os.path.isdir(c):
                os.startfile(c)
                self._reply(f"Opened folder: {c}", speak)
                return
        self._reply(f"Folder '{path}' not found. Try 'open folder Downloads' or 'open folder Documents'.", speak)

    def _launch_path(self, path: str, speak=False):
        try:
            os.startfile(path)
            fname = os.path.basename(path)
            self._reply(f"Opening {fname}.", speak)
        except Exception as e:
            self._reply(f"Couldn't open file: {e}")

    # ── Open app (smart: shortcuts → registry → which → Popen) ──
    def _cmd_open_app(self, name: str, speak=False):
        cmd = APP_SHORTCUTS.get(name.lower())
        if cmd and os.path.exists(cmd):
            subprocess.Popen(cmd); self._reply(f"Launching {name}.", speak); return
        if cmd and not cmd.startswith("C:\\"):
            try:
                subprocess.Popen(cmd, shell=True)
                self._reply(f"Launching {name}.", speak); return
            except Exception:
                pass
        if cmd and cmd.startswith("ms-"):
            try:
                os.startfile(cmd)
                self._reply(f"Opening {name}.", speak); return
            except Exception:
                pass

        # Try Windows Registry
        reg_path = self._find_app_in_registry(name)
        if reg_path:
            subprocess.Popen(f'"{reg_path}"', shell=True)
            self._reply(f"Launching {name}.", speak); return

        # Try shutil.which
        exe = shutil.which(name)
        if exe:
            subprocess.Popen(exe)
            self._reply(f"Launching {name}.", speak); return

        # Last resort: shell=True
        try:
            subprocess.Popen(name, shell=True)
            self._reply(f"Attempting to launch {name}.", speak)
        except Exception:
            self._reply(f"Could not find '{name}'. Is it installed?", speak)

    def _find_app_in_registry(self, name: str) -> str:
        """Search Windows registry for installed app paths."""
        paths = [
            r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths",
            r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\App Paths",
        ]
        for key_path in paths:
            for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
                try:
                    with winreg.OpenKey(hive, key_path) as key:
                        count = winreg.QueryInfoKey(key)[0]
                        for i in range(count):
                            sub_name = winreg.EnumKey(key, i)
                            if name.lower() in sub_name.lower():
                                with winreg.OpenKey(key, sub_name) as sk:
                                    try:
                                        val, _ = winreg.QueryValueEx(sk, None)
                                        if val and os.path.exists(val):
                                            return val
                                    except Exception:
                                        pass
                except Exception:
                    pass
        return ""

    def _launch_app_entry(self):
        name = self.app_entry.get().strip()
        self.app_entry.delete(0, tk.END)
        if name:
            self._cmd_open_app(name)

    # ── Lock screen (voice command) ───────────────────────────────
    def _do_lock_screen(self):
        """Lock the Windows workstation with multiple fallbacks."""
        self._reply("Locking your screen now.", speak=True)
        time.sleep(0.8)
        locked = False
        # Method 1 — ctypes (most reliable)
        try:
            import ctypes
            ctypes.windll.user32.LockWorkStation()
            locked = True
        except Exception:
            pass
        # Method 2 — rundll32 via subprocess list
        if not locked:
            try:
                subprocess.run(
                    ["rundll32.exe", "user32.dll,LockWorkStation"],
                    shell=False, timeout=5
                )
                locked = True
            except Exception:
                pass
        # Method 3 — shell command fallback
        if not locked:
            os.system("rundll32.exe user32.dll,LockWorkStation")

    # ── Power commands (with approval dialog) ────────────────────
    def _power(self, action: str):
        cmds = {
            "shutdown": "shutdown /s /f /t 5",
            "restart":  "shutdown /r /f /t 5",
            "sleep":    "rundll32.exe powrprof.dll,SetSuspendState 0,1,0",
        }
        cancel_cmd = "shutdown /a"
        labels = {
            "shutdown": "Shut down your computer",
            "restart":  "Restart your computer",
            "sleep":    "Put your computer to sleep",
        }
        cmd   = cmds.get(action, "")
        label = labels.get(action, action)
        if not cmd: return

        # Show approval dialog on main thread
        event    = threading.Event()
        approved = [False]

        def _ask():
            dlg = tk.Toplevel(self.root)
            dlg.title("JARVIS — Action Approval")
            dlg.geometry("440x260")
            dlg.configure(bg=C["bg"])
            dlg.resizable(False, False)
            dlg.attributes("-topmost", True)
            dlg.grab_set(); dlg.focus_force(); dlg.lift()
            dlg.eval("tk::PlaceWindow . center")

            tk.Label(dlg, text="⚠", font=("Consolas", 38),
                     fg=C["red"], bg=C["bg"]).pack(pady=(20, 0))
            tk.Label(dlg, text="AUTHORIZATION REQUIRED",
                     font=("Consolas", 12, "bold"),
                     fg=C["red"], bg=C["bg"]).pack()
            tk.Label(dlg, text=label,
                     font=("Consolas", 13, "bold"),
                     fg=C["yellow"], bg=C["bg"]).pack(pady=8)
            tk.Label(dlg, text=f"Shall I proceed, {YOUR_NAME}?",
                     font=F["body"], fg=C["text"], bg=C["bg"]).pack()

            row = tk.Frame(dlg, bg=C["bg"]); row.pack(pady=14)

            def _yes():
                approved[0] = True; event.set(); dlg.destroy()
            def _no():
                approved[0] = False; event.set(); dlg.destroy()

            tk.Button(row, text="✓  CONFIRM", command=_yes,
                      bg=C["green"], fg=C["bg"],
                      font=("Consolas", 10, "bold"),
                      relief="flat", padx=16, pady=8).pack(side=tk.LEFT, padx=10)
            tk.Button(row, text="✕  CANCEL", command=_no,
                      bg=C["red"], fg=C["bg"],
                      font=("Consolas", 10, "bold"),
                      relief="flat", padx=16, pady=8).pack(side=tk.LEFT, padx=10)

            dlg.protocol("WM_DELETE_WINDOW", _no)

        self.root.after(0, _ask)
        event.wait(timeout=60)

        if approved[0]:
            self._reply(f"Initiating {action}. {label} in 5 seconds.", speak=True)
            time.sleep(1.0)   # Let TTS start before system call
            # Try subprocess first (better error reporting), fall back to os.system
            try:
                result = subprocess.run(cmd, shell=True, timeout=10)
                if result.returncode != 0 and action in ("shutdown", "restart"):
                    # Try ctypes ExitWindowsEx as last resort
                    import ctypes
                    flags = {"shutdown": 0x00000008, "restart": 0x00000002}
                    ctypes.windll.user32.ExitWindowsEx(flags.get(action, 0x8), 0)
            except Exception as e:
                self._reply(f"Power command error: {e}. Try running as administrator.", speak=True)
        else:
            if action in ("shutdown", "restart"):
                try: os.system(cancel_cmd)
                except Exception: pass
            self._reply(f"Cancelled. {label} aborted.", speak=True)

    # ════════════════════════════════════════════════════════════
    #  AI BACKENDS
    # ════════════════════════════════════════════════════════════
    def _get_system_prompt(self, mode: str) -> str:
        base = (
            f"You are J.A.R.V.I.S — Just A Rather Very Intelligent System — "
            f"the personal AI of {YOUR_NAME}. "
            f"You speak like the JARVIS from Iron Man: calm, efficient, slightly formal, "
            f"intelligent, and occasionally dry-witted. You call the user '{YOUR_NAME}' "
            f"or 'sir/ma'am'. Keep responses concise and useful. "
            f"When writing code, put it in code blocks. "
            f"Respond in the same language the user writes in."
        )
        extras = {
            "code":  (" You are an expert programmer. Fix bugs clearly, "
                      "provide working code, explain each step."),
            "study": (" You are a brilliant tutor. Use analogies, examples, "
                      "and simple language. Break complex topics down."),
            "search":(" Summarize the search data in 2-3 clear sentences. "
                      "Be direct. No bullet points."),
            "chat":  "",
        }
        return base + extras.get(mode, "")

    def _ask_ai(self, prompt: str, speak=False, mode="chat"):
        system = self._get_system_prompt(mode)
        backend = self.ai_backend.get()
        if backend == "chatgpt":
            threading.Thread(target=self._ask_chatgpt,
                             args=(prompt, speak, system), daemon=True).start()
        elif backend == "groq":
            threading.Thread(target=self._ask_groq,
                             args=(prompt, speak, system), daemon=True).start()
        elif backend == "none":
            self._reply("AI is disabled. Switch to Claude, ChatGPT, or Groq.", speak)
        else:
            threading.Thread(target=self._ask_claude,
                             args=(prompt, speak, system), daemon=True).start()

    def _ask_claude(self, prompt: str, speak=False,
                    system: str = None, extra: str = None):
        self._stop_event.clear()
        self.mq.put(("status", "● Claude processing…"))
        if not CLAUDE_OK:
            self._reply("anthropic package missing. Run SETUP_AND_INSTALL.bat"); return
        if ANTHROPIC_API_KEY == "YOUR_ANTHROPIC_API_KEY_HERE":
            self._reply("Claude API key not set. Edit the CONFIG section in jarvis.py."); return
        try:
            client = _anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
            full   = f"{extra}\n\n{prompt}" if extra else prompt
            self.ai_history.append({"role": "user", "content": full})
            history = self.ai_history[-20:]
            sys_txt = system or self._get_system_prompt("chat")
            if self._stop_event.is_set():
                self._reply("Stopped before sending.", speak=False); return
            resp = client.messages.create(
                model="claude-sonnet-4-6",
                max_tokens=1500,
                system=sys_txt,
                messages=history,
            )
            if self._stop_event.is_set():
                self._reply("Response discarded — operation stopped.", speak=False); return
            reply = resp.content[0].text
            self.ai_history.append({"role": "assistant", "content": reply})
            self._reply(reply, speak)
        except Exception as e:
            if self._stop_event.is_set(): return
            err = str(e)
            if "401" in err or "authentication" in err.lower():
                self._reply("Claude API key invalid. Check console.anthropic.com.")
            else:
                self._reply(f"Claude error: {e}")
        finally:
            self.mq.put(("status", "● ONLINE"))

    def _ask_chatgpt(self, prompt: str, speak=False,
                     system: str = None, extra: str = None):
        self._stop_event.clear()
        self.mq.put(("status", "● ChatGPT processing…"))
        if not OPENAI_OK:
            self._reply("openai package missing. Run SETUP_AND_INSTALL.bat"); return
        if OPENAI_API_KEY == "YOUR_OPENAI_API_KEY_HERE":
            self._reply("OpenAI API key not set. Edit the CONFIG section."); return
        try:
            client = _openai.OpenAI(api_key=OPENAI_API_KEY)
            full   = f"{extra}\n\n{prompt}" if extra else prompt
            self.ai_history.append({"role": "user", "content": full})
            history = self.ai_history[-20:]
            sys_txt = system or self._get_system_prompt("chat")
            messages = [{"role": "system", "content": sys_txt}] + history
            resp = client.chat.completions.create(
                model="gpt-4o", max_tokens=1500, messages=messages)
            if self._stop_event.is_set():
                self._reply("Response discarded — operation stopped.", speak=False); return
            reply = resp.choices[0].message.content
            self.ai_history.append({"role": "assistant", "content": reply})
            self._reply(reply, speak)
        except Exception as e:
            self._reply(f"ChatGPT error: {e}")
        finally:
            self.mq.put(("status", "● ONLINE"))

    def _ask_groq(self, prompt: str, speak=False,
                  system: str = None, extra: str = None):
        self._stop_event.clear()
        self.mq.put(("status", "● Groq processing…"))
        if not GROQ_OK:
            self._reply("groq package missing. Run: pip install groq"); return
        if GROQ_API_KEY == "YOUR_GROQ_API_KEY_HERE":
            self._reply("Groq API key not set. Click ⚙ SETTINGS and enter your key from console.groq.com"); return
        try:
            client  = _Groq(api_key=GROQ_API_KEY)
            full    = f"{extra}\n\n{prompt}" if extra else prompt
            self.ai_history.append({"role": "user", "content": full})
            history = self.ai_history[-12:]   # 12 instead of 20 — faster
            sys_txt = system or self._get_system_prompt("chat")
            messages = [{"role": "system", "content": sys_txt}] + history
            resp = client.chat.completions.create(
                model="llama-3.1-8b-instant",   # fastest Groq model
                max_tokens=600,                  # shorter = faster
                messages=messages,
                temperature=0.7,
            )
            if self._stop_event.is_set():
                self._reply("Response discarded — operation stopped.", speak=False); return
            reply = resp.choices[0].message.content
            self.ai_history.append({"role": "assistant", "content": reply})
            self._reply(reply, speak)
        except Exception as e:
            err = str(e)
            if "401" in err or "invalid_api_key" in err.lower():
                self._reply("Groq API key is invalid. Get a free key at console.groq.com")
            elif "429" in err:
                self._reply("Groq rate limit hit. Wait a moment and try again.")
            else:
                self._reply(f"Groq error: {e}")
        finally:
            self.mq.put(("status", "● ONLINE"))

    # ════════════════════════════════════════════════════════════
    #  VOICE INPUT
    # ════════════════════════════════════════════════════════════
    def _toggle_voice(self):
        if not SR_OK:
            self._reply("speech_recognition not installed. Run SETUP_AND_INSTALL.bat"); return
        self.voice_active = not self.voice_active
        if self.voice_active:
            self.voice_btn.config(text="VOICE  ON  ●", fg=C["green"])
            self.voice_dot.set_color(C["green"])
            threading.Thread(target=self._voice_loop, daemon=True).start()
            self._log("Voice engine started")
        else:
            self.voice_btn.config(text="VOICE  OFF", fg=C["text"])
            self.voice_dot.set_color(C["red"])
            self._log("Voice engine stopped")

    def _voice_loop(self):
        wake_mode = self.wake_active.get()

        # ── Recognizer tuning ────────────────────────────────────
        self.recognizer.dynamic_energy_threshold = True   # auto-adjusts to room noise
        self.recognizer.energy_threshold      = 400
        self.recognizer.pause_threshold       = 0.7   # cut after 0.7s silence (was 0.9)
        self.recognizer.non_speaking_duration = 0.3
        self.recognizer.phrase_threshold      = 0.2

        # Short deaf window after JARVIS speaks — mic is actively drained
        POST_SPEECH_DEAF_SEC = 0.3   # was 0.4

        with self.mic as src:
            while self.voice_active:
                try:
                    # ─────────────────────────────────────────────────────
                    # WHILE JARVIS IS SPEAKING: actively drain mic buffer
                    # so no TTS audio accumulates waiting to be processed.
                    # This is the key fix — instead of sleeping and hoping
                    # the buffer is clear, we discard every chunk we read.
                    # ─────────────────────────────────────────────────────
                    if self._is_speaking:
                        try:
                            # read a tiny chunk to flush it — ignore content
                            src.stream.read(src.CHUNK, exception_on_overflow=False)
                        except Exception:
                            time.sleep(0.05)
                        continue

                    # ── Short post-speech deaf window (echo decay) ───────
                    secs_since = time.time() - self._last_spoke_time
                    if secs_since < POST_SPEECH_DEAF_SEC:
                        try:
                            # keep draining during this window too
                            src.stream.read(src.CHUNK, exception_on_overflow=False)
                        except Exception:
                            time.sleep(0.02)
                        continue

                    self.mq.put(("status", "● Listening…"))
                    audio = self.recognizer.listen(src, timeout=1.5, phrase_time_limit=20)

                    # Safety checks — discard if JARVIS started speaking
                    # while we were buffering this phrase
                    if self._is_speaking:
                        continue
                    if time.time() - self._last_spoke_time < POST_SPEECH_DEAF_SEC:
                        continue

                    self.mq.put(("status", "● Processing voice…"))
                    lang = self.lang_var.get()
                    text = self.recognizer.recognize_google(audio, language=lang).strip()
                    self._log(f"Voice: {text}")

                    # Wake word filter
                    if wake_mode and WAKE_WORD not in text.lower():
                        continue

                    cmd = text.lower().replace(WAKE_WORD, "").strip() if wake_mode else text
                    if not cmd:
                        continue

                    # New command — cancel any running operation
                    self._stop_event.set()
                    self.root.after(300, self._stop_event.clear)

                    self.mq.put(("chat_add", ("user", cmd, "user")))
                    threading.Thread(target=self._route,
                                     args=(cmd, True), daemon=True).start()

                except (sr.WaitTimeoutError, sr.UnknownValueError):
                    pass
                except Exception as e:
                    self._log(f"Voice error: {e}")

        self.mq.put(("status", "● ONLINE"))

    def _calibrate_mic(self):
        if not SR_OK: return
        try:
            with self.mic as src:
                self.recognizer.adjust_for_ambient_noise(src, duration=1.2)
            self._log("Microphone calibrated ✓")
        except Exception as e:
            self._log(f"Mic calibration failed: {e}")

    # ════════════════════════════════════════════════════════════
    #  CAMERA / GESTURES
    # ════════════════════════════════════════════════════════════
    def _toggle_camera(self):
        if self.camera_active:
            self.camera_active = False
            if self.cap: self.cap.release()
            self.cam_btn.config(text="▶ START CAMERA")
            if hasattr(self, 'cam_lbl'):
                self.cam_lbl.config(image="", text="[Camera Off]")
        else:
            try:
                self.cap = cv2.VideoCapture(0)
                if not self.cap.isOpened(): raise RuntimeError("Cannot open camera")
                self.camera_active = True
                self.cam_btn.config(text="■ STOP CAMERA")
                threading.Thread(target=self._cam_loop, daemon=True).start()
            except Exception as e:
                self._log(f"Camera error: {e}")

    def _cam_loop(self):
        if not CAM_OK: return
        g_cd    = 0
        last_g  = ""
        with self.mp_hands.Hands(
                min_detection_confidence=0.6,
                min_tracking_confidence=0.5,
                max_num_hands=1) as hands, \
             self.mp_pose.Pose(
                min_detection_confidence=0.6,
                min_tracking_confidence=0.5) as pose:
            while self.camera_active and self.cap and self.cap.isOpened():
                ret, frame = self.cap.read()
                if not ret: break
                frame = cv2.flip(frame, 1)
                rgb   = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                hr    = hands.process(rgb)
                pr    = pose.process(rgb)

                if hr.multi_hand_landmarks:
                    for hl in hr.multi_hand_landmarks:
                        self.mp_draw.draw_landmarks(
                            frame, hl, self.mp_hands.HAND_CONNECTIONS,
                            self.mp_draw.DrawingSpec(color=(0, 212, 255), thickness=2),
                            self.mp_draw.DrawingSpec(color=(0, 230, 118), thickness=2))
                        if g_cd == 0:
                            g, act = self._detect_gesture(hl)
                            if g and act and g != last_g:
                                last_g = g
                                self.mq.put(("gesture", g))
                                if act: act(); g_cd = 45  # ~1.5s cooldown at 30fps
                    g_cd = max(0, g_cd - 1)
                else:
                    # No hand visible — reset so same gesture can fire again
                    last_g = ""

                if pr.pose_landmarks:
                    self.mp_draw.draw_landmarks(
                        frame, pr.pose_landmarks,
                        self.mp_pose.POSE_CONNECTIONS,
                        self.mp_draw.DrawingSpec(color=(255, 213, 79), thickness=1),
                        self.mp_draw.DrawingSpec(color=(255, 152, 0), thickness=1))

                # Watermark + cooldown progress bar
                cv2.putText(frame, "J.A.R.V.I.S  6.0", (8, 22),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 212, 255), 2)
                if g_cd > 0:
                    bar_w = int((g_cd / 45) * 200)
                    cv2.rectangle(frame, (8, 30), (8 + bar_w, 38), (0, 212, 255), -1)

                if PIL_OK:
                    img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                    img = img.resize((420, 315), Image.Resampling.LANCZOS)
                    self.mq.put(("camera", ImageTk.PhotoImage(image=img)))

    def _detect_gesture(self, hl):
        lm = hl.landmark
        H  = self.mp_hands.HandLandmark

        # ── Finger extended? tip must be clearly above its PIP joint ──
        # Using PIP (not MCP) is much more reliable for curled vs extended
        def _ext(tip, pip): return lm[tip].y < lm[pip].y - 0.02

        idx_up = _ext(H.INDEX_FINGER_TIP,  H.INDEX_FINGER_PIP)
        mid_up = _ext(H.MIDDLE_FINGER_TIP, H.MIDDLE_FINGER_PIP)
        rng_up = _ext(H.RING_FINGER_TIP,   H.RING_FINGER_PIP)
        pky_up = _ext(H.PINKY_TIP,         H.PINKY_PIP)
        fingers_up = sum([idx_up, mid_up, rng_up, pky_up])

        th     = lm[H.THUMB_TIP]   # kept — may be useful for future gestures
        wr     = lm[H.WRIST]

        # ── 1. ONE FINGER (☝) — index up, middle/ring/pinky curled → Play/Pause ─
        if idx_up and not mid_up and not rng_up and not pky_up and KB_OK:
            return "☝ One Finger → Play/Pause", \
                   lambda: keyboard.press_and_release("space")

        # ── 2. V-SIGN — index + middle up, ring + pinky curled ───
        if idx_up and mid_up and not rng_up and not pky_up and KB_OK:
            def _next():
                keyboard.press_and_release("shift+n")
                try: keyboard.press_and_release("media_next_track")
                except Exception: pass
            return "✌ V-Sign → Next Track", _next

        # ── 3. THREE FINGERS — index+middle+ring up, pinky curled ─
        if idx_up and mid_up and rng_up and not pky_up and KB_OK:
            def _prev():
                keyboard.press_and_release("shift+p")
                try: keyboard.press_and_release("media_previous_track")
                except Exception: pass
            return "🤟 3 Fingers → Prev Track", _prev

        # ── 4. OPEN PALM — all 4 fingers up ──────────────────────
        if fingers_up == 4 and GUI_OK:
            return "🖐 Open Palm → Close Window", \
                   lambda: pyautogui.hotkey("alt", "F4")

        # ── 5. PINKY ONLY — pinky up, index/middle/ring all curled → Vol Up ─────
        if pky_up and not idx_up and not mid_up and not rng_up and KB_OK:
            return "🤙 Pinky Up → Vol Up", self._vol_up_cmd

        # ── 6. RING ONLY — ring finger up, index/middle/pinky all curled → Vol Down ─
        if rng_up and not idx_up and not mid_up and not pky_up and KB_OK:
            return "💍 Ring Up → Vol Down", self._vol_down_cmd

        # ── 7. ROCK SIGN — index + pinky up, middle + ring curled → Mute/Unmute ─
        #    Distinct from V-sign (uses middle, not pinky) and One Finger.
        if idx_up and pky_up and not mid_up and not rng_up and KB_OK:
            return "🤘 Rock Sign → Mute/Unmute", self._toggle_mute

        return "", None

    def _toggle_mute(self, speak=False):
        """Toggle mute/unmute — used by Rock Sign gesture."""
        if PYCAW_OK and self._vol_obj:
            try:
                cur = self._vol_obj.GetMute()
                self._vol_obj.SetMute(not cur, None)
                self._reply("Muted." if not cur else "Unmuted.", speak)
                return
            except Exception:
                pass
        if KB_OK:
            keyboard.press_and_release("volume mute")
        self._reply("Toggled mute.", speak)

    # ════════════════════════════════════════════════════════════
    #  SYSTEM TRAY
    # ════════════════════════════════════════════════════════════
    def _start_tray(self):
        if not TRAY_OK: return
        if PIL_OK:
            img = Image.new("RGB", (64, 64), "#070712")
            draw = ImageDraw.Draw(img)
            draw.ellipse([6, 6, 58, 58], fill="#00d4ff")
            draw.text((20, 16), "J", fill="#070712")
        else:
            img = None

        menu = pystray.Menu(
            pystray.MenuItem("Open JARVIS", self._show_from_tray, default=True),
            pystray.MenuItem("Quit", self._quit_from_tray),
        )
        try:
            self._tray_icon = pystray.Icon(
                "JARVIS", img or pystray.Icon.DEFAULT_TITLE,
                f"JARVIS 6.0  —  {YOUR_NAME}", menu)
            self._tray_icon.run()
        except Exception as e:
            self._log(f"Tray error: {e}")

    def _hide_to_tray(self):
        self.root.withdraw()
        self._log("Minimized to system tray")

    def _minimize_jarvis(self):
        """Hide window via voice command. Say wake word to bring back."""
        self.root.withdraw()
        self._log(f"Minimized by voice — say '{WAKE_WORD}' to summon")

    def _show_from_tray(self, *_):
        self.root.after(0, self.root.deiconify)
        self.root.after(0, self.root.lift)

    def _quit_from_tray(self, *_):
        if self._tray_icon:
            self._tray_icon.stop()
        self.root.after(0, self._full_quit)

    def _full_quit(self):
        self.voice_active = self.camera_active = False
        if self.cap: self.cap.release()
        if CAM_OK: cv2.destroyAllWindows()
        self.root.destroy()

    # ════════════════════════════════════════════════════════════
    #  STATS REFRESH
    # ════════════════════════════════════════════════════════════
    def _refresh_stats(self):
        now  = time.strftime("%H:%M:%S")
        date = time.strftime("%a %d %b")
        self.card_time.set(f"{now}\n{date}")
        self.time_lbl.config(text=f"◷ {now}")

        if PSUTIL_OK:
            try:
                b = psutil.sensors_battery()
                if b:
                    icon = "⚡" if b.power_plugged else "▼"
                    self.card_battery.set(f"{icon} {int(b.percent)}%")
                else:
                    self.card_battery.set("Desktop")
                self.card_cpu.set(f"{psutil.cpu_percent()}%")
                mem = psutil.virtual_memory()
                self.card_ram.set(f"{mem.percent}%")
            except Exception:
                pass

        if int(time.time()) % 300 < 2:
            threading.Thread(target=self._bg_weather, daemon=True).start()

        # ── Auto-pause voice when window is minimized or hidden ──
        # This is the reliable way to detect minimize on Windows —
        # binding <Unmap> or WM_DELETE_WINDOW misses the taskbar _ button.
        try:
            state = self.root.wm_state()
            if state in ('iconic', 'withdrawn') and self.voice_active:
                self.voice_active = False
                self.voice_btn.config(text="VOICE  OFF", fg=C["text"])
                self.voice_dot.set_color(C["red"])
                self._log("Voice paused — say 'JARVIS' to summon")
        except Exception:
            pass

        self.root.after(2000, self._refresh_stats)

    def _bg_weather(self):
        if not REQ_OK or WEATHER_API_KEY == "YOUR_OPENWEATHER_API_KEY_HERE": return
        try:
            url = (f"https://api.openweathermap.org/data/2.5/weather"
                   f"?q={CITY}&appid={WEATHER_API_KEY}&units=metric")
            d    = requests.get(url, timeout=5).json()
            temp = round(d["main"]["temp"])
            desc = d["weather"][0]["description"].title()
            self.card_weather.set(f"{temp}°C\n{desc}")
        except Exception:
            self.card_weather.set(f"{CITY}\n(API key?)")

    # ════════════════════════════════════════════════════════════
    #  CHAT DISPLAY
    # ════════════════════════════════════════════════════════════
    def _reply(self, text: str, speak: bool = False):
        """Send a JARVIS reply to chat and optionally speak it."""
        self.mq.put(("chat_add", ("jarvis", text, "jarvis")))
        if speak:
            clean = re.sub(r'```.*?```', 'Here is the code.', text, flags=re.DOTALL)
            clean = re.sub(r'[#*`_>\-]', '', clean).strip()
            self._speak(clean[:450])

    def _chat_add(self, sender: str, text: str, kind: str = "jarvis"):
        self.chat.config(state=tk.NORMAL)
        if kind == "system":
            self.chat.insert(tk.END, f"\n  {text}  \n", "system")
        else:
            hdr_tag  = "user_hdr" if kind == "user" else "j_hdr"
            txt_tag  = "user_txt" if kind == "user" else "j_txt"
            hdr_text = f"▶ {YOUR_NAME}" if kind == "user" else "◈ JARVIS"
            self.chat.insert(tk.END, f"\n{hdr_text}\n", hdr_tag)
            # Render code blocks
            parts = re.split(r'(```[\w]*\n?.*?```)', text, flags=re.DOTALL)
            for part in parts:
                if part.startswith("```"):
                    code = re.sub(r'^```[\w]*\n?', '', part).rstrip('`').strip()
                    self.chat.insert(tk.END, code + "\n", "code")
                elif part.strip():
                    self.chat.insert(tk.END, part.strip() + "\n", txt_tag)
        self.chat.insert(tk.END, "\n")
        self.chat.see(tk.END)
        self.chat.config(state=tk.DISABLED)

    def _clear_chat(self):
        self.chat.config(state=tk.NORMAL)
        self.chat.delete("1.0", tk.END)
        self.chat.config(state=tk.DISABLED)
        self.ai_history.clear()
        self._chat_add("", "Chat cleared. Ready for new session.", "system")

    # ════════════════════════════════════════════════════════════
    #  INPUT HANDLING
    # ════════════════════════════════════════════════════════════
    def _on_enter(self, event):
        if not (event.state & 0x1):
            self._send_message(); return "break"

    def _send_message(self):
        text = self.entry.get("1.0", tk.END).strip()
        if not text: return
        self.entry.delete("1.0", tk.END)
        self._chat_add("user", text, "user")
        self._log(f"CMD: {text[:60]}")
        threading.Thread(target=self._route, args=(text, True), daemon=True).start()

    # ════════════════════════════════════════════════════════════
    #  MESSAGE QUEUE (THREAD-SAFE UI UPDATES)
    # ════════════════════════════════════════════════════════════
    def _process_mq(self):
        try:
            while True:
                item = self.mq.get_nowait()
                kind, data = item[0], item[1:]
                if kind == "camera" and hasattr(self, 'cam_lbl'):
                    img = data[0]
                    self.cam_lbl.config(image=img, text="")
                    self.cam_lbl.image = img
                elif kind == "gesture" and hasattr(self, 'gesture_var'):
                    self.gesture_var.set(f"Gesture: {data[0]}")
                elif kind == "chat_add":
                    self._chat_add(*data[0])
                elif kind == "status":
                    self.status_lbl.config(text=data[0])
        except queue.Empty:
            pass
        finally:
            self.root.after(10, self._process_mq)

    # ════════════════════════════════════════════════════════════
    #  MISC
    # ════════════════════════════════════════════════════════════
    def _on_backend_change(self):
        b = self.ai_backend.get()
        if b == "claude":
            ok = ANTHROPIC_API_KEY != "YOUR_ANTHROPIC_API_KEY_HERE"
            self.ai_status.config(text="✓ Claude ready" if ok else "⚠ Set API key",
                                  fg=C["green"] if ok else C["red"])
        elif b == "chatgpt":
            ok = OPENAI_API_KEY != "YOUR_OPENAI_API_KEY_HERE" and OPENAI_OK
            self.ai_status.config(text="✓ ChatGPT ready" if ok else "⚠ Set API key",
                                  fg=C["green"] if ok else C["red"])
        elif b == "groq":
            ok = GROQ_API_KEY != "YOUR_GROQ_API_KEY_HERE" and GROQ_OK
            self.ai_status.config(text="✓ Groq ready (FREE)" if ok else "⚠ Set API key — console.groq.com",
                                  fg=C["green"] if ok else C["red"])
        else:
            self.ai_status.config(text="Web search only", fg=C["yellow"])
        self.ai_history.clear()

    def _stop_operation(self):
        """Instantly stop TTS speech + cancel any running AI/search operation."""
        # Kill TTS first — shuts JARVIS up immediately
        self._stop_speaking()
        # Cancel background operations (AI calls, file search)
        self._stop_event.set()
        self._log("⛔ Stopped")
        self._reply(f"Stopped, {YOUR_NAME}.", speak=False)
        self.root.after(400, self._stop_event.clear)

    def _lock(self):
        self.root.withdraw()
        ps = PasswordScreen()
        if ps.run():
            self.root.deiconify(); self.root.lift()
            self._reply(f"Welcome back, {YOUR_NAME}.", speak=True)
        else:
            self._full_quit()

    def _log(self, msg: str):
        ts = time.strftime("%H:%M:%S")
        def _u():
            self.console.config(state=tk.NORMAL)
            self.console.insert(tk.END, f"[{ts}] {msg}\n")
            self.console.see(tk.END)
            self.console.config(state=tk.DISABLED)
        self.root.after(0, _u)

    def _show_help(self):
        """Show commands reference window."""
        w = tk.Toplevel(self.root)
        w.title("JARVIS 6.0 — Command Reference")
        w.geometry("700x600")
        w.configure(bg=C["bg"])
        w.resizable(True, True)

        tk.Label(w, text="◈  J.A.R.V.I.S  COMMAND REFERENCE",
                 font=("Consolas", 13, "bold"),
                 fg=C["accent"], bg=C["bg"]).pack(pady=(14, 4))

        txt = tk.Text(w, bg=C["console"], fg=C["text"],
                      font=("Consolas", 10), relief="flat",
                      padx=14, pady=10, wrap=tk.WORD)
        txt.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        HELP = """
◈ TIME & INFORMATION
  time                    → Current time
  date / today            → Today's date
  battery                 → Battery level and status
  weather                 → Weather for your city (needs API key)
  cpu / ram               → System resource usage

◈ BRIGHTNESS CONTROL
  brightness up / down    → Adjust brightness by 15%
  brightness 70           → Set brightness to exactly 70%
  brighter / dimmer       → Quick shortcuts

◈ VOLUME CONTROL
  volume up / down        → Adjust volume by 10%
  volume 50               → Set volume to exactly 50%
  mute / unmute           → Toggle audio

◈ TABS & BROWSER
  close tab               → Close current browser tab (Ctrl+W)
  google <topic>          → Open Google search in Chrome

◈ FILES & FOLDERS
  open file report.pdf    → Find & open a file by name (all drives)
  find file budget.xlsx   → Same as above
  find document letter    → Searches all drives for partial name match
  open folder Downloads   → Open a folder by name
  open downloads          → Open Downloads folder directly
  open desktop / documents / pictures / music / videos

◈ APPS
  open chrome / notepad / spotify / vscode / <any app>
  close spotify           → Close an application by name
  kill chrome             → Force close an application

◈ YOUTUBE
  play <song/video>       → Find and play on YouTube in Chrome
  watch <video name>      → Same as above

◈ WEB SEARCH
  search <topic>          → DuckDuckGo + AI summary
  look up <topic>         → Same
  summarize <topic>       → AI-powered summary

◈ WHATSAPP
  whatsapp mom hello      → Send message to 'mom'
  call diya               → Voice call 'diya' on WhatsApp Web
  call mom / call <name>  → Voice call any saved contact
  (add contacts in WHATSAPP_CONTACTS at top of jarvis.py)

◈ SCREENSHOTS
  screenshot              → Saves screenshot to current folder

◈ MINIMIZE / BACKGROUND
  minimize                → Hide JARVIS to tray
  hide yourself           → Same as minimize
  (say "jarvis" to bring it back from tray)

◈ POWER COMMANDS  (require approval dialog)
  shutdown                → Shut down the computer
  restart / reboot        → Restart the computer
  sleep / hibernate       → Sleep the computer
  lock screen             → Lock Windows
  lock yourself           → Lock JARVIS with password

◈ AI ENGINE CONTROL  (voice or buttons)
  switch to groq          → Use Groq (free, fast)
  switch to claude        → Use Claude (Anthropic)
  switch to chatgpt       → Use ChatGPT (OpenAI)
  turn off ai             → Web search only mode
  which ai                → Ask which engine is active

◈ AI MODES  (set in Mode selector)
  💬 Chat    → General conversation
  💻 Code    → Programming help, debugging
  📚 Study   → Tutoring and explanations
  🔍 Search  → Web search with AI summary

◈ VOICE COMMANDS
  Click "VOICE ON" then speak any command above
  Enable "Wake word" checkbox to activate only on saying "jarvis"
  Say "jarvis" while minimized → window pops up automatically

◈ GESTURE CONTROL  (click START CAMERA first)
  Hold gesture steady — 3 green dots fill = confirmed ✓

  ☝ One Finger    → Play / Pause     (index up, rest curled)
  ✌ V-Sign       → Next track        (index + middle up)
  🤟 3 Fingers    → Previous track   (index + middle + ring up)
  🖐 Open Palm    → Close window     (all 4 fingers up)
  🤙 Pinky Only   → Volume up        (pinky up, rest curled)
  💍 Ring Only    → Volume down      (ring finger up, rest curled)
  🤘 Rock Sign    → Mute / Unmute    (index + pinky up)

◈ AI BACKENDS
  Groq     → Free, fastest (llama-3.1-8b-instant)
  Claude   → Anthropic API
  ChatGPT  → OpenAI API
  No AI    → Web search only

◈ SAMPLE COMMANDS
  "play shape of you"
  "volume 60"
  "brightness 80"
  "call diya"
  "whatsapp mom I'm on my way"
  "open file project.docx"
  "close spotify"
  "switch to groq"
  "find document resume"
  "shutdown"
  "minimize"
  "what time is it"
  "summarize quantum computing"
"""
        txt.insert("1.0", HELP)
        txt.config(state=tk.DISABLED)

    def _show_settings(self):
        """Settings dialog — enter API keys without editing source code."""
        w = tk.Toplevel(self.root)
        w.title("JARVIS 6.0 — Settings")
        w.geometry("560x440")
        w.configure(bg=C["bg"])
        w.resizable(False, False)
        w.grab_set(); w.focus_force()
        w.eval("tk::PlaceWindow . center")

        tk.Label(w, text="⚙  J.A.R.V.I.S  SETTINGS",
                 font=("Consolas", 13, "bold"),
                 fg=C["accent"], bg=C["bg"]).pack(pady=(16, 4))
        tk.Label(w, text="API keys are saved to jarvis_config.json next to jarvis.py",
                 font=F["small"], fg=C["subtext"], bg=C["bg"]).pack(pady=(0, 12))

        # Load existing config
        cfg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "jarvis_config.json")
        cfg = {}
        try:
            if os.path.exists(cfg_path):
                with open(cfg_path) as f:
                    cfg = json.load(f)
        except Exception:
            pass

        fields = [
            ("Anthropic (Claude) API Key",  "anthropic_key",  ANTHROPIC_API_KEY),
            ("OpenAI (ChatGPT) API Key",     "openai_key",     OPENAI_API_KEY),
            ("Groq API Key (FREE ✓)",        "groq_key",       GROQ_API_KEY),
            ("OpenWeather API Key",           "weather_key",    WEATHER_API_KEY),
            ("Your Name",                     "your_name",      YOUR_NAME),
            ("City (for weather)",            "city",           CITY),
            ("JARVIS Password",               "password",       JARVIS_PASSWORD),
        ]

        entries = {}
        frame = tk.Frame(w, bg=C["bg"])
        frame.pack(fill=tk.X, padx=24)

        for label, key, default in fields:
            row = tk.Frame(frame, bg=C["bg"])
            row.pack(fill=tk.X, pady=4)
            tk.Label(row, text=label, font=F["small"], fg=C["text"],
                     bg=C["bg"], width=26, anchor="w").pack(side=tk.LEFT)
            show = "●" if "key" in key.lower() or "password" in key.lower() else ""
            e = tk.Entry(row, font=F["body"], bg=C["card"], fg=C["accent"],
                         insertbackground=C["accent"], relief="flat",
                         show=show, width=30)
            saved = cfg.get(key, "")
            _placeholders = ("YOUR_ANTHROPIC_API_KEY_HERE", "YOUR_OPENAI_API_KEY_HERE",
                             "YOUR_OPENWEATHER_API_KEY_HERE", "YOUR_GROQ_API_KEY_HERE")
            if saved and saved not in _placeholders:
                e.insert(0, saved)
            elif default not in _placeholders:
                e.insert(0, default)
            e.pack(side=tk.LEFT, fill=tk.X, expand=True)
            entries[key] = e

        msg_var = tk.StringVar()
        tk.Label(w, textvariable=msg_var, font=F["small"],
                 fg=C["green"], bg=C["bg"]).pack(pady=6)

        def _save():
            global ANTHROPIC_API_KEY, OPENAI_API_KEY, WEATHER_API_KEY
            global GROQ_API_KEY, YOUR_NAME, CITY, JARVIS_PASSWORD
            new_cfg = {k: e.get().strip() for k, e in entries.items()}
            try:
                with open(cfg_path, "w") as f:
                    json.dump(new_cfg, f, indent=2)
                # Apply immediately
                if new_cfg.get("anthropic_key"):
                    ANTHROPIC_API_KEY = new_cfg["anthropic_key"]
                if new_cfg.get("openai_key"):
                    OPENAI_API_KEY = new_cfg["openai_key"]
                if new_cfg.get("groq_key"):
                    GROQ_API_KEY = new_cfg["groq_key"]
                if new_cfg.get("weather_key"):
                    WEATHER_API_KEY = new_cfg["weather_key"]
                if new_cfg.get("your_name"):
                    YOUR_NAME = new_cfg["your_name"]
                if new_cfg.get("city"):
                    CITY = new_cfg["city"]
                if new_cfg.get("password"):
                    JARVIS_PASSWORD = new_cfg["password"]
                msg_var.set("✓ Settings saved and applied!")
                self._on_backend_change()
                self._log("Settings updated via Settings dialog")
            except Exception as e:
                msg_var.set(f"Error saving: {e}")

        btn_row = tk.Frame(w, bg=C["bg"])
        btn_row.pack(pady=8)
        tk.Button(btn_row, text="✓  SAVE", command=_save,
                  bg=C["green"], fg=C["bg"],
                  font=("Consolas", 10, "bold"),
                  relief="flat", padx=20, pady=8).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_row, text="✕  CLOSE", command=w.destroy,
                  bg=C["border"], fg=C["text"],
                  font=("Consolas", 10),
                  relief="flat", padx=16, pady=8).pack(side=tk.LEFT, padx=10)

        # Auto-load saved config on startup
    def _load_saved_config(self):
        """Load API keys from jarvis_config.json if it exists."""
        global ANTHROPIC_API_KEY, OPENAI_API_KEY, WEATHER_API_KEY
        global YOUR_NAME, CITY, JARVIS_PASSWORD
        cfg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "jarvis_config.json")
        if not os.path.exists(cfg_path):
            return
        try:
            with open(cfg_path) as f:
                cfg = json.load(f)
            if cfg.get("anthropic_key"): ANTHROPIC_API_KEY = cfg["anthropic_key"]
            if cfg.get("openai_key"):    OPENAI_API_KEY    = cfg["openai_key"]
            if cfg.get("groq_key"):      GROQ_API_KEY      = cfg["groq_key"]
            if cfg.get("weather_key"):   WEATHER_API_KEY   = cfg["weather_key"]
            if cfg.get("your_name"):     YOUR_NAME         = cfg["your_name"]
            if cfg.get("city"):          CITY              = cfg["city"]
            if cfg.get("password"):      JARVIS_PASSWORD   = cfg["password"]
            self._log("Loaded config from jarvis_config.json ✓")
        except Exception as e:
            self._log(f"Config load error: {e}")

    # ════════════════════════════════════════════════════════════
    #  BACKGROUND WAKE WORD LISTENER
    #  Runs always — even when JARVIS is minimized/in tray.
    #  Hearing "jarvis" → pops window up + activates voice mode.
    # ════════════════════════════════════════════════════════════
    def _bg_wake_listener(self):
        """Always-on listener. Only wakes JARVIS — does NOT process commands.
        Uses a separate mic instance so it doesn't conflict with voice loop."""
        if not SR_OK:
            return
        bg_rec = sr.Recognizer()
        bg_rec.dynamic_energy_threshold = False
        bg_rec.energy_threshold = 350
        self._log("Background wake listener started — say 'JARVIS' to summon")

        try:
            bg_mic = sr.Microphone()
            with bg_mic as src:
                bg_rec.adjust_for_ambient_noise(src, duration=1)
        except Exception as e:
            self._log(f"Wake listener mic error: {e}")
            return

        while True:
            try:
                # Skip only while voice loop is already active (it handles wake word itself)
                # or while JARVIS is speaking (avoid echo-triggering)
                if self.voice_active or self._is_speaking:
                    time.sleep(0.4)
                    continue

                with bg_mic as src:
                    audio = bg_rec.listen(src, timeout=2, phrase_time_limit=4)
                heard = bg_rec.recognize_google(audio, language="en-US").lower().strip()

                if WAKE_WORD in heard:
                    self._log(f"Wake word detected: '{heard}' — summoning JARVIS")
                    # Pop window up and greet on main thread regardless of current state
                    self.root.after(0, self._summon_from_bg)

            except (sr.WaitTimeoutError, sr.UnknownValueError):
                pass
            except Exception as e:
                if "audio" not in str(e).lower():
                    self._log(f"Wake listener error: {e}")
                time.sleep(1)

    def _summon_from_bg(self):
        """Restore window from ANY state and bring to front.
        Voice always turns ON. Camera state is untouched."""
        # ── Guard: ignore if we summoned less than 3 s ago ─────────
        # This prevents the double-greeting race where both the bg
        # wake listener AND the voice loop fire _summon_from_bg for
        # the same "jarvis" utterance.
        now = time.time()
        if now - self._last_summon_time < 3.0:
            return
        self._last_summon_time = now

        try:
            self.root.deiconify()
            self.root.wm_state('normal')
            self.root.lift()
            self.root.attributes("-topmost", True)
            self.root.focus_force()
            self.root.after(400, lambda: self.root.attributes("-topmost", False))
        except Exception as e:
            self._log(f"Summon error: {e}")

        # Turn voice ON
        if not self.voice_active and SR_OK:
            self.root.after(150, self._toggle_voice)

        self._reply(f"I'm here, {YOUR_NAME}. What can I do for you?", speak=True)

    def _greet(self):
        hour = int(time.strftime("%H"))
        g    = "Good morning" if hour < 12 else "Good afternoon" if hour < 17 else "Good evening"
        b    = self.ai_backend.get()
        engine_name = {"claude": "Claude", "chatgpt": "ChatGPT", "groq": "Groq (Free)", "none": "web search"}.get(b, "AI")
        msg  = (f"{g}, {YOUR_NAME}. I am J.A.R.V.I.S, version 6.0. "
                f"All systems operational. I am running with {engine_name}. "
                f"You may speak or type any command. Say '? HELP' to see all commands. "
                f"How may I assist you today?")
        self.root.after(800,  lambda: self._chat_add("jarvis", msg, "jarvis"))
        self.root.after(1200, lambda: self._speak(f"{g}, {YOUR_NAME}. J.A.R.V.I.S online. How may I assist?"))


# ══════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════════════════════════
def main():
    auth = PasswordScreen()
    if not auth.run():
        print("Authentication failed. JARVIS will not start.")
        sys.exit(0)

    root = tk.Tk()
    app  = Jarvis(root)
    root.mainloop()


if __name__ == "__main__":
    main()