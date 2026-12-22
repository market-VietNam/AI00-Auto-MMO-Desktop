"""Offline desktop acceptance harness, not a production publishing client.

Hypothesis: one runnable fixture exposes integration failures and quantifies
local cache savings before packaging or spending. No realized profit claimed.
Reuse stdlib Tk/SQLite and existing adapters; no new dependency. Risks: native
binary/data provenance, GUI blocking, synthetic ledger misinterpretation.
Acceptance: two shops isolated, real media decodes, repeat cache hits, no
external authority; rollback: remove this additive module.
"""
import argparse
import subprocess
import math
from ai00.offline_pipeline import preview
from ai00.channel_review import CHANNELS, STAGES, prepare, checks
import uuid
import os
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

from ai00 import audio_cache, profit_ledger, workspace_registry, platform_policy_store
from ai00.cached_tts import synthesize
from ai00.local_media import speech
from ai00.media_preview import generate
from ai00.security import Principal
from ai00.desktop_workspace import Workspace

SHOPS = ("fixture-a", "fixture-b")
SCENARIO = dict(commission_vnd=15000, conversion_bps=200,
                cancellation_bps=2000, qualified_clicks=100, cost_vnd=10000)


def binaries():
    paths = {name: shutil.which(name) for name in ("espeak", "ffmpeg")}
    paths["espeak"] = paths["espeak"] or shutil.which("espeak-ng")
    if not all(paths.values()):
        raise RuntimeError("Install approved local eSpeak NG, FFmpeg and FFprobe first")
    return {key: str(Path(value).resolve()) for key, value in paths.items()}


def measure(info):
    streams = info["streams"]
    if len(streams) != 2 or {s["codec_name"] for s in streams} != {"h264", "aac"}:
        raise ValueError("expected H.264 and AAC")
    video = next(s for s in streams if s["codec_name"] == "h264")
    return dict(width=video["width"], height=video["height"],
                duration_ms=math.ceil(float(info["format"]["duration"]) * 1000))


