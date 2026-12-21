"""Offline desktop acceptance harness, not a production publishing client.

Hypothesis: one runnable fixture exposes integration failures and quantifies
local cache savings before packaging or spending. No realized profit claimed.
Reuse stdlib Tk/SQLite and existing adapters; no new dependency. Risks: native
binary/data provenance, GUI blocking, synthetic ledger misinterpretation.
Acceptance: two shops isolated, real media decodes, repeat cache hits, no
external authority; rollback: remove this additive module.
"""
import argparse
import hashlib
import json
from pathlib import Path
import queue
import shutil
import sqlite3
import statistics
import threading
import time
from contextlib import closing

from ai00 import audio_cache, profit_ledger
from ai00.cached_tts import synthesize
from ai00.local_media import speech
from ai00.media_preview import generate
from ai00.security import Principal

SHOPS = ("fixture-a", "fixture-b")
SCENARIO = dict(commission_vnd=15000, conversion_bps=200,
                cancellation_bps=2000, qualified_clicks=100, cost_vnd=10000)


def binaries():
    paths = {name: shutil.which(name) for name in ("espeak", "ffmpeg")}
    if not all(paths.values()):
        raise RuntimeError("Install approved local eSpeak and FFmpeg first")
    return {key: str(Path(value).resolve()) for key, value in paths.items()}


def fixture(shop):
    if shop not in SHOPS:
        raise PermissionError("Fixture workspace only")
    tools = binaries()
    identity = dict(text="Kiểm thử giọng nói tiếng Việt.",
                    model_digest=hashlib.sha256(Path(tools["espeak"]).read_bytes()).hexdigest(),
                    voice_digest=hashlib.sha256(b"fixture-vi-session-only").hexdigest(),
                    settings=dict(sample_rate=24000, speed_percent=100))
    principal = Principal(frozenset([shop]))
    other = next(s for s in SHOPS if s != shop)
    statement = [dict(event_id="r", kind="received", amount=100),
                 dict(event_id="c", kind="cost", amount=20)]
    with closing(sqlite3.connect(":memory:")) as db:
        audio_cache.initialize(db)
        profit_ledger.initialize(db)
        for row in statement:
            profit_ledger.record(db, principal, shop, row["event_id"], row["kind"], row["amount"])
        args = dict(scenario=SCENARIO, statement=statement, identity=identity, **tools)
        t = time.perf_counter()
        first = generate(db, principal, shop, **args)
        cold = (time.perf_counter() - t) * 1000
        t = time.perf_counter()
        second = generate(db, principal, shop, **args)
        warm = (time.perf_counter() - t) * 1000
        if (first["cache_hit"] or not second["cache_hit"] or
                first["audio"] != second["audio"] or
                second["reconciliation"]["fixture_net_vnd"] != 80 or
                second["reconciliation"]["verified"] is not False or
                second["review"]["actual"]["net_vnd"] is not None or
                second["status"] != "pending_human" or
                second["external_action_allowed"] is not False or not second["video"]):
            raise RuntimeError("Fixture acceptance failed")
        try:
            audio_cache.get(db, principal, other, **identity)
        except PermissionError:
            pass
        else:
            raise RuntimeError("Cross-workspace read permitted")
        if audio_cache.get(db, Principal(frozenset([other])), other, **identity) is not None:
            raise RuntimeError("Cross-workspace cache leak")
        misses, hits = [], []
        for i in range(5):
            ident = dict(identity, text=identity["text"] + " " + str(i))
            local = lambda text, settings: speech(text, settings, **tools)
            t = time.perf_counter()
            a, hit = synthesize(db, principal, shop, identity=ident, local_synth=local)
            misses.append((time.perf_counter() - t) * 1000)
            t = time.perf_counter()
            b, reuse = synthesize(db, principal, shop, identity=ident, local_synth=local)
            hits.append((time.perf_counter() - t) * 1000)
            if hit or not reuse or a != b:
                raise RuntimeError("Cache benchmark acceptance failed")
        report = dict(workspace=shop, status="pending_human", external_action_allowed=False,
                      fixture_net_vnd=80, verified_net_vnd=None, cache_reuse=True,
                      audio_miss_median_ms=statistics.median(misses),
                      audio_hit_median_ms=statistics.median(hits), samples=5,
                      preview_cold_ms=cold, preview_warm_ms=warm,
                      video_bytes=len(second["video"]), scope_isolation=True)
        return report, second["video"]


def desktop():
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox

    root = tk.Tk()
    root.title("AI Auto MMO | Offline fixture only")
    root.geometry("700x460")
    shop = tk.StringVar(value=SHOPS[0])
    ttk.Label(root, text="Synthetic shop data only. No posting or live APIs.").pack(pady=10)
    selection = ttk.Combobox(root, values=SHOPS, textvariable=shop, state="readonly")
    selection.pack()
    output = tk.Text(root, height=16, width=80, wrap="word", state="disabled")
    output.pack(padx=10, pady=10, fill="both", expand=True)
    results = queue.Queue()
    video = None

    def show(text):
        output.configure(state="normal")
        output.delete("1.0", "end")
        output.insert("end", text)
        output.configure(state="disabled")

    def work(value):
        try:
            results.put((fixture(value), None))
        except Exception as exc:
            results.put((None, type(exc).__name__))

    def poll():
        nonlocal video
        try:
            result, error = results.get_nowait()
        except queue.Empty:
            root.after(100, poll)
            return
        start.configure(state="normal")
        selection.configure(state="readonly")
        if error:
            show("Offline fixture failed: " + error)
        else:
            report, video = result
            show(json.dumps(report, indent=2))
            save.configure(state="normal")

    def run():
        nonlocal video
        video = None
        start.configure(state="disabled")
        save.configure(state="disabled")
        selection.configure(state="disabled")
        show("Running local fixture; no external actions...")
        threading.Thread(target=work, args=(shop.get(),), daemon=False).start()
        root.after(100, poll)

    def export():
        if video is None:
            return
        name = filedialog.asksaveasfilename(defaultextension=".mp4", filetypes=[("MP4", "*.mp4")])
        if name:
            try:
                with open(name, "xb") as dest:
                    dest.write(video)
            except OSError:
                messagebox.showerror("Export", "Cannot create new file; existing files are not overwritten.")

    start = ttk.Button(root, text="Run offline fixture", command=run)
    start.pack(pady=4)
    save = ttk.Button(root, text="Export fixture MP4", command=export, state="disabled")
    save.pack(pady=4)
    root.mainloop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="run local two-shop acceptance")
    parser.add_argument("--output", type=Path, help="create one fixture MP4, never overwrite")
    args = parser.parse_args()
    if args.self_test:
        reports = []
        for shop in SHOPS:
            report, video = fixture(shop)
            reports.append(report)
        if args.output:
            with args.output.open("xb") as dest:
                dest.write(video)
        print(json.dumps(reports, indent=2))
    elif args.output:
        parser.error("--output requires --self-test")
    else:
        desktop()


if __name__ == "__main__":
    main()
