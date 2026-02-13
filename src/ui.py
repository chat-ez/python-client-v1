# main.py

from tkinter import simpledialog, ttk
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
        root.title("Chat App")
        root.geometry("1000x650")
        root.minsize(800, 500)

        # ---- Data model ----
        self.servers = {
            "Personal": ["general", "random", "notes"],
            "Work": ["announcements", "project-alpha", "support"],
            "Gaming": ["lfg", "clips", "voice-chat"],
        }
        self.messages = {}  # (server, room) -> [lines]
        for s, rooms in self.servers.items():
            for r in rooms:
                self.messages[(s, r)] = []

        self.current_server = None
        self.current_room = None

        # ---- Top bar: servers (Notebook) + plus button ----
        topbar = ttk.Frame(root)
        topbar.pack(fill="x")

        self.server_tabs = ttk.Notebook(topbar)
        self.server_tabs.pack(side="left", fill="x", expand=True)

        self.plus_btn = ttk.Button(topbar, text="+", width=3, command=self.open_join_popup)
        self.plus_btn.pack(side="right", padx=8, pady=6)

        for server_name in self.servers.keys():
            frame = ttk.Frame(self.server_tabs)
            self.server_tabs.add(frame, text=server_name)

        self.server_tabs.bind("<<NotebookTabChanged>>", self.on_server_changed)

        # ---- Main area: left rooms / right chat ----
        self.main = ttk.Panedwindow(root, orient="horizontal")
        self.main.pack(fill="both", expand=True)

        self.left = ttk.Frame(self.main, padding=8)
        self.right = ttk.Frame(self.main, padding=8)
        self.main.add(self.left, weight=1)
        self.main.add(self.right, weight=4)

        # Left: rooms list
        ttk.Label(self.left, text="Rooms").pack(anchor="w", pady=(0, 6))

        rooms_frame = ttk.Frame(self.left)
        rooms_frame.pack(fill="both", expand=True)

        self.rooms_list = tk.Listbox(rooms_frame, activestyle="dotbox")
        self.rooms_list.pack(side="left", fill="both", expand=True)

        rooms_scroll = ttk.Scrollbar(rooms_frame, orient="vertical", command=self.rooms_list.yview)
        rooms_scroll.pack(side="right", fill="y")
        self.rooms_list.configure(yscrollcommand=rooms_scroll.set)

        self.rooms_list.bind("<<ListboxSelect>>", self.on_room_select)

        # Right: chat header
        header = ttk.Frame(self.right)
        header.pack(fill="x")

        self.where_label = ttk.Label(header, text="Select a server/room", font=("Segoe UI", 12, "bold"))
        self.where_label.pack(anchor="w")

        # Right: chat area
        chat_frame = ttk.Frame(self.right)
        chat_frame.pack(fill="both", expand=True, pady=(8, 8))

        self.chat_text = tk.Text(chat_frame, wrap="word", state="disabled")
        self.chat_text.pack(side="left", fill="both", expand=True)

        chat_scroll = ttk.Scrollbar(chat_frame, orient="vertical", command=self.chat_text.yview)
        chat_scroll.pack(side="right", fill="y")
        self.chat_text.configure(yscrollcommand=chat_scroll.set)

        # Right: composer
        composer = ttk.Frame(self.right)
        composer.pack(fill="x")

        self.msg_var = tk.StringVar()
        self.msg_entry = ttk.Entry(composer, textvariable=self.msg_var)
        self.msg_entry.pack(side="left", fill="x", expand=True)

        self.send_btn = ttk.Button(composer, text="Send", command=self.send_message)
        self.send_btn.pack(side="right", padx=(8, 0))

        self.msg_entry.bind("<Return>", lambda e: self.send_message())

        # ---- Initialize selection ----
        first_server = list(self.servers.keys())[0]
        self.select_server(first_server)

    # ---------------- Join popup ----------------

    def open_join_popup(self):
        win = tk.Toplevel(self.root)
        win.title("Join Server")
        win.resizable(False, False)

        # Make it feel "modal"
        win.transient(self.root)
        win.grab_set()

        container = ttk.Frame(win, padding=12)
        container.pack(fill="both", expand=True)

        ttk.Label(container, text="enter ip").pack(anchor="w")

        ip_var = tk.StringVar()
        ip_entry = ttk.Entry(container, textvariable=ip_var, width=35)
        ip_entry.pack(fill="x", pady=(6, 10))
        ip_entry.focus_set()

        btn_row = ttk.Frame(container)
        btn_row.pack(fill="x")

        def do_join():
            ip = ip_var.get().strip()
            if not ip:
                return
            self.join_server(ip)
            win.destroy()

        join_btn = ttk.Button(btn_row, text="Join", command=do_join)
        join_btn.pack(side="right")

        # Enter to join, Esc to close
        ip_entry.bind("<Return>", lambda e: do_join())
        win.bind("<Escape>", lambda e: win.destroy())

        # Center popup relative to root
        self.root.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() // 2) - 160
        y = self.root.winfo_rooty() + (self.root.winfo_height() // 2) - 60
        win.geometry(f"+{x}+{y}")

    def join_server(self, ip: str):
        # Stub: treat IP as a new server name and create a default room list.
        # Replace this with real "connect + fetch rooms" logic.
        server_name = ip

        if server_name in self.servers:
            # already exists -> just switch to it
            self.switch_to_server_tab(server_name)
            return

        self.servers[server_name] = ["general"]
        self.messages[(server_name, "general")] = []

        frame = ttk.Frame(self.server_tabs)
        self.server_tabs.add(frame, text=server_name)
        self.switch_to_server_tab(server_name)

    def switch_to_server_tab(self, server_name: str):
        for i in range(self.server_tabs.index("end")):
            if self.server_tabs.tab(i, "text") == server_name:
                self.server_tabs.select(i)
                break

    # ---------------- Server switching ----------------

    def on_server_changed(self, _event=None):
        idx = self.server_tabs.index(self.server_tabs.select())
        server = self.server_tabs.tab(idx, "text")
        self.select_server(server)

    def select_server(self, server: str):
        self.current_server = server

        self.rooms_list.delete(0, tk.END)
        for room in self.servers[server]:
            self.rooms_list.insert(tk.END, room)

        if self.servers[server]:
            self.rooms_list.selection_set(0)
            self.select_room(self.servers[server][0])
        else:
            self.current_room = None
            self.where_label.config(text=f"{server} (no rooms)")
            self.render_messages([])

    # ---------------- Room switching ----------------

    def on_room_select(self, _event=None):
        sel = self.rooms_list.curselection()
        if not sel:
            return
        room = self.rooms_list.get(sel[0])
        self.select_room(room)

    def select_room(self, room: str):
        self.current_room = room
        self.where_label.config(text=f"{self.current_server}  •  #{room}")
        self.render_room_messages()
        self.msg_entry.focus_set()

    # ---------------- Rendering ----------------

    def render_room_messages(self):
        key = (self.current_server, self.current_room)
        msgs = self.messages.get(key, [])
        self.render_messages(msgs)

    def render_messages(self, msgs):
        self.chat_text.configure(state="normal")
        self.chat_text.delete("1.0", tk.END)
        for line in msgs:
            self.chat_text.insert(tk.END, line + "\n")
        self.chat_text.configure(state="disabled")
        self.chat_text.see(tk.END)

    # ---------------- Sending ----------------

    def send_message(self):
        if not self.current_server or not self.current_room:
            return

        text = self.msg_var.get().strip()
        if not text:
            return

        key = (self.current_server, self.current_room)
        self.messages.setdefault(key, []).append(f"You: {text}")

        self.msg_var.set("")
        self.render_room_messages()