import os
import tkinter as tk
from datetime import datetime
from pathlib import Path


LOG_FILE = Path("logs") / "app.log"


def timestamp():
    return datetime.now().strftime("%H:%M:%S")


def write_to_file(message):
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(f"[{timestamp()}] {message}\n")


def write_to_textbox(textbox, message):
    line = f"[{timestamp()}] {message}"
    textbox.insert(tk.END, line + "\n")
    textbox.see(tk.END)
    textbox.update_idletasks()
    write_to_file(message)


def clear_textbox(textbox):
    textbox.delete("1.0", tk.END)
