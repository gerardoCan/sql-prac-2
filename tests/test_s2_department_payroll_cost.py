"""S2 - Department payroll cost. Contract: docs/user-stories.md."""
import pytest

from builders import pay_item, pay_run
from helpers import assert_report, day, employee, money, reference_data

pytestmark = pytest.mark.S2

COLUMNS = ["pay_date", "department_name", "employees_paid", "gross_total"]


def test_one_row_per_department_with_its_people_and_its_total(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Okafor", "2019-04-01"),
        employee(2, "Ben", "Silva", "2022-08-15"),
        employee(3, "Cara", "Nguyen", "2023-02-20", department_id=20),
    ])
    db.insert("pay_runs", [pay_run(6, "2026-03-31")])
    db.insert("pay_items", [
        pay_item(101, 6, 1, "BASE", "4000.00"),
        pay_item(102, 6, 2, "BASE", "3500.00"),
        pay_item(103, 6, 3, "BASE", "3000.00"),
    ])

    assert_report(
        db.run("department_payroll_cost"),
        columns=COLUMNS,
        rows=[
            (day("2026-03-31"), "Engineering", 2, money("7500.00")),
            (day("2026-03-31"), "Finance", 1, money("3000.00")),
        ],
        ordered=True,
    )


def test_each_pay_run_gets_its_own_rows_earliest_first(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Okafor", "2019-04-01"),
        employee(3, "Cara", "Nguyen", "2023-02-20", department_id=20),
    ])
    db.insert("pay_runs", [pay_run(5, "2026-03-31"), pay_run(6, "2026-03-13")])
    db.insert("pay_items", [
        pay_item(201, 5, 1, "BASE", "4100.00"),
        pay_item(202, 6, 1, "BASE", "4000.00"),
        pay_item(203, 6, 3, "BASE", "3000.00"),
    ])

    assert_report(
        db.run("department_payroll_cost"),
        columns=COLUMNS,
        rows=[
            (day("2026-03-13"), "Engineering", 1, money("4000.00")),
            (day("2026-03-13"), "Finance", 1, money("3000.00")),
            (day("2026-03-31"), "Engineering", 1, money("4100.00")),
        ],
        ordered=True,
    )


def test_someone_with_several_lines_is_one_person_and_every_gross_line_adds_up(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Okafor", "2019-04-01"),
        employee(2, "Ben", "Silva", "2022-08-15"),
    ])
    db.insert("pay_runs", [pay_run(6, "2026-03-31")])
    db.insert("pay_items", [
        pay_item(301, 6, 1, "BASE", "4000.00"),
        pay_item(302, 6, 1, "OVERTIME", "250.50"),
        pay_item(303, 6, 1, "BONUS", "1000.00"),
        pay_item(304, 6, 2, "BASE", "3500.00"),
    ])

    assert_report(
        db.run("department_payroll_cost"),
        columns=COLUMNS,
        rows=[(day("2026-03-31"), "Engineering", 2, money("8750.50"))],
        ordered=True,
    )


def test_deductions_are_not_gross_and_do_not_make_someone_paid(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Okafor", "2019-04-01"),
        employee(2, "Ben", "Silva", "2022-08-15"),
        employee(3, "Cara", "Nguyen", "2023-02-20", department_id=20),
    ])
    db.insert("pay_runs", [pay_run(6, "2026-03-31")])
    db.insert("pay_items", [
        pay_item(401, 6, 1, "BASE", "4000.00"),
        pay_item(402, 6, 1, "DEDUCTION", "300.00"),
        pay_item(403, 6, 2, "DEDUCTION", "50.00"),
        pay_item(404, 6, 3, "DEDUCTION", "75.00"),
    ])

    assert_report(
        db.run("department_payroll_cost"),
        columns=COLUMNS,
        rows=[(day("2026-03-31"), "Engineering", 1, money("4000.00"))],
        ordered=True,
    )


def test_someone_with_no_department_adds_to_the_cost_of_no_department(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Okafor", "2019-04-01"),
        employee(2, "Ben", "Silva", "2022-08-15", department_id=None),
    ])
    db.insert("pay_runs", [pay_run(6, "2026-03-31")])
    db.insert("pay_items", [
        pay_item(501, 6, 1, "BASE", "4000.00"),
        pay_item(502, 6, 2, "BASE", "9000.00"),
    ])

    assert_report(
        db.run("department_payroll_cost"),
        columns=COLUMNS,
        rows=[(day("2026-03-31"), "Engineering", 1, money("4000.00"))],
        ordered=True,
    )
