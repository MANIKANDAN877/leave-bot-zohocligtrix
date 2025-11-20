from typing import List, Dict, Optional
from datetime import date
from models import LeaveRequest, LeaveBalance, LeaveStatus, WorkStatus

# === In-memory "database" ===
_leave_requests: List[LeaveRequest] = []
_leave_balances: Dict[str, LeaveBalance] = {}
_next_leave_id: int = 1


def get_next_leave_id() -> int:
    global _next_leave_id
    current = _next_leave_id
    _next_leave_id += 1
    return current


def get_or_create_leave_balance(user_id: str) -> LeaveBalance:
    if user_id not in _leave_balances:
        _leave_balances[user_id] = LeaveBalance(user_id=user_id)
    return _leave_balances[user_id]


def save_leave_request(req: LeaveRequest) -> None:
    _leave_requests.append(req)


def list_user_leaves(user_id: str) -> List[LeaveRequest]:
    return [lr for lr in _leave_requests if lr.user_id == user_id]


def list_pending_for_manager(manager_id: str) -> List[LeaveRequest]:
    return [lr for lr in _leave_requests
            if lr.manager_id == manager_id and lr.status == LeaveStatus.PENDING]


def find_leave_by_id(leave_id: int) -> Optional[LeaveRequest]:
    for lr in _leave_requests:
        if lr.id == leave_id:
            return lr
    return None


def update_leave_status(leave_id: int, status: LeaveStatus, rejection_reason: Optional[str] = None) -> Optional[LeaveRequest]:
    lr = find_leave_by_id(leave_id)
    if lr is None:
        return None
    lr.status = status
    lr.rejection_reason = rejection_reason
    return lr


def deduct_balance_for_approved_leave(lr: LeaveRequest) -> None:
    """Very simple deduction: only handles Casual/Sick/Earned/Comp-off."""
    balance = get_or_create_leave_balance(lr.user_id)
    days = lr.total_days

    if lr.leave_type.lower() == "casual":
        balance.casual = max(balance.casual - days, 0)
    elif lr.leave_type.lower() == "sick":
        balance.sick = max(balance.sick - days, 0)
    elif lr.leave_type.lower() == "earned":
        balance.earned = max(balance.earned - days, 0)
    elif lr.leave_type.lower() == "comp-off":
        balance.comp_off = max(balance.comp_off - days, 0)
