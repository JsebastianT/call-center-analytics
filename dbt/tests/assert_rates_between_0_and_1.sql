-- Fails if any daily rate falls outside [0, 1].
select call_date, containment_rate, abandonment_rate
from {{ ref('mart_daily_kpis') }}
where containment_rate not between 0 and 1
   or abandonment_rate not between 0 and 1
