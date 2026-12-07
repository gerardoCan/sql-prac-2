"""Row builders for this scenario's tests: pay runs, pay slip lines, leave requests."""
from helpers import day, money


def pay_run(pay_run_id, pay_date):
    """One pay_runs row. The period bounds are not what these reports look at."""
    return {
        "pay_run_id": pay_run_id,
        "pay_date": day(pay_date),
        "period_start": day(pay_date),
        "period_end": day(pay_date),
    }


def pay_item(pay_item_id, pay_run_id, employee_id, item_type, amount):
    """One pay_items row: pay_item(101, 6, 1, "BASE", "4000.00")."""
    return {
        "pay_item_id": pay_item_id,
        "pay_run_id": pay_run_id,
        "employee_id": employee_id,
        "item_type": item_type,
        "amount": money(amount),
    }


def leave(leave_request_id, employee_id, days, status="APPROVED", start_date="2026-02-02",
          leave_type="VACATION"):
    """One leave_requests row: leave(11, 1, 5) is five approved days for employee 1."""
    return {
        "leave_request_id": leave_request_id,
        "employee_id": employee_id,
        "leave_type": leave_type,
        "start_date": day(start_date),
        "end_date": day(start_date),
        "days": days,
        "status": status,
    }


def salary(salary_history_id, employee_id, effective_date, annual_salary):
    """One salary_history row: salary(1, 2, "2022-08-15", "70000.00")."""
    return {
        "salary_history_id": salary_history_id,
        "employee_id": employee_id,
        "effective_date": day(effective_date),
        "annual_salary": money(annual_salary),
    }
