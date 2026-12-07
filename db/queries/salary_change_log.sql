-- Every salary change on file, per person in date order.
SELECT
  e.employee_id,
  CONCAT(e.first_name, ' ', e.last_name) AS employee_name,
  sh.effective_date,
  sh.annual_salary
FROM salary_history AS sh
INNER JOIN employees AS e
  ON e.employee_id = sh.employee_id
ORDER BY
  e.employee_id,
  sh.effective_date;
