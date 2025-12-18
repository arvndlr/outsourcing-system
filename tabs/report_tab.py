# tabs/report_tab.py
import tkinter as tk
from tkinter import ttk, messagebox


class ReportTab:
    def __init__(self, app, notebook: ttk.Notebook):
        self.app = app
        self.db = app.db

        self.frame = ttk.Frame(notebook, style="TFrame", padding="30")
        notebook.add(self.frame, text="Reports & Analytics")

        self.build_ui()

    def on_show(self):
        self.update_report_tree()

    def build_ui(self):
        report_frame = self.frame

        header_card = ttk.Frame(report_frame, style="TFrame", relief="solid", borderwidth=1)
        header_card.pack(fill="x", pady=(0, 20))

        ttk.Label(header_card, text="Active Deployments Report", style="CardTitle.TLabel").pack(
            pady=(20, 10), padx=20, anchor="w"
        )
        ttk.Label(
            header_card,
            text="View and manage all active deployments. Terminate or delete completed deployments.",
            style="Subtitle.TLabel",
        ).pack(pady=(0, 20), padx=20, anchor="w")

        button_frame = ttk.Frame(header_card, style="TFrame")
        button_frame.pack(pady=(0, 20), padx=20, fill="x")

        ttk.Button(
            button_frame,
            text="Refresh Report",
            style="Secondary.TButton",
            command=self.update_report_tree,
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            button_frame,
            text="Terminate/Delete Deployment",
            command=self.terminate_selected_deployment,
        ).pack(side="left", padx=5)

        self.report_tree = ttk.Treeview(
            report_frame,
            columns=("Client", "Job Title", "Candidate", "Rate", "Start Date", "End Date"),
            show="headings",
            height=16,
        )
        for col, txt in [
            ("Client", "Client Name"),
            ("Job Title", "Job Title"),
            ("Candidate", "Candidate Name"),
            ("Rate", "Daily Rate"),
            ("Start Date", "Start Date"),
            ("End Date", "End Date"),
        ]:
            self.report_tree.heading(col, text=txt)

        self.report_tree.column("Client", width=160)
        self.report_tree.column("Job Title", width=160)
        self.report_tree.column("Candidate", width=140)
        self.report_tree.column("Rate", width=110, anchor=tk.CENTER)
        self.report_tree.column("Start Date", width=120, anchor=tk.CENTER)
        self.report_tree.column("End Date", width=120, anchor=tk.CENTER)
        self.report_tree.pack(padx=10, pady=0, fill="both", expand=True)

    def update_report_tree(self):
        for i in self.report_tree.get_children():
            self.report_tree.delete(i)

        try:
            report_data = self.db.get_deployment_report()
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
            return

        if not report_data:
            self.report_tree.insert("", "end", values=("---", "No Deployments Found", "---", "---", "---", "---"))
            return

        for (
            deployment_id,
            job_id,
            candidate_id,
            client,
            job,
            candidate,
            rate,
            start_date,
            end_date,
        ) in report_data:
            formatted_rate = f"{rate:.2f}"
            display_name = self.app._display_name(candidate)
            end_date_display = end_date if end_date else "Ongoing"
            self.report_tree.insert(
                "",
                "end",
                iid=str(deployment_id),
                values=(client, job, display_name, formatted_rate, start_date, end_date_display),
            )

    def terminate_selected_deployment(self):
        selected = self.report_tree.selection()
        if not selected:
            messagebox.showerror("Selection Error", "Please select a deployment in the Report tab.")
            return

        try:
            deployment_id = int(selected[0])
        except Exception as e:
            messagebox.showerror("Error", f"Invalid deployment selected: {e}")
            return

        choice = messagebox.askyesnocancel(
            "Terminate/Delete Deployment",
            "Yes: set end date to today (terminate)\nNo: delete record\nCancel: abort",
        )
        if choice is None:
            return

        try:
            if choice is True:
                self.db.terminate_deployment(deployment_id, delete=False)
            else:
                confirm = messagebox.askyesno("Confirm Delete", "Delete this deployment permanently?")
                if not confirm:
                    return
                self.db.terminate_deployment(deployment_id, delete=True)
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
            return

        messagebox.showinfo("Success", "Deployment updated successfully.")
        self.update_report_tree()

        # refresh other tabs
        matching_tab = self.app.tabs.get("matching")
        if matching_tab:
            matching_tab.load_open_jobs()
            matching_tab.match_candidates()

        candidates_tab = self.app.tabs.get("candidates")
        if candidates_tab:
            candidates_tab.refresh_candidate_list()
