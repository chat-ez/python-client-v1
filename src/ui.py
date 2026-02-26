# main.py

from tkinter import simpledialog, ttk
import tkinter as tk
from client import do_something, get_rooms, send_hello, send_message_to_server   # import function
from crypto import check_keys
from data.message import Message
from data.server import Server
from data.room import Room
import time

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
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title("Chat App")
        root.geometry("1000x650")
        root.minsize(800, 500)

        # ---- Data model ----
        # Keyed by server "name" (you’re using IP as the name right now)
        self.servers: dict[str, Server] = {}

        self.current_server: Server | None = None
        self.current_room: Room | None = None

        # (Optional) your local user id / name
        self.user_id = "TestClient"

        # ---- Top bar: servers (Notebook) + plus button ----
        topbar = ttk.Frame(root)
        topbar.pack(fill="x")

        self.server_tabs = ttk.Notebook(topbar)
        self.server_tabs.pack(side="left", fill="x", expand=True)

        self.plus_btn = ttk.Button(topbar, text="+", width=3, command=self.open_join_popup)
        self.plus_btn.pack(side="right", padx=8, pady=6)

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

        self.where_label = ttk.Label(header, text="Join a server (+) to begin", font=("Segoe UI", 12, "bold"))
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

        # No auto-select at startup because servers dict is empty now.
        # User clicks + to join first.

    # ---------------- Join popup ----------------

    def open_join_popup(self):
        win = tk.Toplevel(self.root)
        win.title("Join Server")
        win.resizable(False, False)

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

        ttk.Button(btn_row, text="Join", command=do_join).pack(side="right")

        ip_entry.bind("<Return>", lambda e: do_join())
        win.bind("<Escape>", lambda e: win.destroy())

        # Center popup relative to root
        self.root.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() // 2) - 160
        y = self.root.winfo_rooty() + (self.root.winfo_height() // 2) - 60
        win.geometry(f"+{x}+{y}")

    def join_server(self, ip: str):
        server_name = ip  # keep “IP as name” for now

        # Already joined -> just switch to it
        if server_name in self.servers:
            self.switch_to_server_tab(server_name)
            return

        response, rooms_data = get_rooms(ip)
        if response != 200:
            print(f"Failed to join {ip}: {response}")
            return

        # Build Server + Rooms using your data classes
        server = Server(server_id=ip, name=server_name)
        server.rooms = [Room.from_dict(r) for r in rooms_data]

        self.servers[server_name] = server

        # Add a new tab for this server
        frame = ttk.Frame(self.server_tabs)
        self.server_tabs.add(frame, text=server_name)

        # Switch to it (this will trigger select_server via tab event)
        self.switch_to_server_tab(server_name)

    def switch_to_server_tab(self, server_name: str):
        for i in range(self.server_tabs.index("end")):
            if self.server_tabs.tab(i, "text") == server_name:
                self.server_tabs.select(i)
                break

    # ---------------- Server switching ----------------

    def on_server_changed(self, _event=None):
        idx = self.server_tabs.index(self.server_tabs.select())
        server_name = self.server_tabs.tab(idx, "text")
        self.select_server(server_name)

    def select_server(self, server_name: str):
        server = self.servers.get(server_name)
        if not server:
            return

        self.current_server = server

        # Populate rooms list from Server.rooms
        self.rooms_list.delete(0, tk.END)
        for room in server.rooms:
            self.rooms_list.insert(tk.END, room.name)

        # Auto-select first room if exists
        if server.rooms:
            self.rooms_list.selection_set(0)
            self.select_room_by_index(0)
        else:
            self.current_room = None
            self.where_label.config(text=f"{server.name} (no rooms)")
            self.render_messages([])

    # ---------------- Room switching ----------------

    def on_room_select(self, _event=None):
        sel = self.rooms_list.curselection()
        if not sel:
            return
        self.select_room_by_index(sel[0])

    def select_room_by_index(self, idx: int):
        if not self.current_server:
            return
        if idx < 0 or idx >= len(self.current_server.rooms):
            return

        room = self.current_server.rooms[idx]
        self.current_room = room
        self.where_label.config(text=f"{self.current_server.name}  •  #{room.name}")
        self.render_room_messages()
        self.msg_entry.focus_set()

    # ---------------- Rendering ----------------

    def render_room_messages(self):
        if not self.current_room:
            self.render_messages([])
            return
        self.render_messages(self.current_room.messages)

    def render_messages(self, msgs: list[Message]):
        self.chat_text.configure(state="normal")
        self.chat_text.delete("1.0", tk.END)

        for m in msgs:
            # You can format however you want; this is a safe default.
            # If you later have usernames, map user_id -> display name here.
            self.chat_text.insert(tk.END, f"{m.user_id}: {m.content}\n")

        self.chat_text.configure(state="disabled")
        self.chat_text.see(tk.END)

    # ---------------- Sending ----------------

    def send_message(self):
        if not self.current_server or not self.current_room:
            return

        text = self.msg_var.get().strip()
        if not text:
            return

        # # Optimistic UI append (local)
        # local_msg = Message(
        #     message_id=f"local-{int(time.time() * 1000)}",
        #     user_id=self.user_id,
        #     content=text,
        #     timestamp=int(time.time()),
        # )
        # self.current_room.messages.append(local_msg)

        # Send to server (network)
        # NOTE: you currently pass room name, keep that consistent with your backend.
        status, messages = send_message_to_server(self.current_server.id, self.current_room.id, self.user_id, text)
        if status == 200 and messages is not None:
            # Update room messages with server response (which includes the new message with real ID)
            self.current_room.messages = messages

        self.msg_var.set("")
        self.render_room_messages()