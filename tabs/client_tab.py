# tabs/client_tab.py
import tkinter as tk
from tkinter import ttk, messagebox


class ClientTab:
    def __init__(self, app, notebook: ttk.Notebook, readonly: bool = False):
        self.app = app
        self.db = app.db
        self.colors = app.colors
        self.readonly = readonly

        tab_text = "Client Profile" if readonly else "Clients & Jobs"
        self.frame = ttk.Frame(notebook, style="TFrame", padding=(28, 24))
        notebook.add(self.frame, text=tab_text)

        self.client_data = {}
        self.client_var = tk.StringVar()

        self.build_ui()

    def on_show(self):
        self.load_clients()

    def build_ui(self):
        client_frame = self.frame

        client_frame.columnconfigure(0, weight=1)
        client_frame.rowconfigure(3, weight=1)

        
        if not self.readonly:
            # Row with 2 cards
            cards_row = ttk.Frame(client_frame, style="TFrame")
            cards_row.grid(row=1, column=0, sticky="nsew")
            cards_row.columnconfigure(0, weight=1, uniform="client_cards")
            cards_row.columnconfigure(1, weight=1, uniform="client_cards")
            cards_row.rowconfigure(0, weight=1)

            # Left: Client Registration
            reg_card = ttk.Frame(cards_row, style="Card.TFrame")
            reg_card.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
            reg_card.columnconfigure(0, weight=1)

            ttk.Label(
                reg_card, text="Client Registration", style="CardTitle.TLabel"
            ).grid(row=0, column=0, sticky="w", padx=22, pady=(18, 10))

            reg_inner = ttk.Frame(reg_card, style="CardInner.TFrame")
            reg_inner.grid(row=1, column=0, sticky="ew", padx=22, pady=(0, 18))
            reg_inner.columnconfigure(0, weight=1)

            ttk.Label(
                reg_inner,
                text="Client Name",
                style="Card.TLabel",
                font=("Segoe UI", 10, "bold"),
            ).grid(row=0, column=0, sticky="w", pady=(0, 5))
            self.client_name_entry = ttk.Entry(reg_inner, font=("Segoe UI", 10))
            self.client_name_entry.grid(row=1, column=0, sticky="ew", pady=(0, 12))

            ttk.Label(
                reg_inner,
                text="Contact Info",
                style="Card.TLabel",
                font=("Segoe UI", 10, "bold"),
            ).grid(row=2, column=0, sticky="w", pady=(0, 5))
            self.client_contact_entry = ttk.Entry(reg_inner, font=("Segoe UI", 10))
            self.client_contact_entry.grid(row=3, column=0, sticky="ew", pady=(0, 14))

            btn_row = ttk.Frame(reg_inner, style="CardInner.TFrame")
            btn_row.grid(row=4, column=0, sticky="w")

            ttk.Button(
                btn_row,
                text="Add Client",
                style="Primary.TButton",
                command=self.add_new_client,
            ).grid(row=0, column=0, padx=(0, 10))

            ttk.Button(
                btn_row,
                text="Refresh List",
                style="Secondary.TButton",
                command=self.load_clients,
            ).grid(row=0, column=1)

            # Right: Job Order Creation
            job_card = ttk.Frame(cards_row, style="Card.TFrame")
            job_card.grid(row=0, column=1, sticky="nsew", padx=(12, 0))
            job_card.columnconfigure(0, weight=1)

            ttk.Label(
                job_card, text="Job Order Creation", style="CardTitle.TLabel"
            ).grid(row=0, column=0, sticky="w", padx=22, pady=(18, 10))

            job_inner = ttk.Frame(job_card, style="CardInner.TFrame")
            job_inner.grid(row=1, column=0, sticky="ew", padx=22, pady=(0, 18))
            job_inner.columnconfigure(0, weight=1)

            form_grid = ttk.Frame(job_inner, style="CardInner.TFrame")
            form_grid.grid(row=0, column=0, sticky="ew")
            form_grid.columnconfigure(0, weight=1)
            form_grid.columnconfigure(1, weight=2)

            ttk.Label(
                form_grid,
                text="Select Client",
                style="Card.TLabel",
                font=("Segoe UI", 10, "bold"),
            ).grid(row=0, column=0, sticky="w", pady=(0, 10), padx=(0, 12))

            self.client_dropdown = ttk.Combobox(
                form_grid,
                textvariable=self.client_var,
                state="readonly",
            )
            self.client_dropdown.grid(row=0, column=1, sticky="ew", pady=(0, 10))
            self.client_dropdown.bind("<Button-1>", self.load_clients)

            ttk.Label(
                form_grid,
                text="Job Title",
                style="Card.TLabel",
                font=("Segoe UI", 10, "bold"),
            ).grid(row=1, column=0, sticky="w", pady=(0, 10), padx=(0, 12))
            self.job_title_entry = ttk.Entry(form_grid)
            self.job_title_entry.grid(row=1, column=1, sticky="ew", pady=(0, 10))

            ttk.Label(
                form_grid,
                text="Required Skill",
                style="Card.TLabel",
                font=("Segoe UI", 10, "bold"),
            ).grid(row=2, column=0, sticky="w", pady=(0, 14), padx=(0, 12))
            self.required_skill_entry = ttk.Entry(form_grid)
            self.required_skill_entry.grid(row=2, column=1, sticky="ew", pady=(0, 14))

            ttk.Button(
                job_inner,
                text="Create Job Order",
                style="Success.TButton",
                command=self.add_new_job_order,
            ).grid(row=1, column=0, sticky="ew")

            # Employee Search Section for Admins
            search_frame = ttk.Frame(client_frame, style="TFrame")
            search_frame.grid(row=2, column=0, sticky="nsew", pady=(10, 10))
            search_frame.columnconfigure(0, weight=1)
            search_frame.rowconfigure(1, weight=1)

            # Search controls
            search_controls = ttk.Frame(search_frame, style="Card.TFrame")
            search_controls.grid(row=0, column=0, sticky="ew", pady=(0, 10))
            search_controls.columnconfigure(1, weight=1)

            ttk.Label(
                search_controls,
                text="Employee Search:",
                style="CardTitle.TLabel",
                font=("Segoe UI", 14, "bold"),
            ).grid(row=0, column=0, sticky="w", padx=22, pady=(18, 10))

            self.search_var = tk.StringVar()
            self.search_entry = ttk.Entry(search_controls, font=("Segoe UI", 12))
            self.search_entry.grid(
                row=0, column=1, sticky="ew", padx=(10, 22), pady=(18, 10)
            )
            # Bind Enter key to search
            self.search_entry.bind("<Return>", lambda e: self.search_employees())

            self.search_button = ttk.Button(
                search_controls,
                text="Search",
                style="Primary.TButton",
                command=self.search_employees,
            )
            self.search_button.grid(row=0, column=2, padx=(0, 10), pady=(18, 10))

            self.clear_button = ttk.Button(
                search_controls,
                text="Clear",
                style="Secondary.TButton",
                command=self.clear_search,
            )
            self.clear_button.grid(row=0, column=3, padx=(0, 22), pady=(18, 10))

            # Search hint
            ttk.Label(
                search_controls,
                text="💡 Search by skill (e.g., 'carpenter', 'welder') or name/contact",
                style="Hint.TLabel",
                foreground="#666666",
                font=("Segoe UI", 8),
            ).grid(row=1, column=0, columnspan=4, sticky="w", padx=22, pady=(0, 10))

            # Advanced Filters
            filter_frame = ttk.Frame(search_controls, style="TFrame")
            filter_frame.grid(
                row=2, column=0, columnspan=4, sticky="ew", padx=22, pady=(0, 18)
            )
            filter_frame.columnconfigure(0, weight=1)
            filter_frame.columnconfigure(1, weight=1)
            filter_frame.columnconfigure(2, weight=1)
            filter_frame.columnconfigure(3, weight=1)

            # Status filter
            ttk.Label(filter_frame, text="Status:", style="Card.TLabel").grid(
                row=0, column=0, sticky="w", padx=(0, 5)
            )
            self.status_filter = ttk.Combobox(
                filter_frame,
                values=["All", "Available", "Deployed"],
                state="readonly",
                width=12,
            )
            self.status_filter.set("All")
            self.status_filter.grid(row=0, column=1, sticky="w", padx=(0, 15))

            # Rate range filter
            ttk.Label(filter_frame, text="Rate (₱):", style="Card.TLabel").grid(
                row=0, column=2, sticky="w", padx=(0, 5)
            )
            rate_frame = ttk.Frame(filter_frame, style="TFrame")
            rate_frame.grid(row=0, column=3, sticky="ew")

            ttk.Label(
                rate_frame, text="Min:", style="Card.TLabel", font=("Segoe UI", 9)
            ).grid(row=0, column=0, sticky="w")
            self.min_rate_var = tk.StringVar()
            self.min_rate_entry = ttk.Entry(
                rate_frame,
                textvariable=self.min_rate_var,
                width=8,
                font=("Segoe UI", 9),
            )
            self.min_rate_entry.grid(row=0, column=1, sticky="w", padx=(2, 5))

            ttk.Label(
                rate_frame, text="Max:", style="Card.TLabel", font=("Segoe UI", 9)
            ).grid(row=0, column=2, sticky="w", padx=(5, 2))
            self.max_rate_var = tk.StringVar()
            self.max_rate_entry = ttk.Entry(
                rate_frame,
                textvariable=self.max_rate_var,
                width=8,
                font=("Segoe UI", 9),
            )
            self.max_rate_entry.grid(row=0, column=3, sticky="w", padx=(2, 0))

            # Skill proficiency filter (second row)
            ttk.Label(filter_frame, text="Skill Level:", style="Card.TLabel").grid(
                row=1, column=0, sticky="w", padx=(0, 5), pady=(8, 0)
            )
            self.proficiency_filter = ttk.Combobox(
                filter_frame,
                values=["All", "High", "Medium", "Low"],
                state="readonly",
                width=12,
            )
            self.proficiency_filter.set("All")
            self.proficiency_filter.grid(
                row=1, column=1, sticky="w", padx=(0, 15), pady=(8, 0)
            )

            # Apply filters button
            self.apply_filters_button = ttk.Button(
                filter_frame,
                text="Apply Filters",
                style="Success.TButton",
                command=self.apply_filters,
            )
            self.apply_filters_button.grid(row=1, column=3, sticky="e", pady=(8, 0))

            # Results area
            results_frame = ttk.Frame(search_frame, style="Card.TFrame")
            results_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 20))
            results_frame.columnconfigure(0, weight=1)
            results_frame.rowconfigure(1, weight=1)

            self.results_title_label = ttk.Label(
                results_frame,
                text="Available Employees",
                style="CardTitle.TLabel",
            )
            self.results_title_label.grid(
                row=0, column=0, sticky="w", padx=22, pady=(18, 10)
            )

            # Treeview for employees
            tree_frame = ttk.Frame(results_frame, style="CardInner.TFrame")
            tree_frame.grid(row=1, column=0, sticky="nsew", padx=22, pady=(0, 18))
            tree_frame.columnconfigure(0, weight=1)
            tree_frame.rowconfigure(0, weight=1)

            self.employee_tree = ttk.Treeview(
                tree_frame,
                columns=("ID", "Name", "Contact", "Rate", "Skills"),
                show="headings",
                height=4
            )

            self.employee_tree.heading("ID", text="ID")
            self.employee_tree.heading("Name", text="Name")
            self.employee_tree.heading("Contact", text="Contact")
            self.employee_tree.heading("Rate", text="Rate/Day")
            self.employee_tree.heading("Skills", text="Skills")

            self.employee_tree.column("ID", width=50, anchor="center")
            self.employee_tree.column("Name", width=150)
            self.employee_tree.column("Contact", width=150)
            self.employee_tree.column("Rate", width=80, anchor="e")
            self.employee_tree.column("Skills", width=200)

            scrollbar = ttk.Scrollbar(
                tree_frame, orient="vertical", command=self.employee_tree.yview
            )
            self.employee_tree.configure(yscrollcommand=scrollbar.set)

            self.employee_tree.grid(row=0, column=0, sticky="nsew")
            scrollbar.grid(row=0, column=1, sticky="ns")

            # Configure treeview tags for visual distinction
            self.employee_tree.tag_configure(
                "available", background=self.colors["background"]
            )
            self.employee_tree.tag_configure(
                "skill_match",
                background="#E8F5E8",
                foreground="#2E7D32",
                font=("Segoe UI", 9, "bold"),
            )

            # Selection list for selected employees
            selection_frame = ttk.Frame(results_frame, style="CardInner.TFrame")
            selection_frame.grid(row=2, column=0, sticky="ew", padx=22, pady=(0, 18))
            selection_frame.columnconfigure(0, weight=1)

            ttk.Label(
                selection_frame,
                text="Selected Employees:",
                style="Card.TLabel",
                font=("Segoe UI", 10, "bold"),
            ).grid(row=0, column=0, sticky="w", pady=(0, 8))

            # Listbox for selected employees
            listbox_frame = ttk.Frame(selection_frame, style="TFrame")
            listbox_frame.grid(row=1, column=0, sticky="ew")
            listbox_frame.columnconfigure(0, weight=1)

            self.selected_listbox = tk.Listbox(
                listbox_frame,
                height=3,
                font=("Segoe UI", 9),
                selectmode=tk.MULTIPLE,
            )
            listbox_scrollbar = ttk.Scrollbar(
                listbox_frame, orient="vertical", command=self.selected_listbox.yview
            )
            self.selected_listbox.configure(yscrollcommand=listbox_scrollbar.set)

            self.selected_listbox.grid(row=0, column=0, sticky="ew")
            listbox_scrollbar.grid(row=0, column=1, sticky="ns")

            # Buttons for managing selections
            btn_frame = ttk.Frame(selection_frame, style="TFrame")
            btn_frame.grid(row=2, column=0, sticky="w", pady=(8, 0))

            ttk.Button(
                btn_frame,
                text="Add Selected",
                style="Success.TButton",
                command=self.add_selected_employees,
            ).grid(row=0, column=0, padx=(0, 8))

            ttk.Button(
                btn_frame,
                text="Remove Selected",
                style="Error.TButton",
                command=self.remove_selected_employees,
            ).grid(row=0, column=1, padx=(0, 8))

            ttk.Button(
                btn_frame,
                text="Submit Request",
                style="Primary.TButton",
                command=self.submit_employee_request,
            ).grid(row=0, column=2)

            # Initialize data
            self.selected_candidates = []
            self.load_available_employees()
        else:
            # Client interface with employee search and request functionality
            view_frame = ttk.Frame(client_frame, style="TFrame")
            view_frame.grid(row=1, column=0, sticky="nsew")
            view_frame.columnconfigure(0, weight=1)
            view_frame.rowconfigure(1, weight=1)

            # Welcome message
            welcome_card = ttk.Frame(view_frame, style="Card.TFrame")
            welcome_card.grid(row=0, column=0, sticky="ew", padx=20, pady=(0, 10))
            welcome_card.columnconfigure(0, weight=1)

            ttk.Label(
                welcome_card, text="Employee Search & Request", style="CardTitle.TLabel"
            ).grid(row=0, column=0, sticky="w", padx=22, pady=(18, 10))

            ttk.Label(
                welcome_card,
                text=f"Welcome, {self.app.username}! Search for available employees and submit requests for approval.",
                style="Card.TLabel",
                wraplength=600,
                justify="left",
            ).grid(row=1, column=0, sticky="w", padx=22, pady=(0, 18))

            # Employee search and request interface
            search_frame = ttk.Frame(view_frame, style="TFrame")
            search_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 10))
            search_frame.columnconfigure(0, weight=1)
            search_frame.rowconfigure(1, weight=1)

            # Search controls
            search_controls = ttk.Frame(search_frame, style="Card.TFrame")
            search_controls.grid(row=0, column=0, sticky="ew", pady=(0, 10))
            search_controls.columnconfigure(1, weight=1)

            ttk.Label(
                search_controls,
                text="Search Employees:",
                style="CardTitle.TLabel",
                font=("Segoe UI", 14, "bold"),
            ).grid(row=0, column=0, sticky="w", padx=22, pady=(18, 10))

            self.search_var = tk.StringVar()
            self.search_entry = ttk.Entry(search_controls, font=("Segoe UI", 12))
            self.search_entry.grid(
                row=0, column=1, sticky="ew", padx=(10, 22), pady=(18, 10)
            )
            # Bind Enter key to search
            self.search_entry.bind("<Return>", lambda e: self.search_employees())

            self.search_button = ttk.Button(
                search_controls,
                text="Search",
                style="Primary.TButton",
                command=self.search_employees,
            )
            self.search_button.grid(row=0, column=2, padx=(0, 10), pady=(18, 10))

            self.clear_button = ttk.Button(
                search_controls,
                text="Clear",
                style="Secondary.TButton",
                command=self.clear_search,
            )
            self.clear_button.grid(row=0, column=3, padx=(0, 22), pady=(18, 10))

            # Search hint
            ttk.Label(
                search_controls,
                text="💡 Search by skill (e.g., 'carpenter', 'welder') or name/contact",
                style="Hint.TLabel",
                foreground="#666666",
                font=("Segoe UI", 8),
            ).grid(row=1, column=0, columnspan=4, sticky="w", padx=22, pady=(0, 10))

            # Advanced Filters
            filter_frame = ttk.Frame(search_controls, style="TFrame")
            filter_frame.grid(
                row=2, column=0, columnspan=4, sticky="ew", padx=22, pady=(0, 18)
            )
            filter_frame.columnconfigure(0, weight=1)
            filter_frame.columnconfigure(1, weight=1)
            filter_frame.columnconfigure(2, weight=1)
            filter_frame.columnconfigure(3, weight=1)

            # Status filter
            ttk.Label(filter_frame, text="Status:", style="Card.TLabel").grid(
                row=0, column=0, sticky="w", padx=(0, 5)
            )
            self.status_filter = ttk.Combobox(
                filter_frame,
                values=["All", "Available", "Deployed"],
                state="readonly",
                width=12,
            )
            self.status_filter.set("All")
            self.status_filter.grid(row=0, column=1, sticky="w", padx=(0, 15))

            # Rate range filter
            ttk.Label(filter_frame, text="Rate (₱):", style="Card.TLabel").grid(
                row=0, column=2, sticky="w", padx=(0, 5)
            )
            rate_frame = ttk.Frame(filter_frame, style="TFrame")
            rate_frame.grid(row=0, column=3, sticky="ew")

            ttk.Label(
                rate_frame, text="Min:", style="Card.TLabel", font=("Segoe UI", 9)
            ).grid(row=0, column=0, sticky="w")
            self.min_rate_var = tk.StringVar()
            self.min_rate_entry = ttk.Entry(
                rate_frame,
                textvariable=self.min_rate_var,
                width=8,
                font=("Segoe UI", 9),
            )
            self.min_rate_entry.grid(row=0, column=1, sticky="w", padx=(2, 5))

            ttk.Label(
                rate_frame, text="Max:", style="Card.TLabel", font=("Segoe UI", 9)
            ).grid(row=0, column=2, sticky="w", padx=(5, 2))
            self.max_rate_var = tk.StringVar()
            self.max_rate_entry = ttk.Entry(
                rate_frame,
                textvariable=self.max_rate_var,
                width=8,
                font=("Segoe UI", 9),
            )
            self.max_rate_entry.grid(row=0, column=3, sticky="w", padx=(2, 0))

            # Skill proficiency filter (second row)
            ttk.Label(filter_frame, text="Skill Level:", style="Card.TLabel").grid(
                row=1, column=0, sticky="w", padx=(0, 5), pady=(8, 0)
            )
            self.proficiency_filter = ttk.Combobox(
                filter_frame,
                values=["All", "High", "Medium", "Low"],
                state="readonly",
                width=12,
            )
            self.proficiency_filter.set("All")
            self.proficiency_filter.grid(
                row=1, column=1, sticky="w", padx=(0, 15), pady=(8, 0)
            )

            # Apply filters button
            self.apply_filters_button = ttk.Button(
                filter_frame,
                text="Apply Filters",
                style="Success.TButton",
                command=self.apply_filters,
            )
            self.apply_filters_button.grid(row=1, column=3, sticky="e", pady=(8, 0))

            # Results area
            results_frame = ttk.Frame(search_frame, style="Card.TFrame")
            results_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 20))
            results_frame.columnconfigure(0, weight=1)
            results_frame.rowconfigure(1, weight=1)

            self.results_title_label = ttk.Label(
                results_frame,
                text="Available Employees",
                style="CardTitle.TLabel",
            )
            self.results_title_label.grid(
                row=0, column=0, sticky="w", padx=22, pady=(18, 10)
            )

            # Treeview for employees
            tree_frame = ttk.Frame(results_frame, style="CardInner.TFrame")
            tree_frame.grid(row=1, column=0, sticky="nsew", padx=22, pady=(0, 18))
            tree_frame.columnconfigure(0, weight=1)
            tree_frame.rowconfigure(0, weight=1)

            self.employee_tree = ttk.Treeview(
                tree_frame,
                columns=("ID", "Name", "Contact", "Rate", "Skills"),
                show="headings",
                height=6,
            )

            self.employee_tree.heading("ID", text="ID")
            self.employee_tree.heading("Name", text="Name")
            self.employee_tree.heading("Contact", text="Contact")
            self.employee_tree.heading("Rate", text="Rate/Day")
            self.employee_tree.heading("Skills", text="Skills")

            self.employee_tree.column("ID", width=50, anchor="center")
            self.employee_tree.column("Name", width=150)
            self.employee_tree.column("Contact", width=150)
            self.employee_tree.column("Rate", width=80, anchor="e")
            self.employee_tree.column("Skills", width=200)

            scrollbar = ttk.Scrollbar(
                tree_frame, orient="vertical", command=self.employee_tree.yview
            )
            self.employee_tree.configure(yscrollcommand=scrollbar.set)

            self.employee_tree.grid(row=0, column=0, sticky="nsew")
            scrollbar.grid(row=0, column=1, sticky="ns")

            # Configure treeview tags for visual distinction
            self.employee_tree.tag_configure(
                "available", background=self.colors["background"]
            )
            self.employee_tree.tag_configure(
                "skill_match",
                background="#E8F5E8",
                foreground="#2E7D32",
                font=("Segoe UI", 9, "bold"),
            )

            # Selection and request controls
            request_frame = ttk.Frame(search_frame, style="Card.TFrame")
            request_frame.grid(row=2, column=0, sticky="ew")
            request_frame.columnconfigure(0, weight=1)

            ttk.Label(
                request_frame,
                text="Selected Employees",
                style="CardTitle.TLabel",
            ).grid(row=0, column=0, sticky="w", padx=22, pady=(18, 10))

            selected_frame = ttk.Frame(request_frame, style="CardInner.TFrame")
            selected_frame.grid(row=1, column=0, sticky="ew", padx=22, pady=(0, 18))
            selected_frame.columnconfigure(0, weight=1)

            self.selected_listbox = tk.Listbox(
                selected_frame, height=3, font=("Segoe UI", 10), selectmode=tk.MULTIPLE
            )
            selected_scrollbar = ttk.Scrollbar(
                selected_frame, orient="vertical", command=self.selected_listbox.yview
            )
            self.selected_listbox.configure(yscrollcommand=selected_scrollbar.set)

            self.selected_listbox.grid(row=0, column=0, sticky="ew")
            selected_scrollbar.grid(row=0, column=1, sticky="ns")

            button_frame = ttk.Frame(selected_frame, style="CardInner.TFrame")
            button_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(10, 0))

            ttk.Button(
                button_frame,
                text="Add Selected",
                style="Primary.TButton",
                command=self.add_selected_employees,
            ).grid(row=0, column=0, padx=(0, 10))

            ttk.Button(
                button_frame,
                text="Remove Selected",
                style="Secondary.TButton",
                command=self.remove_selected_employees,
            ).grid(row=0, column=1, padx=(0, 10))

            ttk.Button(
                button_frame,
                text="Clear All",
                style="Secondary.TButton",
                command=self.clear_selected_employees,
            ).grid(row=0, column=2, padx=(0, 10))

            ttk.Button(
                button_frame,
                text="Submit Request",
                style="Success.TButton",
                command=self.submit_employee_request,
            ).grid(row=0, column=3)

            # Initialize data
            self.selected_candidates = []
            self.load_available_employees()

    def load_clients(self, event=None):
        try:
            clients = self.db.get_all_clients()
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
            return

        self.client_data = {f"{name} (ID: {cid})": cid for cid, name in clients}
        if not self.readonly:
            self.client_dropdown["values"] = list(self.client_data.keys())
            if clients and self.client_var.get() == "":
                self.client_var.set(list(self.client_data.keys())[0])

    def add_new_client(self):
        name = self.client_name_entry.get().strip()
        contact = self.client_contact_entry.get().strip()
        if not name or not contact:
            messagebox.showerror(
                "Input Error", "Client Name and Contact cannot be empty."
            )
            return

        try:
            self.db.add_client(name, contact)
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
            return

        messagebox.showinfo("Success", f"Client '{name}' added successfully.")
        self.client_name_entry.delete(0, tk.END)
        self.client_contact_entry.delete(0, tk.END)
        self.load_clients()

    def add_new_job_order(self):
        selected_client_text = self.client_var.get()
        title = self.job_title_entry.get().strip()
        skill = self.required_skill_entry.get().strip()

        if not selected_client_text or not title or not skill:
            messagebox.showerror(
                "Input Error",
                "Please select a client, provide a job title, and a required skill.",
            )
            return

        client_id = self.client_data.get(selected_client_text)
        try:
            self.db.add_job_order(client_id, title, skill)
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
            return

        messagebox.showinfo("Success", f"Job Order '{title}' created successfully.")
        self.job_title_entry.delete(0, tk.END)
        self.required_skill_entry.delete(0, tk.END)

        # Refresh matching tab jobs (if open)
        matching_tab = self.app.tabs.get("matching")
        if matching_tab:
            matching_tab.load_open_jobs()

    def load_available_employees(self):
        """Load all available employees into the treeview."""

        if not hasattr(self, "employee_tree"):
            return

        # Clear existing items
        for item in self.employee_tree.get_children():
            self.employee_tree.delete(item)

        try:
            # Get all candidates with their status
            candidates = self.db.get_all_candidates_with_status()

            for candidate in candidates:
                candidate_id, name, contact, rate, status = candidate

                # Only show available candidates
                if status == "Available":
                    # Get skills for this candidate
                    skills = self.db.get_candidate_skills(candidate_id)
                    skills_text = ", ".join(
                        [f"{skill[0]} ({skill[1]})" for skill in skills[:3]]
                    )  # Show first 3 skills

                    self.employee_tree.insert(
                        "",
                        "end",
                        values=(
                            candidate_id,
                            name,
                            contact,
                            f"₱{rate:.2f}",
                            skills_text,
                        ),
                        tags=("available",),
                    )

        except Exception as e:
            messagebox.showerror("DB Error", f"Failed to load employees: {str(e)}")

        # Force UI update
        self.employee_tree.update_idletasks()
        self.frame.update_idletasks()

    def search_employees(self):
        """Search employees based on the search term and show filtered results in the treeview."""
        # Visual feedback
        if hasattr(self, "search_button"):
            self.search_button.config(text="Searching...")
            self.search_button.update()

        if not hasattr(self, "employee_tree"):
            if hasattr(self, "search_button"):
                self.search_button.config(text="Search")
            return

        raw = self.search_entry.get().strip().lower()
        terms = [t for t in raw.split() if t]  # tokenized search

        # Clear existing items
        for item in self.employee_tree.get_children():
            self.employee_tree.delete(item)

        try:
            candidates = self.db.get_all_candidates_with_status()
            matching_candidates = []
            available_count = sum(1 for c in candidates if c[4] == "Available")

            for candidate_id, name, contact, rate, status in candidates:
                if status != "Available":
                    continue

                skills = self.db.get_candidate_skills(
                    candidate_id
                )  # expected [(skill, level), ...]
                skill_names = [s.lower() for s, _ in skills]

                name_l = (name or "").lower()
                contact_l = (contact or "").lower()

                # Get filter values
                status_filter = (
                    self.status_filter.get()
                    if hasattr(self, "status_filter")
                    else "All"
                )
                min_rate = (
                    self.min_rate_var.get().strip()
                    if hasattr(self, "min_rate_var")
                    else ""
                )
                max_rate = (
                    self.max_rate_var.get().strip()
                    if hasattr(self, "max_rate_var")
                    else ""
                )
                proficiency_filter = (
                    self.proficiency_filter.get()
                    if hasattr(self, "proficiency_filter")
                    else "All"
                )

                # Apply status filter
                if status_filter != "All" and status != status_filter:
                    continue

                # Apply rate filters
                try:
                    rate_val = float(rate)
                    if min_rate and rate_val < float(min_rate):
                        continue
                    if max_rate and rate_val > float(max_rate):
                        continue
                except ValueError:
                    pass  # Skip rate filtering if conversion fails

                # Apply proficiency filter
                if proficiency_filter != "All":
                    has_matching_proficiency = any(
                        skill[1] and skill[1].lower() == proficiency_filter.lower()
                        for skill in skills
                    )
                    if not has_matching_proficiency:
                        continue

                # Apply search terms
                if not terms:
                    skill_match = False
                    name_match = False
                    contact_match = False
                    matches = True
                else:
                    # Match if ALL terms appear in at least one of: skills OR name OR contact
                    skill_match = all(any(t in s for s in skill_names) for t in terms)
                    name_match = all(t in name_l for t in terms)
                    contact_match = all(t in contact_l for t in terms)

                    matches = skill_match or name_match or contact_match

                if matches:
                    skills_display = ", ".join(
                        [f"{s} ({lvl})" for s, lvl in skills[:3]]
                    )

                    matching_candidates.append(
                        {
                            "values": (
                                candidate_id,
                                name,
                                contact,
                                f"₱{rate:.2f}",
                                skills_display,
                            ),
                            "skill_match": skill_match,
                            "name_match": name_match,
                            "contact_match": contact_match,
                        }
                    )

            # Sort: skill matches first, then other matches
            matching_candidates.sort(
                key=lambda x: (
                    not x["skill_match"],
                    not (x["name_match"] or x["contact_match"]),
                )
            )

            for entry in matching_candidates:
                tag = "skill_match" if entry["skill_match"] else "available"
                self.employee_tree.insert(
                    "", "end", values=entry["values"], tags=(tag,)
                )

            # Force UI update
            self.employee_tree.update_idletasks()
            self.frame.update_idletasks()
            self.frame.winfo_toplevel().update_idletasks()

            # Update the results title to show search results
            if hasattr(self, "results_title_label"):
                if terms:
                    self.results_title_label.config(
                        text=f"Available Employees - {len(matching_candidates)} matches for '{raw}'"
                    )
                else:
                    self.results_title_label.config(text="Available Employees")

            print(
                f"Final tree has {len(self.employee_tree.get_children())} children"
            )  # Debug

            if terms and not matching_candidates:
                print(f"No matches found for '{raw}'")  # Debug
                self.employee_tree.insert(
                    "",
                    "end",
                    values=("", f"No employees found matching '{raw}'", "", "", ""),
                    tags=("available",),
                )

        except Exception as e:
            print(f"ERROR in search: {e}")  # Debug
            messagebox.showerror("DB Error", f"Failed to search employees: {str(e)}")

        # Reset button text
        if hasattr(self, "search_button"):
            self.search_button.config(text="Search")

    def apply_filters(self):
        """Apply the advanced filters and refresh the employee list."""
        print("=== APPLY_FILTERS CALLED ===")  # Debug

        # Visual feedback
        if hasattr(self, "apply_filters_button"):
            self.apply_filters_button.config(text="Applying...")
            self.apply_filters_button.update()

        try:
            # Get filter values
            status_filter = (
                self.status_filter.get() if hasattr(self, "status_filter") else "All"
            )
            min_rate = (
                self.min_rate_var.get().strip() if hasattr(self, "min_rate_var") else ""
            )
            max_rate = (
                self.max_rate_var.get().strip() if hasattr(self, "max_rate_var") else ""
            )
            proficiency_filter = (
                self.proficiency_filter.get()
                if hasattr(self, "proficiency_filter")
                else "All"
            )

            print(
                f"Filters - Status: {status_filter}, Min Rate: {min_rate}, Max Rate: {max_rate}, Proficiency: {proficiency_filter}"
            )  # Debug

            # Clear existing items
            for item in self.employee_tree.get_children():
                self.employee_tree.delete(item)

            # Get all candidates
            candidates = self.db.get_all_candidates_with_status()
            filtered_candidates = []

            for candidate_id, name, contact, rate, status in candidates:
                # Apply status filter
                if status_filter != "All" and status != status_filter:
                    continue

                # Apply rate filters
                try:
                    rate_val = float(rate)
                    if min_rate and rate_val < float(min_rate):
                        continue
                    if max_rate and rate_val > float(max_rate):
                        continue
                except ValueError:
                    pass  # Skip rate filtering if conversion fails

                # Get skills for proficiency filter
                skills = self.db.get_candidate_skills(candidate_id)

                # Apply proficiency filter
                if proficiency_filter != "All":
                    has_matching_proficiency = any(
                        skill[1] and skill[1].lower() == proficiency_filter.lower()
                        for skill in skills
                    )
                    if not has_matching_proficiency:
                        continue

                # If we get here, candidate passes all filters
                skills_display = ", ".join([f"{s} ({lvl})" for s, lvl in skills[:3]])

                filtered_candidates.append(
                    (
                        candidate_id,
                        name,
                        contact,
                        f"₱{rate:.2f}",
                        skills_display,
                    )
                )

            # Display filtered results
            for candidate in filtered_candidates:
                self.employee_tree.insert(
                    "", "end", values=candidate, tags=("available",)
                )

            # Update results title
            filter_desc = []
            if status_filter != "All":
                filter_desc.append(f"Status: {status_filter}")
            if min_rate:
                filter_desc.append(f"Min Rate: ₱{min_rate}")
            if max_rate:
                filter_desc.append(f"Max Rate: ₱{max_rate}")
            if proficiency_filter != "All":
                filter_desc.append(f"Skill Level: {proficiency_filter}")

            filter_text = " | ".join(filter_desc) if filter_desc else "All Employees"
            if hasattr(self, "results_title_label"):
                self.results_title_label.config(
                    text=f"Filtered Employees ({len(filtered_candidates)}) - {filter_text}"
                )

            print(f"Filtered results: {len(filtered_candidates)} candidates")  # Debug

            if not filtered_candidates:
                self.employee_tree.insert(
                    "",
                    "end",
                    values=("", "No employees match the selected filters", "", "", ""),
                    tags=("available",),
                )

        except Exception as e:
            print(f"ERROR in apply_filters: {e}")  # Debug
            messagebox.showerror("Filter Error", f"Failed to apply filters: {str(e)}")

        # Reset button text
        if hasattr(self, "apply_filters_button"):
            self.apply_filters_button.config(text="Apply Filters")

    def clear_search(self):
        """Clear the search field and reload all available employees."""
        print("=== CLEAR_SEARCH CALLED ===")  # Debug

        # Visual feedback
        if hasattr(self, "clear_button"):
            self.clear_button.config(text="Clearing...")
            self.clear_button.update()

        # Clear search field
        self.search_var.set("")

        # Clear filter fields
        if hasattr(self, "status_filter"):
            self.status_filter.set("All")
        if hasattr(self, "min_rate_var"):
            self.min_rate_var.set("")
        if hasattr(self, "max_rate_var"):
            self.max_rate_var.set("")
        if hasattr(self, "proficiency_filter"):
            self.proficiency_filter.set("All")

        self.load_available_employees()

        # Reset button text and title
        if hasattr(self, "clear_button"):
            self.clear_button.config(text="Clear")
        if hasattr(self, "results_title_label"):
            self.results_title_label.config(text="Available Employees")

    def add_selected_employees(self):
        """Add selected employees from treeview to the selection list."""
        if not hasattr(self, "employee_tree") or not hasattr(self, "selected_listbox"):
            return

        selected_items = self.employee_tree.selection()
        if not selected_items:
            messagebox.showwarning(
                "Selection Error", "Please select employees from the list first."
            )
            return

        for item in selected_items:
            values = self.employee_tree.item(item, "values")
            candidate_id = values[0]
            name = values[1]

            # Block placeholder / empty rows
            if not candidate_id or str(candidate_id).strip() == "":
                continue

            try:
                candidate_id_int = int(candidate_id)
            except ValueError:
                continue

            if candidate_id_int not in self.selected_candidates:
                self.selected_candidates.append(candidate_id_int)
                self.selected_listbox.insert(tk.END, f"{name} (ID: {candidate_id_int})")

    def remove_selected_employees(self):
        """Remove selected employees from the selection list."""
        if not hasattr(self, "selected_listbox"):
            return

        selected_indices = list(self.selected_listbox.curselection())
        if not selected_indices:
            messagebox.showwarning(
                "Selection Error", "Please select employees to remove from the list."
            )
            return

        # Remove in reverse order to maintain indices
        for index in reversed(selected_indices):
            self.selected_listbox.delete(index)
            self.selected_candidates.pop(index)

    def clear_selected_employees(self):
        """Clear all selected employees."""
        if hasattr(self, "selected_listbox"):
            self.selected_listbox.delete(0, tk.END)
        self.selected_candidates = []

    def submit_employee_request(self):
        """Submit the employee request to admins."""
        if not self.selected_candidates:
            messagebox.showwarning(
                "Request Error", "Please select at least one employee to request."
            )
            return

        # For now, we'll assume the client is associated with the first client in the database
        # In a real system, you'd link users to specific clients
        try:
            clients = self.db.get_all_clients()
            if not clients:
                messagebox.showerror("Request Error", "No clients found in the system.")
                return

            client_id = clients[0][0]  # Use first client for now

            success = self.db.create_employee_request(
                client_id, self.selected_candidates
            )
            if success:
                # Show brief confirmation without popup
                print(
                    f"Successfully submitted request for {len(self.selected_candidates)} employee(s)."
                )
                # Could also update a status label if available
                self.clear_selected_employees()
                self.load_available_employees()  # Refresh the list
            else:
                messagebox.showerror("Request Error", "Failed to submit request.")

        except Exception as e:
            messagebox.showerror("DB Error", f"Failed to submit request: {str(e)}")
