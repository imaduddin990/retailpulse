select distinct md5(campaign_id) campaign_sk, campaign_id, campaign_name, channel from {{ ref('stg_campaign_spend') }}
