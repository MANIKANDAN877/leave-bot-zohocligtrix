from dataclasses import dataclass, field
from datetime import date, datetime
from enum import Enum
from typing import Optional


class LeaveStatus(str, Enum):
    PENDING = "Pending"
    APPROVED = "Approved"
    REJECTED = "Rejected"


@dataclass
class WorkStatus:
    has_critical_work: bool
    critical_description: Optional[str]
    has_backup: bool
    backup_person: Optional[str]
    impact_level: str  # "No impact" / "Might delay" / "High impact"


@dataclass
class LeaveRequest:
    id: int
    user_id: str
    manager_id: str
    leave_type: str
    start_date: date
    end_date: date
    total_days: int
    reason: str
    work_status: WorkStatus
    status: LeaveStatus = LeaveStatus.PENDING
    rejection_reason: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class LeaveBalance:
    user_id: str
    casual: int = 10
    sick: int = 8
    earned: int = 12
    comp_off: int = 0
