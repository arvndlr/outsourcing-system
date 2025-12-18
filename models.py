from dataclasses import dataclass
from typing import Optional


@dataclass
class User:
    user_id: int
    username: str
    password: str
    role: str  # 'admin' or 'client'


@dataclass
class Client:
    client_id: int
    name: str
    contact: str


@dataclass
class Candidate:
    candidate_id: int
    name: str
    contact: str
    rate_per_day: float


@dataclass
class JobOrder:
    job_id: int
    client_id: int
    title: str
    required_skill: str
    status: str = "Open"


@dataclass
class Skill:
    skill_id: int
    candidate_id: int
    skill_name: str
    proficiency: str


@dataclass
class Deployment:
    deployment_id: int
    job_id: int
    candidate_id: int
    start_date: str
    end_date: Optional[str] = None


@dataclass
class EmployeeRequest:
    request_id: int
    client_id: int
    candidate_ids: str  # Comma-separated list of candidate IDs
    request_date: str
    status: str = "Pending"  # 'Pending', 'Approved', 'Declined'
    admin_notes: Optional[str] = None
