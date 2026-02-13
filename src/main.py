import tkinter as tk
from crypto import check_keys
from ui import App

if __name__ == "__main__":
    check_keys()  # check keys on startup
    root = tk.Tk()
    app = App(root)
    root.mainloop()