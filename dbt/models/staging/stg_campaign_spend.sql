with ranked as (select *, row_number() over(partition by campaign_id, spend_date order by _ingested_at desc) n from {{ source('raw','campaign_spend') }})
select campaign_id, spend_date::date, channel, campaign_name, spend::numeric, impressions::integer, clicks::integer, conversions::integer from ranked where n=1 and spend::numeric >= 0
