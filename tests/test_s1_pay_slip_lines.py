"""S1 - Pay slip lines. Contract: docs/user-stories.md."""
import pytest

from builders import pay_item, pay_run
from helpers import assert_report, employee, money, reference_data

pytestmark = pytest.mark.S1

COLUMNS = ["pay_item_id", "employee_id", "employee_name", "department_name", "city",
           "item_type", "amount"]


def test_each_line_shows_the_department_and_city_of_the_person_paid(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Okafor", "2019-04-01"),
        employee(2, "Ben", "Silva", "2022-08-15", department_id=20),
    ])
    db.insert("pay_runs", [pay_run(6, "2026-03-31")])
    db.insert("pay_items", [
        pay_item(101, 6, 1, "BASE", "4000.00"),
        pay_item(102, 6, 2, "BASE", "3000.00"),
    ])

    assert_report(
        db.run("pay_slip_lines"),
        columns=COLUMNS,
        rows=[
            (101, 1, "Ada Okafor", "Engineering", "Austin", "BASE", money("4000.00")),
            (102, 2, "Ben Silva", "Finance", "Toronto", "BASE", money("3000.00")),
        ],
        ordered=True,
    )


def test_only_the_pay_run_of_31_march_2026(db):
    reference_data(db)
    db.insert("employees", [employee(1, "Ada", "Okafor", "2019-04-01")])
    db.insert("pay_runs", [
        pay_run(6, "2026-03-13"),
        pay_run(9, "2026-03-31"),
        pay_run(7, "2026-04-15"),
    ])
    db.insert("pay_items", [
        pay_item(201, 6, 1, "BASE", "4000.00"),
        pay_item(202, 9, 1, "BASE", "4100.00"),
        pay_item(203, 7, 1, "BASE", "4200.00"),
    ])

    assert_report(
        db.run("pay_slip_lines"),
        columns=COLUMNS,
        rows=[(202, 1, "Ada Okafor", "Engineering", "Austin", "BASE", money("4100.00"))],
        ordered=True,
    )


def test_deductions_are_left_out_and_every_other_kind_of_line_is_kept(db):
    reference_data(db)
    db.insert("employees", [employee(1, "Ada", "Okafor", "2019-04-01")])
    db.insert("pay_runs", [pay_run(6, "2026-03-31")])
    db.insert("pay_items", [
        pay_item(301, 6, 1, "BASE", "4000.00"),
        pay_item(302, 6, 1, "OVERTIME", "250.50"),
        pay_item(303, 6, 1, "DEDUCTION", "125.00"),
        pay_item(304, 6, 1, "BONUS", "1000.00"),
    ])

    assert_report(
        db.run("pay_slip_lines"),
        columns=COLUMNS,
        rows=[
            (301, 1, "Ada Okafor", "Engineering", "Austin", "BASE", money("4000.00")),
            (302, 1, "Ada Okafor", "Engineering", "Austin", "OVERTIME", money("250.50")),
            (304, 1, "Ada Okafor", "Engineering", "Austin", "BONUS", money("1000.00")),
        ],
        ordered=True,
    )


def test_someone_with_no_department_is_listed_with_no_department_and_no_city(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Okafor", "2019-04-01"),
        employee(2, "Ben", "Silva", "2022-08-15", department_id=None),
    ])
    db.insert("pay_runs", [pay_run(6, "2026-03-31")])
    db.insert("pay_items", [
        pay_item(401, 6, 1, "BASE", "4000.00"),
        pay_item(402, 6, 2, "BASE", "3000.00"),
    ])

    assert_report(
        db.run("pay_slip_lines"),
        columns=COLUMNS,
        rows=[
            (401, 1, "Ada Okafor", "Engineering", "Austin", "BASE", money("4000.00")),
            (402, 2, "Ben Silva", None, None, "BASE", money("3000.00")),
        ],
        ordered=True,
    )


def test_ordered_by_employee_then_by_pay_item(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Cara", "Nguyen", "2019-04-01"),
        employee(2, "Ben", "Silva", "2022-08-15"),
        employee(3, "Ada", "Okafor", "2023-02-20", department_id=20),
    ])
    db.insert("pay_runs", [pay_run(6, "2026-03-31")])
    db.insert("pay_items", [
        pay_item(501, 6, 3, "BASE", "3000.00"),
        pay_item(502, 6, 2, "OVERTIME", "90.00"),
        pay_item(503, 6, 1, "BASE", "4000.00"),
        pay_item(504, 6, 2, "BASE", "3500.00"),
    ])

    assert_report(
        db.run("pay_slip_lines"),
        columns=COLUMNS,
        rows=[
            (503, 1, "Cara Nguyen", "Engineering", "Austin", "BASE", money("4000.00")),
            (502, 2, "Ben Silva", "Engineering", "Austin", "OVERTIME", money("90.00")),
            (504, 2, "Ben Silva", "Engineering", "Austin", "BASE", money("3500.00")),
            (501, 3, "Ada Okafor", "Finance", "Toronto", "BASE", money("3000.00")),
        ],
        ordered=True,
    )
