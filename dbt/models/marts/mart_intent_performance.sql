-- How well the bot handles each intent over the last 30 days of data.
with recent as (
    select *
    from {{ ref('stg_calls') }}
    where call_date > (select max(call_date) from {{ ref('stg_calls') }}) - 30
)

select
    intent,
    count(*)                                                        as total_calls,
    round(
        sum(case when is_contained then 1 else 0 end)::numeric
        / nullif(sum(case when not is_abandoned then 1 else 0 end), 0), 4
    )                                                               as containment_rate,
    round(avg(duration_seconds) filter (where not is_abandoned)::numeric, 1) as avg_handle_time_s,
    round(avg(sentiment_score)::numeric, 3)                         as avg_sentiment,
    rank() over (order by count(*) desc)                            as volume_rank
from recent
group by intent
