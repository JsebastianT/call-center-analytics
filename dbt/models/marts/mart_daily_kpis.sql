-- One row per day with the KPIs a contact-center manager tracks.
-- Containment = calls fully resolved by the bot, over calls that were not abandoned.
select
    call_date,
    count(*)                                                        as total_calls,
    sum(case when is_contained then 1 else 0 end)                   as contained_calls,
    sum(case when is_transferred then 1 else 0 end)                 as transferred_calls,
    sum(case when is_abandoned then 1 else 0 end)                   as abandoned_calls,
    round(
        sum(case when is_contained then 1 else 0 end)::numeric
        / nullif(sum(case when not is_abandoned then 1 else 0 end), 0), 4
    )                                                               as containment_rate,
    round(avg(case when is_abandoned then 1.0 else 0.0 end)::numeric, 4) as abandonment_rate,
    round(avg(duration_seconds) filter (where not is_abandoned)::numeric, 1) as avg_handle_time_s,
    round(avg(sentiment_score)::numeric, 3)                         as avg_sentiment
from {{ ref('stg_calls') }}
group by call_date
