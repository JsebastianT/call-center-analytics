-- Fails if any call starts after the end of its own call_date.
select call_id
from {{ ref('stg_calls') }}
where started_at::date <> call_date
