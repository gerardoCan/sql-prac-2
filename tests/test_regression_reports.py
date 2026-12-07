"""Reports that already work. They must keep working."""
import pytest

from builders import leave, salary
from helpers import assert_report, day, employee, money, reference_data

pytestmark = pytest.mark.Regression

LEAVE_COLUMNS = ["leave_request_id", "employee_name", "leave_type", "start_date", "days", "status"]
SALARY_COLUMNS = ["employee_id", "employee_name", "effective_date", "annual_salary"]


def _two_people(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Okafor", "2019-04-01"),
        employee(2, "Ben", "Silva", "2022-08-15"),
    ])


def test_department_locations_names_the_office_of_each_department(db):
    reference_data(db)

    assert_report(
        db.run("department_locations"),
        columns=["department_name", "city", "country"],
        rows=[
            ("Engineering", "Austin", "US"),
            ("Facilities", "Austin", "US"),
            ("Finance", "Toronto", "CA"),
        ],
        ordered=True,
    )


def test_department_locations_with_no_departments_is_empty(db):
    db.insert("locations", [{"location_id": 1, "city": "Austin", "country": "US"}])

    assert_report(
        db.run("department_locations"),
        columns=["department_name", "city", "country"],
        rows=[],
        ordered=True,
    )


def test_leave_request_log_is_oldest_first_with_the_name_of_the_requester(db):
    _two_people(db)
    db.insert("leave_requests", [
        leave(31, 1, 3, start_date="2026-03-02"),
        leave(32, 2, 1, status="PENDING", start_date="2026-01-12", leave_type="SICK"),
    ])

    assert_report(
        db.run("leave_request_log"),
        columns=LEAVE_COLUMNS,
        rows=[
            (32, "Ben Silva", "SICK", day("2026-01-12"), 1, "PENDING"),
            (31, "Ada Okafor", "VACATION", day("2026-03-02"), 3, "APPROVED"),
        ],
        ordered=True,
    )


def test_leave_request_log_breaks_a_same_day_tie_by_request_number(db):
    _two_people(db)
    db.insert("leave_requests", [leave(42, 1, 5), leave(41, 2, 2, status="REJECTED")])

    assert_report(
        db.run("leave_request_log"),
        columns=LEAVE_COLUMNS,
        rows=[
            (41, "Ben Silva", "VACATION", day("2026-02-02"), 2, "REJECTED"),
            (42, "Ada Okafor", "VACATION", day("2026-02-02"), 5, "APPROVED"),
        ],
        ordered=True,
    )


def test_salary_change_log_lists_every_change_per_person_in_date_order(db):
    _two_people(db)
    db.insert("salary_history", [
        salary(1, 2, "2022-08-15", "70000.00"),
        salary(2, 1, "2024-01-01", "98000.00"),
        salary(3, 1, "2019-04-01", "90000.00"),
    ])

    assert_report(
        db.run("salary_change_log"),
        columns=SALARY_COLUMNS,
        rows=[
            (1, "Ada Okafor", day("2019-04-01"), money("90000.00")),
            (1, "Ada Okafor", day("2024-01-01"), money("98000.00")),
            (2, "Ben Silva", day("2022-08-15"), money("70000.00")),
        ],
        ordered=True,
    )


def test_salary_change_log_leaves_out_people_with_no_salary_on_file(db):
    _two_people(db)
    db.insert("salary_history", [salary(1, 2, "2022-08-15", "70000.00")])

    assert_report(
        db.run("salary_change_log"),
        columns=SALARY_COLUMNS,
        rows=[(2, "Ben Silva", day("2022-08-15"), money("70000.00"))],
        ordered=True,
    )
