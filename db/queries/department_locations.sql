-- Where each department sits.
SELECT
  d.department_name,
  l.city,
  l.country
FROM departments AS d
INNER JOIN locations AS l
  ON l.location_id = d.location_id
ORDER BY
  d.department_name;
