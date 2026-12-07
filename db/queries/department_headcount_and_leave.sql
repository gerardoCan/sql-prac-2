-- Department headcount beside the leave its people have had approved.
SELECT
  d.department_name,
  COUNT(e.employee_id) AS headcount,
  COALESCE(SUM(lr.days), 0) AS approved_leave_days
FROM departments AS d
LEFT JOIN employees AS e
  ON e.department_id = d.department_id
-- Only approved requests count towards the total.
LEFT JOIN leave_requests AS lr
  ON lr.employee_id = e.employee_id
  AND lr.status = 'APPROVED'
GROUP BY
  d.department_id,
  d.department_name
ORDER BY
  d.department_name;
