with source as (
    select * from {{ source('raw', 'raw_calls') }}
)

select
    call_id,
    call_date,
    started_at,
    extract(hour from started_at)::int                as call_hour,
    extract(isodow from started_at)::int               as iso_weekday,
    duration_seconds,
    intent,
    channel,
    outcome,
    sentiment_score,
    outcome = 'resolved_by_bot'                        as is_contained,
    outcome = 'transferred_to_agent'                   as is_transferred,
    outcome = 'abandoned'                              as is_abandoned
from source
