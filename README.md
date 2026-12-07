# HR Reports II — Joins & Rollups — scenario

You're on the people-analytics team at a mid-sized employer. HR and finance run the
business off a folder of SQL reports over the HR database. Some reports work and are
tested. Three that payroll, finance and the people team asked for were never written,
and one that finance reads every month has been overstating how many people each
department has.

Read these, in order:

1. `docs/domain.md` — the database, the tables, the ground rules
2. `docs/user-stories.md` — S1, S2, S3
3. `docs/bug-reports.md` — B1
4. `docs/rubric.md` — what a reviewer looks for beyond the tests

## Stack

MySQL 8.4. Each report is one `SELECT` statement in its own file under `db/queries/`.
The tests are Python (pytest) — you run them, you do not need to write Python to do
the work.

A Codespace has everything running, database included — this is the supported path.

## Getting started

```bash
python tools/run_report.py department_locations   # run a report against the sample data
python tools/run_report.py --shell                # explore the data: type SQL, end with ;
python -m pytest -m S1                            # one work item (likewise S2, S3, B1, Regression)
./scripts/check.sh                                # per-work-item summary
```

## Your work

Everything you need to change is in `db/queries/`. Each work item names its report
file. The tests in `tests/` define each report's output exactly — column names, their
order, the rows, and the row order where the story gives one. Each test loads a few
rows of its own, so the sample data is yours to explore and never affects a result.

## Running the checks

In a Codespace the database is already up; run the commands above.

On your own machine you need Docker and Python 3.11. Start Docker Desktop first, then:

```bash
pip install -r requirements.txt
./scripts/check.sh            # scripts\check.ps1 in PowerShell
```

The check script starts MySQL in a Docker container named `hr-reports-db` the first
time and reuses it afterwards. If something on your machine already uses port 3306
(a local MySQL install often does), set `DB_PORT` to a free port before running
anything. If `hr-reports-db` was already created, remove it first
(`docker rm -f hr-reports-db`) so the new port takes effect. To start over with fresh
sample data: `docker rm -f hr-reports-db`.

The HR Reports scenarios share that container — they use the same database. If it will
not start (for example, after deleting the folder it was first created from), remove it
the same way and run the check script again.

## Grading

Every push runs the `Grade` workflow and writes a scorecard to the run summary. A work
item earns its points only when its whole category passes. Skipping tests doesn't help:
any skipped test zeroes its category.

<!-- grading-table:start -->
| Work item | Points |
| --- | --- |
| S1 — Pay slip lines | 20 |
| S2 — Department payroll cost | 20 |
| S3 — Overtime watchlist | 20 |
| B1 — Department headcount is too high | 20 |
| Regression — existing reports | 20 |
<!-- grading-table:end -->

Breaking a report that already works costs you the 20 Regression points — extending
without breaking is the job.
