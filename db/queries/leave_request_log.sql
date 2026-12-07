-- Every leave request with the name of the person who made it, oldest first.
SELECT
  lr.leave_request_id,
  CONCAT(e.first_name, ' ', e.last_name) AS employee_name,
  lr.leave_type,
  lr.start_date,
  lr.days,
  lr.status
FROM leave_requests AS lr
INNER JOIN employees AS e
  ON e.employee_id = lr.employee_id
ORDER BY
  lr.start_date,
  lr.leave_request_id;
