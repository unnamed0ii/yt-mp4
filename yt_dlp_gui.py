"""
yt-dlp GUI - simple front end for yt-dlp.exe
Put this file in the same folder as yt-dlp.exe and run:  python yt_dlp_gui.py
(ffmpeg should be installed / on PATH or next to yt-dlp.exe for best MP4 results)
"""
import os
import re
import shutil
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

if getattr(sys, "frozen", False):
    APP_DIR = os.path.dirname(sys.executable)
    BUNDLE_DIR = getattr(sys, "_MEIPASS", APP_DIR)
else:
    APP_DIR = os.path.dirname(os.path.abspath(sys.argv[0]))
    BUNDLE_DIR = APP_DIR
_bundled = os.path.join(BUNDLE_DIR, "yt-dlp.exe")
DEFAULT_EXE = _bundled if os.path.isfile(_bundled) else os.path.join(APP_DIR, "yt-dlp.exe")
PROGRESS_RE = re.compile(r"\[download\]\s+(\d+(?:\.\d+)?)%")
INVALID_CHARS = r'<>:"/\\|?*'


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("yt-dlp Downloader")
        self.geometry("680x470")
        self.minsize(560, 420)
        self.proc = None

        self.url_var = tk.StringVar()
        self.dir_var = tk.StringVar(value=os.path.join(os.path.expanduser("~"), "Downloads"))
        self.name_var = tk.StringVar()
        self.exe_var = tk.StringVar(value=DEFAULT_EXE)

        self._build()

    def _build(self):
        pad = {"padx": 10, "pady": 6}
        frm = ttk.Frame(self, padding=10)
        frm.pack(fill="both", expand=True)
        frm.columnconfigure(1, weight=1)

        ttk.Label(frm, text="Video URL").grid(row=0, column=0, sticky="w", **pad)
        url_entry = ttk.Entry(frm, textvariable=self.url_var)
        url_entry.grid(row=0, column=1, columnspan=2, sticky="ew", **pad)
        url_entry.focus()

        ttk.Label(frm, text="Save to folder").grid(row=1, column=0, sticky="w", **pad)
        ttk.Entry(frm, textvariable=self.dir_var).grid(row=1, column=1, sticky="ew", **pad)
        ttk.Button(frm, text="Browse…", command=self.pick_dir).grid(row=1, column=2, **pad)

        ttk.Label(frm, text="File name").grid(row=2, column=0, sticky="w", **pad)
        name_row = ttk.Frame(frm)
        name_row.grid(row=2, column=1, columnspan=2, sticky="ew", **pad)
        name_row.columnconfigure(0, weight=1)
        ttk.Entry(name_row, textvariable=self.name_var).grid(row=0, column=0, sticky="ew")
        ttk.Label(name_row, text=".mp4").grid(row=0, column=1, padx=(4, 0))
        ttk.Label(frm, text="Leave blank to use the video's title", foreground="#777").grid(
            row=3, column=1, sticky="w", padx=10)

        ttk.Label(frm, text="yt-dlp.exe").grid(row=4, column=0, sticky="w", **pad)
        ttk.Entry(frm, textvariable=self.exe_var).grid(row=4, column=1, sticky="ew", **pad)
        ttk.Button(frm, text="Locate…", command=self.pick_exe).grid(row=4, column=2, **pad)

        btns = ttk.Frame(frm)
        btns.grid(row=5, column=0, columnspan=3, sticky="ew", **pad)
        self.dl_btn = ttk.Button(btns, text="Download", command=self.start)
        self.dl_btn.pack(side="left")
        self.cancel_btn = ttk.Button(btns, text="Cancel", command=self.cancel, state="disabled")
        self.cancel_btn.pack(side="left", padx=8)
        self.open_btn = ttk.Button(btns, text="Open folder", command=self.open_folder)
        self.open_btn.pack(side="right")

        self.progress = ttk.Progressbar(frm, maximum=100)
        self.progress.grid(row=6, column=0, columnspan=3, sticky="ew", **pad)
        self.status = ttk.Label(frm, text="Ready")
        self.status.grid(row=7, column=0, columnspan=3, sticky="w", padx=10)

        log_frame = ttk.Frame(frm)
        log_frame.grid(row=8, column=0, columnspan=3, sticky="nsew", **pad)
        frm.rowconfigure(8, weight=1)
        self.log = tk.Text(log_frame, height=8, wrap="word", state="disabled",
                           font=("Consolas", 9))
        sb = ttk.Scrollbar(log_frame, command=self.log.yview)
        self.log.configure(yscrollcommand=sb.set)
        self.log.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self.bind("<Return>", lambda e: self.start())

    # ---------- helpers ----------
    def pick_dir(self):
        d = filedialog.askdirectory(initialdir=self.dir_var.get() or None)
        if d:
            self.dir_var.set(d)

    def pick_exe(self):
        f = filedialog.askopenfilename(filetypes=[("yt-dlp", "*.exe"), ("All files", "*.*")])
        if f:
            self.exe_var.set(f)

    def find_ffmpeg(self):
        """Return a folder containing ffmpeg.exe, or None."""
        candidates = [APP_DIR, BUNDLE_DIR, os.path.join(APP_DIR, "ffmpeg"),
                      os.path.join(APP_DIR, "ffmpeg", "bin"), os.getcwd()]
        for d in candidates:
            if os.path.isfile(os.path.join(d, "ffmpeg.exe")):
                return d
        found = shutil.which("ffmpeg")
        return os.path.dirname(found) if found else None

    def open_folder(self):
        d = self.dir_var.get()
        if os.path.isdir(d):
            os.startfile(d) if os.name == "nt" else subprocess.Popen(["xdg-open", d])

    def append_log(self, text):
        self.log.configure(state="normal")
        self.log.insert("end", text + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def set_busy(self, busy):
        self.dl_btn.configure(state="disabled" if busy else "normal")
        self.cancel_btn.configure(state="normal" if busy else "disabled")

    # ---------- download ----------
    def start(self):
        url = self.url_var.get().strip()
        out_dir = self.dir_var.get().strip()
        exe = self.exe_var.get().strip()

        if not url:
            return messagebox.showwarning("Missing URL", "Please paste a video URL.")
        if not os.path.isfile(exe):
            return messagebox.showerror("yt-dlp.exe not found",
                                        "Use 'Locate…' to point to yt-dlp.exe.")
        if not out_dir:
            return messagebox.showwarning("Missing folder", "Please choose a save folder.")
        os.makedirs(out_dir, exist_ok=True)

        name = self.name_var.get().strip()
        if name.lower().endswith(".mp4"):
            name = name[:-4]
        name = "".join(c for c in name if c not in INVALID_CHARS).strip()
        name_tpl = name.replace("%", "%%") if name else "%(title)s"
        out_tpl = os.path.join(out_dir, name_tpl + ".%(ext)s")

        cmd = [
            exe,
            "-f", "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/bv*+ba/b",
            "--merge-output-format", "mp4",
            "--no-playlist",
            "--newline",
            "-o", out_tpl,
            url,
        ]

        ffmpeg_dir = self.find_ffmpeg()
        if ffmpeg_dir:
            cmd[1:1] = ["--ffmpeg-location", ffmpeg_dir]
            self.append_log("Using ffmpeg from: " + ffmpeg_dir)
        else:
            self.append_log("ffmpeg.exe not found - put it next to this app or on PATH "
                            "for best quality MP4.")

        # YouTube needs a JS runtime. yt-dlp only enables deno by default.
        if shutil.which("deno"):
            self.append_log("JS runtime: deno")
        elif shutil.which("node"):
            cmd[1:1] = ["--js-runtimes", "node"]
            self.append_log("JS runtime: node")
        else:
            self.append_log("No JS runtime found - install Deno (winget install "
                            "DenoLand.Deno) or Node.js if YouTube downloads fail.")

        self.progress["value"] = 0
        self.status.configure(text="Starting…")
        self.append_log("> " + " ".join(f'"{c}"' if " " in c else c for c in cmd))
        self.set_busy(True)
        threading.Thread(target=self.run, args=(cmd,), daemon=True).start()

    def run(self, cmd):
        try:
            flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
            self.proc = subprocess.Popen(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace",
                creationflags=flags, cwd=os.path.dirname(cmd[0]) or None)
            for line in self.proc.stdout:
                line = line.rstrip()
                if not line:
                    continue
                m = PROGRESS_RE.search(line)
                if m:
                    pct = float(m.group(1))
                    self.after(0, self.update_progress, pct, line)
                else:
                    self.after(0, self.append_log, line)
            code = self.proc.wait()
            self.after(0, self.finish, code)
        except Exception as e:
            self.after(0, self.finish, -1, str(e))

    def update_progress(self, pct, line):
        self.progress["value"] = pct
        self.status.configure(text=line.replace("[download]", "").strip())

    def finish(self, code, err=None):
        self.set_busy(False)
        if err:
            self.append_log("Error: " + err)
        if code == 0:
            self.progress["value"] = 100
            self.status.configure(text="Done ✔")
        else:
            self.status.configure(text="Failed or cancelled (see log)")
        self.proc = None

    def cancel(self):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            self.append_log("Cancelled.")


if __name__ == "__main__":
    App().mainloop()
