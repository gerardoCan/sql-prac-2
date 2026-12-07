# Bug reports

Bug tests are already written and failing (`tests/`). A bug earns its points when its
category passes. The report describes what users see — finding the cause is part of
the work.

## B1 — Department headcount is too high (20 points)

Filed by: Finance

Report: `db/queries/department_headcount_and_leave.sql`

The department summary shows each department's headcount next to the leave its people
have had approved. The leave figures match our own records. The headcounts do not:
Finance is five people, and the report says eight. Engineering and Support each come
out one too high as well. Sales, Operations and People are right, and so is
Facilities, which has nobody in it.

Nobody caught it for months, because the leave column — the one the report was built
for — has always been correct.

**Expected**

- `headcount` is the number of people in the department: everyone on file for it,
  current or former, whether or not they have ever asked for leave.
- `approved_leave_days` stays as it is today: the total `days` of the department's
  approved leave requests, and 0 when there are none.
- A department with nobody in it is still listed, with 0 and 0.
- The columns and their order do not change; rows stay ordered by `department_name`.
