"""Read-only offline desktop shell; no publishing or credential controls."""
import tkinter as tk
from tkinter import ttk

def main():
    root=tk.Tk()
    root.title("AI Auto MMO - Offline")
    root.geometry("560x320")
    frame=ttk.Frame(root,padding=20)
    frame.pack(fill="both",expand=True)
    ttk.Label(frame,text="AI Auto MMO Vietnam",font=("Segoe UI",18)).pack(anchor="w")
    ttk.Label(frame,text="Offline preview only / Manual review required").pack(anchor="w",pady=12)
    ttk.Label(frame,text="Live API: OFF | Publishing: OFF | Paid services: OFF").pack(anchor="w")
    ttk.Button(frame,text="Close",command=root.destroy).pack(anchor="e",pady=20)
    root.mainloop()

if __name__=="__main__":
    main()
