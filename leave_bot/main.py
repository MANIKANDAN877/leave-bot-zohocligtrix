from storage import get_or_create_leave_balance, list_user_leaves
from leave_flow import run_leave_flow
from manager_flow import approve_or_reject

# For this demo:
EMPLOYEE_ID = "emp001"
MANAGER_ID = "mgr001"


def cmd_leave():
    try:
        run_leave_flow(EMPLOYEE_ID, MANAGER_ID)
    except KeyboardInterrupt as e:
        print(f"\n⚠️ {e}")
    except Exception as e:
        print(f"\n❌ Error while creating leave: {e}")


def cmd_leavebalance():
    balance = get_or_create_leave_balance(EMPLOYEE_ID)
    print("\n📊 Your Leave Balance:")
    print(f"  Casual   : {balance.casual}")
    print(f"  Sick     : {balance.sick}")
    print(f"  Earned   : {balance.earned}")
    print(f"  Comp-off : {balance.comp_off}")


def cmd_myleaves():
    leaves = list_user_leaves(EMPLOYEE_ID)
    if not leaves:
        print("\nYou have no leave requests yet.")
        return

    print("\n🗂 Your Leave Requests:")
    for lr in leaves:
        print("-" * 40)
        print(f"ID: {lr.id}")
        print(f"Type: {lr.leave_type}")
        print(f"Dates: {lr.start_date} to {lr.end_date} ({lr.total_days} days)")
        print(f"Status: {lr.status.value}")
        if lr.status.value == "Rejected" and lr.rejection_reason:
            print(f"Rejection Reason: {lr.rejection_reason}")
        print("-" * 40)


def cmd_manager():
    """Simulate manager side to approve/reject."""
    approve_or_reject(MANAGER_ID)


def main():
    print("=== Leave Management Chatbot (Console Demo) ===")
    print("Commands:")
    print("  /leave         - Apply for leave")
    print("  /leavebalance  - Show your leave balance")
    print("  /myleaves      - Show your leave requests")
    print("  /manager       - Manager: approve/reject leaves")
    print("  /exit          - Quit")

    while True:
        cmd = input("\nEnter command: ").strip()
        if cmd == "/leave":
            cmd_leave()
        elif cmd == "/leavebalance":
            cmd_leavebalance()
        elif cmd == "/myleaves":
            cmd_myleaves()
        elif cmd == "/manager":
            cmd_manager()
        elif cmd == "/exit":
            print("Bye 👋")
            break
        else:
            print("Unknown command. Try again.")


if __name__ == "__main__":
    main()
