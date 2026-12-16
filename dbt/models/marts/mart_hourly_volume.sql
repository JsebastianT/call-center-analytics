-- Average calls per hour of day and weekday: used for staffing the human agents.
with per_day_hour as (
    select call_date, iso_weekday, call_hour, count(*) as calls,
           sum(case when is_transferred then 1 else 0 end) as transfers
    from {{ ref('stg_calls') }}
    group by call_date, iso_weekday, call_hour
)

select
    iso_weekday,
    call_hour,
    round(avg(calls)::numeric, 1)     as avg_calls,
    round(avg(transfers)::numeric, 1) as avg_transfers_to_agents
from per_day_hour
group by iso_weekday, call_hour
