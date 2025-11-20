from typing import Optional

from models import LeaveStatus
from storage import (
    list_pending_for_manager,
    update_leave_status,
    deduct_balance_for_approved_leave,
)


def show_pending_requests(manager_id: str) -> None:
    pending = list_pending_for_manager(manager_id)
    if not pending:
        print("\nNo pending leave requests for you.")
        return

    print("\n📥 Pending Leave Requests:")
    for lr in pending:
        print("-" * 40)
        print(f"ID: {lr.id}")
        print(f"Employee: {lr.user_id}")
        print(f"Type: {lr.leave_type}")
        print(f"Dates: {lr.start_date} to {lr.end_date} ({lr.total_days} days)")
        print(f"Reason: {lr.reason}")
        print("Work Status:")
        print(f"  Critical work: {'Yes' if lr.work_status.has_critical_work else 'No'}")
        if lr.work_status.critical_description:
            print(f"  Critical details: {lr.work_status.critical_description}")
        print(f"  Backup: {'Yes' if lr.work_status.has_backup else 'No'}")
        if lr.work_status.backup_person:
            print(f"  Backup person: {lr.work_status.backup_person}")
        print(f"  Impact: {lr.work_status.impact_level}")
        print("-" * 40)


def approve_or_reject(manager_id: str) -> None:
    """Interactive manager approval flow."""
    show_pending_requests(manager_id)
    choice = input("\nEnter Leave ID to act on (or press Enter to exit): ").strip()
    if not choice:
        return

    if not choice.isdigit():
        print("❌ Invalid ID.")
        return

    leave_id = int(choice)
    print("Choose action:")
    print("1. Approve")
    print("2. Reject")
    action = input("Enter 1 or 2: ").strip()

    if action == "1":
        lr = update_leave_status(leave_id, LeaveStatus.APPROVED)
        if lr is None:
            print("❌ Leave request not found.")
            return
        # Optional: deduct balance
        deduct_balance_for_approved_leave(lr)
        print(f"✅ Leave ID {leave_id} approved.")
        print(f"Notification to employee {lr.user_id}: Your leave has been approved.")
    elif action == "2":
        reason = input("Enter rejection reason: ").strip()
        lr = update_leave_status(leave_id, LeaveStatus.REJECTED, rejection_reason=reason)
        if lr is None:
            print("❌ Leave request not found.")
            return
        print(f"❌ Leave ID {leave_id} rejected.")
        print(f"Notification to employee {lr.user_id}: Your leave has been rejected. Reason: {reason}")
    else:
        print("❌ Invalid action.")