def fixture(shop, database=":memory:", fence=lambda: None):
    if shop not in SHOPS:
        raise PermissionError("Fixture workspace only")
    fence()
    plan = prepare(shop, SCENARIO)
    tools = binaries()
    identity = dict(text=plan["script"],
                    model_digest=hashlib.sha256(Path(tools["espeak"]).read_bytes()).hexdigest(),
                    voice_digest=hashlib.sha256(b"fixture-vi-session-only").hexdigest(),
                    settings=dict(sample_rate=24000, speed_percent=100))
    principal = Principal(frozenset([shop]))
    other = next(s for s in SHOPS if s != shop)
    statement = [dict(event_id="r", kind="received", amount=100),
                 dict(event_id="c", kind="cost", amount=20)]
    with closing(sqlite3.connect(database)) as db:
        audio_cache.initialize(db)
        profit_ledger.initialize(db)
        for row in statement:
            profit_ledger.record(db, principal, shop, row["event_id"], row["kind"], row["amount"])
        workspace_registry.initialize(db)
        platform_policy_store.initialize(db)
        account = plan["account"]
        row = db.execute("SELECT revision FROM workspace_bindings WHERE workspace=?", (shop,)).fetchone()
        if row is None:
            revision = workspace_registry.bind(db, shop, plan["channel"], account, str(uuid.uuid4()))
            platform_policy_store.install(db, principal, shop, revision, dict(width=1080, height=1920, max_duration_ms=60000, max_title_chars=80))
        else:
            revision = row[0]
        platform, bound_account, _, enabled = workspace_registry.read(db, shop, revision)
        if (platform, bound_account, enabled) != (plan["channel"], account, 0):
            raise PermissionError("fixture binding mismatch")
        metadata = plan["metadata"]
        package = dict(evidence={"source_verified": False}, metadata=metadata)
        affiliate = dict(workspace=shop, revision=revision, platform=plan["channel"], account=account, allowed_hosts=[plan["host"]], tracking_key="aff", expected_id=shop)
        args = dict(binding_revision=revision, content_package=package, affiliate_policy=affiliate, scenario=SCENARIO, statement=statement, identity=identity, fence=fence, **tools)
        t = time.perf_counter()
        fence()
        first = generate(db, principal, shop, **args)
        cold = (time.perf_counter() - t) * 1000
        fence()
        probe = Path(tools["ffmpeg"]).with_name("ffprobe.exe" if os.name == "nt" else "ffprobe")
        info = subprocess.run([str(probe), "-v", "error", "-show_entries",
                               "stream=codec_name,width,height:format=duration", "-of", "json", "pipe:0"],
                              input=first["video"], capture_output=True, timeout=15, check=True)
        metadata.update(measure(json.loads(info.stdout)))
        fence()
        t = time.perf_counter()
        second = preview(db, principal, shop, binding_revision=revision,
                         content_package=package, affiliate_policy=affiliate,
                         scenario=SCENARIO, statement=statement, identity=identity,
                         local_synth=lambda *_: None)
        second["video"] = first["video"]
        warm = (time.perf_counter() - t) * 1000
        if (not second["cache_hit"] or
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
        # A fresh ephemeral DB must not contain another shop's data.
        if database == ":memory:" and audio_cache.get(db, Principal(frozenset([other])), other, **identity) is not None:
            raise RuntimeError("Cross-workspace cache leak")
        misses, hits = [], []
        # Unique benchmark identities only for ephemeral self-test, not persistent cache.
        for i in range(5 if database == ":memory:" else 0):
            fence()
            ident = dict(identity, text=identity["text"] + " " + str(i))
            local = lambda text, settings: speech(text, settings, fence=fence, **tools)
            t = time.perf_counter()
            a, hit = synthesize(db, principal, shop, identity=ident, local_synth=local)
            misses.append((time.perf_counter() - t) * 1000)
            t = time.perf_counter()
            b, reuse = synthesize(db, principal, shop, identity=ident, local_synth=local)
            hits.append((time.perf_counter() - t) * 1000)
            if hit or not reuse or a != b:
                raise RuntimeError("Cache benchmark acceptance failed")
        report = dict(duration_ms=metadata["duration_ms"], channel=plan["channel"], agents=checks(second), workspace=shop, status="pending_human", external_action_allowed=False,
                      fixture_net_vnd=80, verified_net_vnd=None, cache_reuse=True,
                      audio_miss_median_ms=statistics.median(misses) if misses else None,
                      audio_hit_median_ms=statistics.median(hits) if hits else None, samples=len(hits),
                      initial_cache_hit=first["cache_hit"],
                      preview_cold_ms=cold, preview_warm_ms=warm,
                      video_bytes=len(second["video"]), scope_isolation=True)
        fence()
        return report, second["video"]


def desktop(database, *, smoke=False, exercise=False):
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox

    workspace = Workspace(database)
    root = tk.Tk()
    root.title("AI Auto MMO | Offline workspace")
    root.geometry("960x710")
    root.minsize(800, 560)
    bg, red, gray = "#f5f5f7", "#c71934", "#77777e"
    root.configure(bg=bg, padx=26, pady=20)
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("TButton", padding=10, background="white", foreground=red,
                    font=("Segoe UI", 10, "bold"), borderwidth=0)
    style.map("TButton", foreground=[("disabled", gray)],
              background=[("disabled", "#e9e9ed"), ("active", "#ffe5ea")])
    style.configure("TRadiobutton", background=bg, foreground=red, font=("Segoe UI", 11, "bold"))
    style.map("TRadiobutton", foreground=[("disabled", gray)])
    shop = tk.StringVar(value=SHOPS[0])
    principal = Principal(frozenset(SHOPS))
    header = tk.Frame(root, bg=bg)
    header.pack(fill="x")
    tk.Label(header, text="Studio", font=("Segoe UI", 24, "bold"), bg=bg).pack(side="left")
    selectors = []
    for key, name in CHANNELS.items():
        button = ttk.Radiobutton(header, text=name, value=key, variable=shop,
                                 command=lambda: refresh())
        button.pack(side="right", padx=10)
        selectors.append(button)
    tk.Label(root, text="OFFLINE    /    Sample data only    •    No posting or paid services",
             bg=bg, fg=gray, font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 18))
    body = tk.Frame(root, bg=bg)
    body.pack(fill="both", expand=True)
    rail = tk.Frame(body, bg="white", padx=16, pady=12)
    rail.pack(side="left", fill="y", padx=(0, 14))
    labels = []
    for i, stage in enumerate(STAGES, 1):
        label = tk.Label(rail, text=f"AI{i:02}   {stage}", bg="white", fg=gray,
                         font=("Segoe UI", 11), anchor="w")
        label.pack(fill="x", expand=True)
        labels.append(label)
    output = tk.Text(body, height=8, width=40, wrap="word", state="disabled",
                     relief="flat", padx=20, pady=16, font=("Segoe UI", 11),
                     foreground="#242426", spacing3=5)
    output.pack(fill="both", expand=True)
    actions = tk.Frame(root, bg=bg)
    actions.pack(fill="x", pady=(16, 0))
    reviews = {}
    results = queue.Queue()
    active = None
    video = None

    def show(text):
        output.configure(state="normal")
        output.delete("1.0", "end")
        output.insert("end", text)
        output.configure(state="disabled")

    def refresh():
        nonlocal video
        state = workspace.status(principal, shop.get())
        video = workspace.preview(principal, shop.get()) if active is None else None
        save.configure(state="normal" if video is not None else "disabled")
        key = shop.get()
        plan = prepare(key, SCENARIO)
        details = reviews.get(key, {}) if state["state"] == "completed" else {}
        for stage, label in zip(STAGES, labels):
            pending = details.get(stage) in (None, "Needs review", "Unverified", "Pending review")
            label.configure(fg=gray if pending else red)
        message = [f'{plan["channel"]}   /   {key}   /   {state["state"].upper()}',
                   plan["script"], "Source unverified. Human review required."]
        if state["result"]:
            message.append(f'Preview   •   {state["result"]["video_bytes"]:,} bytes')
        if state["state"] == "failed":
            message.append("Check eSpeak NG, FFmpeg and the workspace binding.")
        message.extend(f"{name}   ·   {value}" for name, value in details.items())
        show("\n".join(message))
        idle = active is None
        start.configure(state="normal" if idle and state["state"] in ("idle", "completed", "failed") else "disabled")
        stop.configure(state="normal" if state["state"] == "running" else "disabled")
        recover.configure(state="normal" if idle and state["state"] in ("running", "stopping", "review") else "disabled")
        for selector in selectors:
            selector.configure(state="normal" if idle else "disabled")

    def work(value, token):
        try:
            report, data = fixture(value, str(database), lambda: workspace.fence(principal, value, token))
        except Exception:
            report, data = None, None
        try:
            workspace.finish(principal, value, token, report, data)
            if workspace.status(principal, value)["state"] != "completed":
                data = None
        except Exception:
            data = None
            try:
                workspace.finish(principal, value, token)
            except Exception:
                pass
        results.put((data, report if data else None))

    def poll():
        nonlocal active, video
        try:
            video, report = results.get_nowait()
        except queue.Empty:
            root.after(100, poll)
            return
        active = None
        if report:
            key = shop.get()
            reviews[key] = report["agents"]
        save.configure(state="normal" if video is not None else "disabled")
        refresh()

    def run():
        nonlocal active, video
        value = shop.get()
        try:
            token = workspace.start(principal, value)
        except PermissionError:
            refresh()
            return
        video = None
        save.configure(state="disabled")
        reviews.pop(value, None)
        active = threading.Thread(target=work, args=(value, token), daemon=False)
        active.start()
        refresh()
        root.after(100, poll)

    def request_stop():
        workspace.stop(principal, shop.get())
        refresh()

    def recovery():
        value = shop.get()
        state = workspace.status(principal, value)["state"]
        if state in ("running", "stopping"):
            if messagebox.askyesno("Recovery", "Confirm the previous local process and all native media workers have exited. Discard the interrupted run?"):
                workspace.abandon(principal, value)
        elif state == "review":
            if messagebox.askyesno("Recovery", "Discard reviewed fixture run? Nothing will be replayed."):
                workspace.discard(principal, value)
        refresh()

    def export():
        video_data = workspace.preview(principal, shop.get())
        if video_data is None:
            return
        name = filedialog.asksaveasfilename(defaultextension=".mp4")
        if name:
            try:
                with open(name, "xb") as dest:
                    dest.write(video_data)
            except OSError:
                messagebox.showerror("Export", "Cannot create new file.")

    def export_status():
        name = filedialog.asksaveasfilename(defaultextension=".json")
        if name:
            try:
                workspace.export(principal, shop.get(), name)
            except OSError:
                messagebox.showerror("Export", "Cannot create new file.")

    def close():
        if active is not None:
            request_stop()
            messagebox.showinfo("Stopping", "Wait for local media worker termination, then close.")
        else:
            root.destroy()

    start = ttk.Button(actions, text="Run preview", command=run)
    stop = ttk.Button(actions, text="Stop", command=request_stop)
    recover = ttk.Button(actions, text="Recovery", command=recovery)
    save = ttk.Button(actions, text="Save MP4", command=export, state="disabled")
    status = ttk.Button(actions, text="Save JSON", command=export_status)
    for button in (start, stop, recover, save, status):
        button.pack(side="left", padx=(0, 6))
    ttk.Button(actions, text="Publish", state="disabled").pack(side="right")
    root.protocol("WM_DELETE_WINDOW", close)
    refresh()
    if smoke:
        try:
            root.update_idletasks()
            root.update()
            if not root.winfo_viewable() or start.instate(['disabled']) or not save.instate(['disabled']):
                raise RuntimeError('GUI initial state invalid')
            if exercise:
                start.invoke()
                deadline = time.monotonic() + 180
                while active and time.monotonic() < deadline:
                    root.update()
                    time.sleep(.02)
                if active or save.instate(["disabled"]) or not reviews:
                    raise RuntimeError("GUI run failed")
                with database.with_suffix(".mp4").open("xb") as out:
                    out.write(video)
            shop.set(SHOPS[1])
            refresh()
            root.update()
            if not save.instate(["disabled"]):
                raise RuntimeError("preview crossed workspaces")
        finally:
            root.destroy()
        print('GUI_SMOKE_PASS')
        return
    root.mainloop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="run local two-shop acceptance")
    parser.add_argument("--output", type=Path, help="create fixture-a MP4, never overwrite")
    default_db = Path(os.environ.get("LOCALAPPDATA", Path.home() / ".local" / "share")) / "AI00-Offline" / "channels-v1.sqlite"
    parser.add_argument("--database", type=Path)
    parser.add_argument("--gui-smoke", action="store_true")
    parser.add_argument("--gui-run-test", action="store_true")
    args = parser.parse_args()
    if args.gui_run_test:
        if args.output or args.gui_smoke or args.self_test or not args.database or args.database.exists():
            parser.error("GUI run test requires a fresh database and no other test")
        desktop(args.database, smoke=True, exercise=True)
        return
    if args.gui_smoke:
        if args.self_test or args.output:
            parser.error("GUI smoke must run alone")
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            desktop(Path(directory)/"workspace.sqlite", smoke=True)
        return
    if args.self_test:
        reports = []
        for shop in SHOPS:
            report, data = fixture(shop)
            if shop == SHOPS[0]:
                video = data
            reports.append(report)
        if args.output:
            with args.output.open("xb") as dest:
                dest.write(video)
        print(json.dumps(reports, indent=2))
    elif args.output:
        parser.error("--output requires --self-test")
    else:
        desktop(args.database or default_db)


if __name__ == "__main__":
    main()
