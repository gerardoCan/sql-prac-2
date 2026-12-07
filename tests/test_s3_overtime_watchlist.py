"""S3 - Overtime watchlist. Contract: docs/user-stories.md."""
import pytest

from builders import pay_item, pay_run
from helpers import assert_report, employee, money, reference_data

pytestmark = pytest.mark.S3

COLUMNS = ["employee_id", "employee_name", "overtime_runs", "overtime_total"]


def _people_and_runs(db):
    """Four people; three pay runs inside Q1 2026, one of them on its first day; two before
    it, one of those in the first quarter of 2025; and one after."""
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Okafor", "2019-04-01"),
        employee(2, "Ben", "Silva", "2022-08-15"),
        employee(3, "Cara", "Nguyen", "2023-02-20", department_id=20),
        employee(4, "Abe", "Patel", "2024-01-22", department_id=None),
    ])
    db.insert("pay_runs", [
        pay_run(9, "2025-03-13"),
        pay_run(8, "2025-12-31"),
        pay_run(1, "2026-01-01"),
        pay_run(5, "2026-03-13"),
        pay_run(6, "2026-03-31"),
        pay_run(7, "2026-04-15"),
    ])


def test_more_than_500_across_two_pay_runs_is_listed(db):
    _people_and_runs(db)
    db.insert("pay_items", [
        pay_item(101, 1, 1, "OVERTIME", "300.00"),
        pay_item(102, 5, 1, "OVERTIME", "250.50"),
        pay_item(103, 1, 2, "OVERTIME", "100.00"),
        pay_item(104, 5, 2, "OVERTIME", "100.00"),
    ])

    assert_report(
        db.run("overtime_watchlist"),
        columns=COLUMNS,
        rows=[(1, "Ada Okafor", 2, money("550.50"))],
        ordered=True,
    )


def test_all_of_it_in_a_single_pay_run_is_not_listed(db):
    _people_and_runs(db)
    db.insert("pay_items", [
        pay_item(201, 5, 1, "OVERTIME", "900.00"),
        pay_item(202, 1, 2, "OVERTIME", "300.00"),
        pay_item(203, 6, 2, "OVERTIME", "300.00"),
    ])

    assert_report(
        db.run("overtime_watchlist"),
        columns=COLUMNS,
        rows=[(2, "Ben Silva", 2, money("600.00"))],
        ordered=True,
    )


def test_exactly_500_is_not_more_than_500(db):
    _people_and_runs(db)
    db.insert("pay_items", [
        pay_item(301, 1, 1, "OVERTIME", "250.00"),
        pay_item(302, 5, 1, "OVERTIME", "250.00"),
        pay_item(303, 1, 2, "OVERTIME", "250.00"),
        pay_item(304, 5, 2, "OVERTIME", "250.01"),
    ])

    assert_report(
        db.run("overtime_watchlist"),
        columns=COLUMNS,
        rows=[(2, "Ben Silva", 2, money("500.01"))],
        ordered=True,
    )


def test_only_overtime_lines_count(db):
    _people_and_runs(db)
    db.insert("pay_items", [
        pay_item(401, 1, 1, "OVERTIME", "200.00"),
        pay_item(402, 5, 1, "OVERTIME", "200.00"),
        pay_item(403, 5, 1, "BONUS", "5000.00"),
        pay_item(404, 6, 1, "BASE", "4000.00"),
        pay_item(405, 1, 2, "OVERTIME", "400.00"),
        pay_item(406, 5, 2, "OVERTIME", "400.00"),
        pay_item(407, 6, 2, "BASE", "3500.00"),
        pay_item(408, 6, 2, "DEDUCTION", "90.00"),
    ])

    assert_report(
        db.run("overtime_watchlist"),
        columns=COLUMNS,
        rows=[(2, "Ben Silva", 2, money("800.00"))],
        ordered=True,
    )


def test_pay_runs_outside_the_first_quarter_of_2026_do_not_count(db):
    _people_and_runs(db)
    db.insert("pay_items", [
        pay_item(501, 5, 1, "OVERTIME", "300.00"),
        pay_item(502, 7, 1, "OVERTIME", "300.00"),
        pay_item(503, 8, 3, "OVERTIME", "300.00"),
        pay_item(504, 1, 3, "OVERTIME", "300.00"),
        pay_item(505, 1, 2, "OVERTIME", "300.00"),
        pay_item(506, 6, 2, "OVERTIME", "300.00"),
        pay_item(507, 7, 2, "OVERTIME", "400.00"),
        pay_item(508, 9, 4, "OVERTIME", "300.00"),
        pay_item(509, 5, 4, "OVERTIME", "300.00"),
    ])

    assert_report(
        db.run("overtime_watchlist"),
        columns=COLUMNS,
        rows=[(2, "Ben Silva", 2, money("600.00"))],
        ordered=True,
    )


def test_two_lines_in_one_pay_run_are_one_run_and_the_biggest_total_comes_first(db):
    _people_and_runs(db)
    db.insert("pay_items", [
        pay_item(601, 5, 1, "OVERTIME", "300.00"),
        pay_item(602, 5, 1, "OVERTIME", "300.00"),
        pay_item(603, 1, 2, "OVERTIME", "300.00"),
        pay_item(604, 5, 2, "OVERTIME", "300.00"),
        pay_item(605, 1, 3, "OVERTIME", "300.00"),
        pay_item(606, 5, 3, "OVERTIME", "200.00"),
        pay_item(607, 5, 3, "OVERTIME", "200.00"),
        pay_item(608, 5, 4, "OVERTIME", "300.00"),
        pay_item(609, 6, 4, "OVERTIME", "300.00"),
    ])

    assert_report(
        db.run("overtime_watchlist"),
        columns=COLUMNS,
        rows=[
            (3, "Cara Nguyen", 2, money("700.00")),
            (2, "Ben Silva", 2, money("600.00")),
            (4, "Abe Patel", 2, money("600.00")),
        ],
        ordered=True,
    )
