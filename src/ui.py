# main.py

from tkinter import simpledialog
import tkinter as tk
from client import do_something, send_hello   # import function
from crypto import check_keys

def on_button_click():
    send_hello()


def validate_input(text):
    """
    Runs after user enters text.
    Return True or False.
    """
    return text == "secret"

# -------------------------
# UI App
# -------------------------

class App:
    def __init__(self, root):
        self.root = root
        root.title("Conditional UI")
        root.geometry("300x200")

        # Button widget
        self.button = tk.Button(
            root,
            text="Main Button",
            command=on_button_click
        )

        # Input widgets
        self.entry = tk.Entry(root)
        self.submit_btn = tk.Button(
            root,
            text="Submit",
            command=self.handle_submit
        )

        # Decide what to show first
        if check_keys():
            self.show_button()
        else:
            self.show_input()

    # -------------------------

    def show_button(self):
        self.hide_all()
        self.button.pack(pady=40)

    def show_input(self):
        self.hide_all()
        self.entry.pack(pady=10)
        self.submit_btn.pack()

    def hide_all(self):
        self.button.pack_forget()
        self.entry.pack_forget()
        self.submit_btn.pack_forget()

    # -------------------------

    def handle_submit(self):
        text = self.entry.get()

        if validate_input(text):
            self.entry.delete(0, tk.END)
            self.show_button()
        else:
            print("Invalid input, try again")