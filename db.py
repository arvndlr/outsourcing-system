import os
import sqlite3
import random
import uuid
from typing import List, Tuple, Optional
from models import Candidate


class DatabaseManager:
    """Handles all SQLite database connections and CRUD operations."""

    def __init__(self, db_name: str = "outsourcing_system.db"):
        self.db_name = db_name
        self.conn: Optional[sqlite3.Connection] = None
        self.cursor: Optional[sqlite3.Cursor] = None

        self.is_new_db = not os.path.exists(self.db_name)

        self.connect()
        self.create_tables()

        if self.is_new_db:
            self.initialize_dummy_data(per_role_count=100)

        # Always ensure default users exist
        self.ensure_default_users()

    def connect(self):
        try:
            self.conn = sqlite3.connect(
                self.db_name, detect_types=sqlite3.PARSE_DECLTYPES
            )
            self.cursor = self.conn.cursor()
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to connect to SQLite: {e}") from e

    def create_tables(self):
        if not self.conn or not self.cursor:
            raise RuntimeError("Database connection not initialized.")

        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS Users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('admin', 'client'))
            )
            """
        )

        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS Candidates (
                candidate_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                contact TEXT,
                rate_per_day REAL NOT NULL
            )
            """
        )

        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS JobOrders (
                job_id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER,
                title TEXT NOT NULL,
                required_skill TEXT NOT NULL,
                status TEXT DEFAULT 'Open',
                FOREIGN KEY (client_id) REFERENCES Clients(client_id)
            )
            """
        )

        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS Skills (
                skill_id INTEGER PRIMARY KEY AUTOINCREMENT,
                candidate_id INTEGER,
                skill_name TEXT NOT NULL,
                proficiency TEXT,
                FOREIGN KEY (candidate_id) REFERENCES Candidates(candidate_id)
            )
            """
        )

        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS Deployment (
                deployment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id INTEGER,
                candidate_id INTEGER,
                start_date TEXT,
                end_date TEXT,
                FOREIGN KEY (job_id) REFERENCES JobOrders(job_id),
                FOREIGN KEY (candidate_id) REFERENCES Candidates(candidate_id)
            )
            """
        )

        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS EmployeeRequests (
                request_id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER,
                candidate_ids TEXT NOT NULL,
                request_date TEXT DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'Pending' CHECK (status IN ('Pending', 'Approved', 'Declined')),
                admin_notes TEXT,
                FOREIGN KEY (client_id) REFERENCES Clients(client_id)
            )
            """
        )

        self.conn.commit()

    def initialize_dummy_data(self, per_role_count: int = 100):
        if not self.cursor or not self.conn:
            raise RuntimeError("Database connection not initialized.")

        roles = {
            "Electrician": {
                "skills": [
                    "Wiring Installation",
                    "Troubleshooting",
                    "Panel Repair",
                    "Circuit Testing",
                ],
                "rate_min": 600,
                "rate_max": 1000,
            },
            "Welder": {
                "skills": ["SMAW", "MIG", "TIG", "Pipe Welding"],
                "rate_min": 700,
                "rate_max": 1200,
            },
            "Plumber": {
                "skills": ["Pipe Fitting", "Leak Repair", "Drainage", "Sewer Works"],
                "rate_min": 650,
                "rate_max": 1100,
            },
            "Carpenter": {
                "skills": ["Wood Cutting", "Formwork", "Framing", "Finishing"],
                "rate_min": 600,
                "rate_max": 1000,
            },
            "Mason": {
                "skills": [
                    "Block Laying",
                    "Cement Mixing",
                    "Plastering",
                    "Concrete Works",
                ],
                "rate_min": 550,
                "rate_max": 900,
            },
            "Heavy Equipment Operator": {
                "skills": ["Backhoe", "Bulldozer", "Crane Operation", "Excavator"],
                "rate_min": 900,
                "rate_max": 1500,
            },
            "HVAC Technician": {
                "skills": ["AC Repair", "Ducting", "Installation", "Maintenance"],
                "rate_min": 700,
                "rate_max": 1200,
            },
            "Mechanic": {
                "skills": ["Engine Repair", "Diagnostics", "Hydraulics", "Maintenance"],
                "rate_min": 600,
                "rate_max": 1100,
            },
            "Construction Worker": {
                "skills": [
                    "Construction Worker",
                    "Scaffolding",
                    "Mixing Cement",
                    "Heavy Lifting",
                    "Site Clean-up",
                ],
                "rate_min": 450,
                "rate_max": 800,
            },
            "Helper": {
                "skills": ["General Assistance", "Material Handling", "Basic Tools"],
                "rate_min": 350,
                "rate_max": 600,
            },
            "Painter": {
                "skills": ["Surface Preparation", "Spray Painting", "Brush & Roll"],
                "rate_min": 450,
                "rate_max": 800,
            },
            "Steelman": {
                "skills": ["Rebar Bending", "Rebar Tying", "Structural Works"],
                "rate_min": 550,
                "rate_max": 900,
            },
            "Scaffolder": {
                "skills": ["Scaffold Erection", "Safety Procedures", "Inspection"],
                "rate_min": 500,
                "rate_max": 900,
            },
            "Foreman": {
                "skills": ["Site Supervision", "Quality Control", "Crew Management"],
                "rate_min": 900,
                "rate_max": 1400,
            },
            "Office Staff": {
                "skills": ["Clerical", "Reception", "Customer Service"],
                "rate_min": 350,
                "rate_max": 700,
            },
            "Data Encoder": {
                "skills": ["Typing", "Excel", "Data Entry"],
                "rate_min": 300,
                "rate_max": 600,
            },
            "HR Assistant": {
                "skills": ["Recruitment", "Payroll Basics", "Onboarding"],
                "rate_min": 500,
                "rate_max": 900,
            },
            "Secretary": {
                "skills": ["Scheduling", "Correspondence", "Documentation"],
                "rate_min": 400,
                "rate_max": 800,
            },
            "Accounting Staff": {
                "skills": ["Bookkeeping", "Basic Accounting", "Invoices"],
                "rate_min": 500,
                "rate_max": 1000,
            },
            "IT Support": {
                "skills": [
                    "IT Support",
                    "Helpdesk",
                    "Troubleshooting",
                    "Windows/Linux",
                ],
                "rate_min": 600,
                "rate_max": 1100,
            },
            "Computer Technician": {
                "skills": [
                    "Computer Technician",
                    "Hardware Repair",
                    "Assembly",
                    "Diagnostics",
                ],
                "rate_min": 550,
                "rate_max": 1000,
            },
            "Web Developer": {
                "skills": ["Web Developer", "HTML", "CSS", "JavaScript", "Frontend"],
                "rate_min": 700,
                "rate_max": 1300,
            },
            "Network Technician": {
                "skills": [
                    "Network Technician",
                    "Cabling",
                    "Router Setup",
                    "Switch Configuration",
                ],
                "rate_min": 700,
                "rate_max": 1300,
            },
        }

        first_names = [
            "Juan",
            "Maria",
            "Jose",
            "Anna",
            "Mark",
            "Grace",
            "Luis",
            "Clara",
            "Nico",
            "Rosa",
            "Carlos",
            "Mika",
            "Rex",
            "Tara",
            "Ben",
            "Ella",
            "Sam",
            "Liza",
            "Tom",
            "Ivy",
        ]
        last_names = [
            "Dela Cruz",
            "Santos",
            "Reyes",
            "Garcia",
            "Lopez",
            "Martinez",
            "Hernandez",
            "Torres",
            "Flores",
            "Ramirez",
        ]

        for role_name, info in roles.items():
            skills_pool = info["skills"]
            min_rate = info["rate_min"]
            max_rate = info["rate_max"]

            candidates_batch = []
            skills_batch = []

            for _ in range(per_role_count):
                fname = random.choice(first_names)
                lname = random.choice(last_names)
                fullname = f"{fname} {lname}"
                uid = uuid.uuid4().hex[:4].upper()
                db_name = f"{fullname} (UID-{uid})"
                contact = (
                    f"{fname.lower()}.{lname.lower()}.uid{uid.lower()}@workers.local"
                )
                rate = round(random.uniform(min_rate, max_rate), 2)
                candidates_batch.append((db_name, contact, rate))

            self.cursor.executemany(
                "INSERT INTO Candidates (name, contact, rate_per_day) VALUES (?, ?, ?)",
                candidates_batch,
            )
            self.conn.commit()

            self.cursor.execute(
                f"SELECT candidate_id FROM Candidates ORDER BY candidate_id DESC LIMIT {per_role_count}"
            )
            new_ids = [row[0] for row in self.cursor.fetchall()]
            new_ids.reverse()

            for cid in new_ids:
                skills_batch.append(
                    (cid, role_name, random.choice(["High", "Medium", "Low"]))
                )
                other_skills = [s for s in skills_pool if s != role_name]
                num_extra = random.choice([1, 2])
                chosen = random.sample(other_skills, min(num_extra, len(other_skills)))
                for sk in chosen:
                    skills_batch.append(
                        (cid, sk, random.choice(["High", "Medium", "Low"]))
                    )

            self.cursor.executemany(
                "INSERT INTO Skills (candidate_id, skill_name, proficiency) VALUES (?, ?, ?)",
                skills_batch,
            )
            self.conn.commit()

        demo_clients = [
            ("Global Tech Solutions", "recruit@globaltech.com"),
            ("BuildRight Construction", "hr@buildright.com"),
            ("HomeFix Services", "ops@homefix.com"),
            ("OfficeWorks Inc.", "contact@officeworks.com"),
        ]
        for name, contact in demo_clients:
            self.add_client(name, contact)

        self.cursor.execute("SELECT client_id FROM Clients ORDER BY client_id LIMIT 1")
        row = self.cursor.fetchone()
        first_client_id = row[0] if row else None

        if first_client_id:
            for role_name in roles.keys():
                title = f"Hiring: {role_name}"
                required_skill = role_name
                self.add_job_order(first_client_id, title, required_skill)

    def ensure_default_users(self):
        """Ensure default users exist in the database."""
        try:
            # Check if admin user exists
            self.cursor.execute("SELECT COUNT(*) FROM Users WHERE username = 'admin'")
            if self.cursor.fetchone()[0] == 0:
                self.add_user("admin", "admin123", "admin")

            # Check if client user exists
            self.cursor.execute("SELECT COUNT(*) FROM Users WHERE username = 'client'")
            if self.cursor.fetchone()[0] == 0:
                self.add_user("client", "client123", "client")
        except sqlite3.Error as e:
            # If there's an error (maybe table doesn't exist), try to create users anyway
            try:
                self.add_user("admin", "admin123", "admin")
                self.add_user("client", "client123", "client")
            except:
                pass  # Ignore errors during initialization

    def add_client(self, name: str, contact: str) -> bool:
        try:
            self.cursor.execute(
                "INSERT INTO Clients (name, contact) VALUES (?, ?)", (name, contact)
            )
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            raise RuntimeError(f"Error adding client: {e}") from e

    def add_candidate(self, name: str, contact: str, rate_per_day: float) -> int:
        try:
            self.cursor.execute(
                "INSERT INTO Candidates (name, contact, rate_per_day) VALUES (?, ?, ?)",
                (name, contact, rate_per_day),
            )
            self.conn.commit()
            return int(self.cursor.lastrowid)
        except sqlite3.Error as e:
            raise RuntimeError(f"Error adding candidate: {e}") from e

    def add_skill(self, candidate_id: int, skill_name: str, proficiency: str) -> bool:
        try:
            self.cursor.execute(
                "INSERT INTO Skills (candidate_id, skill_name, proficiency) VALUES (?, ?, ?)",
                (candidate_id, skill_name, proficiency),
            )
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            raise RuntimeError(f"Error adding skill: {e}") from e

    def get_all_clients(self) -> List[Tuple[int, str]]:
        self.cursor.execute("SELECT client_id, name FROM Clients")
        return self.cursor.fetchall()

    def add_job_order(self, client_id: int, title: str, skill: str) -> bool:
        try:
            self.cursor.execute(
                "INSERT INTO JobOrders (client_id, title, required_skill) VALUES (?, ?, ?)",
                (client_id, title, skill),
            )
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            raise RuntimeError(f"Error adding job order: {e}") from e

    def get_open_jobs(self) -> List[Tuple[int, str, str]]:
        self.cursor.execute(
            "SELECT job_id, title, required_skill FROM JobOrders WHERE status = 'Open'"
        )
        return self.cursor.fetchall()

    def get_matching_candidates(self, required_skill: str):
        query = """
            SELECT DISTINCT c.candidate_id, c.name, c.contact, s.proficiency, c.rate_per_day
            FROM Candidates c
            JOIN Skills s ON c.candidate_id = s.candidate_id
            WHERE s.skill_name LIKE ?
            ORDER BY
                CASE s.proficiency
                    WHEN 'High' THEN 1
                    WHEN 'Medium' THEN 2
                    WHEN 'Low' THEN 3
                    ELSE 4
                END,
                c.rate_per_day ASC
            LIMIT 1000
        """
        self.cursor.execute(query, (f"%{required_skill}%",))
        return self.cursor.fetchall()

    def deploy_candidate(
        self,
        job_id: int,
        candidate_id: int,
        start_date: str,
        end_date: Optional[str] = None,
    ) -> bool:
        try:
            self.cursor.execute(
                "INSERT INTO Deployment (job_id, candidate_id, start_date, end_date) VALUES (?, ?, ?, ?)",
                (job_id, candidate_id, start_date, end_date),
            )
            self.cursor.execute(
                "UPDATE JobOrders SET status = 'Deployed' WHERE job_id = ?", (job_id,)
            )
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            raise RuntimeError(f"Error deploying candidate: {e}") from e

    def terminate_deployment(self, deployment_id: int, delete: bool = False) -> bool:
        try:
            if delete:
                self.cursor.execute(
                    "DELETE FROM Deployment WHERE deployment_id = ?", (deployment_id,)
                )
            else:
                self.cursor.execute(
                    "UPDATE Deployment SET end_date = date('now') WHERE deployment_id = ?",
                    (deployment_id,),
                )
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            raise RuntimeError(f"Error terminating deployment: {e}") from e

    def get_deployment_report(self):
        query = """
            SELECT d.deployment_id, d.job_id, d.candidate_id, c.name AS client_name, jo.title AS job_title,
                   cd.name AS candidate_name, cd.rate_per_day, d.start_date, d.end_date
            FROM Deployment d
            JOIN JobOrders jo ON d.job_id = jo.job_id
            JOIN Candidates cd ON d.candidate_id = cd.candidate_id
            JOIN Clients c ON jo.client_id = c.client_id
            WHERE d.end_date IS NULL OR d.end_date = '' OR d.end_date > date('now')
            ORDER BY d.start_date DESC
        """
        self.cursor.execute(query)
        return self.cursor.fetchall()

    def get_all_candidates_with_status(self):
        query = """
            SELECT DISTINCT 
                c.candidate_id, 
                c.name, 
                c.contact, 
                c.rate_per_day,
                CASE 
                    WHEN EXISTS (
                        SELECT 1 FROM Deployment d 
                        WHERE d.candidate_id = c.candidate_id 
                        AND (
                            d.end_date IS NULL 
                            OR d.end_date = ''
                            OR d.end_date > date('now')
                        )
                    ) THEN 'Deployed'
                    ELSE 'Available'
                END as status
            FROM Candidates c
            ORDER BY c.name ASC
        """
        self.cursor.execute(query)
        return self.cursor.fetchall()

    def get_candidate_skills(self, candidate_id: int):
        query = """
            SELECT skill_name, proficiency FROM Skills 
            WHERE candidate_id = ?
            ORDER BY skill_name ASC
        """
        self.cursor.execute(query, (candidate_id,))
        return self.cursor.fetchall()

    def get_candidate_by_id(self, candidate_id: int) -> Optional[Candidate]:
        """Get a single candidate by ID."""
        query = """
            SELECT candidate_id, name, contact, rate_per_day FROM Candidates 
            WHERE candidate_id = ?
        """
        self.cursor.execute(query, (candidate_id,))
        result = self.cursor.fetchone()

        if result:
            return Candidate(*result)
        return None

    def close(self):
        if self.conn:
            self.conn.close()
            self.conn = None
            self.cursor = None

    def authenticate_user(
        self, username: str, password: str
    ) -> Optional[Tuple[int, str]]:
        """Authenticate user and return (user_id, role) if successful, None otherwise."""
        try:
            self.cursor.execute(
                "SELECT user_id, role FROM Users WHERE username = ? AND password = ?",
                (username, password),
            )
            result = self.cursor.fetchone()
            return result if result else None
        except sqlite3.Error as e:
            raise RuntimeError(f"Error authenticating user: {e}") from e

    def add_user(self, username: str, password: str, role: str) -> bool:
        """Add a new user. Role should be 'admin' or 'client'."""
        if role not in ["admin", "client"]:
            raise ValueError("Role must be 'admin' or 'client'")
        try:
            self.cursor.execute(
                "INSERT INTO Users (username, password, role) VALUES (?, ?, ?)",
                (username, password, role),
            )
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            raise RuntimeError(f"Error adding user: {e}") from e

    def get_user_by_id(self, user_id: int) -> Optional[Tuple[str, str]]:
        """Get username and role by user_id."""
        try:
            self.cursor.execute(
                "SELECT username, role FROM Users WHERE user_id = ?", (user_id,)
            )
            return self.cursor.fetchone()
        except sqlite3.Error as e:
            raise RuntimeError(f"Error getting user: {e}") from e

    def username_exists(self, username: str) -> bool:
        """Check if username already exists."""
        try:
            self.cursor.execute(
                "SELECT COUNT(*) FROM Users WHERE username = ?", (username,)
            )
            return self.cursor.fetchone()[0] > 0
        except sqlite3.Error as e:
            return False

    def create_employee_request(self, client_id: int, candidate_ids: list) -> bool:
        """Create a new employee request from a client."""
        try:
            candidate_ids_str = ",".join(map(str, candidate_ids))
            self.cursor.execute(
                "INSERT INTO EmployeeRequests (client_id, candidate_ids) VALUES (?, ?)",
                (client_id, candidate_ids_str),
            )
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            raise RuntimeError(f"Error creating employee request: {e}") from e

    def get_employee_requests(self, client_id: Optional[int] = None) -> List[Tuple]:
        """Get employee requests. If client_id is provided, get requests for that client only."""
        try:
            if client_id:
                self.cursor.execute(
                    "SELECT request_id, client_id, candidate_ids, request_date, status, admin_notes FROM EmployeeRequests WHERE client_id = ? ORDER BY request_date DESC",
                    (client_id,),
                )
            else:
                self.cursor.execute(
                    "SELECT request_id, client_id, candidate_ids, request_date, status, admin_notes FROM EmployeeRequests ORDER BY request_date DESC"
                )
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            raise RuntimeError(f"Error getting employee requests: {e}") from e

    def update_request_status(
        self, request_id: int, status: str, admin_notes: Optional[str] = None
    ) -> bool:
        """Update the status of an employee request (for admins)."""
        try:
            if admin_notes:
                self.cursor.execute(
                    "UPDATE EmployeeRequests SET status = ?, admin_notes = ? WHERE request_id = ?",
                    (status, admin_notes, request_id),
                )
            else:
                self.cursor.execute(
                    "UPDATE EmployeeRequests SET status = ? WHERE request_id = ?",
                    (status, request_id),
                )
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            raise RuntimeError(f"Error updating request status: {e}") from e

    def get_candidates_by_ids(self, candidate_ids: list) -> List[Tuple]:
        """Get candidate details by their IDs."""
        try:
            placeholders = ",".join("?" * len(candidate_ids))
            query = f"SELECT candidate_id, name, contact, rate_per_day FROM Candidates WHERE candidate_id IN ({placeholders})"
            self.cursor.execute(query, candidate_ids)
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            raise RuntimeError(f"Error getting candidates by IDs: {e}") from e
