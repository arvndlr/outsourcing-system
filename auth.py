# auth.py
import tkinter as tk
from tkinter import ttk, messagebox


class AuthWindow:
    def __init__(self, db_manager):
        self.db = db_manager
        self.current_user = None

        self.root = tk.Tk()
        self.root.title("Login - Labor & Manpower Outsourcing System")
        self.root.geometry("450x600")
        self.root.resizable(False, False)

        # Center the window
        self.root.eval("tk::PlaceWindow . center")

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

        self.setup_styles()
        self.show_login()

    def setup_styles(self):
        style = ttk.Style()
        style.configure("Auth.TFrame", background=self.colors["background"])
        style.configure(
            "Auth.TLabel",
            background=self.colors["background"],
            foreground=self.colors["text_primary"],
            font=("Segoe UI", 10),
        )
        style.configure(
            "AuthTitle.TLabel",
            background=self.colors["background"],
            foreground=self.colors["primary"],
            font=("Segoe UI", 24, "bold"),
        )
        style.configure(
            "AuthSubtitle.TLabel",
            background=self.colors["background"],
            foreground=self.colors["text_secondary"],
            font=("Segoe UI", 12),
        )
        style.configure("Auth.TEntry", font=("Segoe UI", 12), padding=(10, 8))
        style.configure(
            "Auth.TButton",
            background=self.colors["primary"],
            foreground=self.colors["text_primary"],
            borderwidth=0,
            focusthickness=0,
            focuscolor=self.colors["primary"],
            font=("Segoe UI", 12, "bold"),
            padding=(20, 12),
        )
        style.map(
            "Auth.TButton",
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
            "Link.TLabel",
            background=self.colors["background"],
            foreground=self.colors["primary"],
            font=("Segoe UI", 10, "underline"),
        )
        style.map(
            "Link.TLabel",
            foreground=[("active", self.colors["primary_dark"])],
        )

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_login(self):
        self.clear_window()
        self.root.title("Login - Labor & Manpower Outsourcing System")

        main_frame = ttk.Frame(self.root, style="Auth.TFrame", padding=40)
        main_frame.pack(fill="both", expand=True)

        # Title
        ttk.Label(
            main_frame,
            text="Labor & Manpower",
            style="AuthTitle.TLabel",
            anchor="center",
        ).pack(pady=(0, 5))

        ttk.Label(
            main_frame,
            text="Outsourcing System",
            style="AuthTitle.TLabel",
            anchor="center",
        ).pack(pady=(0, 20))

        ttk.Label(
            main_frame,
            text="Sign in to your account",
            style="AuthSubtitle.TLabel",
            anchor="center",
        ).pack(pady=(0, 40))

        # Login form
        form_frame = ttk.Frame(main_frame, style="Auth.TFrame")
        form_frame.pack(fill="x", pady=(0, 30))

        # Username
        ttk.Label(form_frame, text="Username", style="Auth.TLabel").pack(
            anchor="w", pady=(0, 8)
        )
        self.login_username_entry = ttk.Entry(form_frame, style="Auth.TEntry")
        self.login_username_entry.pack(fill="x", pady=(0, 20))
        self.login_username_entry.focus()

        # Password
        ttk.Label(form_frame, text="Password", style="Auth.TLabel").pack(
            anchor="w", pady=(0, 8)
        )
        self.login_password_entry = ttk.Entry(form_frame, style="Auth.TEntry", show="*")
        self.login_password_entry.pack(fill="x", pady=(0, 30))

        # Login button
        ttk.Button(
            main_frame,
            text="Sign In",
            style="Auth.TButton",
            command=self.attempt_login,
        ).pack(fill="x", pady=(0, 20))

        # Register link
        link_frame = ttk.Frame(main_frame, style="Auth.TFrame")
        link_frame.pack(fill="x", pady=(0, 20))

        ttk.Label(link_frame, text="Don't have an account? ", style="Auth.TLabel").pack(
            side="left"
        )
        ttk.Label(
            link_frame,
            text="Sign up",
            style="Link.TLabel",
            cursor="hand2",
        ).pack(side="left")
        ttk.Label(link_frame, text=" instead", style="Auth.TLabel").pack(side="left")

        # Bind click to register link
        link_frame.winfo_children()[1].bind(
            "<Button-1>", lambda e: self.show_register()
        )

        # Bind Enter key to login
        self.root.bind("<Return>", lambda e: self.attempt_login())

        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def show_register(self):
        self.clear_window()
        self.root.title("Register - Labor & Manpower Outsourcing System")

        main_frame = ttk.Frame(self.root, style="Auth.TFrame", padding=40)
        main_frame.pack(fill="both", expand=True)

        # Title
        ttk.Label(
            main_frame,
            text="Create Account",
            style="AuthTitle.TLabel",
            anchor="center",
        ).pack(pady=(0, 20))

        ttk.Label(
            main_frame,
            text="Join the Labor & Manpower Outsourcing System",
            style="AuthSubtitle.TLabel",
            anchor="center",
        ).pack(pady=(0, 40))

        # Register form
        form_frame = ttk.Frame(main_frame, style="Auth.TFrame")
        form_frame.pack(fill="x", pady=(0, 30))

        # Username
        ttk.Label(form_frame, text="Username", style="Auth.TLabel").pack(
            anchor="w", pady=(0, 8)
        )
        self.reg_username_entry = ttk.Entry(form_frame, style="Auth.TEntry")
        self.reg_username_entry.pack(fill="x", pady=(0, 15))
        self.reg_username_entry.focus()

        # Password
        ttk.Label(form_frame, text="Password", style="Auth.TLabel").pack(
            anchor="w", pady=(0, 8)
        )
        self.reg_password_entry = ttk.Entry(form_frame, style="Auth.TEntry", show="*")
        self.reg_password_entry.pack(fill="x", pady=(0, 15))

        # Confirm Password
        ttk.Label(form_frame, text="Confirm Password", style="Auth.TLabel").pack(
            anchor="w", pady=(0, 8)
        )
        self.reg_confirm_entry = ttk.Entry(form_frame, style="Auth.TEntry", show="*")
        self.reg_confirm_entry.pack(fill="x", pady=(0, 20))

        # Role selection
        ttk.Label(form_frame, text="Account Type", style="Auth.TLabel").pack(
            anchor="w", pady=(0, 8)
        )
        self.role_var = tk.StringVar(value="client")
        role_frame = ttk.Frame(form_frame, style="Auth.TFrame")
        role_frame.pack(fill="x", pady=(0, 30))

        ttk.Radiobutton(
            role_frame,
            text="Client Account",
            variable=self.role_var,
            value="client",
            style="Auth.TRadiobutton",
        ).pack(anchor="w", pady=(0, 10))

        ttk.Radiobutton(
            role_frame,
            text="Admin Account",
            variable=self.role_var,
            value="admin",
            style="Auth.TRadiobutton",
        ).pack(anchor="w")

        # Register button
        ttk.Button(
            main_frame,
            text="Create Account",
            style="Auth.TButton",
            command=self.attempt_register,
        ).pack(fill="x", pady=(0, 20))

        # Login link
        link_frame = ttk.Frame(main_frame, style="Auth.TFrame")
        link_frame.pack(fill="x", pady=(0, 20))

        ttk.Label(
            link_frame, text="Already have an account? ", style="Auth.TLabel"
        ).pack(side="left")
        ttk.Label(
            link_frame,
            text="Sign in",
            style="Link.TLabel",
            cursor="hand2",
        ).pack(side="left")
        ttk.Label(link_frame, text=" instead", style="Auth.TLabel").pack(side="left")

        # Bind click to login link
        link_frame.winfo_children()[1].bind("<Button-1>", lambda e: self.show_login())

        # Bind Enter key to register
        self.root.bind("<Return>", lambda e: self.attempt_register())

    def attempt_login(self):
        username = self.login_username_entry.get().strip()
        password = self.login_password_entry.get().strip()

        if not username or not password:
            messagebox.showerror(
                "Login Error", "Please enter both username and password."
            )
            return

        try:
            result = self.db.authenticate_user(username, password)
            if result:
                user_id, role = result
                self.current_user = (user_id, username, role)
                self.root.quit()  # Close auth window
            else:
                messagebox.showerror("Login Error", "Invalid username or password.")
        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    def attempt_register(self):
        username = self.reg_username_entry.get().strip()
        password = self.reg_password_entry.get().strip()
        confirm = self.reg_confirm_entry.get().strip()
        role = self.role_var.get()

        if not username or not password or not confirm:
            messagebox.showerror("Registration Error", "Please fill in all fields.")
            return

        if password != confirm:
            messagebox.showerror("Registration Error", "Passwords do not match.")
            return

        if len(password) < 6:
            messagebox.showerror(
                "Registration Error", "Password must be at least 6 characters long."
            )
            return

        try:
            if self.db.username_exists(username):
                messagebox.showerror("Registration Error", "Username already exists.")
                return

            if self.db.add_user(username, password, role):
                messagebox.showinfo(
                    "Success",
                    f"Account created successfully! You can now sign in as {role}.",
                )
                self.show_login()
            else:
                messagebox.showerror("Registration Error", "Failed to create account.")
        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    def on_closing(self):
        # If user closes window without logging in, set current_user to None
        if not self.current_user:
            self.current_user = None
        self.root.quit()

    def run(self):
        self.root.mainloop()
        return self.current_user
