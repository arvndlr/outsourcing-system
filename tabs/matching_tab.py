# tabs/matching_tab.py
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

try:
    from tkcalendar import DateEntry
except ImportError:
    DateEntry = None


class MatchingTab:
    def __init__(self, app, notebook: ttk.Notebook):
        self.app = app
        self.db = app.db

        self.frame = ttk.Frame(notebook, style="TFrame", padding="30")
        notebook.add(self.frame, text="Matching & Deployment")

        self.job_data = {}
        self.current_matches = []
        self.current_job_match = None

        self.build_ui()

    def on_show(self):
        self.load_open_jobs()

    def build_ui(self):
        matching_frame = self.frame

        for c in range(4):
            matching_frame.columnconfigure(c, weight=1)
        matching_frame.rowconfigure(8, weight=1)

        job_card = ttk.Frame(matching_frame, style="TFrame", relief="solid", borderwidth=1)
        job_card.grid(row=0, column=0, columnspan=4, sticky="ew", pady=(0, 20))
        ttk.Label(job_card, text="Select Job for Matching", style="CardTitle.TLabel").pack(
            pady=(20, 15), padx=20, anchor="w"
        )

        self.job_match_var = tk.StringVar()
        self.job_match_dropdown = ttk.Combobox(
            matching_frame, textvariable=self.job_match_var, state="readonly", width=80
        )
        self.job_match_dropdown.grid(row=1, column=0, columnspan=4, padx=10, pady=8, sticky="ew")
        self.job_match_dropdown.bind("<Button-1>", self.load_open_jobs)
        self.job_match_dropdown.bind("<<ComboboxSelected>>", self.match_candidates)

        ttk.Separator(matching_frame, orient="horizontal").grid(
            row=2, column=0, columnspan=4, sticky="ew", pady=(10, 20)
        )
        ttk.Label(matching_frame, text="Candidate Filters", font=("Arial", 15, "bold")).grid(
            row=3, column=0, columnspan=4, pady=(0, 15), sticky="w"
        )

        ttk.Label(matching_frame, text="Name contains:").grid(row=4, column=0, sticky="w", padx=10, pady=8)
        self.match_name_filter_var = tk.StringVar()
        ttk.Entry(matching_frame, textvariable=self.match_name_filter_var, width=20).grid(
            row=4, column=1, sticky="ew", padx=10, pady=8
        )

        ttk.Label(matching_frame, text="Proficiency:").grid(row=4, column=2, sticky="w", padx=10, pady=8)
        self.match_prof_filter_var = tk.StringVar(value="All")
        ttk.Combobox(
            matching_frame,
            textvariable=self.match_prof_filter_var,
            values=["All", "High", "Medium", "Low"],
            state="readonly",
            width=15,
        ).grid(row=4, column=3, sticky="ew", padx=10, pady=8)

        ttk.Label(matching_frame, text="Min Rate:").grid(row=5, column=0, sticky="w", padx=10, pady=8)
        self.match_min_rate_var = tk.StringVar()
        ttk.Entry(matching_frame, textvariable=self.match_min_rate_var, width=15).grid(
            row=5, column=1, sticky="ew", padx=10, pady=8
        )

        ttk.Label(matching_frame, text="Max Rate:").grid(row=5, column=2, sticky="w", padx=10, pady=8)
        self.match_max_rate_var = tk.StringVar()
        ttk.Entry(matching_frame, textvariable=self.match_max_rate_var, width=15).grid(
            row=5, column=3, sticky="ew", padx=10, pady=8
        )

        ttk.Button(matching_frame, text="Apply Filter", command=self.apply_match_filter).grid(
            row=6, column=0, padx=10, pady=(15, 10), sticky="w"
        )
        ttk.Button(matching_frame, text="Clear Filter", command=self.clear_match_filter).grid(
            row=6, column=1, padx=10, pady=(15, 10), sticky="w"
        )

        ttk.Label(
            matching_frame,
            text="Candidate Matches (Sorted by Proficiency then Rate)",
            font=("Arial", 12, "bold"),
        ).grid(row=7, column=0, columnspan=4, pady=(15, 10), sticky="w")

        self.match_tree = ttk.Treeview(
            matching_frame,
            columns=("ID", "Name", "Rate", "Proficiency"),
            show="headings",
            height=11,
        )
        self.match_tree.heading("ID", text="Candidate ID")
        self.match_tree.heading("Name", text="Name")
        self.match_tree.heading("Rate", text="Daily Rate")
        self.match_tree.heading("Proficiency", text="Match Level")
        self.match_tree.column("ID", width=90, anchor=tk.CENTER)
        self.match_tree.column("Name", width=230)
        self.match_tree.column("Rate", width=110, anchor=tk.CENTER)
        self.match_tree.column("Proficiency", width=110, anchor=tk.CENTER)
        self.match_tree.grid(row=8, column=0, columnspan=4, padx=10, pady=(0, 15), sticky="nsew")

        ttk.Separator(matching_frame, orient="horizontal").grid(
            row=9, column=0, columnspan=4, sticky="ew", pady=(10, 20)
        )
        ttk.Label(matching_frame, text="Deployment Action", font=("Arial", 15, "bold")).grid(
            row=10, column=0, columnspan=4, pady=(0, 15), sticky="w"
        )

        ttk.Label(matching_frame, text="Start Date (YYYY-MM-DD):").grid(
            row=11, column=0, sticky="w", padx=10, pady=8
        )
        start_date_frame = ttk.Frame(matching_frame)
        start_date_frame.grid(row=11, column=1, sticky="ew", padx=10, pady=8)
        self.deployment_date_entry = ttk.Entry(start_date_frame, width=18)
        self.deployment_date_entry.pack(side="left", fill="x", expand=True)
        ttk.Button(start_date_frame, text="Calendar", width=10, command=self.open_start_date_calendar).pack(
            side="left", padx=(5, 0)
        )

        ttk.Label(matching_frame, text="End Date (YYYY-MM-DD):").grid(
            row=11, column=2, sticky="w", padx=10, pady=8
        )
        end_date_frame = ttk.Frame(matching_frame)
        end_date_frame.grid(row=11, column=3, sticky="ew", padx=10, pady=8)
        self.deployment_end_date_entry = ttk.Entry(end_date_frame, width=18)
        self.deployment_end_date_entry.pack(side="left", fill="x", expand=True)
        ttk.Button(end_date_frame, text="Calendar", width=10, command=self.open_end_date_calendar).pack(
            side="left", padx=(5, 0)
        )

        ttk.Button(
            matching_frame,
            text="Deploy Selected Candidate",
            command=self.deploy_selected_candidate,
        ).grid(row=12, column=0, columnspan=4, pady=(15, 10), sticky="ew", padx=10)

    def load_open_jobs(self, event=None):
        try:
            jobs = self.db.get_open_jobs()
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
            return

        self.job_data = {}
        for job_id, title, skill in jobs:
            display_text = f"{title} (Skill: {skill}) - Job ID: {job_id}"
            self.job_data[display_text] = {"job_id": job_id, "required_skill": skill}

        self.job_match_dropdown["values"] = list(self.job_data.keys())
        if jobs:
            if self.job_match_var.get() not in self.job_data:
                self.job_match_var.set("Select a Job to find Matches...")
        else:
            self.job_match_var.set("No open jobs available.")

    def match_candidates(self, event=None):
        selected_job_text = self.job_match_var.get()
        job_details = self.job_data.get(selected_job_text)

        for i in self.match_tree.get_children():
            self.match_tree.delete(i)

        if not job_details:
            self.current_matches = []
            self.current_job_match = None
            return

        self.current_job_match = job_details
        required_skill = job_details["required_skill"]

        try:
            matches = self.db.get_matching_candidates(required_skill)
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
            self.current_matches = []
            return

        self.current_matches = matches

        if not matches:
            self.match_tree.insert("", "end", values=("---", "No matches found for", required_skill, "---"))
            return

        self.apply_match_filter()

    def apply_match_filter(self):
        for i in self.match_tree.get_children():
            self.match_tree.delete(i)

        if not self.current_matches:
            return

        name_filter = self.match_name_filter_var.get().strip().lower()
        prof_filter = self.match_prof_filter_var.get()
        min_rate_str = self.match_min_rate_var.get().strip()
        max_rate_str = self.match_max_rate_var.get().strip()

        min_rate = None
        max_rate = None

        try:
            if min_rate_str:
                min_rate = float(min_rate_str)
        except ValueError:
            messagebox.showerror("Input Error", "Min Rate must be a valid number.")
            return

        try:
            if max_rate_str:
                max_rate = float(max_rate_str)
        except ValueError:
            messagebox.showerror("Input Error", "Max Rate must be a valid number.")
            return

        for candidate_id, name, contact, proficiency, rate in self.current_matches:
            display_name = self.app._display_name(name)

            if name_filter and name_filter not in display_name.lower():
                continue
            if prof_filter != "All" and proficiency != prof_filter:
                continue
            if min_rate is not None and rate < min_rate:
                continue
            if max_rate is not None and rate > max_rate:
                continue

            formatted_rate = f"{rate:.2f}"
            self.match_tree.insert("", "end", values=(candidate_id, display_name, formatted_rate, proficiency))

        if not self.match_tree.get_children():
            self.match_tree.insert("", "end", values=("---", "No candidates match filters", "---", "---"))

    def clear_match_filter(self):
        self.match_name_filter_var.set("")
        self.match_prof_filter_var.set("All")
        self.match_min_rate_var.set("")
        self.match_max_rate_var.set("")
        self.apply_match_filter()

    def deploy_selected_candidate(self):
        if not self.current_job_match:
            messagebox.showerror("Error", "Please select a Job Order first.")
            return

        selected_item = self.match_tree.selection()
        if not selected_item:
            messagebox.showerror("Error", "Please select a candidate from the matching list.")
            return

        candidate_id = self.match_tree.item(selected_item[0], "values")[0]
        if candidate_id == "---":
            messagebox.showerror("Error", "Please select a real candidate.")
            return

        job_id = self.current_job_match["job_id"]
        start_date = self.deployment_date_entry.get().strip()
        end_date = self.deployment_end_date_entry.get().strip() or None

        if not start_date:
            messagebox.showerror("Input Error", "Please provide a valid Start Date.")
            return

        try:
            candidate_id_int = int(candidate_id)
        except ValueError:
            messagebox.showerror("Error", "Invalid Candidate ID selected.")
            return

        try:
            self.db.deploy_candidate(job_id, candidate_id_int, start_date, end_date)
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
            return

        messagebox.showinfo("Success", f"Candidate ID {candidate_id} deployed to Job ID {job_id} successfully.")

        self.load_open_jobs()
        self.match_candidates()

        # refresh other tabs
        reports_tab = self.app.tabs.get("reports")
        if reports_tab:
            reports_tab.update_report_tree()

        candidates_tab = self.app.tabs.get("candidates")
        if candidates_tab:
            candidates_tab.refresh_candidate_list()

    def open_start_date_calendar(self):
        if DateEntry is None:
            messagebox.showinfo(
                "Date Entry",
                "Enter date in YYYY-MM-DD format.\nTo enable calendar: pip install tkcalendar",
            )
            return

        popup = tk.Toplevel(self.app)
        popup.title("Select Start Date")
        popup.geometry("300x250")
        popup.resizable(False, False)

        try:
            current_date = datetime.strptime(self.deployment_date_entry.get(), "%Y-%m-%d").date()
        except Exception:
            current_date = datetime.now().date()

        cal = DateEntry(
            popup,
            width=12,
            background="darkblue",
            foreground="white",
            borderwidth=2,
            year=current_date.year,
            month=current_date.month,
            day=current_date.day,
        )
        cal.pack(pady=10)

        def set_date():
            selected_date = cal.get_date()
            self.deployment_date_entry.delete(0, tk.END)
            self.deployment_date_entry.insert(0, str(selected_date))
            popup.destroy()

        ttk.Button(popup, text="Select", command=set_date).pack(pady=10)

    def open_end_date_calendar(self):
        if DateEntry is None:
            messagebox.showinfo(
                "Date Entry",
                "Enter date in YYYY-MM-DD format.\nTo enable calendar: pip install tkcalendar",
            )
            return

        popup = tk.Toplevel(self.app)
        popup.title("Select End Date (or Leave Empty)")
        popup.geometry("320x300")
        popup.resizable(False, False)

        try:
            current_date = datetime.strptime(self.deployment_end_date_entry.get(), "%Y-%m-%d").date()
        except Exception:
            current_date = datetime.now().date()

        cal = DateEntry(
            popup,
            width=12,
            background="darkblue",
            foreground="white",
            borderwidth=2,
            year=current_date.year,
            month=current_date.month,
            day=current_date.day,
        )
        cal.pack(pady=10)

        def set_date():
            selected_date = cal.get_date()
            self.deployment_end_date_entry.delete(0, tk.END)
            self.deployment_end_date_entry.insert(0, str(selected_date))
            popup.destroy()

        def leave_empty():
            self.deployment_end_date_entry.delete(0, tk.END)
            popup.destroy()

        btns = ttk.Frame(popup)
        btns.pack(pady=10)
        ttk.Button(btns, text="Select Date", command=set_date).pack(side="left", padx=5)
        ttk.Button(btns, text="Leave Empty", command=leave_empty).pack(side="left", padx=5)