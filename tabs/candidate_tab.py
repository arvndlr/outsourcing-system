# tabs/candidate_tab.py
import tkinter as tk
from tkinter import ttk, messagebox


class CandidateTab:
    def __init__(self, app, notebook: ttk.Notebook):
        self.app = app
        self.db = app.db

        self.frame = ttk.Frame(notebook, style="TFrame", padding="30")
        notebook.add(self.frame, text="Candidates & Skills")

        self.candidate_data = None

        self.build_ui()

    def on_show(self):
        self.refresh_candidate_list()

    def build_ui(self):
        candidate_frame = self.frame

        for c in range(6):
            candidate_frame.columnconfigure(c, weight=1)
        candidate_frame.rowconfigure(3, weight=1)

        reg_card = ttk.Frame(candidate_frame, style="TFrame", relief="solid", borderwidth=1, height=220)
        reg_card.grid(row=0, column=0, columnspan=3, sticky="nsew", pady=(0, 10))

        ttk.Label(reg_card, text="Candidate Registration", style="CardTitle.TLabel").pack(
            pady=(20, 15), padx=20, anchor="w"
        )

        ttk.Label(reg_card, text="Candidate Name:").pack(anchor="w", padx=10, pady=(10, 5))
        self.candidate_name_entry = ttk.Entry(reg_card, width=30)
        self.candidate_name_entry.pack(fill="x", padx=10, pady=(0, 8))

        ttk.Label(reg_card, text="Contact Info:").pack(anchor="w", padx=10, pady=(5, 5))
        self.candidate_contact_entry = ttk.Entry(reg_card, width=30)
        self.candidate_contact_entry.pack(fill="x", padx=10, pady=(0, 8))

        ttk.Label(reg_card, text="Daily Rate:").pack(anchor="w", padx=10, pady=(5, 5))
        self.candidate_rate_entry = ttk.Entry(reg_card, width=30)
        self.candidate_rate_entry.pack(fill="x", padx=10, pady=(0, 8))

        ttk.Button(reg_card, text="Add Candidate (Step 1)", command=self.add_new_candidate).pack(
            pady=(10, 20), padx=10, fill="x"
        )

        skill_card = ttk.Frame(candidate_frame, style="TFrame", relief="solid", borderwidth=1, height=200)
        skill_card.grid(row=0, column=3, columnspan=3, sticky="nsew", pady=(0, 10))

        ttk.Label(skill_card, text="Skill Assignment (Step 2)", style="CardTitle.TLabel").pack(
            pady=(20, 15), padx=20, anchor="w"
        )

        ttk.Label(skill_card, text="Skill Name:").pack(anchor="w", padx=10, pady=(10, 5))
        self.skill_name_entry = ttk.Entry(skill_card, width=30)
        self.skill_name_entry.pack(fill="x", padx=10, pady=(0, 8))

        ttk.Label(skill_card, text="Proficiency:").pack(anchor="w", padx=10, pady=(5, 5))
        self.proficiency_var = tk.StringVar(value="Medium")
        self.proficiency_dropdown = ttk.Combobox(
            skill_card,
            textvariable=self.proficiency_var,
            values=["Low", "Medium", "High"],
            state="readonly",
            width=28,
        )
        self.proficiency_dropdown.pack(fill="x", padx=10, pady=(0, 8))

        ttk.Label(skill_card, text="Candidate ID for Skill:").pack(anchor="w", padx=10, pady=(5, 5))
        self.skill_candidate_id_entry = ttk.Entry(skill_card, width=30)
        self.skill_candidate_id_entry.pack(fill="x", padx=10, pady=(0, 8))

        ttk.Button(skill_card, text="Assign Skill", command=self.assign_skill).pack(
            pady=(10, 20), padx=10, fill="x"
        )

        ttk.Separator(candidate_frame, orient="horizontal").grid(
            row=1, column=0, columnspan=6, sticky="ew", pady=(10, 20)
        )
        ttk.Label(candidate_frame, text="Candidates Directory", font=("Arial", 15, "bold")).grid(
            row=2, column=0, columnspan=6, pady=(0, 15), sticky="w"
        )

        controls_frame = ttk.Frame(candidate_frame, style="TFrame", relief="solid", borderwidth=1, height=300)
        controls_frame.grid(row=3, column=0, sticky="nsew", padx=(0, 15), pady=(0, 10))

        ttk.Label(controls_frame, text="Search & Filters", style="CardTitle.TLabel").pack(
            pady=(15, 10), padx=15, anchor="w"
        )

        ttk.Label(controls_frame, text="Search by Name:", font=("Segoe UI", 10, "bold")).pack(
            anchor="w", pady=(5, 3), padx=15
        )
        self.candidate_search_var = tk.StringVar()
        self.candidate_search_var.trace("w", self.apply_candidate_filter)
        ttk.Entry(controls_frame, textvariable=self.candidate_search_var, width=25).pack(
            fill="x", pady=(0, 8), padx=15
        )

        ttk.Label(controls_frame, text="Filter by Status:", font=("Segoe UI", 10, "bold")).pack(
            anchor="w", pady=(5, 3), padx=15
        )
        self.candidate_status_filter_var = tk.StringVar(value="All")
        ttk.Combobox(
            controls_frame,
            textvariable=self.candidate_status_filter_var,
            values=["All", "Available", "Deployed"],
            state="readonly",
            width=23,
        ).pack(fill="x", pady=(0, 8), padx=15)
        self.candidate_status_filter_var.trace("w", self.apply_candidate_filter)

        ttk.Label(controls_frame, text="Min Rate:", font=("Segoe UI", 10, "bold")).pack(
            anchor="w", pady=(5, 3), padx=15
        )
        self.candidate_min_rate_var = tk.StringVar()
        self.candidate_min_rate_var.trace("w", self.apply_candidate_filter)
        ttk.Entry(controls_frame, textvariable=self.candidate_min_rate_var, width=25).pack(
            fill="x", pady=(0, 8), padx=15
        )

        ttk.Button(
            controls_frame,
            text="Refresh List",
            style="Secondary.TButton",
            command=self.refresh_candidate_list,
        ).pack(pady=(5, 15), padx=15, fill="x")

        list_frame = ttk.Frame(candidate_frame, style="TFrame", relief="solid", borderwidth=1)
        list_frame.grid(row=3, column=1, columnspan=5, sticky="nsew", pady=(0, 10))

        ttk.Label(list_frame, text="All Candidates", style="CardTitle.TLabel").pack(
            pady=(15, 10), padx=15, anchor="w"
        )

        self.candidate_list_tree = ttk.Treeview(
            list_frame,
            columns=("ID", "Name", "Contact", "Rate", "Skills", "Status"),
            show="headings",
            height=16,
        )
        for col, txt in [
            ("ID", "ID"),
            ("Name", "Name"),
            ("Contact", "Contact"),
            ("Rate", "Daily Rate"),
            ("Skills", "Skills"),
            ("Status", "Status"),
        ]:
            self.candidate_list_tree.heading(col, text=txt)

        self.candidate_list_tree.column("ID", width=45, anchor=tk.CENTER)
        self.candidate_list_tree.column("Name", width=140)
        self.candidate_list_tree.column("Contact", width=140)
        self.candidate_list_tree.column("Rate", width=100, anchor=tk.CENTER)
        self.candidate_list_tree.column("Skills", width=250)
        self.candidate_list_tree.column("Status", width=90, anchor=tk.CENTER)

        self.candidate_list_tree.pack(pady=(0, 15), padx=15, fill="both", expand=True)

    def add_new_candidate(self):
        name = self.candidate_name_entry.get().strip()
        contact = self.candidate_contact_entry.get().strip()
        rate_str = self.candidate_rate_entry.get().strip()

        if not name or not contact or not rate_str:
            messagebox.showerror("Input Error", "All fields (Name, Contact, Daily Rate) are required.")
            return

        try:
            rate = float(rate_str)
            if rate <= 0:
                messagebox.showerror("Input Error", "Daily Rate must be a positive number.")
                return
        except ValueError:
            messagebox.showerror("Input Error", "Daily Rate must be a valid number.")
            return

        try:
            candidate_id = self.db.add_candidate(name, contact, rate)
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
            return

        messagebox.showinfo("Success", f"Candidate '{name}' added successfully with ID: {candidate_id}")
        self.candidate_name_entry.delete(0, tk.END)
        self.candidate_contact_entry.delete(0, tk.END)
        self.candidate_rate_entry.delete(0, tk.END)
        self.skill_candidate_id_entry.delete(0, tk.END)
        self.skill_candidate_id_entry.insert(0, str(candidate_id))

        self.refresh_candidate_list()

    def assign_skill(self):
        try:
            candidate_id = int(self.skill_candidate_id_entry.get().strip())
        except ValueError:
            messagebox.showerror("Input Error", "Candidate ID must be a number.")
            return

        skill_name = self.skill_name_entry.get().strip()
        proficiency = self.proficiency_var.get()

        if not skill_name:
            messagebox.showerror("Input Error", "Skill Name cannot be empty.")
            return

        try:
            self.db.add_skill(candidate_id, skill_name, proficiency)
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
            return

        messagebox.showinfo("Success", f"Skill '{skill_name}' assigned to Candidate ID {candidate_id}.")
        self.skill_name_entry.delete(0, tk.END)
        self.refresh_candidate_list()

    def refresh_candidate_list(self):
        try:
            self.candidate_data = self.db.get_all_candidates_with_status()
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
            return
        self.apply_candidate_filter()

        # refresh matching tab results if user already selected a job
        matching_tab = self.app.tabs.get("matching")
        if matching_tab:
            matching_tab.match_candidates()

    def apply_candidate_filter(self, *args):
        for i in self.candidate_list_tree.get_children():
            self.candidate_list_tree.delete(i)

        if not self.candidate_data:
            return

        search_name = self.candidate_search_var.get().strip().lower()
        status_filter = self.candidate_status_filter_var.get()
        min_rate_str = self.candidate_min_rate_var.get().strip()

        min_rate = None
        try:
            if min_rate_str:
                min_rate = float(min_rate_str)
        except ValueError:
            min_rate = None

        for candidate_id, name, contact, rate_per_day, status in self.candidate_data:
            display_name = self.app._display_name(name)

            if search_name and search_name not in display_name.lower():
                continue
            if status_filter != "All" and status != status_filter:
                continue
            if min_rate is not None and rate_per_day < min_rate:
                continue

            try:
                skills = self.db.get_candidate_skills(candidate_id)
            except Exception:
                skills = []

            skills_str = ", ".join([f"{s[0]} ({s[1]})" for s in skills]) if skills else "No skills"
            formatted_rate = f"{rate_per_day:.2f}"

            tag = "Available" if status == "Available" else "Deployed"
            self.candidate_list_tree.insert(
                "",
                "end",
                values=(candidate_id, display_name, contact, formatted_rate, skills_str, status),
                tags=(tag,),
            )

        self.candidate_list_tree.tag_configure("Available", foreground="green")
        self.candidate_list_tree.tag_configure("Deployed", foreground="red")
