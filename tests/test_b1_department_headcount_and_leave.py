"""B1 - Department headcount is too high. Report: docs/bug-reports.md."""
import pytest

from builders import leave
from helpers import assert_report, employee, reference_data

pytestmark = pytest.mark.B1

COLUMNS = ["department_name", "headcount", "approved_leave_days"]


def test_someone_with_several_approved_requests_is_one_person(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Okafor", "2019-04-01"),
        employee(2, "Ben", "Silva", "2022-08-15"),
    ])
    db.insert("leave_requests", [
        leave(11, 1, 5), leave(12, 1, 2), leave(13, 1, 6),
        leave(14, 2, 5),
    ])

    assert_report(
        db.run("department_headcount_and_leave"),
        columns=COLUMNS,
        rows=[("Engineering", 2, 18), ("Facilities", 0, 0), ("Finance", 0, 0)],
        ordered=True,
    )


def test_people_with_no_leave_and_people_who_have_left_are_still_counted(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Okafor", "2019-04-01"),
        employee(2, "Ben", "Silva", "2022-08-15"),
        employee(3, "Cara", "Nguyen", "2023-02-20", termination_date="2025-06-30"),
    ])
    db.insert("leave_requests", [leave(21, 1, 5), leave(22, 1, 3)])

    assert_report(
        db.run("department_headcount_and_leave"),
        columns=COLUMNS,
        rows=[("Engineering", 3, 8), ("Facilities", 0, 0), ("Finance", 0, 0)],
        ordered=True,
    )


def test_a_department_with_nobody_in_it_shows_zero_and_zero(db):
    reference_data(db)
    db.insert("employees", [employee(1, "Ada", "Okafor", "2019-04-01", department_id=20)])
    db.insert("leave_requests", [leave(31, 1, 4), leave(32, 1, 1)])

    assert_report(
        db.run("department_headcount_and_leave"),
        columns=COLUMNS,
        rows=[("Engineering", 0, 0), ("Facilities", 0, 0), ("Finance", 1, 5)],
        ordered=True,
    )


def test_pending_and_rejected_requests_add_no_days_and_no_people(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Okafor", "2019-04-01"),
        employee(2, "Ben", "Silva", "2022-08-15"),
    ])
    db.insert("leave_requests", [
        leave(41, 1, 5), leave(42, 1, 2),
        leave(43, 1, 4, status="PENDING"), leave(44, 1, 3, status="REJECTED"),
        leave(45, 2, 5, status="PENDING"), leave(46, 2, 1, status="REJECTED"),
    ])

    assert_report(
        db.run("department_headcount_and_leave"),
        columns=COLUMNS,
        rows=[("Engineering", 2, 7), ("Facilities", 0, 0), ("Finance", 0, 0)],
        ordered=True,
    )


def test_each_department_counts_its_own_people(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Okafor", "2019-04-01"),
        employee(2, "Ben", "Silva", "2022-08-15"),
        employee(3, "Cara", "Nguyen", "2023-02-20", department_id=20),
        employee(4, "Dev", "Patel", "2024-01-22", department_id=20),
        employee(5, "Eli", "Brooks", "2024-06-03", department_id=20),
    ])
    db.insert("leave_requests", [
        leave(51, 1, 1), leave(52, 1, 1),
        leave(53, 3, 2), leave(54, 3, 2), leave(55, 3, 2),
    ])

    assert_report(
        db.run("department_headcount_and_leave"),
        columns=COLUMNS,
        rows=[("Engineering", 2, 2), ("Facilities", 0, 0), ("Finance", 3, 6)],
        ordered=True,
    )


def test_someone_with_no_department_is_in_the_figures_of_no_department(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Okafor", "2019-04-01"),
        employee(2, "Ben", "Silva", "2022-08-15", department_id=None),
    ])
    db.insert("leave_requests", [
        leave(61, 1, 5), leave(62, 1, 5),
        leave(63, 2, 3), leave(64, 2, 3),
    ])

    assert_report(
        db.run("department_headcount_and_leave"),
        columns=COLUMNS,
        rows=[("Engineering", 1, 10), ("Facilities", 0, 0), ("Finance", 0, 0)],
        ordered=True,
    )
