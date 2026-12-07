# User stories

Story tests are already written (`tests/`). A story earns its points when its whole
category passes. The tests define the output exactly: column names in order, the rows,
and the row order. How you write the query is your call.

Each story's report file exists already and runs — it just returns nothing useful yet.

## S1 — Pay slip lines (20 points)

Payroll wants to check the last pay run of the quarter line by line before the books
close: what was paid, to whom, and where that person sits.

Write the report in `db/queries/pay_slip_lines.sql`.

**Acceptance criteria**

- One row per `pay_items` row of the pay run whose `pay_date` is 2026-03-31, leaving
  out deductions. Every other kind of line is listed.
- Output columns, in this order:
  - `pay_item_id`
  - `employee_id`
  - `employee_name` — first name, a space, last name
  - `department_name`
  - `city` — the city of the department's office
  - `item_type`
  - `amount`
- Someone not assigned to a department is still listed; `department_name` and `city`
  are NULL for them.
- Ordered by `employee_id`, then `pay_item_id`.

## S2 — Department payroll cost (20 points)

Finance wants to see what each department costs in gross pay, pay run by pay run.

Write the report in `db/queries/department_payroll_cost.sql`.

**Acceptance criteria**

- One row for each department in each pay run in which at least one of its people has
  gross pay (see *Money* in `docs/domain.md`).
- Output columns, in this order:
  - `pay_date`
  - `department_name`
  - `employees_paid` — how many of the department's people have gross pay in that pay
    run; a person with several lines is one person
  - `gross_total` — the department's gross pay in that pay run
- Deductions are not gross pay: they add nothing to `gross_total`, and someone whose
  only line in a pay run is a deduction is not one of `employees_paid`.
- People not assigned to a department are not part of any department's cost.
- Ordered by `pay_date` (earliest first), then `department_name`.

## S3 — Overtime watchlist (20 points)

The people team reviews sustained overtime every quarter. One heavy pay run is not a
pattern; a large total spread over several pay runs is.

Write the report in `db/queries/overtime_watchlist.sql`.

**Acceptance criteria**

- One row per employee whose overtime in the first quarter of 2026 (see *Pay runs* in
  `docs/domain.md`) comes to more than 500.00 in total **and** was paid in at least two
  different pay runs.
- Only `OVERTIME` lines count. Two overtime lines in the same pay run are one pay run.
- Output columns, in this order:
  - `employee_id`
  - `employee_name` — first name, a space, last name
  - `overtime_runs` — the number of pay runs in the quarter in which the person has
    overtime
  - `overtime_total` — the person's overtime in the quarter, in total
- Ordered by `overtime_total` (largest first), then `employee_id`.
