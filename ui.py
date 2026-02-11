# main.py

import tkinter as tk
from src.client import do_something   # import function

def on_button_click():
    do_something()

root = tk.Tk()
root.title("Simple App")
root.geometry("300x150")

button = tk.Button(
    root,
    text="Click Me",
    command=on_button_click,
    width=20,
    height=2
)

button.pack(pady=40)

root.mainloop()
