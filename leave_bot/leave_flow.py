from datetime import datetime, timedelta, date
from typing import Tuple, List

from models import WorkStatus, LeaveRequest, LeaveStatus
from storage import (
    get_next_leave_id,
    save_leave_request,
)
from storage import get_or_create_leave_balance

# Static holiday list (example)
HOLIDAYS: List[date] = [
    date(2025, 1, 26),  # Republic Day
    date(2025, 8, 15),  # Independence Day
    date(2025, 10, 2),  # Gandhi Jayanti
]


def parse_date(input_str: str) -> date:
    """Parse date in YYYY-MM-DD format."""
    return datetime.strptime(input_str.strip(), "%Y-%m-%d").date()


def validate_dates(start: date, end: date) -> Tuple[bool, str]:
    if start > end:
        return False, "Start date cannot be after end date."
    if (end - start).days < 0:
        return False, "Total days must be greater than 0."
    # Optional: avoid past dates
    today = date.today()
    if start < today:
        return False, "Start date cannot be in the past (for this demo)."
    return True, ""


def calc_total_days(start: date, end: date) -> int:
    """Inclusive day count."""
    return (end - start).days + 1


def check_weekends_and_holidays(start: date, end: date) -> List[str]:
    warnings = []
    current = start
    while current <= end:
        if current.weekday() >= 5:  # 5 = Saturday, 6 = Sunday
            warnings.append(f"{current} is a weekend.")
        if current in HOLIDAYS:
            warnings.append(f"{current} is a holiday.")
        current += timedelta(days=1)
    return warnings


def run_leave_flow(user_id: str, manager_id: str) -> LeaveRequest:
    """
    Full guided conversation for /leave.
    Uses input() for demo. Returns the created LeaveRequest.
    """

    print("👋 Let's apply for leave.")
    print("Available leave types: Casual / Sick / Earned / Comp-off")

    # 1. Leave type
    leave_type = input("Enter leave type: ").strip()
    valid_types = {"casual", "sick", "earned", "comp-off"}
    if leave_type.lower() not in valid_types:
        raise ValueError("Invalid leave type entered.")

    # 2. Start date
    start_str = input("Enter start date (YYYY-MM-DD): ")
    start_date = parse_date(start_str)

    # 3. End date
    end_str = input("Enter end date (YYYY-MM-DD): ")
    end_date = parse_date(end_str)

    # 4. Reason
    reason = input("Enter reason for leave: ").strip()
    if not reason:
        raise ValueError("Reason cannot be empty.")

    # 5. Work status scrutiny
    print("\n🔎 Work Status Check:")
    has_critical = input("Do you have any critical or time-sensitive work on these dates? (Yes/No): ").strip().lower()
    has_critical_bool = has_critical == "yes"
    critical_desc = None
    if has_critical_bool:
        critical_desc = input("Describe the critical task (deployment, client call, release, etc.): ").strip()

    has_backup = input("Is someone covering your responsibilities while you're on leave? (Yes/No): ").strip().lower()
    has_backup_bool = has_backup == "yes"
    backup_person = None
    if has_backup_bool:
        backup_person = input("Enter name/ID of backup person: ").strip()

    print("Impact on work:")
    print("1. No impact")
    print("2. Might delay")
    print("3. High impact")
    impact_choice = input("Choose impact level (1/2/3): ").strip()
    impact_map = {
        "1": "No impact",
        "2": "Might delay",
        "3": "High impact",
    }
    impact_level = impact_map.get(impact_choice, "No impact")

    work_status = WorkStatus(
        has_critical_work=has_critical_bool,
        critical_description=critical_desc,
        has_backup=has_backup_bool,
        backup_person=backup_person,
        impact_level=impact_level,
    )

    # 6. Validations
    ok, msg = validate_dates(start_date, end_date)
    if not ok:
        raise ValueError(f"Date validation error: {msg}")

    total_days = calc_total_days(start_date, end_date)

    warnings = check_weekends_and_holidays(start_date, end_date)
    if warnings:
        print("\n⚠️ Info about weekends/holidays in your range:")
        for w in warnings:
            print(" -", w)

    # Optional: show current balance
    balance = get_or_create_leave_balance(user_id)
    print("\n📊 Your current leave balance:")
    print(f"  Casual: {balance.casual}")
    print(f"  Sick: {balance.sick}")
    print(f"  Earned: {balance.earned}")
    print(f"  Comp-off: {balance.comp_off}")

    # 7. Summary
    print("\n📌 Leave Summary:")
    print(f"Employee ID: {user_id}")
    print(f"Leave Type: {leave_type}")
    print(f"From: {start_date} To: {end_date} (Total days: {total_days})")
    print(f"Reason: {reason}")
    print("Work Status:")
    print(f"  Critical work: {'Yes' if has_critical_bool else 'No'}")
    if critical_desc:
        print(f"  Critical details: {critical_desc}")
    print(f"  Backup: {'Yes' if has_backup_bool else 'No'}")
    if backup_person:
        print(f"  Backup person: {backup_person}")
    print(f"  Impact: {impact_level}")

    confirm = input("\nConfirm leave request? (Yes/No): ").strip().lower()
    if confirm != "yes":
        raise KeyboardInterrupt("Leave request cancelled by user.")

    # 8. Create and save LeaveRequest
    leave_id = get_next_leave_id()
    leave_req = LeaveRequest(
        id=leave_id,
        user_id=user_id,
        manager_id=manager_id,
        leave_type=leave_type,
        start_date=start_date,
        end_date=end_date,
        total_days=total_days,
        reason=reason,
        work_status=work_status,
        status=LeaveStatus.PENDING,
    )

    save_leave_request(leave_req)

    print("\n✅ Your leave request has been submitted and is pending approval.")
    return leave_req
