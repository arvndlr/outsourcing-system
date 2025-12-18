# tabs/admin_tab.py
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from typing import List


class AdminTab:
    def __init__(self, app, notebook: ttk.Notebook):
        self.app = app
        self.db = app.db
        self.colors = app.colors

        self.frame = ttk.Frame(notebook, style="TFrame", padding=(28, 24))
        notebook.add(self.frame, text="Admin Panel")

        self.build_ui()

    def on_show(self):
        self.load_employee_requests()

    def build_ui(self):
        admin_frame = self.frame

        admin_frame.columnconfigure(0, weight=1)
        admin_frame.rowconfigure(2, weight=1)

        # Banner
        banner_card = ttk.Frame(admin_frame, style="Card.TFrame")
        banner_card.grid(row=0, column=0, sticky="ew", pady=(0, 18))
        banner_card.columnconfigure(0, weight=1)

        ttk.Label(
            banner_card,
            text="Employee Request Management",
            style="Title.TLabel",
            anchor="center",
            justify="center",
        ).grid(row=0, column=0, sticky="ew", padx=22, pady=(18, 6))

        ttk.Label(
            banner_card,
            text="Review and approve/decline employee requests from clients",
            style="Subtitle.TLabel",
            anchor="center",
            justify="center",
        ).grid(row=1, column=0, sticky="ew", padx=22, pady=(0, 18))

        # Main content area
        content_frame = ttk.Frame(admin_frame, style="Card.TFrame")
        content_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 18))
        content_frame.columnconfigure(0, weight=1)
        content_frame.rowconfigure(0, weight=1)

        # Requests treeview
        tree_frame = ttk.Frame(content_frame)
        tree_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        tree_frame.columnconfigure(0, weight=1)
        tree_frame.rowconfigure(0, weight=1)

        # Treeview for employee requests
        columns = ("ID", "Client", "Employees", "Request Date", "Status", "Notes")
        self.requests_tree = ttk.Treeview(
            tree_frame, columns=columns, show="headings", height=15
        )

        self.requests_tree.heading("ID", text="Request ID")
        self.requests_tree.heading("Client", text="Client")
        self.requests_tree.heading("Employees", text="Requested Employees")
        self.requests_tree.heading("Request Date", text="Request Date")
        self.requests_tree.heading("Status", text="Status")
        self.requests_tree.heading("Notes", text="Admin Notes")

        self.requests_tree.column("ID", width=80, anchor="center")
        self.requests_tree.column("Client", width=150)
        self.requests_tree.column("Employees", width=200)
        self.requests_tree.column("Request Date", width=120, anchor="center")
        self.requests_tree.column("Status", width=100, anchor="center")
        self.requests_tree.column("Notes", width=200)

        # Style for status colors
        self.requests_tree.tag_configure(
            "pending", background="#FFF3CD", foreground="#856404"
        )
        self.requests_tree.tag_configure(
            "approved", background="#D4EDDA", foreground="#155724"
        )
        self.requests_tree.tag_configure(
            "declined", background="#F8D7DA", foreground="#721C24"
        )

        scrollbar = ttk.Scrollbar(
            tree_frame, orient="vertical", command=self.requests_tree.yview
        )
        self.requests_tree.configure(yscrollcommand=scrollbar.set)

        self.requests_tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        # Bind double-click to view details
        self.requests_tree.bind("<Double-1>", self.view_request_details)

        # Action buttons
        button_frame = ttk.Frame(content_frame)
        button_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 20))
        button_frame.configure(style="Card.TFrame")

        ttk.Button(
            button_frame,
            text="Approve Request",
            command=self.approve_request,
            style="Success.TButton",
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            button_frame,
            text="Decline Request",
            command=self.decline_request,
            style="Danger.TButton",
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            button_frame, text="Refresh", command=self.load_employee_requests
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            button_frame, text="View Details", command=self.view_request_details
        ).pack(side="left")

    def load_employee_requests(self):
        """Load all employee requests for admin review."""
        # Clear existing items
        for item in self.requests_tree.get_children():
            self.requests_tree.delete(item)

        try:
            requests = self.db.get_employee_requests()

            for request in requests:
                (
                    request_id,
                    client_id,
                    candidate_ids,
                    request_date,
                    status,
                    admin_notes,
                ) = request

                # Get client name
                client_name = self.get_client_name(client_id)

                # Get employee names
                employee_names = self.get_employee_names(candidate_ids)

                # Format date
                formatted_date = datetime.fromisoformat(request_date).strftime(
                    "%Y-%m-%d"
                )

                # Determine tag based on status
                tag = (
                    status.lower()
                    if status in ["pending", "approved", "declined"]
                    else ""
                )

                self.requests_tree.insert(
                    "",
                    "end",
                    values=(
                        request_id,
                        client_name,
                        employee_names,
                        formatted_date,
                        status,
                        admin_notes or "",
                    ),
                    tags=(tag,),
                )

        except Exception as e:
            messagebox.showerror("DB Error", f"Failed to load requests: {str(e)}")

    def get_client_name(self, client_id: int) -> str:
        """Get client name by ID."""
        try:
            clients = self.db.get_all_clients()
            for client in clients:
                if client[0] == client_id:
                    return client[1]  # client name
            return f"Client {client_id}"
        except:
            return f"Client {client_id}"

    def get_employee_names(self, candidate_ids_str: str) -> str:
        """Get employee names from candidate IDs string."""
        try:
            candidate_ids = [
                int(id.strip()) for id in candidate_ids_str.split(",") if id.strip()
            ]
            names = []

            for candidate_id in candidate_ids:
                candidate = self.db.get_candidate_by_id(candidate_id)
                if candidate:
                    names.append(candidate.name)

            return ", ".join(names) if names else "Unknown"
        except:
            return "Error loading names"

    def view_request_details(self, event=None):
        """View detailed information about a selected request."""
        selected_item = self.requests_tree.selection()
        if not selected_item:
            messagebox.showwarning(
                "Selection Error", "Please select a request to view details."
            )
            return

        item = self.requests_tree.item(selected_item[0])
        values = item["values"]
        request_id = values[0]

        # Get full request details
        try:
            requests = self.db.get_employee_requests()
            request_details = None
            for req in requests:
                if req[0] == request_id:
                    request_details = req
                    break

            if not request_details:
                messagebox.showerror("Error", "Request details not found.")
                return

            request_id, client_id, candidate_ids, request_date, status, admin_notes = (
                request_details
            )

            # Create details window
            details_window = tk.Toplevel(self.app)
            details_window.title(f"Request Details - ID: {request_id}")
            details_window.geometry("600x400")
            details_window.configure(bg=self.colors["background"])

            # Client info
            client_name = self.get_client_name(client_id)
            ttk.Label(
                details_window,
                text=f"Client: {client_name}",
                font=("Segoe UI", 12, "bold"),
            ).pack(pady=(20, 5), anchor="w", padx=20)

            # Request date
            formatted_date = datetime.fromisoformat(request_date).strftime(
                "%B %d, %Y at %I:%M %p"
            )
            ttk.Label(details_window, text=f"Request Date: {formatted_date}").pack(
                anchor="w", padx=20
            )

            # Status
            ttk.Label(details_window, text=f"Status: {status}").pack(
                anchor="w", padx=20, pady=(0, 10)
            )

            # Employees requested
            ttk.Label(
                details_window,
                text="Requested Employees:",
                font=("Segoe UI", 10, "bold"),
            ).pack(anchor="w", padx=20, pady=(10, 5))

            employee_listbox = tk.Listbox(
                details_window, height=8, font=("Segoe UI", 10)
            )
            employee_listbox.pack(fill="x", padx=20, pady=(0, 10))

            candidate_ids_list = [
                int(id.strip()) for id in candidate_ids.split(",") if id.strip()
            ]
            for candidate_id in candidate_ids_list:
                candidate = self.db.get_candidate_by_id(candidate_id)
                if candidate:
                    skills = self.db.get_candidate_skills(candidate_id)
                    skills_text = ", ".join(
                        [f"{skill[0]} ({skill[1]})" for skill in skills[:2]]
                    )
                    employee_listbox.insert(
                        tk.END,
                        f"{candidate.name} - {candidate.contact} - ₱{candidate.rate:.2f}/day",
                    )
                    employee_listbox.insert(tk.END, f"  Skills: {skills_text}")
                    employee_listbox.insert(tk.END, "")

            # Admin notes
            if admin_notes:
                ttk.Label(
                    details_window, text="Admin Notes:", font=("Segoe UI", 10, "bold")
                ).pack(anchor="w", padx=20, pady=(10, 5))
                notes_text = tk.Text(
                    details_window, height=3, wrap="word", font=("Segoe UI", 10)
                )
                notes_text.insert("1.0", admin_notes)
                notes_text.config(state="disabled")
                notes_text.pack(fill="x", padx=20, pady=(0, 20))

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load request details: {str(e)}")

    def approve_request(self):
        """Approve the selected employee request."""
        selected_item = self.requests_tree.selection()
        if not selected_item:
            messagebox.showwarning(
                "Selection Error", "Please select a request to approve."
            )
            return

        item = self.requests_tree.item(selected_item[0])
        values = item["values"]
        request_id = values[0]
        current_status = values[4]

        if current_status != "pending":
            messagebox.showwarning(
                "Status Error", f"Request is already {current_status}."
            )
            return

        # Ask for approval notes
        notes_window = tk.Toplevel(self.app)
        notes_window.title("Approval Notes")
        notes_window.geometry("400x200")
        notes_window.configure(bg=self.colors["background"])

        ttk.Label(
            notes_window,
            text="Approval Notes (optional):",
            font=("Segoe UI", 10, "bold"),
        ).pack(pady=(20, 5))

        notes_text = tk.Text(notes_window, height=5, wrap="word", font=("Segoe UI", 10))
        notes_text.pack(fill="x", padx=20, pady=(0, 10))

        def confirm_approve():
            notes = notes_text.get("1.0", "end-1c").strip()
            success = self.db.update_request_status(
                request_id, "approved", notes if notes else None
            )
            if success:
                messagebox.showinfo("Success", "Request approved successfully!")
                self.load_employee_requests()
                notes_window.destroy()
            else:
                messagebox.showerror("Error", "Failed to approve request.")

        ttk.Button(
            notes_window,
            text="Approve",
            command=confirm_approve,
            style="Success.TButton",
        ).pack(side="left", padx=20, pady=10)
        ttk.Button(notes_window, text="Cancel", command=notes_window.destroy).pack(
            side="right", padx=20, pady=10
        )

    def decline_request(self):
        """Decline the selected employee request."""
        selected_item = self.requests_tree.selection()
        if not selected_item:
            messagebox.showwarning(
                "Selection Error", "Please select a request to decline."
            )
            return

        item = self.requests_tree.item(selected_item[0])
        values = item["values"]
        request_id = values[0]
        current_status = values[4]

        if current_status != "pending":
            messagebox.showwarning(
                "Status Error", f"Request is already {current_status}."
            )
            return

        # Ask for decline reason
        reason_window = tk.Toplevel(self.app)
        reason_window.title("Decline Reason")
        reason_window.geometry("400x200")
        reason_window.configure(bg=self.colors["background"])

        ttk.Label(
            reason_window,
            text="Reason for declining (required):",
            font=("Segoe UI", 10, "bold"),
        ).pack(pady=(20, 5))

        reason_text = tk.Text(
            reason_window, height=5, wrap="word", font=("Segoe UI", 10)
        )
        reason_text.pack(fill="x", padx=20, pady=(0, 10))

        def confirm_decline():
            reason = reason_text.get("1.0", "end-1c").strip()
            if not reason:
                messagebox.showwarning(
                    "Input Error", "Please provide a reason for declining."
                )
                return

            success = self.db.update_request_status(request_id, "declined", reason)
            if success:
                messagebox.showinfo("Success", "Request declined.")
                self.load_employee_requests()
                reason_window.destroy()
            else:
                messagebox.showerror("Error", "Failed to decline request.")

        ttk.Button(
            reason_window,
            text="Decline",
            command=confirm_decline,
            style="Danger.TButton",
        ).pack(side="left", padx=20, pady=10)
        ttk.Button(reason_window, text="Cancel", command=reason_window.destroy).pack(
            side="right", padx=20, pady=10
        )
