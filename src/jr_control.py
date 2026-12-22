"""JR Control hardware dashboard."""
import json
import queue
import threading
import tkinter as tk
from tkinter import ttk
from jr_diagnostics import inventory

BG="#11151d"
PANEL="#1c2432"
FG="#e9effa"

def main():
    root=tk.Tk()
    root.title("JR Control")
    root.configure(bg=BG)
    root.attributes("-fullscreen", True)
    root.minsize(640, 400)
    style=ttk.Style(root)
    style.theme_use("clam")
    style.configure("TButton",padding=10,font=("DejaVu Sans",11))
    results=queue.Queue()
    header=tk.Frame(root,bg=BG)
    header.pack(fill="x",padx=28,pady=(24,12))
    tk.Label(header,text="JR CONTROL",font=("DejaVu Sans",25,"bold"),bg=BG,fg=FG).pack(side="left")
    tk.Label(header,text="BUILD 001",font=("DejaVu Sans",10),bg=BG,fg="#8fa7c6").pack(side="right")
    status=tk.StringVar(value="Scanning hardware…")
    tk.Label(root,textvariable=status,bg=PANEL,fg="#9ccaff",font=("DejaVu Sans",13),anchor="w",padx=16,pady=14).pack(fill="x",padx=28)
    output=tk.Text(root,bg=PANEL,fg=FG,relief="flat",padx=14,pady=14,wrap="word",font=("DejaVu Sans Mono",10))
    output.pack(fill="both",expand=True,padx=28,pady=12)
    output.configure(state="disabled")
    controls=tk.Frame(root,bg=BG)
    controls.pack(fill="x",padx=28,pady=(0,20))
    def refresh():
        scan.configure(state="disabled")
        status.set("Scanning hardware…")
        threading.Thread(target=lambda:results.put(inventory()),daemon=True).start()
    def poll():
        try:
            d=results.get_nowait()
        except queue.Empty:
            pass
        else:
            status.set(f"Bluetooth controllers: {len(d['controllers'])}  •  Input devices: {len(d['input_devices'])}  •  HID not yet verified")
            output.configure(state="normal")
            output.delete("1.0","end")
            output.insert("end",json.dumps(d,indent=2))
            output.configure(state="disabled")
            scan.configure(state="normal")
        root.after(100,poll)
    scan=ttk.Button(controls,text="Rescan",command=refresh)
    scan.pack(side="left")
    ttk.Button(controls,text="Exit fullscreen",command=lambda:root.attributes("-fullscreen",False)).pack(side="right")
    root.bind("<Escape>",lambda _:root.attributes("-fullscreen",False))
    root.after(100,poll)
    root.after(100,refresh)
    root.update_idletasks()
    print("JR_CONTROL_UI_READY",flush=True)
    root.mainloop()

if __name__=="__main__":
    main()
