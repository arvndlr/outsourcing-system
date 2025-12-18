# gui.py
import tkinter as tk
from tkinter import ttk, messagebox

from db import DatabaseManager

from tabs.client_tab import ClientTab
from tabs.candidate_tab import CandidateTab
from tabs.matching_tab import MatchingTab
from tabs.report_tab import ReportTab
from tabs.admin_tab import AdminTab


class OutsourcingApp(tk.Tk):
    def __init__(self, db, user_id, username, role):
        super().__init__()
        self.db = db
        self.user_id = user_id
        self.username = username
        self.user_role = role
        self.title("Labor and Manpower Outsourcing System")
        self.geometry("1400x800")
        self.minsize(1200, 700)

        self.colors = {
            "primary": "#1e40af",
            "primary_dark": "#1e3a8a",
            "secondary": "#475569",
            "accent": "#d97706",
            "success": "#059669",
            "warning": "#d97706",
            "error": "#dc2626",
            "background": "#f1f5f9",
            "surface": "#ffffff",
            "surface_dark": "#e2e8f0",
            "text_primary": "#0f172a",
            "text_secondary": "#475569",
            "border": "#cbd5e1",
            "shadow": "#94a3b8",
        }

        self.setup_modern_styles()
        self.configure(bg=self.colors["background"])

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        try:
            self.db = DatabaseManager()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
            raise

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(pady=20, padx=20, expand=True, fill="both")

        # Tab registry for cross-refresh
        self.tabs = {}

        # Create tabs based on user role
        if self.user_role == "admin":
            self.tabs["admin"] = AdminTab(self, self.notebook)
            self.tabs["clients"] = ClientTab(self, self.notebook)
            self.tabs["candidates"] = CandidateTab(self, self.notebook)
            self.tabs["matching"] = MatchingTab(self, self.notebook)
            self.tabs["reports"] = ReportTab(self, self.notebook)
        elif self.user_role == "client":
            # Clients can only view reports and their own client management
            self.tabs["clients"] = ClientTab(self, self.notebook, readonly=True)
            self.tabs["reports"] = ReportTab(self, self.notebook)

        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_change)

        self.create_status_bar()
        self.create_menu_bar()
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

        # initial load
        first_tab = list(self.tabs.keys())[0]
        self.after(50, self.tabs[first_tab].on_show)

    def setup_modern_styles(self):
        style = ttk.Style()

        style.configure("TFrame", background=self.colors["background"])
        style.configure(
            "TLabel",
            background=self.colors["background"],
            foreground=self.colors["text_primary"],
        )
        style.configure("TButton", font=("Segoe UI", 10, "bold"))
        style.configure("TEntry", font=("Segoe UI", 10), padding=(8, 4))
        style.configure("TCombobox", font=("Segoe UI", 10), padding=(8, 4))

        style.configure(
            "Primary.TButton",
            background=self.colors["primary"],
            foreground=self.colors["text_primary"],
            borderwidth=0,
            focusthickness=0,
            focuscolor=self.colors["primary"],
            font=("Segoe UI", 10, "bold"),
            padding=(25, 10),
        )
        style.map(
            "Primary.TButton",
            background=[
                ("active", self.colors["primary_dark"]),
                ("pressed", self.colors["primary_dark"]),
            ],
            foreground=[
                ("active", self.colors["text_primary"]),
                ("pressed", self.colors["text_primary"]),
            ],
        )

        style.configure(
            "Secondary.TButton",
            background=self.colors["surface"],
            foreground=self.colors["text_primary"],
            borderwidth=1,
            relief="solid",
            font=("Segoe UI", 10),
            padding=(15, 6),
        )
        style.map(
            "Secondary.TButton",
            background=[("active", self.colors["surface_dark"])],
            foreground=[("active", self.colors["text_primary"])],
        )

        # IMPORTANT: you used this style in ClientTab
        style.configure(
            "Success.TButton",
            background=self.colors["success"],
            foreground=self.colors["text_primary"],
            borderwidth=0,
            focusthickness=0,
            focuscolor=self.colors["success"],
            font=("Segoe UI", 10, "bold"),
            padding=(18, 10),
        )
        style.map(
            "Success.TButton",
            background=[
                ("active", self.colors["success"]),
                ("pressed", self.colors["success"]),
            ],
            foreground=[
                ("active", self.colors["text_primary"]),
                ("pressed", self.colors["text_primary"]),
            ],
        )

        style.configure(
            "Title.TLabel",
            font=("Segoe UI", 24, "bold"),
            foreground=self.colors["primary"],
            background=self.colors["background"],
        )
        style.configure(
            "Subtitle.TLabel",
            font=("Segoe UI", 14),
            foreground=self.colors["text_secondary"],
            background=self.colors["background"],
        )
        style.configure(
            "CardTitle.TLabel",
            font=("Segoe UI", 18, "bold"),
            foreground=self.colors["text_primary"],
            background=self.colors["surface"],
        )

        style.configure(
            "TNotebook", background=self.colors["background"], borderwidth=0
        )
        style.configure(
            "TNotebook.Tab",
            background=self.colors["surface"],
            foreground=self.colors["text_primary"],
            font=("Segoe UI", 11, "bold"),
            padding=(25, 12),
            borderwidth=1,
        )
        style.map(
            "TNotebook.Tab",
            background=[
                ("selected", self.colors["primary"]),
                ("active", self.colors["surface_dark"]),
            ],
            foreground=[
                ("selected", self.colors["text_primary"]),
                ("active", self.colors["text_primary"]),
            ],
        )

        style.configure(
            "Treeview",
            background=self.colors["surface"],
            foreground=self.colors["text_primary"],
            fieldbackground=self.colors["surface"],
            borderwidth=1,
            relief="solid",
            font=("Segoe UI", 10),
            rowheight=28,
        )
        style.configure(
            "Treeview.Heading",
            background=self.colors["surface_dark"],
            foreground=self.colors["text_primary"],
            font=("Segoe UI", 10, "bold"),
            borderwidth=1,
            relief="solid",
            padding=(8, 6),
        )

        style.configure(
            "TEntry",
            fieldbackground=self.colors["surface"],
            borderwidth=1,
            relief="solid",
            font=("Segoe UI", 10),
            padding=(8, 4),
        )
        style.configure(
            "TCombobox",
            fieldbackground=self.colors["surface"],
            background=self.colors["surface"],
            borderwidth=1,
            relief="solid",
            font=("Segoe UI", 10),
            padding=(8, 4),
        )

        # Card containers
        style.configure(
            "Card.TFrame",
            background=self.colors["surface"],
            relief="solid",
            borderwidth=1,
        )
        style.configure("CardInner.TFrame", background=self.colors["surface"])
        style.configure(
            "Card.TLabel",
            background=self.colors["surface"],
            foreground=self.colors["text_primary"],
            font=("Segoe UI", 10),
        )
        style.configure(
            "CardSubtitle.TLabel",
            background=self.colors["surface"],
            foreground=self.colors["text_secondary"],
            font=("Segoe UI", 12),
        )

    def create_status_bar(self):
        status_frame = ttk.Frame(self, style="TFrame", relief="solid", borderwidth=1)
        status_frame.pack(side="bottom", fill="x", padx=20, pady=(0, 20))

        ttk.Label(
            status_frame,
            text="Ready",
            font=("Segoe UI", 9),
            foreground=self.colors["text_secondary"],
            background=self.colors["surface"],
        ).pack(side="left", padx=20, pady=10)

        ttk.Label(
            status_frame,
            text="Database: Connected",
            font=("Segoe UI", 9),
            foreground=self.colors["success"],
            background=self.colors["surface"],
        ).pack(side="right", padx=20, pady=10)

        ttk.Label(
            status_frame,
            text=f"User: {self.username} ({self.user_role.title()})",
            font=("Segoe UI", 9),
            foreground=self.colors["primary"],
            background=self.colors["surface"],
        ).pack(side="right", padx=20, pady=10)

    def create_menu_bar(self):
        menubar = tk.Menu(self)
        self.config(menu=menubar)

        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Logout", command=self.logout)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.on_closing)

        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)

    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            try:
                self.db.close()
            except Exception:
                pass
            self.destroy()
            # Re-run the authentication process
            from main import main

            main()

    def show_about(self):
        about_text = """Labor & Manpower Outsourcing System v2.0

A comprehensive system for managing labor outsourcing operations.

Features:
• Client Management
• Candidate Database
• Job Order Creation
• Skill-based Matching
• Deployment Tracking
• Reporting & Analytics

Developed by: Aleya M. Delos Reyes – BSU ARASOF"""
        messagebox.showinfo("About", about_text)

    def _display_name(self, name: str) -> str:
        marker = " (UID-"
        idx = name.find(marker)
        return name[:idx] if idx != -1 else name

    def on_tab_change(self, event):
        tab_index = self.notebook.index(self.notebook.select())
        tab_keys = list(self.tabs.keys())
        if tab_index < len(tab_keys):
            tab_name = tab_keys[tab_index]
            if tab_name in self.tabs:
                self.tabs[tab_name].on_show()

    def on_closing(self):
        if messagebox.askokcancel("Quit", "Do you want to quit the system?"):
            try:
                self.db.close()
            except Exception:
                pass
            self.destroy()


if __name__ == "__main__":
    app = OutsourcingApp()
    app.mainloop()
