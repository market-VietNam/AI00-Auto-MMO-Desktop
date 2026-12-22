"""Single-user offline fixture UI. No platform access."""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading, queue, sqlite3, shutil, pathlib, hashlib, os
from contextlib import closing
from ai00 import audio_cache, cached_tts, local_media, profit_ledger
from ai00.security import Principal
from ai00.safe_output import save_video
from ai00.profit_risk import assess

def main():
    root=tk.Tk()
    root.title("AI Auto MMO - Offline")
    root.geometry("620x480")
    frame=ttk.Frame(root,padding=20)
    frame.pack(fill="both",expand=True)
    status=tk.StringVar(value="Ready / manual review only")
    ttk.Label(frame,text="AI Auto MMO Vietnam").pack(anchor="w")
    ttk.Label(frame,text="Live API OFF | Publishing OFF | Paid OFF").pack(anchor="w")
    ttk.Label(frame,textvariable=status).pack(anchor="w",pady=12)
    progress=ttk.Progressbar(frame,mode="indeterminate")
    progress.pack(fill="x")
    events=queue.Queue()
    stop=threading.Event()
    worker=None
    def manage_cache(delete=False):
        if worker is not None and worker.is_alive():
            return
        if delete and not messagebox.askyesno("Cache","Clear fixture workspace audio?"):
            return
        try:
            directory=pathlib.Path(os.environ.get("LOCALAPPDATA") or pathlib.Path.home()/".cache")/"AI00"/"fixture"
            directory.mkdir(parents=True,exist_ok=True)
            with closing(sqlite3.connect(directory/"audio.sqlite3",timeout=1)) as db:
                audio_cache.initialize(db)
                p=Principal(frozenset(["fixture"]))
                if delete:
                    audio_cache.clear(db,p,"fixture")
                info=audio_cache.usage(db,p,"fixture")
            status.set("Cache: %s entries / %s bytes"%(info["entries"],info["payload_bytes"]))
        except Exception as exc:
            status.set(type(exc).__name__)
    def work(target):
        try:
            def fence():
                if stop.is_set():
                    raise InterruptedError("Cancelled")
            espeak,ffmpeg=shutil.which("espeak"),shutil.which("ffmpeg")
            if not espeak or not ffmpeg:
                raise RuntimeError("Missing local executables")
            identity=dict(text="Xin chao Viet Nam",model_digest=hashlib.sha256(pathlib.Path(espeak).read_bytes()).hexdigest(),voice_digest=hashlib.sha256(b"vi-fixture").hexdigest(),settings=dict(sample_rate=24000,speed_percent=100))
            cache_dir=pathlib.Path(os.environ.get("LOCALAPPDATA") or pathlib.Path.home()/".cache")/"AI00"/"fixture"
            cache_dir.mkdir(parents=True,exist_ok=True)
            with closing(sqlite3.connect(cache_dir/"audio.sqlite3")) as db:
                audio_cache.initialize(db)
                p=Principal(frozenset(["fixture"]))
                for _ in range(1):
                    fence()
                    audio,hit=cached_tts.synthesize(db,p,"fixture",identity=identity,local_synth=lambda t,s:local_media.speech(t,s,espeak=espeak,ffmpeg=ffmpeg,fence=fence))
                video=local_media.render_fixture(audio,24000,ffmpeg=ffmpeg,fence=fence)
                fence()
                save_video(target,video,fence)
            events.put("Preview saved / cache hit: "+str(hit))
        except Exception as exc:
            events.put(type(exc).__name__)
    def start():
        nonlocal worker
        target=filedialog.asksaveasfilename(defaultextension=".mp4",filetypes=[("MP4","*.mp4")])
        if not target:
            return
        stop.clear()
        generate.configure(state="disabled")
        progress.start()
        status.set("Generating offline fixture")
        worker=threading.Thread(target=work,args=(target,))
        worker.start()
    def poll():
        try:
            status.set(events.get_nowait())
            progress.stop()
            generate.configure(state="normal")
        except queue.Empty:
            pass
        root.after(100,poll)
    def close():
        stop.set()
        if worker is not None and worker.is_alive():
            root.after(100,close)
        else:
            root.destroy()
    generate=ttk.Button(frame,text="Generate fixture",command=start)
    generate.pack(pady=10)
    ttk.Button(frame,text="Stop",command=stop.set).pack()
    ttk.Label(frame,text="Persistent fixture cache: 32 MiB audio payload limit").pack(pady=8)
    ttk.Button(frame,text="Cache usage",command=manage_cache).pack()
    ttk.Button(frame,text="Clear fixture cache",command=lambda:manage_cache(True)).pack()
    def refresh_profit():
        if worker is not None and worker.is_alive():
            return
        try:
            directory=pathlib.Path(os.environ.get("LOCALAPPDATA") or pathlib.Path.home()/".cache")/"AI00"/"fixture"
            directory.mkdir(parents=True,exist_ok=True)
            with closing(sqlite3.connect(directory/"profit.sqlite3",timeout=1)) as db:
                profit_ledger.initialize(db)
                ledger=profit_ledger.totals(db,Principal(frozenset(["fixture"])),"fixture")
            assessment=assess(ledger["received_vnd"],ledger["cost_vnd"],complete=False,risk_clear=False,sample_sufficient=False)
            status.set("Fixture VND: received=%s cost=%s reversal=%s | %s"%(ledger["received_vnd"],ledger["cost_vnd"],ledger["reversal_vnd"],assessment["decision"]))
        except Exception as exc:
            status.set(type(exc).__name__)
    ttk.Button(frame,text="Refresh offline profit ledger",command=refresh_profit).pack()
    ttk.Label(frame,text="Profit unverified / Manual review required").pack(pady=8)
    root.protocol("WM_DELETE_WINDOW",close)
    root.after(100,poll)
    root.mainloop()

if __name__=="__main__":
    main()
