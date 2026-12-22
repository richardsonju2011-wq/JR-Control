"""JR Control hardware dashboard."""
import json
import queue
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from jr_diagnostics import inventory
from hid_reports import key_usage, keyboard_report, mouse_report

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
    pairing=tk.StringVar(value="Bluetooth HID: stopped")
    peripheral=None
    capture=None
    pair_deadline=None
    import time
    pressed={}
    buttons=0
    center=(0,0)
    tk.Label(root,textvariable=status,bg=PANEL,fg="#9ccaff",font=("DejaVu Sans",13),anchor="w",padx=16,pady=14).pack(fill="x",padx=28)
    tk.Label(root,textvariable=pairing,bg=BG,fg="#9ccaff",anchor="w",padx=28,pady=8).pack(fill="x")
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
    def update_status(text):
        pairing.set(text)
    def approve(device,prompt):
        if pair_deadline is None or time.monotonic()>pair_deadline:
            return False
        return messagebox.askyesno("Confirm Bluetooth pairing",prompt+"\nOnly approve your own receiving device.",parent=root)
    def start_pairing():
        nonlocal peripheral,pair_deadline
        if peripheral is not None:
            stop_pairing()
        try:
            from ble_hid import Peripheral
            pair_deadline=time.monotonic()+120
            peripheral=Peripheral(approve,update_status)
            pairing.set("Starting Bluetooth HID…")
        except Exception as exc:
            pairing.set(f"Unable to start HID: {exc}")
            peripheral=None
    def end_capture(event=None):
        nonlocal capture,buttons
        if peripheral:
            try: peripheral.release()
            except Exception: pass
        pressed.clear()
        buttons=0
        if capture is not None:
            window=capture
            capture=None
            window.destroy()
        if peripheral and not peripheral.closed:
            pairing.set("Local control restored. Select Control to reconnect.")
        return "break"
    def stop_pairing():
        nonlocal peripheral,pair_deadline
        end_capture()
        if peripheral is not None:
            peripheral.close()
        peripheral=None
        pair_deadline=None
        pairing.set("Bluetooth HID: stopped")
    def send(**kwargs):
        try:
            if not peripheral or not peripheral.send(**kwargs):
                end_capture()
                pairing.set("Receiver disconnected or more than one connected; input stopped.")
        except Exception as exc:
            end_capture()
            pairing.set(f"Input stopped: {exc}")
    def start_control():
        nonlocal capture,center,pair_deadline,buttons
        if not peripheral:
            pairing.set("Start pairing first.")
            return
        try:
            name=peripheral.select_peer()
        except Exception as exc:
            pairing.set(str(exc))
            return
        pair_deadline=None
        capture=tk.Toplevel(root)
        capture.configure(bg=BG)
        capture.attributes("-fullscreen",True)
        capture.title("JR Control — active input")
        capture.protocol("WM_DELETE_WINDOW",end_capture)
        capture.configure(cursor="none")
        tk.Label(capture,text=f"Controlling {name}",bg=BG,fg=FG,font=("DejaVu Sans",24,"bold")).pack(pady=(42,12))
        tk.Label(capture,text="F12 or Escape returns control to BARLA",bg=BG,fg="#9ccaff",font=("DejaVu Sans",14)).pack()
        capture.update_idletasks()
        center=(capture.winfo_screenwidth()//2,capture.winfo_screenheight()//2)
        capture.focus_force()
        def key_down(event):
            if event.keysym in ("F12","Escape"):
                return end_capture()
            usage=key_usage(event.keysym)
            if usage is not None and event.keycode not in pressed:
                pressed[event.keycode]=usage
                send(keyboard=keyboard_report(pressed.values()))
            return "break"
        def key_up(event):
            if event.keycode in pressed:
                pressed.pop(event.keycode)
                send(keyboard=keyboard_report(pressed.values()))
            return "break"
        def motion(event):
            if capture is None: return
            dx,dy=event.x_root-center[0],event.y_root-center[1]
            if dx or dy:
                send(mouse=mouse_report(buttons,dx,dy))
                if capture is not None:
                    capture.event_generate("<Motion>",warp=True,x=center[0],y=center[1])
        def click(event,down):
            nonlocal buttons
            if event.num in (4,5):
                if down: send(mouse=mouse_report(buttons,wheel=1 if event.num==4 else -1))
                return
            mask={1:1,2:4,3:2}.get(event.num,0)
            if mask:
                buttons=(buttons|mask) if down else (buttons&~mask)
                send(mouse=mouse_report(buttons))
        capture.bind("<KeyPress>",key_down)
        capture.bind("<KeyRelease>",key_up)
        capture.bind("<Motion>",motion)
        capture.bind("<ButtonPress>",lambda event:click(event,True))
        capture.bind("<ButtonRelease>",lambda event:click(event,False))
        capture.bind("<FocusOut>",lambda event:end_capture() if event.widget is capture else None)
        capture.event_generate("<Motion>",warp=True,x=center[0],y=center[1])
        pairing.set(f"Controlling {name}")
    def bluetooth_poll():
        nonlocal peripheral,pair_deadline
        if peripheral is not None:
            try:
                from ble_hid import pump
                pump()
                if peripheral.closed:
                    peripheral=None
                elif pair_deadline and time.monotonic()>pair_deadline:
                    # Keep a single paired receiver connected for explicit Control;
                    # otherwise end the discoverable session.
                    peers=peripheral.peers()
                    if len(peers)==1 and peers[0][2]:
                        import dbus
                        peripheral.props.Set("org.bluez.Adapter1","Pairable",dbus.Boolean(False))
                        pair_deadline=None
                        pairing.set("Receiver paired. Select Control to begin.")
                    else:
                        stop_pairing()
                        pairing.set("Pairing timed out.")
                elif capture is not None and not peripheral.can_send():
                    end_capture()
            except Exception as exc:
                stop_pairing()
                pairing.set(f"Bluetooth error: {exc}")
        root.after(100,bluetooth_poll)
    scan=ttk.Button(controls,text="Rescan",command=refresh)
    scan.pack(side="left",padx=(0,8))
    ttk.Button(controls,text="Pair",command=start_pairing).pack(side="left",padx=(0,8))
    ttk.Button(controls,text="Control",command=start_control).pack(side="left",padx=(0,8))
    ttk.Button(controls,text="Stop",command=stop_pairing).pack(side="left")
    ttk.Button(controls,text="Exit fullscreen",command=lambda:root.attributes("-fullscreen",False)).pack(side="right")
    root.bind("<Escape>",lambda _:root.attributes("-fullscreen",False))
    root.after(100,poll)
    root.after(100,refresh)
    root.after(100,bluetooth_poll)
    root.protocol("WM_DELETE_WINDOW",lambda:(stop_pairing(),root.destroy()))
    root.update_idletasks()
    print("JR_CONTROL_UI_READY",flush=True)
    root.mainloop()

if __name__=="__main__":
    main()
