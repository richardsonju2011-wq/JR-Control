import tkinter as tk
from tkinter import ttk
import threading
import json
from jr_diagnostics import inventory

root = tk.Tk()
root.title("JR Control | Build 001")
root.geometry("900x600")
root.configure(bg="#10151f")
tk.Label(root,text="JR CONTROL",font=("Sans",28,"bold"),fg="#60a5fa",bg="#10151f").pack(pady=20)
tk.Label(root,text="BARLA • Hardware diagnostics • HID not enabled",fg="white",bg="#10151f").pack()
output=tk.Text(root,bg="#1b2535",fg="white",wrap="word")
output.pack(fill="both",expand=True,padx=24,pady=16)
def refresh():
    button.config(state="disabled")
    def work():
        result=json.dumps(inventory(),indent=2)
        root.after(0,lambda: display(result))
    threading.Thread(target=work,daemon=True).start()
def display(result):
    output.delete("1.0","end")
    output.insert("end",result)
    button.config(state="normal")
button=ttk.Button(root,text="Scan hardware",command=refresh)
button.pack(pady=10)
root.bind("<Escape>",lambda event: root.destroy())
root.after(100,refresh)
root.mainloop()
