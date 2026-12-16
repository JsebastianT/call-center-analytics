-- Fails if a weekday/hour pair appears more than once in the hourly mart.
select iso_weekday, call_hour, count(*)
from {{ ref('mart_hourly_volume') }}
group by iso_weekday, call_hour
having count(*) > 1
